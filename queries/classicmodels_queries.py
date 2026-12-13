# Potongan SQL yang dipakai bersama oleh query profit/penjualan
BASE_FROM = """
FROM orders o
JOIN orderdetails od ON o.orderNumber = od.orderNumber
JOIN products p ON od.productCode = p.productCode
JOIN customers cu ON o.customerNumber = cu.customerNumber
LEFT JOIN employees e ON cu.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices off ON e.officeCode = off.officeCode
"""

# Pesanan Cancelled selalu dikeluarkan dari profit dan penjualan
BASE_WHERE = """
WHERE o.status <> 'Cancelled'
  AND (:year IS NULL OR YEAR(o.orderDate) = :year)
  AND (:product_line IS NULL OR p.productLine = :product_line)
  AND (:office IS NULL OR off.officeCode = :office)
  AND (:status IS NULL OR o.status = :status)
"""

# KPI 1 dan 2: total profit dan margin profit (%)
Q_KPI_PROFIT = """
SELECT ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2) AS total_profit,
       ROUND(100 * SUM(od.quantityOrdered * (od.priceEach - p.buyPrice))
                 / SUM(od.quantityOrdered * od.priceEach), 2) AS margin_persen
""" + BASE_FROM + BASE_WHERE

# KPI 3 dan 4: rata-rata lama kirim (hari) dan pengiriman tepat waktu (%)
# Hanya pesanan yang sudah dikirim (shippedDate tidak kosong)
Q_KPI_PENGIRIMAN = """
SELECT ROUND(AVG(DATEDIFF(o.shippedDate, o.orderDate)), 1) AS rata_hari_kirim,
       ROUND(100 * SUM(o.shippedDate <= o.requiredDate) / COUNT(*), 2) AS tepat_waktu_persen
FROM orders o
JOIN customers cu ON o.customerNumber = cu.customerNumber
LEFT JOIN employees e ON cu.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices off ON e.officeCode = off.officeCode
WHERE o.shippedDate IS NOT NULL
  AND (:year IS NULL OR YEAR(o.orderDate) = :year)
  AND (:office IS NULL OR off.officeCode = :office)
  AND (:status IS NULL OR o.status = :status)
  AND (:product_line IS NULL OR EXISTS (
        SELECT 1 FROM orderdetails od2
        JOIN products p2 ON od2.productCode = p2.productCode
        WHERE od2.orderNumber = o.orderNumber
          AND p2.productLine = :product_line))
"""
# Pilihan untuk filter
Q_OPT_TAHUN = "SELECT DISTINCT YEAR(orderDate) AS tahun FROM orders ORDER BY tahun"
Q_OPT_PRODUCTLINE = "SELECT productLine FROM productlines ORDER BY productLine"
Q_OPT_OFFICE = "SELECT officeCode, city FROM offices ORDER BY city"
Q_OPT_STATUS = "SELECT DISTINCT status FROM orders ORDER BY status"

# ---------- Query untuk grafik, tabel, dan insight ----------

# Profit per sales rep (pelanggan tanpa sales rep tidak ikut, sesuai rancangan)
Q_PROFIT_SALESREP = """
SELECT CONCAT(e.firstName, ' ', e.lastName) AS sales_rep,
       ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2) AS profit
""" + BASE_FROM + BASE_WHERE + """
  AND e.employeeNumber IS NOT NULL
GROUP BY e.employeeNumber, e.firstName, e.lastName
ORDER BY profit DESC
"""

# Tabel kinerja sales rep
Q_SALESREP_TABEL = """
SELECT CONCAT(e.firstName, ' ', e.lastName) AS sales_rep,
       off.city AS kantor,
       COUNT(DISTINCT cu.customerNumber) AS jumlah_pelanggan,
       ROUND(SUM(od.quantityOrdered * od.priceEach), 2) AS total_penjualan,
       ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2) AS profit
""" + BASE_FROM + BASE_WHERE + """
  AND e.employeeNumber IS NOT NULL
GROUP BY e.employeeNumber, e.firstName, e.lastName, off.city
ORDER BY profit DESC
"""

# Satu baris per produk (untuk scatter dan insight)
Q_PRODUK = """
SELECT p.productName, p.productLine,
       SUM(od.quantityOrdered) AS jumlah_terjual,
       ROUND(100 * SUM(od.quantityOrdered * (od.priceEach - p.buyPrice))
                 / SUM(od.quantityOrdered * od.priceEach), 2) AS margin_persen,
       ROUND(SUM(od.quantityOrdered * od.priceEach), 2) AS total_penjualan,
       ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2) AS profit
""" + BASE_FROM + BASE_WHERE + """
GROUP BY p.productCode, p.productName, p.productLine
"""

# 10 produk dengan profit terbesar
Q_TOP_PRODUK = Q_PRODUK + "ORDER BY profit DESC\nLIMIT 10"

# Komposisi status pesanan (tidak memakai filter status dan Cancelled tetap tampil)
Q_STATUS = """
SELECT o.status, COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan
""" + BASE_FROM + """
WHERE (:year IS NULL OR YEAR(o.orderDate) = :year)
  AND (:product_line IS NULL OR p.productLine = :product_line)
  AND (:office IS NULL OR off.officeCode = :office)
GROUP BY o.status
ORDER BY jumlah_pesanan DESC
"""

# Dasar query pengiriman (hanya pesanan yang sudah dikirim)
PENGIRIMAN_BASE = """
FROM orders o
JOIN customers cu ON o.customerNumber = cu.customerNumber
LEFT JOIN employees e ON cu.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices off ON e.officeCode = off.officeCode
WHERE o.shippedDate IS NOT NULL
  AND (:year IS NULL OR YEAR(o.orderDate) = :year)
  AND (:office IS NULL OR off.officeCode = :office)
  AND (:status IS NULL OR o.status = :status)
  AND (:product_line IS NULL OR EXISTS (
        SELECT 1 FROM orderdetails od2
        JOIN products p2 ON od2.productCode = p2.productCode
        WHERE od2.orderNumber = o.orderNumber
          AND p2.productLine = :product_line))
"""

# Jumlah pesanan terkirim dan terlambat
Q_JUMLAH_PENGIRIMAN = """
SELECT COUNT(*) AS total_terkirim,
       COALESCE(SUM(o.shippedDate > o.requiredDate), 0) AS terlambat
""" + PENGIRIMAN_BASE

# Sebaran lama kirim per product line (untuk box plot)
Q_BOX_PENGIRIMAN = """
SELECT DISTINCT o.orderNumber, p.productLine,
       DATEDIFF(o.shippedDate, o.orderDate) AS hari_kirim
FROM orders o
JOIN orderdetails od ON o.orderNumber = od.orderNumber
JOIN products p ON od.productCode = p.productCode
JOIN customers cu ON o.customerNumber = cu.customerNumber
LEFT JOIN employees e ON cu.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices off ON e.officeCode = off.officeCode
WHERE o.shippedDate IS NOT NULL
  AND (:year IS NULL OR YEAR(o.orderDate) = :year)
  AND (:product_line IS NULL OR p.productLine = :product_line)
  AND (:office IS NULL OR off.officeCode = :office)
  AND (:status IS NULL OR o.status = :status)
"""

# 10 pesanan dengan pengiriman terlama
Q_PENGIRIMAN_TERLAMA = """
SELECT o.orderNumber AS nomor_pesanan,
       cu.customerName AS pelanggan,
       o.orderDate AS tanggal_pesan,
       o.shippedDate AS tanggal_kirim,
       DATEDIFF(o.shippedDate, o.orderDate) AS lama_kirim_hari,
       DATEDIFF(o.shippedDate, o.requiredDate) AS selisih_dari_tenggat
""" + PENGIRIMAN_BASE + """
ORDER BY lama_kirim_hari DESC, o.orderNumber
LIMIT 10
"""