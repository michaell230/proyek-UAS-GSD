"""Inference, directory filtering, and evaluation engine for the FMIPA UNESA Supervisor Recommender."""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

from app.export_artifacts import build_and_save_artifacts, resolve_artifact_path
from app.model_defs import MODEL_NAME, PRODI_ORDER, UAS_ROOT, HeteroLinkPredModel

PHOTOS_DIR = UAS_ROOT / "app" / "static" / "photos"
PHOTO_EXTS = (".jpg", ".jpeg", ".png", ".webp")

PRESET_DRAFTS = [
    {
        "id": "cnn-padi",
        "short_label": "CNN Penyakit Tanaman Padi",
        "default_prodi": "S1 Sains Data",
        "judul": "Deteksi Penyakit Tanaman Padi Menggunakan Convolutional Neural Network dan Transfer Learning",
        "abstrak": (
            "Penelitian ini mengklasifikasikan penyakit daun padi menggunakan arsitektur ResNet dan "
            "MobileNet berbasis citra digital untuk membantu petani."
        ),
    },
    {
        "id": "risiko-asuransi",
        "short_label": "Risiko Klaim Asuransi Kesehatan",
        "default_prodi": "S1 Sains Data",
        "judul": "Pemodelan Risiko Klaim Asuransi Kesehatan Menggunakan Regresi Logistik dan Machine Learning",
        "abstrak": (
            "Analisis prediksi probabilitas klaim asuransi menggunakan model aktuarial, random forest, "
            "dan gradient boosting pada data peserta asuransi."
        ),
    },
    {
        "id": "sentimen-indobert-kg",
        "short_label": "Sentimen Aplikasi Pendidikan & KG",
        "default_prodi": "S1 Sains Data",
        "judul": "Analisis Sentimen Ulasan Pengguna Aplikasi Pendidikan Menggunakan IndoBERT dan Knowledge Graph",
        "abstrak": (
            "Ekstraksi opini dan pemodelan relasi topik keluhan pengguna aplikasi pembelajaran daring "
            "berbasis transformer multibahasa dan graf pengetahuan."
        ),
    },
]


class SupervisorRecommenderEngine:
    """Thread-safe CPU inference and query engine backed by NB04 GNN artifacts and CSV graph tables."""

    def __init__(self) -> None:
        artifact_path = resolve_artifact_path()
        if not artifact_path.exists():
            artifact_path = build_and_save_artifacts(force=False)

        bundle = torch.load(artifact_path, map_location="cpu", weights_only=False)
        metadata = tuple(bundle["metadata"])
        self.model = HeteroLinkPredModel(
            metadata=metadata,
            in_dims=bundle["in_dims"],
            hidden_dim=int(bundle.get("hidden_dim", 128)),
            w_raw=float(bundle.get("w_raw", 0.60)),
        )
        self.model.load_state_dict(bundle["model_state_dict"])
        self.model.eval()

        self.best_val_auc = float(bundle.get("best_val_auc", 0.7114))
        self.z_full = {k: v.cpu() for k, v in bundle["z_full"].items()}
        self.x_dict_full = {k: v.cpu() for k, v in bundle["x_dict_full"].items()}
        self.emb_pub: np.ndarray = np.asarray(bundle["emb_pub"], dtype=np.float32)
        self.emb_topik: np.ndarray = np.asarray(bundle["emb_topik"], dtype=np.float32)

        self.encoder_lm = SentenceTransformer(MODEL_NAME, device="cpu")

        proc_dir = UAS_ROOT / "dataset" / "processed"
        res_dir = UAS_ROOT / "outputs" / "results"

        self.df_dosen = pd.read_csv(proc_dir / "nodes_dosen.csv").reset_index(drop=True)
        self.df_pub = pd.read_csv(proc_dir / "nodes_publikasi.csv").reset_index(drop=True)
        self.df_topik = pd.read_csv(proc_dir / "nodes_topik.csv").reset_index(drop=True)
        self.df_menulis = pd.read_csv(proc_dir / "edges_menulis.csv")
        self.df_membahas = pd.read_csv(proc_dir / "edges_membahas.csv")
        self.df_rel_dt = pd.read_csv(proc_dir / "edges_memiliki_topik_penelitian.csv")
        self.df_ena = pd.read_csv(res_dir / "ena_statistik_dosen.csv")
        self.df_eval = pd.read_csv(res_dir / "evaluasi_perbandingan_model.csv")

        self.df_pub["judul_clean"] = self.df_pub["judul"].fillna("").astype(str).str.strip()
        self.df_pub["tahun_int"] = pd.to_numeric(self.df_pub["tahun_terbit"], errors="coerce").fillna(2020).astype(int)
        self.df_pub["sitasi_int"] = pd.to_numeric(self.df_pub["jumlah_sitasi"], errors="coerce").fillna(0).astype(int)
        self.df_pub["doi_clean"] = self.df_pub["doi"].fillna("").astype(str).str.strip()
        self.df_pub["jenis_clean"] = self.df_pub["jenis_publikasi"].fillna("article").astype(str).str.strip()

        self.dosen2idx = {aid: i for i, aid in enumerate(self.df_dosen["author_id"])}
        self.pub2idx = {wid: i for i, wid in enumerate(self.df_pub["work_id"])}
        self.topik2idx = {tid: i for i, tid in enumerate(self.df_topik["topic_id"])}

        # Pre-index ENA stats, publications, and topics per lecturer for fast directory & modal responses
        self.ena_by_dosen: dict[str, dict[str, Any]] = {}
        for _, row in self.df_ena.iterrows():
            self.ena_by_dosen[str(row["author_id"])] = {
                "jumlah_topik_unik": int(row["jumlah_topik_unik"]),
                "total_frekuensi_topik": int(row["total_frekuensi_topik"]),
                "bipartite_degree_centrality": float(row["bipartite_degree_centrality"]),
                "komunitas_tematik": int(row["komunitas_tematik"]),
            }

        self.pub_indices_by_dosen: dict[str, list[int]] = {}
        self.pub_rows_by_dosen: dict[str, list[dict[str, Any]]] = {}
        for aid, grp in self.df_menulis.groupby("author_id"):
            wids = [w for w in grp["work_id"].tolist() if w in self.pub2idx]
            p_idxs = [self.pub2idx[w] for w in wids]
            self.pub_indices_by_dosen[str(aid)] = p_idxs
            sub_p = self.df_pub.iloc[p_idxs].sort_values(
                by=["tahun_int", "sitasi_int"], ascending=[False, False]
            )
            self.pub_rows_by_dosen[str(aid)] = [
                self._format_pub_record(r) for _, r in sub_p.iterrows()
            ]

        dt_enriched = self.df_rel_dt.merge(self.df_topik, on="topic_id", how="left")
        self.topics_by_dosen: dict[str, list[dict[str, Any]]] = {}
        for aid, grp in dt_enriched.groupby("author_id"):
            grp_sorted = grp.sort_values(
                by=["frekuensi_publikasi", "rata_rata_skor"], ascending=[False, False]
            )
            self.topics_by_dosen[str(aid)] = [
                {
                    "topic_id": str(r["topic_id"]),
                    "nama_topik": str(r["nama_topik"]),
                    "subfield": str(r.get("subfield") or ""),
                    "field": str(r.get("field") or ""),
                    "domain": str(r.get("domain") or ""),
                    "frekuensi_publikasi": int(r["frekuensi_publikasi"]),
                    "rata_rata_skor": round(float(r["rata_rata_skor"]), 4),
                }
                for _, r in grp_sorted.iterrows()
            ]

        linked_topics = self.df_topik[self.df_topik["topic_id"].isin(set(self.df_rel_dt["topic_id"]))]
        field_to_subfields: dict[str, list[str]] = {}
        for field_val, grp in linked_topics.groupby("field"):
            field_name = str(field_val).strip()
            if field_name:
                subs = sorted({str(s).strip() for s in grp["subfield"].dropna() if str(s).strip()})
                field_to_subfields[field_name] = subs
        self.field_to_subfields = dict(sorted(field_to_subfields.items(), key=lambda kv: kv[0]))

        prodi_counts = self.df_dosen["prodi"].value_counts().to_dict()
        self.prodi_list = [
            {"name": pr, "count": int(prodi_counts.get(pr, 0))}
            for pr in PRODI_ORDER
            if pr in prodi_counts
        ]

    @staticmethod
    def _format_pub_record(row: pd.Series, similarity: float | None = None) -> dict[str, Any]:
        work_id = str(row["work_id"])
        judul = str(row["judul_clean"])
        rec: dict[str, Any] = {
            "work_id": work_id,
            "judul": judul,
            "tahun_terbit": int(row["tahun_int"]),
            "jumlah_sitasi": int(row["sitasi_int"]),
            "jenis_publikasi": str(row["jenis_clean"]),
            "doi": str(row["doi_clean"]),
            "openalex_work_url": f"https://openalex.org/{work_id}",
            "scholar_url": f"https://scholar.google.com/scholar?q={quote_plus(judul)}",
        }
        if similarity is not None:
            rec["similarity"] = round(float(similarity), 4)
        return rec

    @staticmethod
    def _get_initials(nama: str) -> str:
        base = re.sub(r"^(Prof\.|Dr\.|Ir\.)\s+", "", str(nama).strip(), flags=re.IGNORECASE)
        base = base.split(",")[0].strip()
        parts = [re.sub(r"[^A-Za-z]", "", p) for p in base.split()]
        parts = [p for p in parts if p]
        if not parts:
            return "DS"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    @staticmethod
    def _get_photo_url(author_id: str) -> str | None:
        if not PHOTOS_DIR.exists():
            return None
        for ext in PHOTO_EXTS:
            candidate = PHOTOS_DIR / f"{author_id}{ext}"
            if candidate.exists() and candidate.is_file():
                return f"/static/photos/{candidate.name}"
        return None

    def get_metadata(self) -> dict[str, Any]:
        return {
            "stats": {
                "total_dosen": int(len(self.df_dosen)),
                "total_publikasi": int(len(self.df_pub)),
                "total_topik": int(len(self.df_topik)),
                "total_edges": int(len(self.df_menulis) + len(self.df_membahas) + len(self.df_rel_dt)),
                "sparsity_pct": 93.78,
            },
            "prodi_list": self.prodi_list,
            "fields": list(self.field_to_subfields.keys()),
            "field_to_subfields": self.field_to_subfields,
            "presets": PRESET_DRAFTS,
        }

    def recommend(
        self,
        judul: str,
        abstrak: str = "",
        filter_prodi: str | None = "S1 Sains Data",
        top_n: int = 5,
        top_k_topik: int = 5,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        j_clean = judul.strip()
        a_clean = abstrak.strip()
        teks_q = f"{j_clean}. {a_clean}" if a_clean else j_clean
        q_emb = self.encoder_lm.encode([teks_q], normalize_embeddings=True)[0]

        sims = self.emb_topik @ q_emb
        top_t_idx = np.argsort(sims)[::-1][:top_k_topik]
        top_t_weights = np.maximum(sims[top_t_idx], 0.0)
        top_t_weights = top_t_weights / (top_t_weights.sum() + 1e-8)

        prodi_norm = (filter_prodi or "").strip()
        if prodi_norm in ("", "ALL", "Semua Prodi", "Semua"):
            kandidat_mask = np.ones(len(self.df_dosen), dtype=bool)
            effective_prodi = "Semua Prodi FMIPA"
        else:
            kandidat_mask = (self.df_dosen["prodi"] == prodi_norm).values
            effective_prodi = prodi_norm

        kandidat_indices = np.where(kandidat_mask)[0]
        top_n_clamped = max(1, min(int(top_n), len(kandidat_indices))) if len(kandidat_indices) else 0

        matched_topics = [
            {
                "topic_id": str(self.df_topik.iloc[int(i)]["topic_id"]),
                "nama_topik": str(self.df_topik.iloc[int(i)]["nama_topik"]),
                "subfield": str(self.df_topik.iloc[int(i)]["subfield"]),
                "field": str(self.df_topik.iloc[int(i)]["field"]),
                "similarity": round(float(sims[int(i)]), 4),
            }
            for i in top_t_idx
        ]

        if len(kandidat_indices) == 0:
            return {
                "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
                "filter_prodi": effective_prodi,
                "total_candidates": 0,
                "matched_topics": matched_topics,
                "results": [],
            }

        skor_gnn = np.zeros(len(kandidat_indices), dtype=np.float64)
        with torch.no_grad():
            d_tensor = torch.tensor(kandidat_indices, dtype=torch.long)
            for w_t, tidx in zip(top_t_weights, top_t_idx):
                t_tensor = torch.full((len(kandidat_indices),), int(tidx), dtype=torch.long)
                ei_q = torch.stack([d_tensor, t_tensor], dim=0)
                probs = torch.sigmoid(self.model.decode(self.z_full, ei_q, self.x_dict_full)).numpy()
                skor_gnn += float(w_t) * probs

        pub_sim_all = self.emb_pub @ q_emb
        skor_pub_max = np.zeros(len(kandidat_indices), dtype=np.float64)
        for pos_idx, d_idx in enumerate(kandidat_indices):
            aid = str(self.df_dosen.iloc[int(d_idx)]["author_id"])
            p_idxs = self.pub_indices_by_dosen.get(aid, [])
            if p_idxs:
                top2_s = np.sort(pub_sim_all[p_idxs])[::-1][:2]
                skor_pub_max[pos_idx] = float(np.mean(top2_s))

        skor_total = 0.65 * skor_gnn + 0.35 * np.clip(skor_pub_max, 0.0, 1.0)
        urut = np.argsort(skor_total)[::-1][:top_n_clamped]

        results = []
        for rank, pos_idx in enumerate(urut, 1):
            d_idx = int(kandidat_indices[pos_idx])
            row_d = self.df_dosen.iloc[d_idx]
            aid = str(row_d["author_id"])
            p_idxs = self.pub_indices_by_dosen.get(aid, [])

            supporting_pubs = []
            if p_idxs:
                sub_p = self.df_pub.iloc[p_idxs].copy()
                sub_p["rel_sim"] = [float(pub_sim_all[p]) for p in p_idxs]
                for _, r_pub in sub_p.sort_values("rel_sim", ascending=False).head(2).iterrows():
                    supporting_pubs.append(
                        self._format_pub_record(r_pub, similarity=float(r_pub["rel_sim"]))
                    )

            lecturer_topics = self.topics_by_dosen.get(aid, [])
            ena = self.ena_by_dosen.get(aid, {})
            total_topics_count = int(ena.get("jumlah_topik_unik", len(lecturer_topics)))
            skor_val = float(skor_total[pos_idx])

            results.append(
                {
                    "rank": rank,
                    "author_id": aid,
                    "nama_dosen": str(row_d["nama_dosen"]),
                    "initials": self._get_initials(str(row_d["nama_dosen"])),
                    "photo_url": self._get_photo_url(aid),
                    "prodi": str(row_d["prodi"]),
                    "jumlah_publikasi_fmipa": int(row_d["jumlah_publikasi_fmipa"]),
                    "total_sitasi": int(row_d["total_sitasi"]),
                    "jumlah_topik_unik": total_topics_count,
                    "skor_kecocokan": round(skor_val, 4),
                    "skor_kecocokan_pct": round(skor_val * 100.0, 1),
                    "skor_gnn": round(float(skor_gnn[pos_idx]), 4),
                    "skor_publikasi": round(float(np.clip(skor_pub_max[pos_idx], 0.0, 1.0)), 4),
                    "openalex_url": f"https://openalex.org/authors/{aid}",
                    "top_topics": lecturer_topics[:3],
                    "extra_topics_count": max(0, total_topics_count - 3),
                    "supporting_publications": supporting_pubs,
                }
            )

        return {
            "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
            "filter_prodi": effective_prodi,
            "total_candidates": int(len(kandidat_indices)),
            "matched_topics": matched_topics,
            "results": results,
        }

    def list_lecturers(
        self,
        prodi: str = "",
        field: str = "",
        subfield: str = "",
        q: str = "",
    ) -> dict[str, Any]:
        q_norm = q.strip().lower()
        prodi_norm = prodi.strip()
        field_norm = field.strip()
        subfield_norm = subfield.strip()

        df_sorted = self.df_dosen.sort_values(
            by=["jumlah_publikasi_fmipa", "total_sitasi"], ascending=[False, False]
        )

        items = []
        for _, row in df_sorted.iterrows():
            aid = str(row["author_id"])
            nama = str(row["nama_dosen"])
            pr = str(row["prodi"])
            if prodi_norm and prodi_norm not in ("ALL", "Semua Prodi") and pr != prodi_norm:
                continue

            topics = self.topics_by_dosen.get(aid, [])
            if field_norm and not any(t["field"] == field_norm for t in topics):
                continue
            if subfield_norm and not any(t["subfield"] == subfield_norm for t in topics):
                continue

            if q_norm:
                haystack_parts = [nama.lower(), pr.lower()]
                haystack_parts.extend(t["nama_topik"].lower() for t in topics)
                haystack_parts.extend(p["judul"].lower() for p in self.pub_rows_by_dosen.get(aid, [])[:20])
                if not any(q_norm in part for part in haystack_parts):
                    continue

            ena = self.ena_by_dosen.get(aid, {})
            total_topik_unik = int(ena.get("jumlah_topik_unik", len(topics)))
            items.append(
                {
                    "author_id": aid,
                    "nama_dosen": nama,
                    "initials": self._get_initials(nama),
                    "photo_url": self._get_photo_url(aid),
                    "prodi": pr,
                    "jumlah_publikasi_fmipa": int(row["jumlah_publikasi_fmipa"]),
                    "total_sitasi": int(row["total_sitasi"]),
                    "jumlah_topik_unik": total_topik_unik,
                    "komunitas_tematik": int(ena.get("komunitas_tematik", 0)),
                    "openalex_url": f"https://openalex.org/authors/{aid}",
                    "top_topics": topics[:3],
                    "extra_topics_count": max(0, total_topik_unik - 3),
                }
            )

        return {"total": len(items), "lecturers": items}

    def get_lecturer_detail(self, author_id: str) -> dict[str, Any] | None:
        match = self.df_dosen[self.df_dosen["author_id"] == author_id]
        if match.empty:
            return None
        row = match.iloc[0]
        aid = str(row["author_id"])
        ena = self.ena_by_dosen.get(aid, {})
        topics = self.topics_by_dosen.get(aid, [])
        pubs = self.pub_rows_by_dosen.get(aid, [])
        return {
            "author_id": aid,
            "nama_dosen": str(row["nama_dosen"]),
            "initials": self._get_initials(str(row["nama_dosen"])),
            "photo_url": self._get_photo_url(aid),
            "prodi": str(row["prodi"]),
            "jumlah_publikasi_fmipa": int(row["jumlah_publikasi_fmipa"]),
            "total_sitasi": int(row["total_sitasi"]),
            "jumlah_topik_unik": int(ena.get("jumlah_topik_unik", len(topics))),
            "bipartite_degree_centrality": round(float(ena.get("bipartite_degree_centrality", 0.0)), 4),
            "komunitas_tematik": int(ena.get("komunitas_tematik", 0)),
            "openalex_url": f"https://openalex.org/authors/{aid}",
            "topics": topics[:12],
            "total_topics_count": len(topics),
            "publications": pubs,
        }

    def get_evaluation(self) -> dict[str, Any]:
        rows = self.df_eval.to_dict(orient="records")
        return {
            "metrics": rows,
            "temporal_split": {
                "train_label": "<= 2024",
                "train_pos": 1245,
                "val_label": "2025 (baru)",
                "val_pos": 419,
                "test_label": ">= 2026 (baru)",
                "test_pos": 300,
                "leakage_2hop": 0,
                "best_val_auc": round(self.best_val_auc, 4),
            },
            "visuals": {
                "gnn_eval_plot": "/outputs/visualisasi_mentah/04_training_dan_evaluasi_gnn.png",
                "pyvis_graph": "/outputs/visualisasi_mentah/jejaring_dosen_topik_interaktif.html",
                "ena_prodi_plot": "/outputs/visualisasi_mentah/01_distribusi_prodi_dan_publikasi.png",
                "ena_bipartite_plot": "/outputs/visualisasi_mentah/02_jejaring_dosen_topik.png",
                "ena_topics_plot": "/outputs/visualisasi_mentah/03_top_topik_fmipa.png",
            },
        }
