import plotly.express as px
import streamlit as st

from utils.sakila_processor import (
    compute_kpis,
    filter_data,
    get_active_customers_table,
    get_category_performance,
    get_country_summary_table,
    get_monthly_trend,
    get_top10_countries,
    load_and_clean_sakila,
)
from utils.style import PALET, SKALA, hero, pasang_css, rapikan, tampil_tabel

st.set_page_config(page_title="Dashboard Sakila", page_icon="🎬", layout="wide")


pasang_css()


# DATA
@st.cache_data
def muat():
    return load_and_clean_sakila()


df_raw = muat()
top10_list = get_top10_countries(df_raw)["country_clean"].tolist()
semua_kategori = sorted(df_raw["category"].unique().tolist())
min_date = df_raw["rental_date_only"].min()
max_date = df_raw["rental_date_only"].max()

# STATE AWAL 
st.session_state.setdefault("f_negara", [])
st.session_state.setdefault("f_kategori", [])
st.session_state.setdefault("f_tanggal", (min_date, max_date))
st.session_state.setdefault("peta_ver", 0)


def reset_filter():
    st.session_state["f_negara"] = []
    st.session_state["f_kategori"] = []
    st.session_state["f_tanggal"] = (min_date, max_date)
    st.session_state["peta_ver"] += 1  # kosongkan seleksi pada peta


def dari_peta():
    """Callback: klik pada peta mengisi filter negara."""
    state = st.session_state.get(f"peta_{st.session_state['peta_ver']}")
    titik = []
    if state:
        titik = state.get("selection", {}).get("points", []) if isinstance(state, dict) \
            else state.selection.get("points", [])
    negara = [p["location"] for p in titik if "location" in p]
    st.session_state["f_negara"] = [n for n in negara if n in top10_list]


# BANNER 
hero(
    "Dashboard Sakila",
    "Pantau pendapatan, transaksi, dan perilaku pelanggan rental DVD.",
    chips=[
        f"{min_date:%d %b %Y} - {max_date:%d %b %Y}",
        f"{len(df_raw):,} transaksi",
        "Klik negara pada peta untuk memfilter",
    ],
)

# FILTER 
with st.container(border=True):
    c1, c2, c3, c4 = st.columns([3, 3, 3, 1])
    c1.multiselect("Negara (Top 10)", top10_list, key="f_negara")
    c2.multiselect("Kategori film", semua_kategori, key="f_kategori")
    c3.date_input("Rentang tanggal rental", key="f_tanggal",
                  min_value=min_date, max_value=max_date)
    c4.write("")
    c4.button("Reset Filter", on_click=reset_filter)

negara = st.session_state["f_negara"]
kategori = st.session_state["f_kategori"]
tgl = st.session_state["f_tanggal"]
# date_input bisa mengembalikan 1 tanggal saat pengguna baru memilih tanggal awal
rentang = tuple(tgl) if isinstance(tgl, (tuple, list)) and len(tgl) == 2 else (min_date, max_date)

df = filter_data(df_raw, selected_countries=negara,
                 selected_categories=kategori, date_range=rentang)

if df.empty:
    st.warning("Tidak ada data transaksi untuk kombinasi filter ini. Silakan reset filter.")
    st.stop()

# KPI 
kpis = compute_kpis(df)
k1, k2, k3 = st.columns(3)
with k1.container(border=True):
    st.metric("Total Pendapatan", f"$ {kpis['total_pendapatan']:,.2f}")
with k2.container(border=True):
    st.metric("Total Transaksi Rental", f"{kpis['total_transaksi']:,}")
with k3.container(border=True):
    st.metric("Pelanggan Aktif", f"{kpis['total_pelanggan_aktif']:,}")

# PETA 
with st.container(border=True):
    st.subheader("Peta Top 10 Negara Transaksi Terbanyak")
    st.caption("Warna lebih gelap = transaksi lebih banyak. Klik negara (Shift + klik untuk "
               "beberapa) untuk memfilter seluruh dashboard; klik area kosong untuk melepas. "
               "Peta tidak dipengaruhi filter negara.")
    df_map = get_top10_countries(filter_data(df_raw, [], kategori, rentang))
    if df_map.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        df_map = df_map.copy()
        df_map["status"] = df_map["country_clean"].apply(
            lambda c: "Terpilih" if c in negara else "Top 10")
        fig = px.choropleth(
            df_map, locations="country_clean", locationmode="country names",
            color="total_transaksi", hover_name="country_clean",
            hover_data={"country_clean": False, "total_transaksi": ":,",
                        "total_pendapatan": ":$,.2f", "jumlah_pelanggan": ":,",
                        "status": True},
            color_continuous_scale=SKALA,
            labels={"total_transaksi": "Total Transaksi",
                    "total_pendapatan": "Total Pendapatan",
                    "jumlah_pelanggan": "Pelanggan Aktif"},
        )
        fig.update_traces(
            marker_line_width=[2.5 if c in negara else 0.7 for c in df_map["country_clean"]],
            marker_line_color=["#3B0764" if c in negara else "#FFFFFF"
                               for c in df_map["country_clean"]],
        )
        fig.update_geos(showframe=False, showcoastlines=True,
                        projection_type="natural earth")
        st.plotly_chart(rapikan(fig, 380), on_select=dari_peta,
                        selection_mode="points",
                        key=f"peta_{st.session_state['peta_ver']}")

# GRAFIK 
g1, g2 = st.columns(2)

df_trend = get_monthly_trend(df)
with g1.container(border=True):
    st.subheader("Tren Pendapatan Bulanan")
    st.caption("Total pembayaran per bulan (USD).")
    if df_trend.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        fig = px.line(df_trend, x="bulan", y="total_pendapatan", markers=True,
                      labels={"bulan": "Bulan", "total_pendapatan": "Pendapatan (USD)"},
                      color_discrete_sequence=[PALET[0]])
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        st.plotly_chart(rapikan(fig, 350))

df_cat = get_category_performance(df)
with g2.container(border=True):
    st.subheader("Kategori Film Terlaris")
    st.caption("Batang lebih panjang = transaksi rental lebih banyak.")
    if df_cat.empty:
        st.info("Tidak ada data untuk kombinasi filter ini.")
    else:
        d = df_cat.sort_values("total_transaksi")
        fig = px.bar(d, x="total_transaksi", y="category", orientation="h",
                     color="total_transaksi", color_continuous_scale=SKALA,
                     labels={"total_transaksi": "Total Transaksi", "category": "Kategori"})
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(rapikan(fig, 350))

# TABEL 
df_cust = get_active_customers_table(df)
df_neg = get_country_summary_table(df)

with st.container(border=True):
    st.subheader("Tabel Hasil Analisis")
    tab1, tab2 = st.tabs(["50 Pelanggan Teraktif", "Transaksi per Negara"])
    with tab1:
        if df_cust.empty:
            st.info("Tidak ada data untuk kombinasi filter ini.")
        else:
            tampil_tabel(df_cust.head(50))
    with tab2:
        if df_neg.empty:
            st.info("Tidak ada data untuk kombinasi filter ini.")
        else:
            tampil_tabel(df_neg)

# INSIGHT
st.subheader("Insight Utama")
i1, i2, i3 = st.columns(3)

with i1.container(border=True):
    st.markdown("**Pelanggan teraktif**")
    if df_cust.empty:
        st.write("Tidak ada data untuk dianalisis.")
    else:
        c = df_cust.iloc[0]
        st.write(f"**{c['Nama Pelanggan']}** ({c['Negara']}) mencatat "
                 f"**{c['Total Rental']} transaksi** dengan total pembayaran "
                 f"**${c['Total Bayar ($)']:,.2f}**.")

with i2.container(border=True):
    st.markdown("**Negara dan pendapatan**")
    if df_neg.empty:
        st.write("Tidak ada data untuk dianalisis.")
    else:
        n = df_neg.iloc[0]
        porsi = 100 * n["Total Pendapatan ($)"] / df_neg["Total Pendapatan ($)"].sum()
        st.write(f"**{n['Negara']}** memimpin dengan **{n['Total Transaksi']:,} transaksi** "
                 f"dan **${n['Total Pendapatan ($)']:,.2f}** pendapatan "
                 f"({porsi:.1f}% dari total pada filter ini).")

with i3.container(border=True):
    st.markdown("**Genre dan rating**")
    if df_cat.empty:
        st.write("Tidak ada data untuk dianalisis.")
    else:
        genre = df_cat.loc[df_cat["total_transaksi"].idxmax()]
        rating = df["rating"].value_counts()
        st.write(f"Genre terlaris adalah **{genre['category']}** "
                 f"({genre['total_transaksi']:,} rental), sedangkan rating dominan "
                 f"adalah **{rating.idxmax()}** ({100 * rating.max() / len(df):.1f}%).")

st.caption("Sumber data: database Sakila (hasil pemrosesan di utils/sakila_processor.py).")
