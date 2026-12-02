# SIM Cabai Merah Sumatera Utara

Dashboard produksi, luas panen, produktivitas, dan persebaran cabai merah kabupaten/kota di Provinsi Sumatera Utara. Project disiapkan untuk alur **Neon PostgreSQL → Google Colab (ETL) → GitHub → Streamlit Community Cloud**.

## 1. Isi project

```text
SIM_Cabai_Merah_Sumut/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── cabai_merah_kabkota_2025.csv
│   └── cabai_merah_provinsi_2023_2025.csv
├── neon/
│   ├── 01_db_cabai_wilayah_2025.sql
│   ├── 02_db_tren_provinsi.sql
│   └── 03_db_pusat_cabai.sql
├── notebooks/
│   └── SIM_Cabai_Merah_Sumut_Colab.ipynb
└── .streamlit/
    └── secrets.toml.example
```

## 2. Cakupan dan sumber data

| Dataset | Cakupan | Jumlah baris | Isi |
|---|---:|---:|---|
| `cabai_merah_kabkota_2025.csv` | 2025 | 33 | Produksi dan luas panen seluruh 25 kabupaten dan 8 kota |
| `cabai_merah_provinsi_2023_2025.csv` | 2023–2025 | 3 | Produksi dan luas panen agregat tingkat provinsi |

Sumber utama adalah *Buku Statistik Sektoral Provinsi Sumatera Utara Tahun 2025*: Tabel 5.1.37 (produksi cabai merah kabupaten/kota), Tabel 5.1.40 (luas panen kabupaten/kota), Tabel 5.1.41 (seri produksi tingkat provinsi), dan Tabel 5.1.44 (seri luas panen tingkat provinsi). Dalam buku tersebut, tabel wilayah mencantumkan Dinas Pertanian dan Ketahanan Pangan Provinsi Sumatera Utara sebagai sumber.

- Pratinjau *Statistik Sektoral Sumatera Utara 2025*: https://fliphtml5.com/tmvrg/BAB-5---2025_TRIAL/
- *Provinsi Sumatera Utara Dalam Angka 2026* (BPS): https://sumut.bps.go.id/id/publication/2026/02/27/cc9ebe7b48da2db36146409c/sumatera-utara-province-in-figures-2026.html
- *Statistik Tanaman Hortikultura Provinsi Sumatera Utara 2024* (BPS): https://sumut.bps.go.id/id/publication/2025/11/14/5738d83643ef4e3cc84ae954/statistics-of-horticulture-crops-of-sumatera-utara-province-2024.html

**Batasan penting:** rincian kabupaten/kota yang dimasukkan ke sistem ini adalah tahun 2025. Tahun 2023 dan 2024 tersedia sebagai agregat provinsi, bukan rincian setiap kabupaten/kota. Jangan mengisi sendiri nilai kabupaten/kota 2023–2024. Seri tahunan 2023–2025 pada Tabel 5.1.41/5.1.44 dalam buku sektoral memakai label **Cabai Besar**; nilai 2025-nya sama dengan total **Cabai Merah** pada tabel rincian kabupaten/kota. Label tahun 2023–2024 tetap mengikuti istilah sumber dan perlu disebutkan saat membahas tren. Publikasi BPS juga memisahkan kategori Cabai Besar/TW/Teropong dan Cabai Keriting; kategori tersebut tidak otomatis identik dengan Cabai Merah pada sumber sektoral.

**Pemeriksaan total:** jumlah produksi dari 33 baris wilayah adalah 214.873,90 ton, sedangkan total agregat provinsi yang tercantum dalam sumber adalah 214.873,86 ton. Selisih 0,04 ton dipertahankan dan dicatat sebagai kemungkinan pembulatan tabel. Jumlah luas panen rinci 16.371,82 ha sama dengan total agregat provinsi. Angka sumber tidak diubah paksa untuk menyamakan total.

Produktivitas dihitung oleh notebook menggunakan rumus `produksi_ton / luas_panen_ha`. Jika luas panen nol, produktivitas menjadi `NULL`/kosong (bukan nol atau tak terhingga). Pertumbuhan tahunan dihitung dari seri agregat provinsi.

## 3. Tahap A — siapkan tiga project Neon

Buka https://console.neon.tech dan login. Buat tiga project terpisah. Gunakan region yang dekat dengan Indonesia jika tersedia (misalnya Singapore), lalu tunggu project selesai dibuat.

| No. | Nama project Neon | Fungsi |
|---:|---|---|
| 1 | `db_CABAI_WILAYAH_2025` | Database sumber: 33 kabupaten/kota |
| 2 | `db_TREN_PROVINSI_CABAI` | Database sumber: agregat provinsi 2023–2025 |
| 3 | `db_PUSAT_CABAI_MERAH` | Database pusat/warehouse hasil sinkronisasi Colab |

Untuk setiap project:

1. Pilih project yang benar dari menu project di Neon.
2. Buka **SQL Editor**.
3. Buka file SQL dari folder `neon/` pada project ini.
4. Salin seluruh isi file yang sesuai, tempel ke SQL Editor, lalu klik **Run**.
5. Pastikan pesan eksekusi berhasil dan jalankan SELECT pemeriksaan yang tersedia di bagian akhir skrip.

Jalankan dengan urutan berikut:

**Project 1 — `db_CABAI_WILAYAH_2025`**

Jalankan `neon/01_db_cabai_wilayah_2025.sql`. File ini membuat tabel `cabai_wilayah_sumber` dan mengisi 33 kabupaten/kota tahun 2025. Hasil `SELECT COUNT(*)` seharusnya **33**.

**Project 2 — `db_TREN_PROVINSI_CABAI`**

Jalankan `neon/02_db_tren_provinsi.sql`. File ini membuat tabel `cabai_provinsi_sumber` dan mengisi tiga tahun (2023, 2024, 2025). Jumlah baris seharusnya **3**.

**Project 3 — `db_PUSAT_CABAI_MERAH`**

Jalankan `neon/03_db_pusat_cabai.sql`. File ini membuat tiga tabel warehouse kosong (`cabai_wilayah_pusat`, `cabai_provinsi_pusat`, `sumber_data`) dan mengisi metadata tiga sumber. Sebelum Colab dijalankan, hasil jumlah baris seharusnya: tabel wilayah **0**, tabel provinsi **0**, tabel sumber **3**.

### Ambil tiga connection string

Untuk masing-masing project, klik tombol **Connect** di Neon, pilih format connection string untuk aplikasi, lalu salin URL PostgreSQL. Simpan sementara di tempat pribadi (misalnya Notepad lokal), dengan label yang jelas:

- `DB_WILAYAH` — dari project `db_CABAI_WILAYAH_2025`.
- `DB_TREN` — dari project `db_TREN_PROVINSI_CABAI`.
- `DB_PUSAT` — dari project `db_PUSAT_CABAI_MERAH`.

Gunakan URL yang memuat `sslmode=require` (atau tambahkan parameter tersebut jika belum tersedia). **Jangan** menaruh password atau connection string di file Python, notebook, GitHub, tangkapan layar, atau chat publik.

## 4. Tahap B — jalankan Google Colab

1. Buka https://colab.research.google.com/.
2. Pilih **Upload** lalu unggah `notebooks/SIM_Cabai_Merah_Sumut_Colab.ipynb`.
3. Setelah notebook terbuka, pilih **Runtime → Run all** atau jalankan cell satu per satu dari atas.
4. Pada cell koneksi, masukkan tiga connection string ketika diminta. Input disembunyikan oleh `getpass`; jangan menampilkan atau mencetak nilainya.
5. Pastikan uji koneksi untuk ketiga database menunjukkan `BERHASIL`.
6. Pastikan ekstraksi menampilkan 33 baris data wilayah dan 3 baris tren provinsi.
7. Cell validasi harus menyatakan jumlah wilayah 33, seri provinsi 3, tidak ada duplikasi, tidak ada nilai produksi/luas negatif, serta selisih produksi rincian 0,04 ton.
8. Jalankan cell transformasi untuk menghitung produktivitas, pangsa produksi, pangsa luas, peringkat produksi, dan pertumbuhan tahunan.
9. Jalankan cell sinkronisasi UPSERT dan cell verifikasi akhir.

**Target akhir warehouse:**

| Tabel pusat | Target |
|---|---:|
| `cabai_wilayah_pusat` | 33 baris |
| `cabai_provinsi_pusat` | 3 baris |
| `sumber_data` | 3 baris |

UPSERT membuat notebook aman dijalankan ulang: baris dengan primary key yang sama diperbarui, bukan ditambahkan sebagai duplikasi. Jika validasi gagal, jangan lanjut ke deployment sebelum sumber atau koneksi diperbaiki.

## 5. Tahap C — unggah project ke GitHub

1. Buka https://github.com/ dan login.
2. Klik **New repository**.
3. Isi nama repository, misalnya `sim-cabai-merah-sumut`.
4. Pilih **Public** (agar Streamlit Community Cloud mudah mengakses) atau Private jika akun Streamlit kamu memiliki akses ke repository privat.
5. Klik **Create repository**.
6. Pada halaman repository, pilih **Add file → Upload files**.
7. Unggah isi folder project ini, termasuk `app.py`, `requirements.txt`, `README.md`, `data/`, `neon/`, `notebooks/`, `.gitignore`, serta `.streamlit/secrets.toml.example`.
8. Jangan unggah file bernama `.streamlit/secrets.toml` yang berisi password. File contoh `secrets.toml.example` aman karena berisi placeholder.
9. Klik **Commit changes**.

Alternatif melalui Git pada komputer, dari dalam folder project:

```bash
git init
git add .
git commit -m "Buat SIM Cabai Merah Sumatera Utara"
git branch -M main
git remote add origin https://github.com/USERNAME/sim-cabai-merah-sumut.git
git push -u origin main
```

Ganti `USERNAME` dengan username GitHub milikmu. Jika repository sudah memiliki commit awal, ikuti petunjuk `git pull`/`push` yang ditampilkan GitHub agar riwayat tidak bertabrakan.

## 6. Tahap D — deploy ke Streamlit Community Cloud

1. Buka https://share.streamlit.io/ dan login dengan akun GitHub.
2. Klik **Create app**.
3. Pilih repository `sim-cabai-merah-sumut`, branch `main`, dan file utama `app.py`.
4. Buka **Advanced settings / Secrets** sebelum atau setelah deploy.
5. Isi secret dengan connection string dari project pusat `db_PUSAT_CABAI_MERAH` saja:

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
```

Ganti teks contoh dengan connection string asli project pusat. Jangan gunakan connection string dari database sumber untuk Streamlit karena aplikasi membaca tabel warehouse pusat.

6. Simpan pengaturan, lalu klik **Deploy**.
7. Tunggu proses build selesai. Streamlit akan memasang library yang tercantum pada `requirements.txt`, kemudian menjalankan `app.py`.

Aplikasi juga memiliki CSV cadangan dalam folder `data/`. Jika `DATABASE_URL` belum diatur atau Neon sedang tidak dapat diakses, dashboard akan mencoba membaca CSV lokal dan menampilkan mode sumber data tersebut pada sidebar. Untuk penggunaan akhir yang tersinkron ke warehouse, atur `DATABASE_URL` ke project pusat.

## 7. Fitur dashboard

- **Filter tahun:** 2023–2025.
- **Filter wilayah:** kabupaten/kota; filter wilayah memengaruhi data rinci 2025.
- **KPI:** total produksi, luas panen, produktivitas, dan cakupan wilayah.
- **Ringkasan:** 10 produsen terbesar, komposisi produksi, treemap luas panen, dan grafik tren.
- **Produktivitas:** ranking produktivitas, scatter plot produksi vs luas panen, dan tabel indikator.
- **Perkembangan:** tren produksi, luas panen, produktivitas, dan pertumbuhan tahunan tingkat provinsi.
- **Banding Wilayah:** perbandingan produksi, luas panen, dan produktivitas pada tahun 2025.
- **Data & Kualitas:** cek kelengkapan, duplikasi, selisih agregat, tabel data, dan daftar sumber.

## 8. Menjalankan dashboard secara lokal (opsional)

Pastikan Python terpasang. Buka terminal di folder project, lalu jalankan:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Jika belum mengatur `DATABASE_URL`, aplikasi akan membaca CSV cadangan. Untuk koneksi ke Neon secara lokal, buat `.streamlit/secrets.toml` berdasarkan file contoh dan isi `DATABASE_URL` milik project pusat. File tersebut sudah dikecualikan oleh `.gitignore`.

## 9. Pemecahan masalah

| Gejala | Pemeriksaan |
|---|---|
| `password authentication failed` | Pastikan connection string berasal dari project Neon yang benar dan password terbaru. |
| `relation does not exist` | Pastikan file SQL nomor 1, 2, dan 3 dijalankan pada project yang tepat. |
| Colab gagal konek | Pastikan project aktif, URL benar, dan `sslmode=require` digunakan. |
| Target warehouse bukan 33/3/3 | Jalankan ulang cell ekstraksi, validasi, dan UPSERT; cek terlebih dahulu isi database sumber. |
| Streamlit menampilkan CSV cadangan | Periksa secret `DATABASE_URL`; gunakan URL project pusat, bukan project sumber. |
| Perubahan GitHub belum tampil | Pastikan perubahan sudah di-commit dan di-push; lakukan Reboot/redeploy pada Streamlit bila perlu. |

---

**Catatan penggunaan akademik:** cantumkan sumber data dan batasan cakupan pada laporan. Data kabupaten/kota 2025 dan tren agregat 2023–2025 memiliki tingkat rincian berbeda; jangan memperlakukan tiga observasi agregat sebagai panel lengkap kabupaten/kota.
