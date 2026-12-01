# Planning Final Proyek UAS Graf Sains Data (Versi Optimal & Selaras Proposal)

Dokumen ini adalah **acuan resmi final** proyek UAS Graf Sains Data Kelas 2023 D yang telah diselaraskan sepenuhnya dengan dokumen proposal di `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` serta hasil eksekusi dan audit independen pipeline.

---

## 1. Spesifikasi Teknis & Statistik Aktual Dataset

* **Judul:** Pemetaan Kolaborasi Riset dan Rekomendasi Dosen Pembimbing Skripsi pada Lima Program Studi Serumpun FMIPA UNESA Menggunakan Heterogeneous Graph Neural Network
* **Tema Unggulan UNESA:** Kependidikan Tinggi
* **Permasalahan Graf:** **Link Prediction** (`(Dosen) —[PAKAR_DI]→ (Topik)`) + pemetaan jejaring kolaborasi `(Dosen) —[BERKOLABORASI]↔ (Dosen)`
* **Kategori Pembelajaran:** **Inductive Learning** (Temporal Holdout + Inferensi Topik Skripsi Baru)
* **Cakupan Dataset Terukur (`dataset/processed/`):** **52/52 dosen aktif** dari **5 program studi serumpun** FMIPA UNESA (`S1 Pendidikan Matematika`: 18, `S1 Sains Data`: 14, `S1 Matematika`: 9, `S1 Sains Aktuaria`: 6, `S1 Kecerdasan Artifisial`: 5), **`1.247` publikasi** (`2020–2026`, `1.28%` tanpa abstrak), **`607` topik**, **`1.561` edge MENULIS**, **`233` edge BERKOLABORASI**, **`3.741` edge MEMBAHAS**, **`1.964` edge PAKAR_DI** (`Sparsity: 93.78%`, `Imbalance: 1:15.1`).
* **Akuisisi Data:** OpenAlex REST API (dengan dukungan `OPENALEX_API_KEY` lokal) + Direktori Resmi FMIPA UNESA (`dataset/reference/master_dosen_fmipa.csv` & `openalex_author_mapping.csv`)

### Arsitektur GNN Design Space Final (`04_modeling_gnn_evaluasi.ipynb`)
* **Pra-proses:** Proyeksi terpisah semantik `384-d` (`Linear(384, 128)`) & metadata (`Linear(d-384, 32)`), digabung via `Linear(160, 128) + LayerNorm(128) + PReLU`.
* **MESSAGE & Lapisan GNN:** 2 lapis **Heterogeneous GraphSAGE (`to_hetero(SAGEConv, aggr='mean')`)** dengan `LayerNorm(128) + PReLU + Dropout(0.25)` dan koneksi residual **Skip-Sum**.
* **Post-proses:** **L2-Normalized Semantic-Residual Scoring** (`0.40 * sim_gnn + 0.60 * raw_cos` dengan `logit_scale` & `bias`) untuk `BCEWithLogitsLoss`, disertai **Domain-Constrained Prodi-Masking** (`prodi == 'S1 Sains Data'`) dan validasi semantik publikasi pendukung.
* **Split & Evaluasi Anti-Leakage:** **Temporal Holdout Split** (`Train <= 2024`: `1.245` pos, `Val 2025 baru`: `419` pos, `Test 2026 baru`: `300` pos; **0% kebocoran jalur 2-hop**), dievaluasi dengan **ROC-AUC, Average Precision, serta Filtered Full-607 Ranking (MRR, Hits@10, Recall@10)** melawan *Random Guess*, *Cosine Similarity*, dan *MLP Non-Graf*.

---

## 2. Linimasa Lanjutan (1 – 17 Desember 2026)

1. **1 – 2 Des (Finalisasi Proposal & Push Awal):**
   * ✅ Notebook `01`, `02`, `03`, `04` selesai dieksekusi & tervalidasi bebas kebocoran data.
   * ⬜ Lengkapi 3 digit akhir NIM Michael, Farah, dan Zahra di `Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` & `README.md`, lalu `git push origin main`.
2. **2 – 3 Des (Paparan Proposal Luring):** Presentasi `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx`.
3. **4 – 10 Des (Pelaporan Kemajuan Asinkron):** Lengkapi `GSD_Template-Kemajuan.docx`, pastikan seluruh anggota punya commit di branch `main` GitHub, dan kumpulkan tautan repo di Google Classroom.
4. **11 – 15 Des (Laporan Akhir):** Susun `GSD_Template-Laporan.docx` ($\ge$ 250 kata latar belakang, Flowchart/BPMN, Zotero/Mendeley) dan isi `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx`.
5. **16 – 17 Des (Seminar Hasil & Pengumpulan Akhir Luring):** Presentasi, unggah softcopy + Form AI, dan serahkan hardcopy laporan.
