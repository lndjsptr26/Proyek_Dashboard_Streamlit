import streamlit as st

from utils.style import hero, pasang_css

st.set_page_config(page_title="Database Analytics Dashboard", layout="wide")
pasang_css()

hero("Database Analytics Dashboard",
     "Analisis dan visualisasi data dari dua database relasional dengan SQL, Python, dan Streamlit.",
     chips=["Proyek Akhir Basis Data", "2 database", "Data langsung dari query SQL"])

with st.container(border=True):
    st.markdown("**Identitas Pengembang**")
    st.write("Nama: Linduaji Saputra, Alodia Velda Rianti, Qurrotul Uyuni, Restu Nawang Wulan")
    st.write("NIM: 25031030026, 25031030042, 25031030079, 25031030082")

col1, col2 = st.columns(2)

with col1.container(border=True):
    st.subheader("Database 1: Sakila")
    st.write("Database penyewaan film (DVD): pelanggan, film, kategori, rental, dan pembayaran.")
    st.write("Jumlah tabel: 16")
    st.write("Tujuan analisis: memahami pendapatan, aktivitas rental, sebaran negara, "
             "dan kategori film terlaris.")
    st.caption("Periode data: 24 Mei 2005 - 14 Feb 2006 | 16.044 transaksi | 599 pelanggan")
    st.page_link("pages/1_Dashboard_Sakila.py", label="Buka Dashboard 1")

with col2.container(border=True):
    st.subheader("Database 2: Classicmodels")
    st.write("Database penjualan model mobil: produk, pelanggan, pesanan, sales rep, dan kantor.")
    st.write("Jumlah tabel: 8")
    st.write("Tujuan analisis: memahami profit produk, kinerja sales rep, dan ketepatan pengiriman.")
    st.caption("Periode data: 6 Jan 2003 - 31 Mei 2005 | 326 pesanan")
    st.page_link("pages/2_Dashboard_Classicmodels.py", label="Buka Dashboard 2")

with st.container(border=True):
    st.subheader("Tujuan Proyek")
    st.write("Mengembangkan dashboard analitik interaktif berbasis SQL, Python, dan Streamlit "
             "agar data transaksi dari database relasional lebih mudah dipahami, termasuk oleh "
             "pembaca nonteknis. Seluruh angka bersumber langsung dari query SQL pada database asli.")

st.caption("Sumber data: database Sakila dan Classicmodels (dataset contoh MySQL).")
