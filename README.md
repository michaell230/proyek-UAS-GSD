# Pemetaan Kolaborasi Riset dan Rekomendasi Dosen Pembimbing Skripsi FMIPA UNESA Berbasis Heterogeneous GNN

Repositori proyek Ujian Akhir Semester (UAS) mata kuliah **Graf Sains Data** (Semester Gasal 2026/2027), Program Studi S1 Sains Data, Fakultas Matematika dan Ilmu Pengetahuan Alam, Universitas Negeri Surabaya.

* **Repositori GitHub:** https://github.com/michaell230/proyek-UAS-GSD
* **Kategori Permasalahan Graf:** Link Prediction (*Inductive Heterogeneous Graph Learning*)
* **Tema Unggulan UNESA:** Kependidikan Tinggi

---

## Anggota Tim (Kelas 2023 D)
* **Michael Fahrudin** (`23031554___`) — Ketua
* **Farah Raina Febiana** (`23031554___`)
* **Reva Deshinta Isyana** (`23031554153`)
* **Zahra Zaskia Nabila** (`23031554___`)

> **Catatan:** Lengkapi 3 digit akhir NIM anggota di atas dan pada `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` sebelum pengumpulan final.

---

## Ringkasan Proyek
Proyek ini memodelkan ekosistem publikasi ilmiah dari **52 dosen aktif** pada **5 program studi serumpun** di lingkungan FMIPA UNESA (S1 Sains Data, S1 Kecerdasan Artifisial, S1 Matematika, S1 Sains Aktuaria, dan S1 Pendidikan Matematika) ke dalam bentuk **Heterogeneous Knowledge Graph**.

Model **Heterogeneous GraphSAGE** (`to_hetero`) berbasis kerangka *GNN Design Space* (2 lapis dengan *Skip-Sum* dan *MLP Link Scoring Head*) dilatih untuk menyelesaikan tugas **Link Prediction** pada relasi kepakaran `(Dosen) —[PAKAR_DI]→ (Topik)`. Pada tahap inferensi, sistem menerapkan penyaringan batasan program studi (*prodi-masking*) khusus untuk **14 dosen aktif S1 Sains Data** sebagai Sistem Pendukung Keputusan (*Decision Support System*) bagi mahasiswa maupun Koordinator Program Studi (Kaprodi).

---

## Struktur Repositori
```text
.
├── README.md                                                     # Dokumentasi proyek dan panduan eksekusi
├── MANAJEMEN_TIM_DAN_KEKURANGAN.md                               # Papan kontrol progres, pembagian tugas, & audit kekurangan
├── requirements.txt                                              # Daftar dependensi pustaka Python
├── .gitignore                                                    # Aturan pengecualian berkas pada Git (termasuk .env & raw JSON)
├── docs/
│   ├── UAS-GSD26.pdf                                             # Panduan resmi UAS dari dosen
│   ├── PLANNING_PROYEK_FINAL.md                                  # Acuan teknis final yang selaras dengan Proposal
│   ├── Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx       # Dokumen proposal proyek tim
│   └── templates/                                                # Template resmi (Proposal, Kemajuan, Laporan, Form AI)
├── dataset/
│   ├── DATA_DICTIONARY.md                                        # Deskripsi skema tabel dan statistik graf
│   ├── reference/
│   │   └── master_dosen_fmipa.csv                                # Data referensi 52 dosen dari 5 prodi serumpun
│   ├── raw/
│   │   └── .gitkeep                                              # Direktori arsip mentah OpenAlex (.json.gz, di-ignore Git)
│   └── processed/
│       └── .gitkeep                                              # Output 7 berkas CSV (nodes_*.csv & edges_*.csv)
├── notebooks/
│   ├── 01_akuisisi_data_openalex.ipynb                           # Penarikan metadata publikasi via OpenAlex REST API
│   └── 02_wrangling_cleaning.ipynb                               # Entity matching, rekonstruksi abstrak, & ekspor CSV
└── outputs/
    ├── visualisasi_mentah/                                       # Grafik eksplorasi jaringan dan plot pelatihan
    └── results/                                                  # Tabel evaluasi metrik dan hasil rekomendasi
```

---

## Skema Heterogeneous Knowledge Graph
* **Simpul (`Nodes`):**
  * `Dosen` (391 fitur): *Mean pooling* vektor publikasi (384-d), jumlah publikasi & total sitasi ternormalisasi (2-d), dan *One-Hot Encoding* unit program studi (5-d).
  * `Publikasi` (386 fitur): Vektor semantik `paraphrase-multilingual-MiniLM-L12-v2` dari judul dan abstrak (384-d), tahun terbit (1-d), serta jumlah sitasi `log1p` (1-d).
  * `Topik` (385 fitur): Vektor semantik nama sub-bidang keilmuan (384-d) dan frekuensi kemunculan topik (1-d).
* **Busur (`Edges`):** `MENULIS`, `BERKOLABORASI`, `MEMBAHAS`, dan `PAKAR_DI` beserta busur arah baliknya (`reverse edges`).

---

## Cara Menjalankan Kode
1. **Kloning repositori dan pasang dependensi:**
   ```bash
   git clone https://github.com/michaell230/proyek-UAS-GSD.git
   cd proyek-UAS-GSD
   pip install -r requirements.txt
   ```
2. **Siapkan API Key gratis OpenAlex (Disarankan agar tidak terkena batas kuota IP `HTTP 429`):**
   * Daftar gratis di https://openalex.org (*Account Settings*) lalu simpan ke file `.env` lokal Anda (`OPENALEX_API_KEY=...`). Notebook `01` akan membacanya otomatis bila tersedia.
3. **Jalankan Jupyter Notebook secara berurutan di folder `notebooks/`:**
   * `01_akuisisi_data_openalex.ipynb`: Mengunduh metadata karya ilmiah UNESA (2020–2026) dari OpenAlex API ke `dataset/raw/raw_openalex_unesa.json.gz`.
   * `02_wrangling_cleaning.ipynb`: Memadankan data penulis dengan `dataset/reference/master_dosen_fmipa.csv`, menghasilkan 7 berkas CSV di `dataset/processed/`, serta memperbarui statistik di `dataset/DATA_DICTIONARY.md`.
   * *(Tahap berikutnya)* `03_eksplorasi_jaringan.ipynb` & `04_modeling_gnn_evaluasi.ipynb`.
