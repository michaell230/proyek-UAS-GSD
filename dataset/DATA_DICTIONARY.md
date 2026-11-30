# Kamus Data (Data Dictionary)

> Dokumen ini wajib diisi lengkap sebagai bukti *cleaning* dan *archiving* dataset mandiri sesuai ketentuan `UAS-GSD26.pdf`.

---

## 1. Tabel Entitas (Nodes)

### A. `processed/nodes_dosen.csv`
| Kolom | Tipe Data | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- |
| `author_id` | `string` | ID unik penulis dari OpenAlex / SINTA | `A50...` |
| `nama_bersih` | `string` | Nama lengkap dosen tanpa gelar akademik | `Ibnu Febry Kurniawan` |
| `prodi` | `string` | Program studi asal di FMIPA UNESA | `S1 Sains Data` |
| `total_publikasi` | `int` | Jumlah publikasi terindeks (rentang tahun proyek) | `24` |
| `total_sitasi` | `int` | Akumulasi sitasi publikasi dosen | `145` |

### B. `processed/nodes_publikasi.csv`
| Kolom | Tipe Data | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- |
| `work_id` | `string` | ID unik karya ilmiah dari OpenAlex | `W43...` |
| `judul` | `string` | Judul publikasi ilmiah | `Graph Neural Network...` |
| `abstrak` | `string` | Teks abstrak hasil rekonstruksi dari `abstract_inverted_index` | `This study explores...` |
| `tahun_terbit` | `int` | Tahun publikasi diterbitkan | `2024` |
| `jenis_publikasi` | `string` | Tipe publikasi (`article`, `proceedings-article`, dll.) | `article` |

### C. `processed/nodes_topik.csv`
| Kolom | Tipe Data | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- |
| `topic_id` | `string` | ID unik topik/sub-bidang dari OpenAlex | `T10...` |
| `nama_topik` | `string` | Nama topik riset spesifik (bukan kategori terlalu umum) | `Graph Neural Networks` |

---

## 2. Tabel Relasi (Edges)

### A. `processed/edges_menulis.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id` | `string` | ID dosen penulis (`nodes_dosen`) |
| `work_id` | `string` | ID karya ilmiah (`nodes_publikasi`) |

### B. `processed/edges_kolaborasi.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id_1` | `string` | ID dosen pertama |
| `author_id_2` | `string` | ID dosen kedua yang berkolaborasi dalam satu karya |
| `weight` | `int` | Jumlah publikasi bersama antar kedua dosen |

### C. `processed/edges_membahas.csv`
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `work_id` | `string` | ID karya ilmiah (`nodes_publikasi`) |
| `topic_id` | `string` | ID topik (`nodes_topik`) |
| `score` | `float` | Skor relevansi topik dari OpenAlex (`0.0 – 1.0`) |

### D. `processed/edges_pakar.csv` *(Target Link Prediction)*
| Kolom | Tipe Data | Deskripsi |
| :--- | :--- | :--- |
| `author_id` | `string` | ID dosen (`nodes_dosen`) |
| `topic_id` | `string` | ID topik keahlian (`nodes_topik`) |
| `weight` | `int` | Frekuensi karya dosen pada topik terkait |

---

## 3. Catatan Pembersihan Data (*Data Cleaning Log*)
* `[Tanggal]` — Cakupan prodi yang diambil: `[Contoh: S1 Sains Data, S1 Matematika, S1 Pendidikan Matematika]`
* `[Tanggal]` — Rentang tahun publikasi: `[Contoh: 2021–2026]`
* `[Tanggal]` — Ambang batas *fuzzy matching* nama dosen: `[Contoh: rapidfuzz >= 90% + cek manual]`
* `[Tanggal]` — Jumlah publikasi tanpa abstrak yang dihapus/diimputasi: `[isi angka]`
