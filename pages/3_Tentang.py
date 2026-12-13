import pandas as pd
import streamlit as st

from utils.style import hero, pasang_css

st.set_page_config(page_title="Tentang", page_icon="ℹ️", layout="wide")
pasang_css()


def tabel(baris, kolom):
    """Tabel statis dengan teks yang membungkus (tidak terpotong)."""
    df = pd.DataFrame(baris, columns=kolom).set_index(kolom[0])
    st.table(df)


hero(
    "Tentang",
    "Cara penggunaan, catatan metodologi, serta penjelasan KPI dan visualisasi.",
    chips=["Cara penggunaan", "Metodologi", "KPI & visualisasi"],
)

tab_cara, tab_met, tab_kpi = st.tabs(["Cara Penggunaan", "Catatan Metodologi",
                                      "Penjelasan KPI dan Visualisasi"])

# =====================================================================
# TAB: CARA PENGGUNAAN
# =====================================================================
with tab_cara:
    with st.container(border=True):
        st.subheader("Cara Menggunakan")
        st.markdown(
            "1. Pilih dashboard dari menu di sidebar atau dari tombol pada halaman utama.\n"
            "2. Atur filter di bagian atas halaman; KPI, grafik, tabel, dan insight akan "
            "menyesuaikan.\n"
            "3. Pada Dashboard Sakila, klik negara di peta untuk memfilter (Shift + klik untuk "
            "beberapa negara).\n"
            "4. Tekan **Reset Filter** untuk kembali ke tampilan awal.\n"
            "5. Aktifkan **Mode gelap** di sidebar bila diperlukan."
        )

# =====================================================================
# TAB: METODOLOGI
# =====================================================================
with tab_met:
    m1, m2 = st.columns(2)

    with m1.container(border=True):
        st.subheader("Dashboard Sakila")
        st.markdown(
            "- **Pendapatan** adalah jumlah nilai pembayaran dari transaksi yang lolos filter.\n"
            "- **Pelanggan aktif** adalah jumlah pelanggan unik yang memiliki minimal satu "
            "rental pada rentang dan filter yang dipilih.\n"
            "- **Negara** diambil dari alamat pelanggan dan sudah dibersihkan (kolom "
            "`country_clean`) agar nama negara seragam.\n"
            "- **Top 10 negara** diurutkan berdasarkan jumlah transaksi. Peta tidak "
            "dipengaruhi filter negara agar 10 negara tetap tampil, tetapi tetap mengikuti "
            "filter kategori dan tanggal.\n"
            "- Klik pada peta mengisi filter negara; seluruh KPI, grafik, tabel, dan insight "
            "ikut berubah.\n"
            "- **Tren bulanan** mengelompokkan pendapatan per bulan berdasarkan tanggal "
            "rental."
        )

    with m2.container(border=True):
        st.subheader("Dashboard Classicmodels")
        st.markdown(
            "- **Profit** = jumlah dari kuantitas × (harga jual − harga beli) pada setiap "
            "item pesanan.\n"
            "- **Margin profit** = total profit ÷ total penjualan × 100%.\n"
            "- Pesanan berstatus **Cancelled tidak dihitung** pada profit.\n"
            "- **Lama kirim** = tanggal kirim − tanggal pesan. **Tepat waktu** berarti "
            "tanggal kirim tidak melewati tanggal tenggat (required date).\n"
            "- Analisis pengiriman hanya memakai pesanan yang sudah terkirim.\n"
            "- **Sales rep** dihubungkan lewat pelanggan; pelanggan tanpa sales rep tidak ikut "
            "pada analisis per sales rep. Kantor mengikuti kantor tempat sales rep bertugas.\n"
            "- Grafik komposisi status tidak dipengaruhi filter status, supaya proporsi "
            "seluruh status tetap terlihat."
        )

    with st.container(border=True):
        st.subheader("Catatan Umum")
        st.markdown(
            "- Seluruh angka berasal dari query SQL ke database MySQL asli, lalu diolah "
            "dengan Pandas dan divisualisasikan dengan Plotly.\n"
            "- Satu set filter berlaku untuk semua komponen di halaman yang sama.\n"
            "- Hasil query disimpan sementara (cache) agar dashboard cepat. Jika data di "
            "database diubah, muat ulang aplikasi atau kosongkan cache.\n"
            "- Insight dibuat otomatis dari data terfilter, sehingga isinya berubah ketika "
            "filter berubah."
        )

    with st.container(border=True):
        st.subheader("Keterbatasan Data")
        st.markdown(
            "- Sakila dan Classicmodels adalah **dataset contoh**, bukan data operasional "
            "terkini. Hasilnya cocok untuk latihan analisis, bukan untuk keputusan bisnis nyata.\n"
            "- Periode Sakila hanya 24 Mei 2005 - 14 Feb 2006 dan tidak merata antarbulan: "
            "bulan pertama dan terakhir tidak penuh, sehingga tren bulanan yang menurun di "
            "ujung periode lebih mencerminkan cakupan data, bukan penurunan bisnis.\n"
            "- Classicmodels hanya memuat 326 pesanan, sehingga persentase (misalnya "
            "ketepatan waktu) sensitif terhadap perubahan kecil, apalagi setelah difilter."
        )

# =====================================================================
# TAB: KPI DAN VISUALISASI
# =====================================================================
with tab_kpi:
    with st.container(border=True):
        st.subheader("KPI Dashboard Sakila")
        tabel([
            ("Total Pendapatan", "Jumlah pembayaran dari seluruh transaksi yang lolos filter (USD).",
             "Semakin besar, semakin banyak uang yang masuk dari rental."),
            ("Total Transaksi Rental", "Jumlah transaksi rental yang lolos filter.",
             "Mengukur volume aktivitas, terlepas dari nilai uangnya."),
            ("Pelanggan Aktif", "Jumlah pelanggan unik yang menyewa pada filter tersebut.",
             "Dibandingkan dengan total transaksi, menunjukkan seberapa sering pelanggan "
             "menyewa."),
        ], ["KPI", "Definisi", "Cara membaca"])

    with st.container(border=True):
        st.subheader("Visualisasi Dashboard Sakila")
        tabel([
            ("Peta Top 10 Negara", "Peta choropleth",
             "Negara mana yang paling banyak bertransaksi?",
             "Warna lebih gelap = transaksi lebih banyak. Arahkan kursor untuk melihat "
             "pendapatan dan pelanggan; klik untuk memfilter dashboard."),
            ("Tren Pendapatan Bulanan", "Grafik garis dengan penanda",
             "Bagaimana pendapatan berubah dari bulan ke bulan?",
             "Naik/turunnya garis menunjukkan perubahan pendapatan. Perhatikan bulan "
             "yang datanya tidak penuh."),
            ("Kategori Film Terlaris", "Bar horizontal",
             "Genre apa yang paling sering disewa?",
             "Batang lebih panjang = transaksi lebih banyak."),
            ("Tabel Pelanggan dan Negara", "Tabel",
             "Siapa pelanggan teraktif dan negara mana yang unggul?",
             "Diurutkan dari yang terbesar; dipakai untuk detail angka."),
        ], ["Visualisasi", "Jenis", "Pertanyaan yang dijawab", "Cara membaca"])

    with st.container(border=True):
        st.subheader("KPI Dashboard Classicmodels")
        tabel([
            ("Total Profit", "Σ kuantitas × (harga jual − harga beli), tanpa pesanan Cancelled (USD).",
             "Keuntungan kotor dari penjualan."),
            ("Margin Profit", "Total profit ÷ total penjualan × 100%.",
             "Seberapa besar bagian penjualan yang menjadi keuntungan."),
            ("Rata-rata Lama Pengiriman", "Rata-rata (tanggal kirim − tanggal pesan) pada pesanan terkirim.",
             "Semakin kecil, semakin cepat pengiriman."),
            ("Pengiriman Tepat Waktu", "Persentase pesanan terkirim yang tidak melewati tanggal tenggat.",
             "Semakin tinggi, semakin andal layanan pengiriman."),
        ], ["KPI", "Definisi", "Cara membaca"])

    with st.container(border=True):
        st.subheader("Visualisasi Dashboard Classicmodels")
        tabel([
            ("Profit per Sales Rep", "Bar horizontal",
             "Sales rep mana yang paling banyak menyumbang profit?",
             "Batang lebih panjang = kontribusi profit lebih besar."),
            ("Komposisi Status Pesanan", "Donut",
             "Bagaimana sebaran status pesanan?",
             "Irisan lebih besar = porsi pesanan lebih banyak. Tidak dipengaruhi filter status."),
            ("Produk Bintang atau Beban", "Scatter (bubble)",
             "Produk mana yang laku sekaligus menguntungkan?",
             "X = jumlah terjual, Y = margin, ukuran = total penjualan. Garis putus-putus "
             "adalah median: kanan atas = bintang, kiri bawah = beban."),
            ("Sebaran Lama Pengiriman", "Box plot per product line",
             "Product line mana yang pengirimannya lambat atau tidak stabil?",
             "Kotak = 50% data tengah, garis dalam kotak = median, titik di luar = "
             "pengiriman tidak biasa."),
            ("Tabel Hasil Analisis", "Tiga tabel dalam tab",
             "Apa detail angka di balik grafik?",
             "10 produk profit terbesar, kinerja sales rep, dan 10 pengiriman terlama."),
        ], ["Visualisasi", "Jenis", "Pertanyaan yang dijawab", "Cara membaca"])

st.caption("Definisi di halaman ini mengikuti query pada folder queries/ dan "
           "utils/sakila_processor.py.")
