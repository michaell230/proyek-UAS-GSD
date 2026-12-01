# Manajemen Proyek GitHub & Audit Kekurangan UAS Graf Sains Data

**Status Progres Tim per 1 Desember 2026 (Siang):**
* ✅ **Struktur Repo & GitHub:** Repo `https://github.com/michaell230/proyek-UAS-GSD` aktif, kolaborator sudah diundang.
* ✅ **Draf Proposal (`docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx`):** Sudah diperbarui & dibersihkan (5 DOI jurnal internasional non-MDPI $\ge$ 2020 lengkap, 2 gambar diagram terpasang, arsitektur *GNN Design Space* selaras dengan `docs/PLANNING_PROYEK_FINAL.md`, dan plan lama yang bentrok telah dihapus).
* ✅ **Daftar Referensi Dosen (`dataset/reference/master_dosen_fmipa.csv`):** Selesai untuk **52 dosen aktif dari 5 prodi serumpun**.
* 🟡 **Notebook Akuisisi & Wrangling (`01` & `02`):** Kode siap pakai dan valid, **belum dieksekusi** (file raw & 7 CSV belum terbentuk).
* ❌ **Notebook Eksplorasi (`03`) & Modeling GNN (`04`):** Belum dibuat.

---

## Audit Sisa Kekurangan Menuju Proposal (2–3 Des) & Kemajuan (9–10 Des)

| Prioritas | Item yang Masih Kurang / Perlu Segera Dikerjakan | Target |
| :---: | :--- | :---: |
| 🔴 **1** | **Lengkapi 3 Digit Terakhir NIM Anggota:** Isi NIM lengkap Michael, Farah, dan Zahra pada tabel awal `docs/Proposal_UAS_Graf_Sains_Data_FMIPA_UNESA_2023D.docx` dan `README.md` (saat ini masih `23031554___`). | **Hari ini / 2 Des** |
| 🔴 **2** | **Jalankan Notebook `01` & `02`:** Eksekusi `01_akuisisi_data_openalex.ipynb` (pakai `OPENALEX_API_KEY` gratis di `.env`) dan `02_wrangling_cleaning.ipynb` untuk menghasilkan 7 CSV di `dataset/processed/` + angka statistik aktual di `DATA_DICTIONARY.md`. | **1–2 Des** |
| 🟡 **3** | **Push Seluruh Pembaruan ke GitHub `main` & Pastikan Semua Anggota Commit:** Pastikan selain Ketua, anggota lain juga melakukan commit kontribusi di repo. | **2–9 Des** |
| 🟡 **4** | **Buat Notebook `03_eksplorasi_jaringan.ipynb` & `04_modeling_gnn_evaluasi.ipynb`:** Untuk memenuhi target **Pelaporan Kemajuan (9–10 Des)**. | **4–9 Des** |
| 🟢 **5** | **Persiapan Akhir (`16–17 Des`):** Latar belakang Laporan Akhir $\ge 250$ kata, flowchart/BPMN, Mendeley/Zotero, hardcopy laporan, & `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx`. | **14–16 Des** |
