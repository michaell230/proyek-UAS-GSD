# Planning Final Proyek UAS Graf Sains Data (Versi Optimal & Selaras Proposal)

Dokumen ini adalah **acuan resmi final** proyek UAS Graf Sains Data Kelas 2023 D yang telah diselaraskan sepenuhnya dengan dokumen proposal di `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx`.

---

## 1. Spesifikasi Teknis Final

* **Judul:** Pemetaan Kolaborasi Riset dan Rekomendasi Dosen Pembimbing Skripsi pada Lima Program Studi Serumpun FMIPA UNESA Menggunakan Heterogeneous Graph Neural Network
* **Tema Unggulan UNESA:** Kependidikan Tinggi
* **Permasalahan Graf:** **Link Prediction** (`(Dosen) —[PAKAR_DI]→ (Topik)`) + pemetaan jejaring kolaborasi `(Dosen) —[BERKOLABORASI]↔ (Dosen)`
* **Kategori Pembelajaran:** **Inductive Learning**
* **Cakupan Dataset:** **52 dosen aktif** dari **5 program studi serumpun** FMIPA UNESA (`S1 Pendidikan Matematika`: 18, `S1 Sains Data`: 14, `S1 Matematika`: 9, `S1 Sains Aktuaria`: 6, `S1 Kecerdasan Artifisial`: 5) periode **2020–2026**
* **Akuisisi Data:** OpenAlex REST API (dengan dukungan Free `OPENALEX_API_KEY` di `.env`) + Direktori Resmi FMIPA UNESA (`dataset/reference/master_dosen_fmipa.csv`)

### Skema Heterogeneous Knowledge Graph (`HeteroData`)
* **3 Tipe Simpul:**
  * `Dosen` (391 fitur): *mean pooling* embedding publikasi (384-d) + jumlah publikasi & sitasi ternormalisasi (2-d) + One-Hot prodi (5-d).
  * `Publikasi` (386 fitur): embedding `paraphrase-multilingual-MiniLM-L12-v2` judul+abstrak (384-d) + tahun terbit ternormalisasi (1-d) + `log1p(sitasi)` (1-d).
  * `Topik` (385 fitur): embedding nama topik (384-d) + frekuensi kemunculan topik ternormalisasi (1-d).
* **4 Tipe Busur + Reverse Edges:** `MENULIS` (`ditulis_oleh`), `BERKOLABORASI`, `MEMBAHAS` (`dibahas_dalam`), dan `PAKAR_DI` (`dipelajari_oleh`).

### Arsitektur GNN Design Space & Evaluasi
* **Pra-proses:** `Heterogeneous Linear Projection MLP`: `Linear(in_dim, 128) + LayerNorm(128) + PReLU` (`391/386/385 → 128`).
* **MESSAGE:** `Linear(128, 128) + BatchNorm1d(128) + Dropout(0.25) + PReLU + Agregasi Mean`.
* **Lapisan GNN:** 2 lapis **Heterogeneous GraphSAGE (`to_hetero(SAGEConv)`)** dengan koneksi residual **Skip-Sum**: $H^{(2)} = H^{(1)} + \text{SAGEConv}^{(2)}(H^{(1)}, E)$. *(R-GCN bersifat opsional apabila eksperimen utama telah selesai).*
* **Post-proses:** *Pairwise Feature Fusion* `[z_dosen ⊙ z_topik || z_dosen || z_topik]` (384-d) $\rightarrow$ `Linear(384, 128) → ReLU → Dropout(0.2) → Linear(128, 1)` menghasilkan logit mentah untuk pelatihan `BCEWithLogitsLoss`, lalu aktivasi `Sigmoid` saat evaluasi/inferensi + **Domain-Constrained Prodi-Masking** (`prodi == 'S1 Sains Data'`).
* **Pembanding (Baseline):** Cosine Similarity & MLP non-graf.
* **Split & Evaluasi:** `RandomLinkSplit` (80% Train / 10% Val / 10% Test, negative sampling 1:1), optimizer `AdamW` (`lr=1e-3`, `weight_decay=1e-4`), `ReduceLROnPlateau`, `early stopping`, dan metrik **ROC-AUC, Average Precision (AP), Hits@3, Hits@5**.

---

## 2. Linimasa Eksekusi (1 – 17 Desember 2026)

1. **1 – 2 Des (Finalisasi Proposal):**
   * Lengkapi 3 digit akhir NIM Michael, Farah, dan Zahra pada tabel identitas Proposal & `README.md`.
   * Jalankan `notebooks/01_akuisisi_data_openalex.ipynb` (dengan `OPENALEX_API_KEY`) dan `notebooks/02_wrangling_cleaning.ipynb` untuk menghasilkan 7 CSV + statistik aktual.
2. **2 – 3 Des (Paparan Proposal Luring):** Presentasi `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx`.
3. **4 – 8 Des (Eksplorasi & Pemodelan):** Buat dan jalankan `03_eksplorasi_jaringan.ipynb` (ENA + Louvain/Leiden + visualisasi ke `outputs/visualisasi_mentah/`) serta `04_modeling_gnn_evaluasi.ipynb` (Baseline vs Heterogeneous GraphSAGE).
4. **9 – 10 Des (Pelaporan Kemajuan Asinkron):** Lengkapi `GSD_Template-Kemajuan.docx`, pastikan seluruh anggota punya commit di branch `main` GitHub, dan kumpulkan tautan repo di Google Classroom.
5. **11 – 15 Des (Evaluasi Final & Laporan):** Uji studi kasus rekomendasi S1 Sains Data, susun `GSD_Template-Laporan.docx` ($\ge$ 250 kata latar belakang, Flowchart/BPMN, Zotero/Mendeley), dan isi `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx`.
6. **16 – 17 Des (Seminar Hasil & Pengumpulan Akhir Luring):** Presentasi, unggah softcopy + Form AI, dan serahkan hardcopy laporan.
