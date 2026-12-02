-- Jalankan pada masing-masing project sesuai tabel yang ingin diperiksa.
--
-- Project 1: db_CABAI_WILAYAH_2025
SELECT COUNT(*) AS jumlah_baris,
       COUNT(DISTINCT kode_wilayah) AS jumlah_wilayah,
       SUM(produksi_ton) AS total_produksi_ton,
       SUM(luas_panen_ha) AS total_luas_panen_ha
FROM cabai_wilayah_sumber
WHERE tahun = 2025;

-- Project 2: db_TREN_PROVINSI_CABAI
SELECT tahun, produksi_ton, luas_panen_ha,
       ROUND(produksi_ton / NULLIF(luas_panen_ha, 0), 4) AS produktivitas_ton_ha
FROM cabai_provinsi_sumber
ORDER BY tahun;

-- Project 3: db_PUSAT_CABAI_MERAH
SELECT 'cabai_wilayah_pusat' AS nama_tabel, COUNT(*) AS jumlah_baris
FROM cabai_wilayah_pusat
UNION ALL
SELECT 'cabai_provinsi_pusat', COUNT(*) FROM cabai_provinsi_pusat
UNION ALL
SELECT 'sumber_data', COUNT(*) FROM sumber_data;

SELECT peringkat_produksi, nama_wilayah, produksi_ton, luas_panen_ha,
       produktivitas_ton_ha, pangsa_produksi_persen
FROM cabai_wilayah_pusat
WHERE tahun = 2025
ORDER BY peringkat_produksi
LIMIT 10;
