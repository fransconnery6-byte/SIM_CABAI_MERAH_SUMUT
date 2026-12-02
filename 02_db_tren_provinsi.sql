-- PROJECT NEON 2: db_TREN_PROVINSI_CABAI
-- Seri agregat provinsi 2023-2025 dari Tabel 5.1.41 (Cabai Besar) dan 5.1.44 (luas panen) Statistik Sektoral Sumut 2025. Label seri tahunan dipertahankan sesuai sumber.

CREATE TABLE IF NOT EXISTS cabai_provinsi_sumber (
    tahun INT PRIMARY KEY,
    produksi_ton NUMERIC(14,2) NOT NULL CHECK (produksi_ton >= 0),
    luas_panen_ha NUMERIC(12,2) NOT NULL CHECK (luas_panen_ha >= 0),
    sumber_id VARCHAR(10) NOT NULL,
    catatan TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO cabai_provinsi_sumber
(tahun,produksi_ton,luas_panen_ha,sumber_id,catatan)
VALUES
(2023,217917.27,17656.55,'K01','Seri tahunan berlabel Cabai Besar pada Tabel 5.1.41; jangan diasumsikan otomatis identik dengan label Cabai Merah pada tabel rincian wilayah.'),
(2024,194593.04,16666.64,'K01','Seri tahunan berlabel Cabai Besar pada Tabel 5.1.41; jangan diasumsikan otomatis identik dengan label Cabai Merah pada tabel rincian wilayah.'),
(2025,214873.86,16371.82,'K01','Seri tahunan berlabel Cabai Besar pada Tabel 5.1.41; nilai 2025 sama dengan total Cabai Merah pada Tabel 5.1.37. Jumlah rincian 33 kabupaten/kota berbeda 0,04 ton akibat pembulatan.')
ON CONFLICT (tahun) DO UPDATE SET
produksi_ton=EXCLUDED.produksi_ton,
luas_panen_ha=EXCLUDED.luas_panen_ha,
sumber_id=EXCLUDED.sumber_id,
catatan=EXCLUDED.catatan,
updated_at=now();

SELECT * FROM cabai_provinsi_sumber ORDER BY tahun;
