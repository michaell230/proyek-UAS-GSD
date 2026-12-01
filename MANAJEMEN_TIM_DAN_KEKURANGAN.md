# Manajemen Proyek GitHub & Audit Kekurangan UAS Graf Sains Data

**Status Progres Tim per 1 Desember 2026:**
* ✅ **Struktur Repo & GitHub:** Repo `https://github.com/michaell230/proyek-UAS-GSD` aktif, kolaborator sudah diundang.
* ✅ **Daftar Referensi Dosen (`master_dosen_fmipa.csv`):** Selesai dikumpulkan untuk **52 dosen aktif dari 5 prodi serumpun** (S1 Pendidikan Matematika: 18, S1 Sains Data: 14, S1 Matematika: 9, S1 Sains Aktuaria: 6, S1 Kecerdasan Artifisial: 5).
* 🟡 **Skrip Akuisisi & Wrangling (`01_akuisisi_data_openalex.ipynb` & `02_wrangling_cleaning.ipynb`):** Kode sudah ditulis rapi dan modular, **TETAPI BELUM DIEKSEKUSI** (belum ada file `raw_openalex_unesa.json.gz` maupun 7 CSV di `dataset/processed/`).
* ❌ **Eksplorasi Graf (`03`) & Modeling GNN (`04`):** Belum dibuat.

---

## 1. Catatan Pembersihan File yang Sudah Dilakukan
Agar repositori bersih dan tidak ada duplikat/konflik:
* `dataset_gsd - Sheet1.csv` dihapus karena isinya 100% duplikat mentah dari `master_dosen_fmipa.csv`.
* `import os.txt` dan `01_akuisisi_wrangling.ipynb` dihapus karena versi lama monolitik yang sudah digantikan oleh `notebooks/01_akuisisi_data_openalex.ipynb` + `notebooks/02_wrangling_cleaning.ipynb`.
* `gitignore.md` digabungkan ke `.gitignore` dan dihapus.
* `CE8593FE.pdf` dipindahkan dan diganti namanya menjadi `docs/Rancangan_Teknis_Proyek_UAS.pdf`.
* `master_dosen_fmipa.csv` dipindahkan ke `dataset/reference/master_dosen_fmipa.csv`.
* Notebook `01` diperbaiki agar mendukung `OPENALEX_API_KEY` dari `.env` (mencegah `HTTP 429`), dan Notebook `02` diperbaiki penanganan apostrof nama (misal `"A'yunin Sofro"`), ditambah diagnostik *near-miss* (80–89%) serta pembaruan statistik ke `dataset/DATA_DICTIONARY.md`.

---

## 2. Audit Kekurangan Mendesak Menuju Proposal (2–3 Des) & Kemajuan (9–10 Des)

| Prioritas | Item yang Masih Kurang / Perlu Segera Dikerjakan | Target |
| :---: | :--- | :---: |
| 🔴 **1** | **Jalankan Notebook `01` & `02` Sekarang:** Eksekusi `01_akuisisi_data_openalex.ipynb` (pakai `OPENALEX_API_KEY` gratis) lalu `02_wrangling_cleaning.ipynb` agar muncul **7 CSV bersih** dan angka eksak **jumlah node, edge, sparsity %, imbalance ratio, & % abstrak kosong** untuk dimasukkan ke Proposal! | **1–2 Des** |
| 🔴 **2** | **Lengkapi 3–4 Referensi Jurnal Non-MDPI ($\ge$ 2020) ber-DOI:** Proposal wajib punya **4–5 jurnal internasional penerbit SELAIN MDPI, terbit $\ge$ 2020, beserta link DOI**. *(Baru punya 1 terverifikasi: `https://doi.org/10.3389/frai.2022.881704`).* | **1–2 Des** |
| 🔴 **3** | **Buat 2 Gambar Wajib Proposal:** (a) Diagram **Ontologi/Topologi Graf** (`Dosen`, `Publikasi`, `Topik` + 4 relasi + reverse edges), dan (b) Diagram **Arsitektur Heterogeneous GraphSAGE (`to_hetero`)** sesuai komponen *GNN Design Space*. | **2 Des** |
| 🟡 **4** | **Lengkapi NIM Anggota di `README.md` & Proposal:** NIM Michael, Farah, dan Zahra masih perlu diisi (Reva `23031554153` sudah ada). Juga sinkronkan isi `Rancangan_Teknis_Proyek_UAS.pdf` (yang masih menyebut 10 prodi) agar konsisten dengan `README.md` (52 dosen, 5 prodi). | **2 Des** |
| 🟡 **5** | **Buat Notebook `03_eksplorasi_jaringan.ipynb` & `04_modeling_gnn_evaluasi.ipynb`:** Untuk memenuhi deadline **Pelaporan Kemajuan (9–10 Des)** di GitHub (`main` branch). | **5–9 Des** |
| 🟢 **6** | **Persiapan Akhir (`16–17 Des`):** Latar belakang $\ge 250$ kata, flowchart/BPMN, Mendeley/Zotero, hardcopy laporan, & `FTransparansi-Penggunaan-KA_Riset-dan-Pembelajaran.docx`. | **14–16 Des** |

---

## 3. Pembagian Tugas Tim (Kelas 2023 D — 4 Anggota)

| Anggota | Peran | Tugas Konkret |
| :--- | :--- | :--- |
| **Michael Fahrudin (Ketua)** | Lead Repo, Integrasi, & Modeling GNN | Manajemen GitHub `main`, jalankan/verifikasi `01` & `02`, kembangkan `04_modeling_gnn_evaluasi.ipynb` bersama tim, koordinasi Proposal/Laporan |
| **Anggota 2** | Data & Entity Matching | Pastikan semua 52 dosen terpadankan dengan benar (cek daftar *unmatched/near-miss* di output `02`), lengkapi `DATA_DICTIONARY.md` |
| **Anggota 3** | ENA & Visualisasi Graf | Buat `03_eksplorasi_jaringan.ipynb`, hitung centrality/komunitas, ekspor grafik mentah ke `outputs/visualisasi_mentah/`, buat diagram ontologi Proposal |
| **Anggota 4** | Dokumentasi, Referensi, & QA | Kumpulkan 4–5 DOI jurnal non-MDPI ($\ge$ 2020) di Zotero/Mendeley, lengkapi isi Proposal/Kemajuan/Laporan di Google Docs, siapkan Form Transparansi AI |

---

## 4. Perintah Git Wajib Tim (Push Pembaruan ke `main`)
```bash
git pull origin main
git add .
git commit -m "feat: update progres ..."
git push origin main
```
