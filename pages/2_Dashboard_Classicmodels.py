import pandas as pd
import plotly.express as px
import streamlit as st

from queries.classicmodels_queries import (
    Q_BOX_PENGIRIMAN, Q_JUMLAH_PENGIRIMAN, Q_KPI_PENGIRIMAN, Q_KPI_PROFIT,
    Q_OPT_OFFICE, Q_OPT_PRODUCTLINE, Q_OPT_STATUS, Q_OPT_TAHUN,
    Q_PENGIRIMAN_TERLAMA, Q_PRODUK, Q_PROFIT_SALESREP, Q_SALESREP_TABEL,
    Q_STATUS, Q_TOP_PRODUK,
)
from utils.db_connection import run_query
from utils.style import PALET, SKALA, hero, pasang_css, rapikan, tampil_tabel

DB = "classicmodels"
SEMUA = "Semua"

st.set_page_config(page_title="Dashboard Classicmodels", layout="wide")
pasang_css()


@st.cache_data
def ambil(sql, params=None):
    return run_query(sql, DB, params)


def numerik(df, kolom):
    for k in kolom:
        df[k] = pd.to_numeric(df[k])
    return df


def angka(nilai, format_str):
    if nilai is None or pd.isna(nilai):
        return "-"
    return format_str.format(nilai)


# BANNER
hero("Dashboard Classicmodels",
     "Pantau profit, kinerja sales rep, dan ketepatan pengiriman penjualan model mobil.",
     chips=["6 Jan 2003 - 31 Mei 2005", "326 pesanan", "Cancelled tidak dihitung pada profit"])

# FILTER
tahun_opsi = [SEMUA] + ambil(Q_OPT_TAHUN)["tahun"].tolist()
lini_opsi = [SEMUA] + ambil(Q_OPT_PRODUCTLINE)["productLine"].tolist()
kantor_df = ambil(Q_OPT_OFFICE)
kantor_map = dict(zip(kantor_df["city"], kantor_df["officeCode"]))
kantor_opsi = [SEMUA] + list(kantor_map.keys())
status_opsi = [SEMUA] + ambil(Q_OPT_STATUS)["status"].tolist()


def reset_filter():
    for kunci in ("f_tahun", "f_lini", "f_kantor", "f_status"):
        st.session_state[kunci] = SEMUA


with st.container(border=True):
    c1, c2, c3, c4, c5 = st.columns([2, 2, 2, 2, 1])
    tahun = c1.selectbox("Tahun pesanan", tahun_opsi, key="f_tahun")
    lini = c2.selectbox("Product line", lini_opsi, key="f_lini")
    kantor = c3.selectbox("Kantor (kota)", kantor_opsi, key="f_kantor")
    status = c4.selectbox("Status pesanan", status_opsi, key="f_status")
    c5.write("")
    c5.button("Reset Filter", on_click=reset_filter)

params = {
    "year": None if tahun == SEMUA else int(tahun),
    "product_line": None if lini == SEMUA else lini,
    "office": None if kantor == SEMUA else kantor_map[kantor],
    "status": None if status == SEMUA else status,
}

# AMBIL DATA 
profit_df = ambil(Q_KPI_PROFIT, params)
kirim_df = ambil(Q_KPI_PENGIRIMAN, params)
salesrep_df = numerik(ambil(Q_PROFIT_SALESREP, params), ["profit"])
salesrep_tabel = numerik(ambil(Q_SALESREP_TABEL, params),
                         ["jumlah_pelanggan", "total_penjualan", "profit"])
produk_df = numerik(ambil(Q_PRODUK, params),
                    ["jumlah_terjual", "margin_persen", "total_penjualan", "profit"])
top_produk = numerik(ambil(Q_TOP_PRODUK, params),
                     ["jumlah_terjual", "margin_persen", "total_penjualan", "profit"])
status_df = numerik(ambil(Q_STATUS, params), ["jumlah_pesanan"])
box_df = numerik(ambil(Q_BOX_PENGIRIMAN, params), ["hari_kirim"])
jumlah_kirim = ambil(Q_JUMLAH_PENGIRIMAN, params)
terlama_df = ambil(Q_PENGIRIMAN_TERLAMA, params)

# KPI 
k1, k2, k3, k4 = st.columns(4)
with k1.container(border=True):
    st.metric("Total Profit", angka(profit_df["total_profit"][0], "$ {:,.2f}"))
with k2.container(border=True):
    st.metric("Margin Profit", angka(profit_df["margin_persen"][0], "{:.2f}%"))
with k3.container(border=True):
    st.metric("Rata-rata Lama Pengiriman", angka(kirim_df["rata_hari_kirim"][0], "{:.1f} hari"))
with k4.container(border=True):
    st.metric("Pengiriman Tepat Waktu", angka(kirim_df["tepat_waktu_persen"][0], "{:.2f}%"))

# GRAFIK BARIS 1 
g1, g2 = st.columns([3, 2])

with g1.container(border=True):
    st.subheader("Profit per Sales Rep")
    st.caption("Batang lebih panjang = kontribusi profit lebih besar (USD).")
    if salesrep_df.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        d = salesrep_df.sort_values("profit")
        fig = px.bar(d, x="profit", y="sales_rep", orientation="h", color="profit",
                     color_continuous_scale=SKALA,
                     labels={"profit": "Profit (USD)", "sales_rep": "Sales rep"})
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(rapikan(fig, 430))

with g2.container(border=True):
    st.subheader("Komposisi Status Pesanan")
    st.caption("Proporsi pesanan menurut status (tidak dipengaruhi filter status).")
    if status_df.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        fig = px.pie(status_df, names="status", values="jumlah_pesanan", hole=0.55,
                     color_discrete_sequence=PALET)
        fig.update_layout(legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(rapikan(fig, 430))

# GRAFIK BARIS 2 
g3, g4 = st.columns(2)

with g3.container(border=True):
    st.subheader("Produk Bintang atau Beban")
    st.caption("Satu titik = satu produk. X: jumlah terjual, Y: margin (%), ukuran: total "
               "penjualan. Garis putus-putus = median; kanan atas bintang, kiri bawah beban.")
    if produk_df.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        fig = px.scatter(produk_df, x="jumlah_terjual", y="margin_persen",
                         size="total_penjualan", color="productLine",
                         hover_name="productName", color_discrete_sequence=PALET,
                         labels={"jumlah_terjual": "Jumlah terjual (unit)",
                                 "margin_persen": "Margin (%)",
                                 "total_penjualan": "Total penjualan (USD)",
                                 "productLine": "Product line"})
        fig.add_vline(x=produk_df["jumlah_terjual"].median(), line_dash="dash", line_color="#A78BFA")
        fig.add_hline(y=produk_df["margin_persen"].median(), line_dash="dash", line_color="#A78BFA")
        st.plotly_chart(rapikan(fig, 450))

with g4.container(border=True):
    st.subheader("Sebaran Lama Pengiriman per Product Line")
    st.caption("Kotak = 50% data di tengah, garis di kotak = median, titik di luar = pengiriman tidak biasa.")
    if box_df.empty:
        st.info("Tidak ada pesanan terkirim untuk kombinasi filter ini.")
    else:
        fig = px.box(box_df, x="productLine", y="hari_kirim", color="productLine",
                     color_discrete_sequence=PALET,
                     labels={"productLine": "Product line", "hari_kirim": "Lama pengiriman (hari)"})
        fig.update_layout(showlegend=False)
        st.plotly_chart(rapikan(fig, 450))

# TABEL 
with st.container(border=True):
    st.subheader("Tabel Hasil Analisis")
    tab1, tab2, tab3 = st.tabs(["10 Produk Profit Terbesar",
                                "Kinerja Sales Rep",
                                "10 Pengiriman Terlama"])
    with tab1:
        if top_produk.empty:
            st.info("Tidak ada data untuk kombinasi filter ini.")
        else:
            tampil_tabel(top_produk.rename(columns={
                "productName": "Produk", "productLine": "Product Line",
                "jumlah_terjual": "Qty", "margin_persen": "Margin (%)",
                "total_penjualan": "Total Penjualan ($)", "profit": "Profit ($)"}),
                {"Margin (%)": "{:.2f}".format, "Total Penjualan ($)": "{:,.2f}".format,
                 "Profit ($)": "{:,.2f}".format})
    with tab2:
        if salesrep_tabel.empty:
            st.info("Tidak ada data untuk kombinasi filter ini.")
        else:
            tampil_tabel(salesrep_tabel.rename(columns={
                "sales_rep": "Sales Rep", "kantor": "Kantor",
                "jumlah_pelanggan": "Jumlah Pelanggan",
                "total_penjualan": "Total Penjualan ($)", "profit": "Profit ($)"}),
                {"Total Penjualan ($)": "{:,.2f}".format, "Profit ($)": "{:,.2f}".format})
    with tab3:
        if terlama_df.empty:
            st.info("Tidak ada pesanan terkirim untuk kombinasi filter ini.")
        else:
            tampil_tabel(terlama_df.rename(columns={
                "nomor_pesanan": "No. Pesanan", "pelanggan": "Pelanggan",
                "tanggal_pesan": "Tanggal Pesan", "tanggal_kirim": "Tanggal Kirim",
                "lama_kirim_hari": "Lama Kirim (hari)",
                "selisih_dari_tenggat": "Selisih dari Tenggat (hari)"}))

# INSIGHT 
st.subheader("Insight Utama")
i1, i2, i3 = st.columns(3)

with i1.container(border=True):
    st.markdown("**Produk dan product line**")
    if produk_df.empty:
        st.write("Tidak ada data untuk dianalisis.")
    else:
        lini_df = produk_df.groupby("productLine").agg(
            profit=("profit", "sum"), qty=("jumlah_terjual", "sum")).reset_index()
        lini_untung = lini_df.loc[lini_df["profit"].idxmax()]
        lini_laku = lini_df.loc[lini_df["qty"].idxmax()]
        produk_top = produk_df.loc[produk_df["profit"].idxmax()]
        teks = (f"**{lini_untung['productLine']}** adalah product line paling menguntungkan "
                f"(profit $ {lini_untung['profit']:,.0f}). ")
        if lini_untung["productLine"] == lini_laku["productLine"]:
            teks += f"Lini ini juga yang paling laku ({lini_laku['qty']:,.0f} unit). "
        else:
            teks += (f"Namun yang paling laku adalah **{lini_laku['productLine']}** "
                     f"({lini_laku['qty']:,.0f} unit), jadi yang paling laku belum tentu "
                     f"paling menguntungkan. ")
        teks += f"Produk paling menguntungkan: **{produk_top['productName']}** (${produk_top['profit']:,.0f})."
        st.write(teks)

with i2.container(border=True):
    st.markdown("**Sales rep dan kantor**")
    if salesrep_tabel.empty:
        st.write("Tidak ada data untuk dianalisis.")
    else:
        rep_top = salesrep_tabel.iloc[0]
        kantor_profit = salesrep_tabel.groupby("kantor")["profit"].sum().sort_values(ascending=False)
        porsi = 100 * kantor_profit.iloc[0] / kantor_profit.sum()
        st.write(f"Sales rep dengan profit tertinggi adalah **{rep_top['sales_rep']}** "
                 f"(${rep_top['profit']:,.0f}, kantor {rep_top['kantor']}). "
                 f"Kantor dengan profit tertinggi adalah **{kantor_profit.index[0]}** "
                 f"(${kantor_profit.iloc[0]:,.0f}, {porsi:.1f}% dari profit seluruh sales rep).")

with i3.container(border=True):
    st.markdown("**Ketepatan pengiriman**")
    total = int(jumlah_kirim["total_terkirim"][0])
    telat = int(jumlah_kirim["terlambat"][0])
    if total == 0:
        st.write("Tidak ada pesanan terkirim untuk dianalisis.")
    else:
        teks = (f"Dari {total} pesanan terkirim, **{telat}** terlambat dikirim "
                f"({100 * (total - telat) / total:.2f}% tepat waktu). ")
        if not box_df.empty:
            rata_lini = box_df.groupby("productLine")["hari_kirim"].mean().sort_values(ascending=False)
            teks += (f"Rata-rata pengiriman paling lama ada pada **{rata_lini.index[0]}** "
                     f"({rata_lini.iloc[0]:.1f} hari).")
        st.write(teks)

st.caption("Sumber data: database classicmodels (hasil query SQL). "
           "Pelanggan tanpa sales rep tidak ikut pada analisis per sales rep.")