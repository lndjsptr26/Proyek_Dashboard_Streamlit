# Pengembangan Dashboard Analitik Database Menggunakan Streamlit

Project Akhir mata kuliah **Basis Data untuk Statistika**, Program Studi Statistika, FMIPA, Universitas Negeri Yogyakarta (UNY), tahun 2026.

Aplikasi ini adalah *dashboard* analitik interaktif berbasis SQL, Python, Streamlit, dan Plotly yang menyatukan dua *database* MySQL dalam satu aplikasi berhalaman jamak.

## Identitas Pengembang (Kelompok 9)

| Nama | NIM |
|---|---|
| Alodia Velda Ariati |25031030042|
| Qurrotul Uyuni | 25031030079|
| Restu Nawang Wulan | 25031030082|
| Linduaji Saputra |25031030026|

**Dosen pengampu:** Nur Hadi Waryanto, S.Si., M.Eng. dan Thesa Adi Saputra Yusri, M.Cs.

## Database yang Digunakan

| Database | Domain | Versi |
|---|---|---|
| Sakila | Penyewaan film DVD | `[ISI: versi/rilis skrip Sakila]` |
| Classicmodels | Penjualan miniatur kendaraan klasik | `[ISI: versi/rilis skrip Classicmodels]` |

Server MySQL yang dipakai: `[ISI: hasil perintah SELECT VERSION();]`

Sumber skrip dan langkah impor ada di [`database/petunjuk_import_database.md`](database/petunjuk_import_database.md).

## Prasyarat

- Python `[ISI: versi, misalnya 3.11]`
- MySQL Server yang sudah berjalan, dengan kedua *database* sudah diimpor
- Git (opsional)

## Instalasi

Semua perintah dijalankan di terminal VS Code pada folder proyek (PowerShell, Windows).

### 1. Izinkan skrip PowerShell (sekali saja)

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2. Buat dan aktifkan *virtual environment*

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Setelah aktif, awal baris terminal menampilkan `(venv)`. Untuk macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instal dependensi

```powershell
pip install -r requirements.txt
```

### 4. Siapkan kredensial *database*

Salin `.env.example` menjadi `.env`, lalu isi nilainya sesuai MySQL di komputer Anda.

```powershell
Copy-Item .env.example .env
```

(macOS/Linux: `cp .env.example .env`)

Contoh isi `.env` (sesuaikan nama variabel dengan `.env.example` di repositori):

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=isi_username_anda
DB_PASSWORD=isi_password_anda
```

> **Penting:** jangan menuliskan password asli di `README.md` maupun `.env.example`, dan jangan meng-*commit* file `.env` (pastikan `.env` ada di `.gitignore`).

### 5. Impor *database*

Ikuti [`database/petunjuk_import_database.md`](database/petunjuk_import_database.md) sampai kedua *database* siap dihubungkan.

## Menjalankan Aplikasi

```powershell
streamlit run app.py
```

Buka alamat yang tampil di terminal (biasanya `http://localhost:8501`).

## Struktur Aplikasi

| Halaman | File |
|---|---|
| *Overview* | `app.py` |
| *Dashboard* Sakila | `pages/1_Sakila.py` |
| *Dashboard* Classicmodels | `pages/2_Classicmodels.py` |
| Tentang Proyek | `pages/3_Tentang.py` |

Kueri SQL berada di folder `queries/` dan dibaca melalui modul `db.py` (koneksi SQLAlchemy, parameter *filter*, dan *cache*).

## Video Penjelasan

Tautan video: `[ISI: tautan YouTube Unlisted / Google Drive]`

## Pemecahan Masalah Singkat

- **`Activate.ps1 cannot be loaded`**: jalankan perintah pada langkah 1.
- **`Access denied for user`**: periksa `DB_USER` dan `DB_PASSWORD` di `.env`.
- **`Can't connect to MySQL server`**: pastikan MySQL (atau XAMPP) berjalan dan `DB_PORT` benar.
- **Tabel tidak ditemukan**: pastikan impor *database* sudah selesai (lihat panduan impor).
