-- PROJECT NEON 3: db_PUSAT_CABAI_MERAH
-- Database pusat/warehouse. Tabel fakta akan diisi oleh notebook Google Colab.

CREATE TABLE IF NOT EXISTS cabai_wilayah_pusat (
    kode_wilayah VARCHAR(6) NOT NULL,
    nama_wilayah VARCHAR(100) NOT NULL,
    jenis_wilayah VARCHAR(15) NOT NULL,
    tahun INT NOT NULL,
    komoditas VARCHAR(40) NOT NULL,
    produksi_ton NUMERIC(14,2) NOT NULL,
    luas_panen_ha NUMERIC(12,2) NOT NULL,
    produktivitas_ton_ha NUMERIC(10,4),
    produktivitas_ku_ha NUMERIC(10,2),
    pangsa_produksi_persen NUMERIC(8,2),
    pangsa_luas_persen NUMERIC(8,2),
    peringkat_produksi INT,
    sumber_id VARCHAR(10),
    catatan TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (kode_wilayah,tahun,komoditas)
);

CREATE TABLE IF NOT EXISTS cabai_provinsi_pusat (
    tahun INT PRIMARY KEY,
    produksi_ton NUMERIC(14,2) NOT NULL,
    luas_panen_ha NUMERIC(12,2) NOT NULL,
    produktivitas_ton_ha NUMERIC(10,4),
    produktivitas_ku_ha NUMERIC(10,2),
    pertumbuhan_produksi_persen NUMERIC(8,2),
    pertumbuhan_luas_persen NUMERIC(8,2),
    sumber_id VARCHAR(10),
    catatan TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS sumber_data (
    sumber_id VARCHAR(10) PRIMARY KEY,
    nama_sumber TEXT NOT NULL,
    jenis_sumber VARCHAR(100),
    url TEXT,
    peringkat INT NOT NULL,
    keterangan TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO sumber_data (sumber_id,nama_sumber,jenis_sumber,url,peringkat,keterangan)
VALUES
('K01','Buku Statistik Sektoral Provinsi Sumatera Utara Tahun 2025 - Dinas Pertanian dan Ketahanan Pangan Provinsi Sumatera Utara','Publikasi sektoral pemerintah daerah','https://fliphtml5.com/tmvrg/BAB-5---2025_TRIAL/',1,'Tabel 5.1.37 produksi Cabai Merah kabupaten/kota 2025; Tabel 5.1.38 produktivitas; Tabel 5.1.40 luas panen. Seri provinsi 2023-2025 di Tabel 5.1.41/5.1.44 memakai label Cabai Besar; nilai tahun 2025 sama dengan total Cabai Merah. Label historis 2023-2024 dipertahankan sesuai sumber dan tidak dianggap otomatis identik. Selisih 0,04 ton pada penjumlahan produksi rincian dicatat sebagai pembulatan.'),
('K02','Provinsi Sumatera Utara Dalam Angka 2026 - BPS Provinsi Sumatera Utara','Publikasi BPS','https://sumut.bps.go.id/id/publication/2026/02/27/cc9ebe7b48da2db36146409c/sumatera-utara-province-in-figures-2026.html',2,'Rujukan pembanding terbaru; tabel hortikultura kabupaten/kota 2024-2025 menggunakan klasifikasi Cabai Besar/TW/Teropong dan Cabai Keriting yang disajikan terpisah. Tidak dicampur ke seri K01 tanpa harmonisasi definisi.'),
('K03','Statistik Tanaman Hortikultura Provinsi Sumatera Utara 2024 - BPS Provinsi Sumatera Utara','Publikasi BPS','https://sumut.bps.go.id/id/publication/2025/11/14/5738d83643ef4e3cc84ae954/statistics-of-horticulture-crops-of-sumatera-utara-province-2024.html',3,'Publikasi ATAP Hortikultura 2024; metodologi pengumpulan data melalui petugas Dinas Pertanian dan pengolahan BPS kabupaten/kota berdasarkan laporan KCD.')
ON CONFLICT (sumber_id) DO UPDATE SET
nama_sumber=EXCLUDED.nama_sumber,
jenis_sumber=EXCLUDED.jenis_sumber,
url=EXCLUDED.url,
peringkat=EXCLUDED.peringkat,
keterangan=EXCLUDED.keterangan,
updated_at=now();

-- Verifikasi awal: hasil 3 tabel fakta tetap 0 sebelum notebook Colab dijalankan.
SELECT 'cabai_wilayah_pusat' AS tabel, COUNT(*) AS jumlah_baris FROM cabai_wilayah_pusat
UNION ALL SELECT 'cabai_provinsi_pusat', COUNT(*) FROM cabai_provinsi_pusat
UNION ALL SELECT 'sumber_data', COUNT(*) FROM sumber_data;
