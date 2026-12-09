"""Train and export deterministic Heterogeneous GraphSAGE weights & embeddings for fast GUI inference."""

import random
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sentence_transformers import SentenceTransformer
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
from torch_geometric.data import HeteroData

try:
    from app.model_defs import (
        MODEL_NAME,
        PRODI_ORDER,
        SEED,
        UAS_ROOT,
        HeteroLinkPredModel,
    )
except ImportError:
    from model_defs import (
        MODEL_NAME,
        PRODI_ORDER,
        SEED,
        UAS_ROOT,
        HeteroLinkPredModel,
    )

ARTIFACT_PATH = UAS_ROOT / "models" / "gnn_artifacts.pt"
FALLBACK_ARTIFACT_PATH = Path("/tmp/gnn_artifacts.pt")


def resolve_artifact_path() -> Path:
    """Return existing artifact path or writable target path (with /tmp fallback for Spaces)."""
    if ARTIFACT_PATH.exists():
        return ARTIFACT_PATH
    if FALLBACK_ARTIFACT_PATH.exists():
        return FALLBACK_ARTIFACT_PATH
    try:
        ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
        probe = ARTIFACT_PATH.parent / ".write_test"
        probe.touch()
        probe.unlink()
        return ARTIFACT_PATH
    except OSError:
        FALLBACK_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
        return FALLBACK_ARTIFACT_PATH


def _sample_negatives(pos_pairs, forbidden_set, n_dosen: int, n_topik: int, seed: int = 42):
    rng = np.random.default_rng(seed)
    negs = []
    used = set(forbidden_set)
    for d, _ in pos_pairs:
        while True:
            t_neg = int(rng.integers(0, n_topik))
            if (d, t_neg) not in used:
                negs.append((d, t_neg))
                used.add((d, t_neg))
                break
    return negs


def _pack_sup(pos_l, neg_l):
    pairs = pos_l + neg_l
    lbl = [1.0] * len(pos_l) + [0.0] * len(neg_l)
    ei = torch.tensor(np.array(pairs).T, dtype=torch.long)
    y = torch.tensor(lbl, dtype=torch.float)
    return ei, y


def build_and_save_artifacts(force: bool = False) -> Path:
    """Replicate NB04 training pipeline and save cached model state & embeddings."""
    target_path = resolve_artifact_path()
    if target_path.exists() and not force:
        return target_path

    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    proc_dir = UAS_ROOT / "dataset" / "processed"
    df_dosen = pd.read_csv(proc_dir / "nodes_dosen.csv").reset_index(drop=True)
    df_pub = pd.read_csv(proc_dir / "nodes_publikasi.csv").reset_index(drop=True)
    df_topik = pd.read_csv(proc_dir / "nodes_topik.csv").reset_index(drop=True)
    df_menulis = pd.read_csv(proc_dir / "edges_menulis.csv")
    df_membahas = pd.read_csv(proc_dir / "edges_membahas.csv")

    dosen2idx = {aid: i for i, aid in enumerate(df_dosen["author_id"])}
    pub2idx = {wid: i for i, wid in enumerate(df_pub["work_id"])}
    topik2idx = {tid: i for i, tid in enumerate(df_topik["topic_id"])}

    df_pub["judul_clean"] = df_pub["judul"].fillna("").astype(str).str.strip()
    df_pub["abstrak_clean"] = df_pub["abstrak"].fillna("").astype(str).str.strip()
    teks_pub = [
        f"{j}. {a}".strip(" .") if a else j
        for j, a in zip(df_pub["judul_clean"], df_pub["abstrak_clean"])
    ]
    teks_topik = df_topik["nama_topik"].fillna("").astype(str).tolist()

    print("Memuat MiniLM & mengekstrak embedding semantik publikasi/topik...")
    encoder_lm = SentenceTransformer(MODEL_NAME, device=str(device))
    emb_pub = encoder_lm.encode(
        teks_pub, batch_size=64, show_progress_bar=False, normalize_embeddings=True
    ).astype(np.float32)
    emb_topik = encoder_lm.encode(
        teks_topik, batch_size=64, show_progress_bar=False, normalize_embeddings=True
    ).astype(np.float32)

    prodi_onehot = np.zeros((len(df_dosen), len(PRODI_ORDER)), dtype=np.float32)
    for i, pr in enumerate(df_dosen["prodi"]):
        if pr in PRODI_ORDER:
            prodi_onehot[i, PRODI_ORDER.index(pr)] = 1.0

    df_mpt = (
        df_menulis.merge(df_pub[["work_id", "tahun_terbit", "jumlah_sitasi"]], on="work_id")
        .merge(df_membahas, on="work_id")
    )
    df_mpt["tahun_terbit"] = df_mpt["tahun_terbit"].fillna(2020).astype(int)

    def bangun_snapshot_graf(max_year: int, fit_scalers=None):
        sub_pub = df_pub[df_pub["tahun_terbit"].fillna(2020) <= max_year].copy()
        valid_wids = set(sub_pub["work_id"])
        sub_menulis = df_menulis[df_menulis["work_id"].isin(valid_wids)]
        sub_membahas = df_membahas[df_membahas["work_id"].isin(valid_wids)]
        sub_mpt = df_mpt[df_mpt["tahun_terbit"] <= max_year]

        pub_yrs = df_pub[["tahun_terbit"]].fillna(sub_pub["tahun_terbit"].median()).values
        pub_cit = np.log1p(df_pub[["jumlah_sitasi"]].fillna(0).values)
        in_mask = df_pub["work_id"].isin(valid_wids).values.astype(np.float32)[:, None]

        topik_freq = sub_membahas["topic_id"].value_counts().to_dict()
        freq_arr = np.log1p(
            df_topik["topic_id"].map(lambda t: topik_freq.get(t, 0)).values.reshape(-1, 1)
        )

        emb_dosen_snap = np.zeros((len(df_dosen), emb_pub.shape[1]), dtype=np.float32)
        pub_by_aid = sub_menulis.groupby("author_id")["work_id"].apply(list).to_dict()
        pub_cit_map = dict(zip(sub_pub["work_id"], sub_pub["jumlah_sitasi"].fillna(0)))
        prod_arr = np.zeros((len(df_dosen), 2), dtype=np.float32)
        for i, aid in enumerate(df_dosen["author_id"]):
            wids = [w for w in pub_by_aid.get(aid, []) if w in pub2idx]
            prod_arr[i, 0] = np.log1p(len(wids))
            prod_arr[i, 1] = np.log1p(sum(pub_cit_map.get(w, 0) for w in wids))
            if wids:
                w_indices = [pub2idx[w] for w in wids]
                vec = emb_pub[w_indices].mean(axis=0)
                norm = np.linalg.norm(vec)
                emb_dosen_snap[i] = vec / norm if norm > 0 else vec

        if fit_scalers is None:
            sc_yr = StandardScaler().fit(pub_yrs[in_mask[:, 0] > 0])
            sc_cit = StandardScaler().fit(pub_cit[in_mask[:, 0] > 0])
            sc_freq = StandardScaler().fit(freq_arr)
            sc_prod = StandardScaler().fit(prod_arr)
            fit_scalers = (sc_yr, sc_cit, sc_freq, sc_prod)
        else:
            sc_yr, sc_cit, sc_freq, sc_prod = fit_scalers

        x_pub_snap = np.hstack(
            [emb_pub * in_mask, sc_yr.transform(pub_yrs) * in_mask, sc_cit.transform(pub_cit) * in_mask]
        ).astype(np.float32)
        x_topik_snap = np.hstack([emb_topik, sc_freq.transform(freq_arr)]).astype(np.float32)
        x_dosen_snap = np.hstack(
            [emb_dosen_snap, sc_prod.transform(prod_arr), prodi_onehot]
        ).astype(np.float32)

        u_m = [dosen2idx[a] for a in sub_menulis["author_id"] if a in dosen2idx]
        v_m = [
            pub2idx[w]
            for a, w in zip(sub_menulis["author_id"], sub_menulis["work_id"])
            if a in dosen2idx and w in pub2idx
        ]
        ei_menulis = (
            torch.tensor([u_m, v_m], dtype=torch.long) if u_m else torch.empty((2, 0), dtype=torch.long)
        )

        u_b = [
            pub2idx[w]
            for w, t in zip(sub_membahas["work_id"], sub_membahas["topic_id"])
            if w in pub2idx and t in topik2idx
        ]
        v_b = [
            topik2idx[t]
            for w, t in zip(sub_membahas["work_id"], sub_membahas["topic_id"])
            if w in pub2idx and t in topik2idx
        ]
        ei_membahas = (
            torch.tensor([u_b, v_b], dtype=torch.long) if u_b else torch.empty((2, 0), dtype=torch.long)
        )

        dt_pairs = sorted(
            {
                (dosen2idx[a], topik2idx[t])
                for a, t in zip(sub_mpt["author_id"], sub_mpt["topic_id"])
                if a in dosen2idx and t in topik2idx
            }
        )
        ei_dt = (
            torch.tensor(np.array(dt_pairs).T, dtype=torch.long)
            if dt_pairs
            else torch.empty((2, 0), dtype=torch.long)
        )

        g = HeteroData()
        g["dosen"].x = torch.tensor(x_dosen_snap, dtype=torch.float)
        g["publikasi"].x = torch.tensor(x_pub_snap, dtype=torch.float)
        g["topik"].x = torch.tensor(x_topik_snap, dtype=torch.float)
        g["dosen", "menulis", "publikasi"].edge_index = ei_menulis
        g["publikasi", "ditulis_oleh", "dosen"].edge_index = ei_menulis.flip(0)
        g["publikasi", "membahas", "topik"].edge_index = ei_membahas
        g["topik", "dibahas_dalam", "publikasi"].edge_index = ei_membahas.flip(0)
        g["dosen", "memiliki_topik_penelitian", "topik"].edge_index = ei_dt
        g["topik", "dimiliki_oleh", "dosen"].edge_index = ei_dt.flip(0)
        return g, set(dt_pairs), fit_scalers

    g_2024, pos_2024, scalers_tr = bangun_snapshot_graf(2024, fit_scalers=None)
    g_2025, pos_2025, _ = bangun_snapshot_graf(2025, fit_scalers=scalers_tr)
    g_full, _, _ = bangun_snapshot_graf(2026, fit_scalers=scalers_tr)

    tr_pos_list = sorted(pos_2024)
    va_pos_list = sorted(pos_2025 - pos_2024)
    n_d, n_t = len(df_dosen), len(df_topik)
    va_neg_list = _sample_negatives(va_pos_list, pos_2025, n_d, n_t, seed=101)
    va_edge_idx, va_edge_lbl = _pack_sup(va_pos_list, va_neg_list)
    va_y_np = va_edge_lbl.numpy()

    g24_dev = g_2024.to(device)
    gfull_dev = g_full.to(device)
    va_ei_dev = va_edge_idx.to(device)
    criterion = nn.BCEWithLogitsLoss()

    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    in_dims = {k: g_2024[k].x.shape[1] for k in ["dosen", "publikasi", "topik"]}
    model = HeteroLinkPredModel(g_2024.metadata(), in_dims, hidden_dim=128, w_raw=0.60).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=2e-3)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=12
    )

    history = {"epoch": [], "train_loss": [], "val_auc": [], "val_ap": []}
    best_val_auc, best_state, patience_cnt = -1.0, None, 0

    print("Melatih model Heterogeneous GraphSAGE (replikasi NB04)...")
    for epoch in range(1, 121):
        tr_neg_ep = _sample_negatives(tr_pos_list, pos_2024, n_d, n_t, seed=420 + epoch)
        tr_ei_ep, tr_y_ep = _pack_sup(tr_pos_list, tr_neg_ep)
        tr_ei_ep, tr_y_ep = tr_ei_ep.to(device), tr_y_ep.to(device)

        model.train()
        optimizer.zero_grad()
        logits = model(g24_dev.x_dict, g24_dev.edge_index_dict, tr_ei_ep)
        loss = criterion(logits, tr_y_ep)
        loss.backward()
        optimizer.step()

        model.eval()
        with torch.no_grad():
            v_logits = model(g24_dev.x_dict, g24_dev.edge_index_dict, va_ei_dev)
            v_probs = torch.sigmoid(v_logits).cpu().numpy()
            v_auc = roc_auc_score(va_y_np, v_probs)
            v_ap = average_precision_score(va_y_np, v_probs)

        scheduler.step(v_auc)
        history["epoch"].append(epoch)
        history["train_loss"].append(float(loss.item()))
        history["val_auc"].append(float(v_auc))
        history["val_ap"].append(float(v_ap))

        if v_auc > best_val_auc:
            best_val_auc = v_auc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}
            patience_cnt = 0
        else:
            patience_cnt += 1
            if patience_cnt >= 35:
                print(f"Early stopping pada epoch {epoch} (Best Val AUC: {best_val_auc:.4f})")
                break

    print(f"Best Val ROC-AUC (2025): {best_val_auc:.4f}")
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        z_full = {
            k: v.cpu() for k, v in model.encode(gfull_dev.x_dict, gfull_dev.edge_index_dict).items()
        }

    target_path.parent.mkdir(parents=True, exist_ok=True)
    node_types, edge_types = g_2024.metadata()
    bundle = {
        "model_state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
        "metadata": (list(node_types), [tuple(et) for et in edge_types]),
        "in_dims": in_dims,
        "hidden_dim": 128,
        "w_raw": 0.60,
        "best_val_auc": float(best_val_auc),
        "history": history,
        "z_full": z_full,
        "x_dict_full": {k: v.cpu() for k, v in g_full.x_dict.items()},
        "emb_pub": emb_pub,
        "emb_topik": emb_topik,
    }
    torch.save(bundle, target_path)
    print("Artefak model & cache embedding tersimpan di:", target_path)
    return target_path


if __name__ == "__main__":
    build_and_save_artifacts(force=True)
