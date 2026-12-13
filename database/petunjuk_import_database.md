# Petunjuk Impor Database

Dokumen ini menjelaskan cara menyiapkan dua *database* yang dipakai proyek: **Sakila** dan **Classicmodels**.

## 1. Identitas dan Versi Database

| Database | Versi | Keterangan |
|---|---|---|
| Sakila | `[ISI: versi/rilis skrip]` | 16 tabel, penyewaan film DVD |
| Classicmodels | `[ISI: versi/rilis skrip]` | 8 tabel, penjualan model kendaraan |

Server: MySQL `[ISI: hasil SELECT VERSION();]`

Cara memeriksa versi server:

```sql
SELECT VERSION();
```

Versi skrip biasanya tertulis pada komentar di bagian awal file `.sql`.

## 2. Sumber / Tautan Database

| Database | Sumber resmi |
|---|---|
| Sakila | Dokumentasi MySQL: https://dev.mysql.com/doc/sakila/en/ (unduhan: https://downloads.mysql.com/docs/sakila-db.zip) |
| Classicmodels | MySQL Tutorial: https://www.mysqltutorial.org/getting-started-with-mysql/mysql-sample-database/ |

> Pastikan tautan di atas masih aktif dan sesuai dengan file yang benar-benar Anda gunakan. Ubah jika berbeda.

File yang dipakai:

- Sakila: `sakila-schema.sql` dan `sakila-data.sql`
- Classicmodels: `mysqlsampledatabase.sql`

## 3. Langkah Instalasi dan Impor

Pastikan MySQL (atau XAMPP) sudah berjalan. Ganti `C:/path/ke` dengan lokasi file `.sql` Anda (gunakan garis miring `/`).

### Opsi A. MySQL CLI (PowerShell)

Masuk ke MySQL (password akan diminta lewat prompt):

```powershell
mysql -u root -p
```

Di dalam prompt `mysql>`:

```sql
-- Sakila (skema dahulu, lalu data)
SOURCE C:/path/ke/sakila-schema.sql;
SOURCE C:/path/ke/sakila-data.sql;

-- Classicmodels (skrip sudah membuat database-nya sendiri)
SOURCE C:/path/ke/mysqlsampledatabase.sql;
```

Atau tanpa masuk prompt, langsung dari PowerShell (operator `<` tidak bisa dipakai di PowerShell, jadi gunakan `-e "SOURCE ..."`):

```powershell
mysql -u root -p -e "SOURCE C:/path/ke/sakila-schema.sql"
mysql -u root -p -e "SOURCE C:/path/ke/sakila-data.sql"
mysql -u root -p -e "SOURCE C:/path/ke/mysqlsampledatabase.sql"
```

### Opsi B. MySQL Workbench

1. Buka koneksi ke server lokal.
2. Menu **File > Open SQL Script**, pilih `sakila-schema.sql`, lalu klik ikon petir (*Execute*).
3. Ulangi untuk `sakila-data.sql`, lalu `mysqlsampledatabase.sql`.
4. Klik kanan area *Schemas* > **Refresh All**.

### Opsi C. XAMPP (phpMyAdmin)

1. Jalankan modul **MySQL** (dan **Apache**) di XAMPP Control Panel.
2. Buka `http://localhost/phpmyadmin`.
3. Tab **Import**, pilih file `.sql`, lalu **Go**. Urutan: `sakila-schema.sql`, `sakila-data.sql`, `mysqlsampledatabase.sql`.
4. Jika file besar gagal diimpor, gunakan Opsi A.

## 4. Verifikasi Impor

```sql
SHOW DATABASES;            -- harus ada sakila dan classicmodels

USE sakila;
SELECT COUNT(*) FROM rental;       -- 16044
SELECT COUNT(*) FROM customer;

USE classicmodels;
SELECT COUNT(*) FROM orders;       -- 326
SELECT COUNT(*) FROM customers;    -- 122
```

Jika jumlah baris sesuai, kedua *database* siap dihubungkan ke Python.

## 5. Catatan Kredensial

Konfigurasi koneksi (`host`, `port`, `username`, dan `password`) diatur melalui file `.env`, yang disalin dari `.env.example`. **Password asli tidak ditulis** di dokumen ini, di `README.md`, maupun di `.env.example`, dan file `.env` tidak boleh di-*commit*.

```powershell
Copy-Item .env.example .env
```

Langkah lengkap menjalankan aplikasi ada di `README.md`.
