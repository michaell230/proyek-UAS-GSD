# Pemetaan Kolaborasi Riset dan Rekomendasi Dosen Pembimbing Skripsi FMIPA UNESA Berbasis Heterogeneous GNN

Repositori proyek Ujian Akhir Semester (UAS) mata kuliah **Graf Sains Data** (Semester Gasal 2026/2027), Program Studi S1 Sains Data, Fakultas Matematika dan Ilmu Pengetahuan Alam, Universitas Negeri Surabaya.

* **Repositori GitHub:** https://github.com/michaell230/proyek-UAS-GSD
* **Kategori Permasalahan Graf:** Link Prediction (*Inductive Heterogeneous Graph Learning*)
* **Tema Unggulan UNESA:** Kependidikan Tinggi

---

## Anggota Tim (Kelas 2023 D)
* **Michael Fahrudin** (`23031554___`) — Ketua
* **Farah Raina Febiana** (`23031554132`)
* **Reva Deshinta Isyana** (`23031554153`)
* **Zahra Zaskia Nabila** (`23031554222`)

> **Catatan:** Lengkapi 3 digit akhir NIM anggota di atas dan pada `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` sebelum paparan proposal / pengumpulan final.

---

## Ringkasan Proyek & Capaian Eksperimen
Proyek ini memodelkan ekosistem publikasi ilmiah dari **52 dosen aktif** (`52/52` terpadankan) pada **5 program studi serumpun** FMIPA UNESA (S1 Sains Data, S1 Kecerdasan Artifisial, S1 Matematika, S1 Sains Aktuaria, dan S1 Pendidikan Matematika) ke dalam **Heterogeneous Knowledge Graph** berisi **1.906 simpul** (`52` Dosen, `1.247` Publikasi tahun 2020–2026, `607` Topik) dan **7.499 busur utama** (`1.561` `MENULIS`, `233` `BERKOLABORASI`, `3.741` `MEMBAHAS`, `1.964` `PAKAR_DI`).

Model **Semantic-Residual Heterogeneous GraphSAGE (`to_hetero`)** 2 lapis (`LayerNorm` + *Skip-Sum* + *L2-Normalized Scoring Head*) dilatih dan dievaluasi dengan **Temporal Holdout Split** (`Train <= 2024`, `Val 2025`, `Test 2026`) yang **100% bebas kebocoran jalur 2-hop** (`Val 2-hop = 0`, `Test 2-hop = 0`):

| Model | ROC-AUC | Average Precision | Filtered MRR (607) | Hits@10 (Full-607) | Recall@10 (Full-607) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Baseline 0: Random Guess | 0.4812 | 0.4866 | 0.0365 | 0.1042 | 0.0173 |
| Baseline 1: Cosine Similarity (Non-Graf) | 0.6514 | 0.6560 | 0.1131 | 0.2500 | 0.0874 |
| Baseline 2: MLP (Non-Graf) | 0.5996 | **0.6657** | **0.1935** | **0.4792** | **0.1659** |
| **Model Utama: Heterogeneous GraphSAGE** | **0.6521** | 0.6572 | 0.1716 | 0.4167 | 0.1584 |

---

## Struktur Repositori
```text
.
├── README.md                                                     # Dokumentasi proyek, metrik aktual, & panduan eksekusi
├── MANAJEMEN_TIM_DAN_KEKURANGAN.md                               # Papan kontrol progres, pembagian tugas, & audit kekurangan
├── requirements.txt                                              # Daftar dependensi pustaka Python terverifikasi
├── .gitignore                                                    # Aturan pengecualian Git (termasuk .env & raw .json.gz)
├── docs/
│   ├── UAS-GSD26.pdf                                             # Panduan resmi UAS dari dosen
│   ├── PLANNING_PROYEK_FINAL.md                                  # Acuan teknis final yang selaras dengan Proposal
│   ├── Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx       # Dokumen proposal proyek tim
│   └── templates/                                                # Template resmi (Proposal, Kemajuan, Laporan, Form AI)
├── dataset/
│   ├── DATA_DICTIONARY.md                                        # Deskripsi skema tabel dan statistik aktual graf
│   ├── reference/
│   │   ├── master_dosen_fmipa.csv                                # Data referensi 52 dosen dari 5 prodi serumpun
│   │   └── openalex_author_mapping.csv                           # Pemetaan OpenAlex Author ID terkurasi
│   ├── raw/
│   │   └── .gitkeep                                              # Direktori arsip mentah OpenAlex (.json.gz, di-ignore Git)
│   └── processed/                                                # 7 berkas CSV graf bersih (nodes_*.csv & edges_*.csv)
├── notebooks/
│   ├── 01_akuisisi_data_openalex.ipynb                           # Penarikan metadata 52 dosen via OpenAlex REST API
│   ├── 02_wrangling_cleaning.ipynb                               # Entity matching, rekonstruksi abstrak, & ekspor CSV
│   ├── 03_eksplorasi_jaringan.ipynb                              # ENA centrality, komunitas Louvain, & visualisasi jaringan
│   └── 04_modeling_gnn_evaluasi.ipynb                            # Temporal HeteroData, GraphSAGE, & simulasi rekomendasi
└── outputs/
    ├── visualisasi_mentah/                                       # Grafik PNG eksplorasi jaringan, plot GNN, & HTML interaktif
    └── results/                                                  # Tabel ENA centrality, evaluasi model, & simulasi skripsi
```

---

## Cara Menjalankan Kode
1. **Kloning repositori dan pasang dependensi:**
   ```bash
   git clone https://github.com/michaell230/proyek-UAS-GSD.git
   cd proyek-UAS-GSD
   pip install -r requirements.txt
   ```
2. **Siapkan API Key gratis OpenAlex (untuk menjalankan ulang Notebook `01`):**
   * Daftar gratis di https://openalex.org (*Account Settings*) lalu simpan ke file `.env` lokal Anda (`OPENALEX_API_KEY=...`, jangan pernah di-commit ke Git).
3. **Jalankan Notebook secara berurutan di folder `notebooks/`:**
   * `01_akuisisi_data_openalex.ipynb` $\rightarrow$ menghasilkan `dataset/reference/openalex_author_mapping.csv` dan `dataset/raw/raw_openalex_unesa.json.gz`.
   * `02_wrangling_cleaning.ipynb` $\rightarrow$ menghasilkan 7 berkas CSV di `dataset/processed/` dan memperbarui `dataset/DATA_DICTIONARY.md`.
   * `03_eksplorasi_jaringan.ipynb` $\rightarrow$ menghasilkan analisis ENA (`outputs/results/ena_centrality_dosen.csv`) dan visualisasi PNG + HTML PyVis interaktif di `outputs/visualisasi_mentah/`.
   * `04_modeling_gnn_evaluasi.ipynb` $\rightarrow$ melatih & mengevaluasi Heterogeneous GraphSAGE vs Baseline secara temporal, lalu menyimpan hasil di `outputs/results/` dan `outputs/visualisasi_mentah/`.
