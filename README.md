---
title: Rekomendasi Dospem FMIPA UNESA
emoji: 🎓
colorFrom: blue
colorTo: yellow
sdk: gradio
sdk_version: 5.49.1
app_file: hf_app.py
pinned: false
---

# Prediksi Dosen Pembimbing Skripsi Berdasarkan Kesesuaian Topik Penelitian Menggunakan Heterogeneous Graph Neural Network di FMIPA UNESA

Repositori proyek Ujian Akhir Semester (UAS) mata kuliah **Graf Sains Data** (Semester Gasal 2026/2027), Program Studi S1 Sains Data, Fakultas Matematika dan Ilmu Pengetahuan Alam, Universitas Negeri Surabaya.

* **Repositori GitHub:** https://github.com/michaell230/proyek-UAS-GSD
* **Kategori Permasalahan Graf:** Link Prediction (*Inductive Heterogeneous Graph Learning*)
* **Tema Unggulan UNESA:** Kependidikan Tinggi

---

## Anggota Tim (Kelas 2023 D)
* **Michael Fahrudin** (`23031554139`) — Ketua
* **Farah Raina Febiana** (`23031554132`)
* **Reva Deshinta Isyana** (`23031554153`)
* **Zahra Zaskia Nabila** (`23031554222`)

---

## Ringkasan Proyek & Capaian Eksperimen
Proyek ini memodelkan ekosistem publikasi ilmiah dari **52 dosen aktif** (`52/52` terpadankan) pada **5 program studi serumpun** FMIPA UNESA (S1 Sains Data, S1 Kecerdasan Artifisial, S1 Matematika, S1 Sains Aktuaria, dan S1 Pendidikan Matematika) ke dalam **Heterogeneous Knowledge Graph** dengan skema **3 tipe simpul dan 3 relasi utama** (tanpa relasi kolaborasi): **1.906 simpul** (`52` Dosen, `1.247` Publikasi tahun 2020–2026, `607` Topik Penelitian) dan **7.266 busur utama** (`1.561` `MENULIS`, `3.741` `MEMBAHAS`, `1.964` `MEMILIKI_TOPIK_PENELITIAN`, beserta relasi balik `ditulis_oleh`, `dibahas_dalam`, dan `dimiliki_oleh`).

Model **Semantic-Residual Heterogeneous GraphSAGE (`to_hetero`)** 2 lapis (`LayerNorm` + *Skip-Sum* + *L2-Normalized Semantic-Residual Scoring Head*) dilatih dan dievaluasi dengan **Temporal Holdout Split** (`Train <= 2024`, `Val 2025`, `Test 2026`) yang **100% bebas kebocoran jalur 2-hop** (`Val 2-hop = 0`, `Test 2-hop = 0`):

| Model | ROC-AUC | Average Precision | Filtered MRR (607) | Hits@10 (Full-607) | Recall@10 (Full-607) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Baseline: Random Guess | 0.4812 | 0.4866 | 0.0365 | 0.1042 | 0.0173 |
| **Model Utama: Heterogeneous GraphSAGE** | **0.6574** | **0.6584** | **0.1858** | **0.4583** | **0.1496** |

---

## Struktur Repositori
```text
.
├── README.md                                                     # Dokumentasi proyek, metrik aktual, & panduan eksekusi
├── hf_app.py                                                     # Entrypoint deploy gratis Hugging Face Spaces (Gradio SDK + FastAPI)
├── requirements.txt                                              # Daftar dependensi pustaka Python terverifikasi (lokal & Space)
├── requirements-deploy.txt                                       # Dependensi CPU-only ringan untuk container Docker portabel
├── Dockerfile                                                    # Konfigurasi Docker portabel (port 7860) untuk cloud/VPS
├── .dockerignore                                                 # Pengecualian berkas non-runtime saat build image Docker
├── .gitignore                                                    # Aturan pengecualian berkas pada Git (.env, raw JSON, model .pt, foto)
├── app/
│   ├── main.py                                                   # Server FastAPI & endpoint REST API antarmuka web
│   ├── engine.py                                                 # Mesin inferensi Heterogeneous GraphSAGE & pencarian direktori dosen
│   ├── model_defs.py                                             # Definisi arsitektur HomoSAGEEncoder & HeteroLinkPredModel
│   ├── export_artifacts.py                                       # Eksportir bobot terlatih & cache embedding graf
│   ├── templates/index.html                                      # Antarmuka web 3 tab (Rekomendasi, Direktori, Graf & Evaluasi)
│   └── static/                                                   # CSS kustom, pengendali JS, & folder opsional foto lokal dosen
├── models/
│   └── .gitkeep                                                  # Direktori cache gnn_artifacts.pt (dibangun otomatis saat run/build)
├── docs/
│   ├── Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx       # Dokumen proposal proyek tim
│   └── FTransparansi-Penggunaan-KA_Kelompok_2023D.docx           # Formulir pernyataan transparansi penggunaan KA resmi UNESA
├── dataset/
│   ├── DATA_DICTIONARY.md                                        # Deskripsi skema tabel dan statistik aktual graf
│   ├── reference/
│   │   ├── master_dosen_fmipa.csv                                # Data referensi 52 dosen dari 5 prodi serumpun
│   │   └── openalex_author_mapping.csv                           # Pemetaan OpenAlex Author ID terkurasi
│   ├── raw/
│   │   └── .gitkeep                                              # Direktori arsip mentah OpenAlex (.json.gz, di-ignore Git)
│   └── processed/                                                # 6 berkas CSV graf bersih (3 nodes_*.csv & 3 edges_*.csv)
├── notebooks/
│   ├── 01_akuisisi_data_openalex.ipynb                           # Penarikan metadata 52 dosen via OpenAlex REST API
│   ├── 02_wrangling_cleaning.ipynb                               # Entity matching, rekonstruksi abstrak, & ekspor CSV
│   ├── 03_eksplorasi_jaringan.ipynb                              # ENA bipartit, komunitas Louvain, & visualisasi jaringan
│   └── 04_modeling_gnn_evaluasi.ipynb                            # Temporal HeteroData, GraphSAGE, & simulasi rekomendasi
└── outputs/
    ├── visualisasi_mentah/                                       # Grafik PNG eksplorasi jaringan, plot GNN, & HTML interaktif
    └── results/                                                  # Tabel statistik dosen ENA, evaluasi model, & simulasi skripsi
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
   * `02_wrangling_cleaning.ipynb` $\rightarrow$ menghasilkan 6 berkas CSV di `dataset/processed/` dan memperbarui `dataset/DATA_DICTIONARY.md`.
   * `03_eksplorasi_jaringan.ipynb` $\rightarrow$ menghasilkan analisis ENA bipartit (`outputs/results/ena_statistik_dosen.csv`) serta visualisasi PNG (`01_distribusi_prodi_dan_publikasi.png`, `02_jejaring_dosen_topik.png`, `03_top_topik_fmipa.png`) dan HTML PyVis (`jejaring_dosen_topik_interaktif.html`) di `outputs/visualisasi_mentah/`.
   * `04_modeling_gnn_evaluasi.ipynb` $\rightarrow$ melatih & mengevaluasi Heterogeneous GraphSAGE vs Baseline Random Guess secara temporal, lalu menyimpan hasil di `outputs/results/` dan `outputs/visualisasi_mentah/`.

---

## Cara Menjalankan Aplikasi Web (GUI) Lokal
Setelah dependensi terpasang (`pip install -r requirements.txt`), jalankan perintah berikut dari root folder proyek (`UAS/`):
```bash
python app/export_artifacts.py
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Kemudian buka **`http://127.0.0.1:8000`** di browser. *(Langkah pertama `export_artifacts.py` hanya perlu dijalankan sekali untuk membangun cache `models/gnn_artifacts.pt`.)*

---

## Cara Deploy Publik Gratis (Hugging Face Spaces — Gradio SDK Gratis)
Repositori ini dikonfigurasi agar berjalan pada **Gradio SDK + CPU Basic (Free)** (`16 GB RAM, 2 vCPU, gratis`) dengan tetap menyajikan antarmuka web **FastAPI FMIPA UNESA** penuh di `/` melalui `hf_app.py`:
1. Buat Space baru di [huggingface.co/new-space](https://huggingface.co/new-space):
   * Pilih **Gradio** (template **Blank**)
   * Pilih hardware **CPU Basic (Free)**
2. Push repositori ke Space (atau hubungkan GitHub `michaell230/proyek-UAS-GSD` dari menu Space):
   ```bash
   git remote add hf https://huggingface.co/spaces/<username>/<nama-space>
   git push hf main
   ```
3. Tunggu proses instalasi & pembangunan cache model selesai (±3–6 menit). Setelah berstatus *Running*, buka URL publik Space (`https://<username>-<nama-space>.hf.space`) — halaman utama langsung menampilkan portal rekomendasi dosen pembimbing.
