# Proyek UAS Graf Sains Data (Gasal 2026/2027)

**Pemetaan Kolaborasi Riset dan Rekomendasi Topik/Dosen Pembimbing Skripsi FMIPA UNESA Berbasis Heterogeneous Knowledge Graph**

> **Mata Kuliah:** Graf Sains Data (3 SKS) — Prodi S1 Sains Data, FMIPA Universitas Negeri Surabaya  
> **Kategori Permasalahan Graf:** Link Prediction (*Inductive Heterogeneous Graph Learning*)  
> **Tema Unggulan UNESA:** Kependidikan Tinggi  

---

## 1. Anggota Tim
* **Kelas:** `[2024-A / INT / ...]`
* **Ketua:** `[Nama Lengkap] ([NIM])` — *GitHub: `@username`*
* **Anggota 1:** `[Nama Lengkap] ([NIM])` — *GitHub: `@username`*
* **Anggota 2:** `[Nama Lengkap] ([NIM])` — *GitHub: `@username`*
* **Anggota 3:** `[Nama Lengkap] ([NIM])` — *GitHub: `@username`*
* **Anggota 4 (jika 5 orang):** `[Nama Lengkap] ([NIM])` — *GitHub: `@username`*
* **Tautan Dokumen Kerja Bersama (Google Docs/Sheet):** `[Tempel link di sini]`

---

## 2. Deskripsi Singkat Proyek
Proyek ini memodelkan ekosistem riset dosen di lingkungan FMIPA UNESA sebagai **Heterogeneous Knowledge Graph** yang menghubungkan tiga jenis entitas utama (`Dosen`, `Publikasi`, dan `Topik`) beserta relasi kolaborasi penulisan ilmiah. Dengan memanfaatkan arsitektur **Heterogeneous Graph Neural Network (GraphSAGE)** pada PyTorch Geometric, sistem mempelajari representasi struktural dan semantik untuk:
1. Memetakan jaringan kolaborasi riset dan peran sentral dosen (*Degree* & *Betweenness Centrality*).
2. Memprediksi kecocokan keahlian (`Link Prediction`) guna merekomendasikan calon dosen pembimbing skripsi yang relevan dengan topik penelitian mahasiswa.

---

## 3. Struktur Repositori

```text
.
├── README.md                        # Dokumentasi utama proyek
├── MANAJEMEN_TIM_DAN_KEKURANGAN.md  # Tracker pembagian tugas, kekurangan & deadline
├── requirements.txt                 # Dependensi library Python
├── .gitignore                       # Daftar file yang diabaikan Git (termasuk .env)
├── docs/
│   ├── UAS-GSD26.pdf                # Panduan resmi UAS dari dosen
│   └── templates/                   # Template Proposal, Kemajuan, Laporan Akhir, & Form AI
├── dataset/
│   ├── DATA_DICTIONARY.md           # Kamus data (nodes & edges)
│   ├── raw/                         # Data mentah hasil scraping / OpenAlex JSON
│   └── processed/                   # Data bersih (nodes_*.csv, edges_*.csv)
├── notebooks/                       # Seluruh source code dalam format Jupyter Notebook (.ipynb)
│   ├── 01_scraping_akuisisi.ipynb   # (Target) Akuisisi daftar dosen & OpenAlex API
│   ├── 02_wrangling_cleaning.ipynb  # (Target) Disambiguasi nama & pembentukan nodes/edges
│   ├── 03_ena_visualisasi_graf.ipynb# (Target) Exploratory Network Analysis & graf mentah
│   └── 04_modeling_gnn_evaluasi.ipynb# (Target) HeteroData, Baseline vs GraphSAGE, Evaluasi
└── outputs/
    └── visualisasi_mentah/          # Grafik mentah, screenshot corat-coret, plot training
```

---

## 4. Sumber Data & Cara Menjalankan

### Sumber Data Primer & Terbuka
1. **Daftar Dosen FMIPA UNESA:**
   * Direktori resmi fakultas/prodi: https://fmipa.unesa.ac.id/ & https://datascience.unesa.ac.id/
   * Portal SINTA UNESA (`Affiliation ID: 499`): https://sinta.kemdikbud.go.id/affiliations/profile/499
2. **Metadata Publikasi & Topik Riset:**
   * OpenAlex API Institusi UNESA (`I23758234`): https://api.openalex.org/institutions/I23758234

### Langkah Setup Lokal
```bash
# 1. Clone repositori tim
git clone <URL_GITHUB_REPO_TIM>
cd <NAMA_REPO>

# 2. Install dependensi
pip install -r requirements.txt

# 3. Siapkan API Key gratis OpenAlex (wajib agar tidak terkena HTTP 429)
# Daftar gratis di https://openalex.org (Account Settings), lalu simpan ke file .env lokal:
# OPENALEX_API_KEY=isi_key_anda_di_sini
```

---

## 5. Linimasa & Tahapan UAS
| Tahap | Pengumpulan | Revisi | Status |
| :--- | :--- | :--- | :--- |
| **Proposal (Luring)** | 2–3 Des | 9–10 Des | ⏳ Dalam Pengerjaan |
| **Pelaporan Kemajuan (GitHub - Asinkron)** | 9–10 Des | 16–17 Des | ⏳ Belum |
| **Seminar Hasil & Laporan Akhir (Luring)** | 16–17 Des | — | ⏳ Belum |
