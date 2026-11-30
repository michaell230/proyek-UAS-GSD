# Manajemen Proyek GitHub & Audit Kekurangan UAS Graf Sains Data

Dokumen ini menjadi pusat kontrol tim agar pembagian kerja jelas, progress *scraping* teman langsung terpantau lewat GitHub, dan seluruh syarat dari `docs/UAS-GSD26.pdf` serta 4 template `.docx` terpenuhi tanpa ada yang terlewat.

---

## 1. Audit Apa Saja yang Masih Kurang Saat Ini (Per 30 Nov)

### A. Kekurangan di Infrastruktur GitHub & Sinkronisasi Tim
1. **Belum Ada URL Repo GitHub Resmi Tim:**
   * Belum ada remote repository di GitHub yang terhubung dengan folder lokal ini.
   * **Syarat Wajib Dosen (`UAS-GSD26.pdf` 2.2):** Semua anggota tim (4–5 orang) **wajib tergabung sebagai Collaborator** di repo GitHub tersebut, dan ketepatan waktu dinilai dari **waktu commit terakhir pada branch `main`**.
2. **Progres Scraping Teman Belum Masuk Repo:**
   * Teman yang sedang *scraping* wajib segera mengunggah skripnya dalam format **Jupyter Notebook (`.ipynb`)** ke folder `notebooks/` (misal `01_scraping_akuisisi.ipynb`) dan hasil mentahnya ke `dataset/raw/` (atau contoh sampel CSV jika file JSON terlalu besar >100 MB untuk GitHub).
   * Pastikan menggunakan **Free OpenAlex API Key** (bukan tanpa key, karena hasil uji coba menunjukkan akses tanpa key terkena `HTTP 429`).
3. **Belum Ada Penetapan Cakupan Prodi Final:**
   * Perlu kesepakatan tertulis sekarang: apakah memakai **3–4 prodi serumpun** (S1 Sains Data, Matematika, Pendidikan Matematika) agar pembersihan nama dosen cepat dan bersih, atau seluruh FMIPA.

### B. Kekurangan Tersembunyi yang Ditemukan dari Isi 4 Template `.docx`
Banyak syarat detail di dalam file template yang sering terlewat jika hanya membaca PDF panduan:

| Dokumen | Syarat Kritis yang Wajib Ada & Masih Kosong | Status |
| :--- | :--- | :---: |
| **`GSD_Template-Proposal.docx`**<br>*(Deadline 2–3 Des)* | **1. Referensi Jurnal Ketat:** Wajib **4–5 jurnal internasional penerbit SELAIN MDPI, terbit minimal tahun 2020**, lengkap dengan **judul & link DOI**. *(Saat ini baru 1 DOI terverifikasi siap pakai: `10.3389/frai.2022.881704`; masih perlu 3–4 DOI jurnal non-MDPI lagi!)* | ❌ Kurang 3–4 DOI |
| **`GSD_Template-Proposal.docx`** | **2. Kategori Masalah Graf:** Pilih `Link Prediction` dan tentukan kategori `Inductive Learning`. | ⏳ Siap diisi |
| **`GSD_Template-Proposal.docx`** | **3. Statistik Awal Dataset:** Wajib cantumkan **deskripsi atribut + tipe data**, **sparsity (%)**, **imbalance ratio**, dan **outlier/sebaran**. *(Artinya data sampel awal harus sudah ada sebelum 2–3 Des!)* | ❌ Menunggu data scraping |
| **`GSD_Template-Proposal.docx`** | **4. Dua Gambar Wajib di Proposal:** (a) **Ilustrasi Ontologi/Topologi Graf** (simpul `Dosen`, `Publikasi`, `Topik` & relasinya); (b) **Ilustrasi Arsitektur Model GNN**. | ❌ Belum dibuat |
| **`GSD_Template-Proposal.docx`** | **5. Rincian *GNN Design Space*:** Wajib uraikan terpisah: *Desain Pra-proses* (beserta `in_dim`/`out_dim`), *Desain MESSAGE* (misal `Linear + BatchNorm + Dropout + Activation`), *Lapisan GNN* (jumlah layer & skip connection), dan *Desain Post-proses* + alasan masing-masing. | ⏳ Belum ditulis |
| **`GSD_Template-Kemajuan.docx`**<br>*(Deadline 9–10 Des)* | **6. Bukti ENA & Latih Awal:** Sparsity, centrality measures, heterophily rate, gambar graf mentah (`outputs/visualisasi_mentah/`), grafik loss/validasi, metrik awal (`ROC-AUC`, `AP`, `Hits@5`), dan analisis *overfitting/underfitting* + rencana tuning. | ⏳ Tahap berikutnya |
| **`GSD_Template-Laporan.docx`**<br>*(Deadline 16–17 Des)* | **7. Syarat Laporan Akhir:** Latar belakang **$\ge 250$ kata**, diagram **Flowchart / BPMN alur penelitian**, sitasi wajib **Mendeley / Zotero**, plus **hardcopy**. | ⏳ Tahap akhir |
| **`FTransparansi-Penggunaan-KA...`**<br>*(Deadline 16–17 Des)* | **8. Formulir Pernyataan AI:** Wajib diisi jujur (model AI, versi/tanggal akses, tahap pemakaian, kontribusi AI vs manusia, langkah verifikasi, tanda tangan) dan diunggah bersama laporan akhir. | ⏳ Tahap akhir |

---

## 2. Pembagian Kerja Tim & Pemantauan Progres (Template Manajemen)

Agar teman yang sedang *scraping* tidak bekerja sendirian dan semua anggota tercatat berkontribusi di GitHub, gunakan pembagian peran berikut:

| Peran / PIC | Fokus Utama | Deliverable Wajib di GitHub (`main`) | Target Selesai |
| :--- | :--- | :--- | :--- |
| **Anggota 1 (Lead Data & Scraping)** | Kompilasi daftar dosen + tarik OpenAlex API pakai API key | `notebooks/01_scraping_akuisisi.ipynb`, `dataset/raw/` | **1 Des** *(Sampel untuk Proposal)* |
| **Anggota 2 (Wrangling & Cleaning)** | Fuzzy matching (`rapidfuzz`), rekonstruksi abstrak, bikin CSV `nodes` & `edges`, isi `DATA_DICTIONARY.md` | `notebooks/02_wrangling_cleaning.ipynb`, `dataset/processed/*.csv` | **4 Des** |
| **Anggota 3 (ENA & Visualisasi)** | Hitung sparsity, degree/betweenness centrality, komunitas, buat gambar ontologi & graf mentah | `notebooks/03_ena_visualisasi_graf.ipynb`, `outputs/visualisasi_mentah/*.png` | **7 Des** *(+ Gambar ontologi untuk Proposal 2 Des)* |
| **Anggota 4 (GNN Modeling & Eval)** | Bangun `HeteroData`, `RandomLinkSplit`, Baseline Cosine vs GraphSAGE (`to_hetero`), plot training & metrik | `notebooks/04_modeling_gnn_evaluasi.ipynb`, `outputs/visualisasi_mentah/training_*.png` | **9 Des** |
| **Ketua / Dokumentasi & Integrasi** | Kelola repo GitHub, rapikan `README.md`, koordinasi Google Docs Proposal/Kemajuan/Laporan, cari 4–5 DOI jurnal non-MDPI, siapkan Form Transparansi AI | `README.md`, sinkronisasi branch `main`, dokumen Proposal/Laporan | **2 Des / 9 Des / 16 Des** |

*(Catatan: Jika tim beranggotakan 5 orang, tugas Anggota 4 bisa dipecah menjadi Pemodelan Baseline/GNN dan Evaluasi/Simulasi Rekomendasi Top-5.)*

---

## 3. Aturan Pakai GitHub Tim (Biar Repo Tidak Berantakan & Tidak Conflict)

1. **Undang Semua Anggota:** Pembuat repo di GitHub membuka **Settings $\rightarrow$ Collaborators $\rightarrow$ Add people** untuk memasukkan username GitHub seluruh anggota tim.
2. **Jangan Push File Besar/Rahasia:** File `.env` (berisi OpenAlex API key) dan checkpoint `.pt` otomatis diblokir oleh `.gitignore`. Jika `raw_openalex_unesa.json` berukuran >50 MB, simpan versi JSON penuh di Google Drive/Zenodo dan commit versi ringkas/sampel + skrip penarikannya ke GitHub.
3. **Alur Kerja Harian Tiap Anggota:**
   ```bash
   # Selalu tarik pembaruan terbaru sebelum mulai kerja
   git pull origin main

   # Simpan notebook di notebooks/ dan gambar di outputs/visualisasi_mentah/
   git add notebooks/ dataset/ outputs/ README.md
   git commit -m "feat(scraping): tambah skrip penarikan data OpenAlex prodi Sains Data & Matematika"
   git push origin main
   ```
   *(Atau gunakan Pull Request dari branch masing-masing seperti `feat/scraping`, `feat/wrangling`, `feat/gnn` sebelum di-merge ke `main` agar lebih aman dari bentrok kode.)*

---

## 4. Langkah Cepat Menghubungkan Folder Lokal Ini ke GitHub

Setelah salah satu anggota membuat repositori kosong baru di GitHub (tanpa mencentang *Initialize with README*, atau kalau sudah terlanjur dibuat oleh teman yang lagi *scraping*):

### Skenario A: Belum Ada Repo di GitHub (Buat Baru dari Folder Ini)
1. Buat repository kosong baru di https://github.com/new (misal nama: `uas-gsd-kg-gnn-fmipa-unesa`).
2. Jalankan perintah ini di terminal di dalam folder `UAS/`:
   ```powershell
   git remote add origin https://github.com/<USERNAME>/<NAMA_REPO>.git
   git push -u origin main
   ```

### Skenario B: Teman Sudah Membuat Repo GitHub Duluan
1. Minta teman mengirimkan URL repo GitHub-nya dan mengundang semua anggota di menu **Collaborators**.
2. Tarik dan gabungkan isinya ke folder ini (atau *clone* repo teman ke folder terpisah lalu salin struktur rapi ini ke dalamnya):
   ```powershell
   git remote add origin <URL_REPO_TEMAN>
   git pull origin main --allow-unrelated-histories
   ```
3. Periksa apa saja hasil *scraping* teman yang sudah ada, lalu pindahkan ke `notebooks/01_scraping_akuisisi.ipynb` dan `dataset/raw/`.
