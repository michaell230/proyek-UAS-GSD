# Kamus Data (Data Dictionary) - Knowledge Graph Riset FMIPA UNESA

> Dokumen ini menjelaskan skema dataset referensi (`reference/`) dan hasil pemrosesan (`processed/`) sebagai bagian dari dokumentasi & *archiving* dataset mandiri sesuai ketentuan `UAS-GSD26.pdf`.

---

## 1. Dataset Referensi (`dataset/reference/`)

### `master_dosen_fmipa.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `nama_lengkap` | `string` | Nama resmi 52 dosen aktif dari 5 program studi serumpun FMIPA UNESA (tanpa gelar) |
| `prodi` | `string` | Program studi asal (`S1 Sains Data`, `S1 Kecerdasan Artifisial`, `S1 Matematika`, `S1 Sains Aktuaria`, `S1 Pendidikan Matematika`) |

---

## 2. Tabel Entitas / Simpul (`dataset/processed/nodes_*.csv`)

### A. `nodes_dosen.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id` | `string` | ID unik penulis dari OpenAlex (atau `FMIPA_XXXX` jika kosong) |
| `nama_dosen` | `string` | Nama lengkap dosen terpadankan |
| `prodi` | `string` | Program studi asal di FMIPA UNESA |
| `jumlah_publikasi_fmipa` | `int` | Jumlah publikasi terindeks (rentang tahun proyek) |
| `total_sitasi` | `int` | Akumulasi sitasi publikasi dosen |

### B. `nodes_publikasi.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `work_id` | `string` | ID unik karya ilmiah dari OpenAlex (`W...`) |
| `judul` | `string` | Judul publikasi ilmiah |
| `abstrak` | `string` | Teks abstrak hasil rekonstruksi dari `abstract_inverted_index` |
| `tahun_terbit` | `int` | Tahun publikasi diterbitkan (2020–2026) |
| `jenis_publikasi` | `string` | Tipe publikasi (`article`, `proceedings-article`, dll.) |
| `jumlah_sitasi` | `int` | Jumlah sitasi artikel |
| `doi` | `string` | Tautan DOI artikel (jika tersedia) |

### C. `nodes_topik.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `topic_id` | `string` | ID unik topik/sub-bidang dari OpenAlex (`T...`) |
| `nama_topik` | `string` | Nama topik riset spesifik |
| `subfield` | `string` | Sub-bidang keilmuan OpenAlex |
| `field` | `string` | Bidang keilmuan OpenAlex |
| `domain` | `string` | Domain keilmuan utama OpenAlex |

---

## 3. Tabel Relasi / Busur (`dataset/processed/edges_*.csv`)

### A. `edges_menulis.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id` | `string` | ID dosen penulis (`nodes_dosen`) |
| `work_id` | `string` | ID karya ilmiah (`nodes_publikasi`) |
| `posisi_penulis` | `int` | Urutan penulis pada artikel (1 = penulis pertama, dst.) |

### B. `edges_kolaborasi.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id_1` | `string` | ID dosen pertama |
| `author_id_2` | `string` | ID dosen kedua yang menulis artikel bersama |
| `weight` | `int` | Jumlah publikasi bersama antar kedua dosen |

### C. `edges_membahas.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `work_id` | `string` | ID karya ilmiah (`nodes_publikasi`) |
| `topic_id` | `string` | ID topik (`nodes_topik`) |
| `score` | `float` | Skor relevansi topik dari OpenAlex (`0.0 – 1.0`) |

### D. `edges_pakar.csv` *(Target Link Prediction)*
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id` | `string` | ID dosen (`nodes_dosen`) |
| `topic_id` | `string` | ID topik keahlian (`nodes_topik`) |
| `frekuensi_publikasi` | `int` | Frekuensi karya dosen pada topik terkait |
| `rata_rata_skor` | `float` | Rata-rata skor relevansi topik untuk dosen terkait |

---

## 4. Catatan Pembersihan Data (*Data Cleaning Log*)
* Cakupan: **52 dosen aktif** dari 5 prodi serumpun FMIPA UNESA (`2020–2026`).
* Ambang batas *fuzzy matching*: `token_sort_ratio >= 90.0` (penanganan apostrof diperbaiki agar `"A'yunin"` cocok dengan `"Ayunin"`).
* *(Bagian statistik jumlah baris, sparsity, imbalance ratio, dan % abstrak kosong akan diperbarui otomatis di bawah ini setelah `02_wrangling_cleaning.ipynb` selesai dijalankan.)*

---

## Ringkasan Hasil Eksekusi Dataset (Otomatis dari 02_wrangling_cleaning.ipynb)

| Berkas CSV | Jumlah Baris | Kolom |
| :--- | :---: | :--- |
| `nodes_dosen.csv` | 52 | `author_id, nama_dosen, prodi, jumlah_publikasi_fmipa, total_sitasi` |
| `nodes_publikasi.csv` | 1247 | `work_id, judul, abstrak, tahun_terbit, jenis_publikasi, jumlah_sitasi, doi` |
| `nodes_topik.csv` | 607 | `topic_id, nama_topik, subfield, field, domain` |
| `edges_menulis.csv` | 1561 | `author_id, work_id, posisi_penulis` |
| `edges_kolaborasi.csv` | 233 | `author_id_1, author_id_2, weight` |
| `edges_membahas.csv` | 3741 | `work_id, topic_id, score` |
| `edges_pakar.csv` | 1964 | `author_id, topic_id, frekuensi_publikasi, rata_rata_skor` |

- **Dosen Terpadankan:** `52 / 52`
- **Sparsity Dosen-Topik:** `93.78%`
- **Rasio Imbalance (Pos:Neg):** `1 : 15.1`
- **Persentase Abstrak Kosong:** `1.28%`
