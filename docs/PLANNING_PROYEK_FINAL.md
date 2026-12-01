# Planning Final Proyek UAS Graf Sains Data (Versi Ramping & Realistis)

Dokumen ini adalah **acuan resmi terbaru** yang menyelaraskan rekomendasi final dengan progres tim saat ini (mengoreksi bagian yang terlalu berat atau tidak konsisten di `Rancangan_Teknis_Proyek_UAS.pdf`).

---

## 1. Perbandingan Penyesuaian Plan (Lama vs Final)

| Aspek | Rancangan Lama (`Rancangan_Teknis_Proyek_UAS.pdf`) | **Plan Final yang Dipakai (Ramping & Realistis)** |
| :--- | :--- | :--- |
| **Cakupan Dosen & Prodi** | 10 prodi se-FMIPA (±150–250 dosen) | **5 prodi serumpun (52 dosen aktif)** di `dataset/reference/master_dosen_fmipa.csv` |
| **Akses OpenAlex API** | Diklaim gratis tanpa API key | **Wajib pakai Free `OPENALEX_API_KEY`** di `.env` (fallback `mailto`) agar tidak kena `HTTP 429` |
| **Model Pembanding & Utama** | Cosine + MLP + GraphSAGE (`to_hetero`) + R-GCN + HGT | **Baseline (Cosine Similarity) vs 1 Model Utama (Heterogeneous GraphSAGE `to_hetero`)** *(R-GCN/HGT hanya bonus jika sempat)* |
| **Inferensi Akhir** | Terbuka seluruh FMIPA | **Prodi-Masking khusus 14 dosen aktif S1 Sains Data** |

---

## 2. Spesifikasi Teknis Final (Untuk Isi Proposal `2–3 Des`)

* **Judul:** Pemetaan Kolaborasi Riset dan Rekomendasi Dosen Pembimbing Skripsi FMIPA UNESA Berbasis Heterogeneous Knowledge Graph
* **Tema Unggulan UNESA:** Kependidikan Tinggi
* **Permasalahan Graf:** **Link Prediction** (`(Dosen) —[PAKAR_DI]→ (Topik)`)
* **Kategori Pembelajaran:** **Inductive Learning** (menggunakan `SAGEConv` agar dapat mengeneralisasi ke simpul/topik baru)
* **Skema Graf Heterogen:**
  * **3 Tipe Simpul (`Nodes`):**
    1. `Dosen` (391 fitur): *mean pooling* embedding publikasi (384-d) + jumlah publikasi & sitasi ternormalisasi (2-d) + One-Hot prodi (5-d).
    2. `Publikasi` (386 fitur): embedding `paraphrase-multilingual-MiniLM-L12-v2` judul+abstrak (384-d) + tahun terbit ternormalisasi (1-d) + `log1p(sitasi)` (1-d).
    3. `Topik` (385 fitur): embedding nama topik (384-d) + frekuensi kemunculan topik (1-d).
  * **4 Tipe Busur (`Edges`) + Reverse Edges:** `MENULIS`, `BERKOLABORASI`, `MEMBAHAS`, `PAKAR_DI`.
* **GNN Design Space:**
  * **Pra-proses:** Proyeksi Linear / encoder teks `paraphrase-multilingual-MiniLM-L12-v2` (384-d) + normalisasi numerik.
  * **MESSAGE:** `Linear` + `ReLU` + `Dropout(0.25)` pada setiap relasi heterogen.
  * **Lapisan GNN:** 2 lapis `SAGEConv` (`to_hetero`, agregasi `mean`/`sum`, dilengkapi *residual/skip-connection* bawaan GraphSAGE untuk mencegah *over-smoothing*).
  * **Post-proses:** *Dot-product decoder* antara embedding akhir `Dosen` dan `Topik` untuk skor probabilitas tautan.
* **Evaluasi:** `RandomLinkSplit` (80% Train / 10% Val / 10% Test, *negative sampling* 1:1) dengan metrik **ROC-AUC, Average Precision (AP), Hits@3, dan Hits@5**.

---

## 3. Linimasa Eksekusi Harian (1 – 17 Desember 2026)

### Hari Ini — 1 Des (Kejar Sebelum Proposal!)
1. Jalankan `notebooks/01_akuisisi_data_openalex.ipynb` (pakai `OPENALEX_API_KEY` gratis di `.env`).
2. Jalankan `notebooks/02_wrangling_cleaning.ipynb` untuk menghasilkan 7 CSV di `dataset/processed/` + statistik eksak (`jumlah node`, `edge`, `sparsity %`, `imbalance ratio`, `% abstrak kosong`) di `dataset/DATA_DICTIONARY.md`.
3. Kumpulkan **4–5 jurnal internasional non-MDPI ($\ge$ 2020) ber-DOI** (1 sudah terverifikasi: `https://doi.org/10.3389/frai.2022.881704`).
4. Buat **2 gambar wajib Proposal**: Ontologi Graf & Arsitektur Heterogeneous GraphSAGE.
5. Lengkapi `GSD_Template-Proposal.docx` (termasuk NIM seluruh anggota) dan push commit terbaru ke `main`.

### 2 – 3 Des: Paparan Proposal (Luring)
* Presentasi usulan judul, skema graf 5 prodi (52 dosen), statistik dataset awal, dan rencana GNN Design Space ke dosen pengampu.

### 4 – 8 Des: Eksplorasi Jaringan & Training Awal
* Buat & jalankan `notebooks/03_eksplorasi_jaringan.ipynb` (Degree/Betweenness Centrality, komunitas Louvain/Leiden, simpan visualisasi mentah ke `outputs/visualisasi_mentah/`).
* Buat & jalankan `notebooks/04_modeling_gnn_evaluasi.ipynb` (konstruksi `HeteroData`, Baseline Cosine Similarity vs Heterogeneous GraphSAGE, simpan plot training & metrik ke `outputs/results/`).
* Push semua notebook & output ke branch `main` GitHub (pastikan semua anggota punya riwayat commit!).

### 9 – 10 Des: Pelaporan Kemajuan (Asinkron) & Revisi Proposal
* Isi `GSD_Template-Kemajuan.docx` (Sparsity, langkah ENA, ilustrasi arsitektur, nilai metrik awal, grafik loss/validasi, temuan overfitting/underfitting).
* Kumpulkan tautan repositori GitHub di Google Classroom sebelum tenggat (penilaian waktu berdasarkan **commit terakhir di `main`**).

### 11 – 15 Des: Finalisasi Model, Studi Kasus, & Laporan Akhir
* Lakukan *hyperparameter tuning* jika perlu, uji skenario rekomendasi Top-5 pembimbing S1 Sains Data (3–5 contoh judul skripsi).
* Susun `GSD_Template-Laporan.docx` (Latar belakang $\ge$ 250 kata, Flowchart/BPMN penelitian, hasil eksplorasi & eksperimen, sitasi via Mendeley/Zotero).
* Isi `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx` secara jujur dan ditandatangani.

### 16 – 17 Des: Seminar Hasil & Pengumpulan Akhir (Luring)
* Presentasi seminar hasil, upload softcopy Laporan + Form Transparansi AI, serta serahkan hardcopy laporan ke dosen.
