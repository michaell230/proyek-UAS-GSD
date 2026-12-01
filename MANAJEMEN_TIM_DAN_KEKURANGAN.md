# Manajemen Proyek GitHub & Audit Kekurangan UAS Graf Sains Data

**Status Progres Tim per 1 Desember 2026 (Sore):**
* ✅ **Struktur Repo & GitHub:** Repo `https://github.com/michaell230/proyek-UAS-GSD` aktif, kolaborator sudah diundang, dan `.gitignore` melindungi `.env` serta arsip raw `.json.gz`.
* ✅ **Akuisisi & Wrangling (`01` & `02`):** Seluruh notebook telah dieksekusi dengan `OPENALEX_API_KEY` lokal. Terkumpul `1.247` publikasi unik (`2020–2026`), `52/52` dosen aktif terpadankan ke `607` topik riset, dan 7 berkas CSV di `dataset/processed/` beserta `DATA_DICTIONARY.md` telah terbentuk bebas duplikasi dan `0` judul kosong.
* ✅ **Eksplorasi Jaringan (`03`):** Notebook `03_eksplorasi_jaringan.ipynb` telah selesai dieksekusi (`8` komunitas Louvain, `Modularity = 0.5731`, kolaborasi `60.52%` intra-prodi vs `39.48%` lintas-prodi, serta grafik PNG + jaringan interaktif HTML PyVis di `outputs/visualisasi_mentah/`).
* ✅ **Pemodelan GNN & Audit Independen (`04`):** Notebook `04_modeling_gnn_evaluasi.ipynb` telah dieksekusi dan disempurnakan pasca-audit independen menjadi **Temporal Holdout Split** (`<=2024 / 2025 / 2026`, `0%` kebocoran jalur 2-hop), evaluasi **Filtered Full-607 Ranking**, serta arsitektur **Semantic-Residual Heterogeneous GraphSAGE** anti-*popularity bias* (`Test ROC-AUC = 0.6521`, `Filtered MRR = 0.1716`, `Hits@10 = 0.4167`).
* ✅ **Proposal Proyek (`docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx`):** Sudah dimutakhirkan dengan angka statistik riil hasil eksekusi dan perbaikan arsitektur final.

---

## Audit Sisa Kekurangan Menuju Proposal (2–3 Des), Kemajuan (9–10 Des), & Final (16–17 Des)

| Prioritas | Item yang Masih Perlu Diselesaikan | Target |
| :---: | :--- | :---: |
| 🔴 **1** | **Lengkapi 3 Digit Terakhir NIM Anggota:** Isi NIM lengkap Michael, Farah, dan Zahra pada tabel awal `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` dan `README.md` (saat ini masih `23031554___`). | **Sebelum Paparan Proposal (2–3 Des)** |
| 🔴 **2** | **Push ke GitHub & Rotasi API Key:** Lakukan `git push origin main` agar seluruh kode, 7 CSV, dan output terbaru sinkron di GitHub. *(Disarankan me-rotate/membuat ulang `OPENALEX_API_KEY` di akun OpenAlex karena sempat dikirim di chat).* | **Hari ini / 2 Des** |
| 🟡 **3** | **Bukti Kontribusi Commit Anggota Lain:** Pastikan selain Ketua, anggota tim (Farah, Reva, Zahra) melakukan minimal 1 commit di branch `main` (misalnya pembaruan NIM, dokumentasi laporan kemajuan, atau anotasi hasil). | **2–9 Des** |
| 🟡 **4** | **Isi Laporan Kemajuan (`9–10 Des`):** Salin metrik ENA (`03`), statistik 7 CSV (`DATA_DICTIONARY.md`), serta metrik awal GNN (`04`) ke `docs/templates/GSD_Template-Kemajuan.docx` dan unggah tautan repo di Google Classroom. | **4–9 Des** |
| 🟢 **5** | **Persiapan Laporan Akhir & Seminar (`16–17 Des`):** Susun `GSD_Template-Laporan.docx` (latar belakang $\ge 250$ kata, flowchart/BPMN, sitasi Mendeley/Zotero, hardcopy laporan) dan lengkapi `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx`. | **11–16 Des** |
