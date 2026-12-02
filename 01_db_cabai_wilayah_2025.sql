-- PROJECT NEON 1: db_CABAI_WILAYAH_2025
-- Jalankan seluruh skrip ini pada SQL Editor project sumber wilayah.

CREATE TABLE IF NOT EXISTS cabai_wilayah_sumber (
    kode_wilayah VARCHAR(6) NOT NULL,
    nama_wilayah VARCHAR(100) NOT NULL,
    jenis_wilayah VARCHAR(15) NOT NULL CHECK (jenis_wilayah IN ('kabupaten','kota')),
    tahun INT NOT NULL,
    komoditas VARCHAR(40) NOT NULL DEFAULT 'Cabai Merah',
    produksi_ton NUMERIC(14,2) NOT NULL CHECK (produksi_ton >= 0),
    luas_panen_ha NUMERIC(12,2) NOT NULL CHECK (luas_panen_ha >= 0),
    sumber_id VARCHAR(10) NOT NULL,
    catatan TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (kode_wilayah, tahun, komoditas)
);

INSERT INTO cabai_wilayah_sumber
(kode_wilayah,nama_wilayah,jenis_wilayah,tahun,komoditas,produksi_ton,luas_panen_ha,sumber_id,catatan)
VALUES
('12.01','Kabupaten Tapanuli Tengah','kabupaten',2025,'Cabai Merah',379.00,24.00,'K01',NULL),
('12.02','Kabupaten Tapanuli Utara','kabupaten',2025,'Cabai Merah',8558.47,1540.85,'K01',NULL),
('12.03','Kabupaten Tapanuli Selatan','kabupaten',2025,'Cabai Merah',2163.61,219.64,'K01',NULL),
('12.04','Kabupaten Nias','kabupaten',2025,'Cabai Merah',107.03,22.45,'K01',NULL),
('12.05','Kabupaten Langkat','kabupaten',2025,'Cabai Merah',2212.90,115.90,'K01',NULL),
('12.06','Kabupaten Karo','kabupaten',2025,'Cabai Merah',74366.06,6634.00,'K01',NULL),
('12.07','Kabupaten Deli Serdang','kabupaten',2025,'Cabai Merah',5021.20,575.80,'K01',NULL),
('12.08','Kabupaten Simalungun','kabupaten',2025,'Cabai Merah',74128.10,2426.00,'K01',NULL),
('12.09','Kabupaten Asahan','kabupaten',2025,'Cabai Merah',1326.60,205.00,'K01',NULL),
('12.10','Kabupaten Labuhanbatu','kabupaten',2025,'Cabai Merah',63.00,31.00,'K01',NULL),
('12.11','Kabupaten Dairi','kabupaten',2025,'Cabai Merah',10579.95,1174.50,'K01',NULL),
('12.12','Kabupaten Toba','kabupaten',2025,'Cabai Merah',1735.80,113.60,'K01',NULL),
('12.13','Kabupaten Mandailing Natal','kabupaten',2025,'Cabai Merah',4215.15,364.17,'K01',NULL),
('12.14','Kabupaten Nias Selatan','kabupaten',2025,'Cabai Merah',582.80,110.25,'K01',NULL),
('12.15','Kabupaten Pakpak Bharat','kabupaten',2025,'Cabai Merah',558.54,82.99,'K01',NULL),
('12.16','Kabupaten Humbang Hasundutan','kabupaten',2025,'Cabai Merah',4823.99,677.00,'K01',NULL),
('12.17','Kabupaten Samosir','kabupaten',2025,'Cabai Merah',2298.63,425.05,'K01',NULL),
('12.18','Kabupaten Serdang Bedagai','kabupaten',2025,'Cabai Merah',1505.00,168.00,'K01',NULL),
('12.19','Kabupaten Batu Bara','kabupaten',2025,'Cabai Merah',16060.69,1010.52,'K01',NULL),
('12.20','Kabupaten Padang Lawas Utara','kabupaten',2025,'Cabai Merah',526.60,64.50,'K01',NULL),
('12.21','Kabupaten Padang Lawas','kabupaten',2025,'Cabai Merah',297.50,49.00,'K01',NULL),
('12.22','Kabupaten Labuhanbatu Selatan','kabupaten',2025,'Cabai Merah',626.50,17.80,'K01',NULL),
('12.23','Kabupaten Labuhanbatu Utara','kabupaten',2025,'Cabai Merah',230.12,23.00,'K01',NULL),
('12.24','Kabupaten Nias Utara','kabupaten',2025,'Cabai Merah',262.05,83.15,'K01',NULL),
('12.25','Kabupaten Nias Barat','kabupaten',2025,'Cabai Merah',9.24,18.85,'K01',NULL),
('12.71','Kota Medan','kota',2025,'Cabai Merah',2.95,0.80,'K01',NULL),
('12.72','Kota Pematangsiantar','kota',2025,'Cabai Merah',22.47,3.57,'K01',NULL),
('12.73','Kota Sibolga','kota',2025,'Cabai Merah',0.00,0.00,'K01','Produksi dan luas panen tercatat nol'),
('12.74','Kota Tanjung Balai','kota',2025,'Cabai Merah',183.20,18.00,'K01',NULL),
('12.75','Kota Binjai','kota',2025,'Cabai Merah',156.35,40.06,'K01',NULL),
('12.76','Kota Tebing Tinggi','kota',2025,'Cabai Merah',6.38,2.08,'K01',NULL),
('12.77','Kota Padang Sidempuan','kota',2025,'Cabai Merah',1721.00,110.00,'K01',NULL),
('12.78','Kota Gunungsitoli','kota',2025,'Cabai Merah',143.02,20.29,'K01',NULL)
ON CONFLICT (kode_wilayah,tahun,komoditas) DO UPDATE SET
nama_wilayah=EXCLUDED.nama_wilayah,
jenis_wilayah=EXCLUDED.jenis_wilayah,
produksi_ton=EXCLUDED.produksi_ton,
luas_panen_ha=EXCLUDED.luas_panen_ha,
sumber_id=EXCLUDED.sumber_id,
catatan=EXCLUDED.catatan,
updated_at=now();

-- Pemeriksaan: target 33 baris.
SELECT COUNT(*) AS jumlah_baris FROM cabai_wilayah_sumber;
SELECT SUM(produksi_ton) AS total_produksi_ton, SUM(luas_panen_ha) AS total_luas_panen_ha
FROM cabai_wilayah_sumber WHERE tahun=2025;
