"""Shared model definitions and constants matching NB04 (04_modeling_gnn_evaluasi.ipynb)."""

from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import SAGEConv, to_hetero

UAS_ROOT = Path(__file__).resolve().parent.parent
SEED = 42
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
PRODI_ORDER = [
    "S1 Sains Data",
    "S1 Kecerdasan Artifisial",
    "S1 Matematika",
    "S1 Sains Aktuaria",
    "S1 Pendidikan Matematika",
]


class HomoSAGEEncoder(nn.Module):
    """2-layer GraphSAGE encoder with LayerNorm, PReLU, Dropout, and Skip-Sum residual."""

    def __init__(self, hidden_dim: int = 128, dropout: float = 0.25):
        super().__init__()
        self.conv1 = SAGEConv((-1, -1), hidden_dim, aggr="mean")
        self.ln1 = nn.LayerNorm(hidden_dim)
        self.act1 = nn.PReLU()
        self.conv2 = SAGEConv((-1, -1), hidden_dim, aggr="mean")
        self.ln2 = nn.LayerNorm(hidden_dim)
        self.act2 = nn.PReLU()
        self.drop = nn.Dropout(dropout)

    def forward(self, x, edge_index):
        h1 = self.drop(self.act1(self.ln1(self.conv1(x, edge_index))))
        h2 = self.act2(self.ln2(self.conv2(h1, edge_index)))
        return h1 + h2


class HeteroLinkPredModel(nn.Module):
    """Semantic-Residual Heterogeneous GraphSAGE with L2-normalized scoring head."""

    def __init__(self, metadata, in_dims: dict[str, int], hidden_dim: int = 128, w_raw: float = 0.60):
        super().__init__()
        self.w_raw = w_raw
        self.sem_proj = nn.Linear(384, hidden_dim)
        self.meta_proj = nn.ModuleDict(
            {k: nn.Linear(d - 384, hidden_dim // 4) for k, d in in_dims.items()}
        )
        self.pre_merge = nn.ModuleDict(
            {
                k: nn.Sequential(
                    nn.Linear(hidden_dim + hidden_dim // 4, hidden_dim),
                    nn.LayerNorm(hidden_dim),
                    nn.PReLU(),
                )
                for k in in_dims
            }
        )
        self.encoder = to_hetero(
            HomoSAGEEncoder(hidden_dim=hidden_dim, dropout=0.25),
            metadata,
            aggr="mean",
        )
        self.gnn_out = nn.Linear(hidden_dim, hidden_dim)
        self.alpha = nn.Parameter(torch.tensor(0.35))
        self.scale = nn.Parameter(torch.tensor(8.0))
        self.bias = nn.Parameter(torch.tensor(-1.0))

    def encode(self, x_dict, edge_index_dict):
        h_in, sem_map = {}, {}
        for k, v in x_dict.items():
            sem = self.sem_proj(v[:, :384])
            sem_map[k] = F.normalize(sem, dim=-1)
            meta_f = self.meta_proj[k](v[:, 384:])
            h_in[k] = self.pre_merge[k](torch.cat([sem, meta_f], dim=-1))
        z_g = self.encoder(h_in, edge_index_dict)
        return {
            k: F.normalize(
                sem_map[k] + self.alpha * F.normalize(self.gnn_out(z_g[k]), dim=-1),
                dim=-1,
            )
            for k in ["dosen", "topik"]
        }

    def decode(self, z_dict, edge_label_index, x_dict=None):
        u_d = z_dict["dosen"][edge_label_index[0]]
        u_t = z_dict["topik"][edge_label_index[1]]
        sim_gnn = (u_d * u_t).sum(dim=-1)
        if x_dict is not None:
            raw_cos = (
                x_dict["dosen"][edge_label_index[0], :384]
                * x_dict["topik"][edge_label_index[1], :384]
            ).sum(dim=-1)
            sim = (1.0 - self.w_raw) * sim_gnn + self.w_raw * raw_cos
        else:
            sim = sim_gnn
        return self.scale * sim + self.bias

    def forward(self, x_dict, edge_index_dict, edge_label_index):
        z_dict = self.encode(x_dict, edge_index_dict)
        return self.decode(z_dict, edge_label_index, x_dict)
