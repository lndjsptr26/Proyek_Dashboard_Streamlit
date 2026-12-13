import streamlit as st

# Palet warna untuk grafik
PALET = ["#8B5CF6", "#EC4899", "#A78BFA", "#F472B6", "#6366F1", "#C084FC", "#FB7185"]
SKALA = ["#DDD6FE", "#A78BFA", "#EC4899"]

TERANG = dict(
    bg1="#FFF5FB", bg2="#F7F0FF", side1="#E9D5FF", side2="#FBCFE8",
    card="#FFFFFF", text="#2D1B4E", head="#3B1F6B", muted="#6B5B95",
    accent="#7C3AED", shadow="rgba(139, 92, 246, 0.12)", input="#FFFFFF",
    border="#E5DAF7", grid="#EDE9FE",
)
GELAP = dict(
    bg1="#15122E", bg2="#1E1946", side1="#241E4F", side2="#33215A",
    card="#262152", text="#EDE9FE", head="#F5F3FF", muted="#B4A9DD",
    accent="#C4B5FD", shadow="rgba(0, 0, 0, 0.35)", input="#1B1740",
    border="#3A3470", grid="#3A3470",
)

CSS = """
.stApp { background: linear-gradient(180deg, %%bg1%% 0%, %%bg2%% 100%); }
header[data-testid="stHeader"] { background: transparent; }
header[data-testid="stHeader"] * { color: %%text%% !important; }

[data-testid="stSidebar"] { background: linear-gradient(180deg, %%side1%% 0%, %%side2%% 100%); }
[data-testid="stSidebar"] * { color: %%text%%; }
[data-testid="stSidebar"] a { border-radius: 12px; }

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: %%card%%;
    border: none !important;
    border-radius: 18px;
    box-shadow: 0 6px 20px %%shadow%%;
}

.stApp h1, .stApp h2, .stApp h3 { color: %%head%% !important; }
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stMarkdownContainer"] strong { color: %%text%%; }
.stApp [data-testid="stWidgetLabel"] * { color: %%text%% !important; }
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] * { color: %%muted%% !important; }
.stApp [data-testid="stMetricLabel"] * { color: %%muted%% !important; }
.stApp [data-testid="stMetricValue"] * { color: %%accent%% !important; font-weight: 800; }

/* Kotak pilihan (selectbox) dan daftar dropdown */
div[data-baseweb="select"] > div {
    background: %%input%%; border-color: %%border%%; color: %%text%%;
}
div[data-baseweb="select"] * { color: %%text%% !important; }
div[data-baseweb="select"] svg { fill: %%text%% !important; }
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li,
div[data-baseweb="popover"] > div { background: %%card%% !important; color: %%text%% !important; }
div[data-baseweb="popover"] li:hover { background: %%border%% !important; }

div[data-testid="stAlert"] { background: rgba(139, 92, 246, 0.16); border-radius: 12px; }
div[data-testid="stAlert"] * { color: %%text%% !important; }

.stButton > button, [data-testid="stPageLink"] a {
    border-radius: 999px; border: none; font-weight: 600;
    background: linear-gradient(90deg, #8B5CF6, #EC4899);
}
.stButton > button *, [data-testid="stPageLink"] a * { color: #FFFFFF !important; }
.stButton > button:hover { opacity: 0.9; }

button[data-baseweb="tab"] * { color: %%muted%% !important; }
button[data-baseweb="tab"][aria-selected="true"] * { color: %%accent%% !important; }

/* Tabel HTML */
.tabel-wrap { overflow: auto; max-height: 430px; border-radius: 12px; border: 1px solid %%border%%; }
table.tbl { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
table.tbl th {
    position: sticky; top: 0; text-align: left; padding: 10px 14px;
    background: linear-gradient(90deg, #8B5CF6, #EC4899); color: #FFFFFF !important;
}
table.tbl td { padding: 9px 14px; border-bottom: 1px solid %%border%%; color: %%text%% !important; }
table.tbl tr:nth-child(even) td { background: rgba(139, 92, 246, 0.08); }

/* Banner */
.hero {
    background: linear-gradient(120deg, #8B5CF6 0%, #EC4899 100%);
    border-radius: 22px; padding: 28px 34px; margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(139, 92, 246, 0.30);
}
.stApp .hero h1, .stApp .hero p, .stApp .hero .chip { color: #FFFFFF !important; }
.hero h1 { margin: 0; font-size: 2rem; }
.hero p { margin: 8px 0 0 0; opacity: 0.92; }
.hero .chip {
    display: inline-block; margin-top: 12px; margin-right: 8px;
    padding: 4px 14px; border-radius: 999px; font-size: 0.85rem;
    background: rgba(255, 255, 255, 0.22);
}
"""


def mode_gelap():
    return st.session_state.get("gelap", False)


def pasang_css():
    """Pasang sakelar mode gelap di sidebar dan CSS sesuai pilihan."""
    with st.sidebar:
        nilai = st.toggle("Mode gelap", value=st.session_state.get("gelap", False),
                          key="gelap_widget")
    st.session_state["gelap"] = nilai
    css = CSS
    for kunci, warna in (GELAP if nilai else TERANG).items():
        css = css.replace(f"%%{kunci}%%", warna)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def hero(judul, subjudul, chips=()):
    chip_html = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(f'<div class="hero"><h1>{judul}</h1><p>{subjudul}</p>{chip_html}</div>',
                unsafe_allow_html=True)


def rapikan(fig, tinggi=420):
    """Samakan gaya grafik Plotly dengan mode terang atau gelap."""
    t = GELAP if mode_gelap() else TERANG
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=t["text"]),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(font=dict(color=t["text"])),
    )
    fig.update_xaxes(gridcolor=t["grid"], zerolinecolor=t["grid"])
    fig.update_yaxes(gridcolor=t["grid"], zerolinecolor=t["grid"])
    return fig


def tampil_tabel(df, format_kolom=None):
    """Tampilkan DataFrame sebagai tabel HTML yang mengikuti mode terang/gelap."""
    html = df.to_html(index=False, classes="tbl", border=0,
                      formatters=format_kolom or {}).replace("\n", "")
    st.markdown(f'<div class="tabel-wrap">{html}</div>', unsafe_allow_html=True)