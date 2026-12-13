import pandas as pd
import streamlit as st
from utils.db_connection import run_query
from queries.sakila_queries import QUERY_MASTER_SAKILA

COUNTRY_NAME_MAP = {
    "Russian Federation": "Russia",
    "Runion": "Reunion",
    "Virgin Islands, U.S.": "United States Virgin Islands",
    "Holy See (Vatican City State)": "Vatican City",
    "Congo, The Democratic Republic of the": "Democratic Republic of the Congo",
}

@st.cache_data(ttl=600)
def load_and_clean_sakila() -> pd.DataFrame:
    df = run_query(QUERY_MASTER_SAKILA, "sakila")

    df["rental_date"] = pd.to_datetime(df["rental_date"])
    df["rental_date_only"] = df["rental_date"].dt.date
    df["bulan"] = df["rental_date"].dt.to_period("M").astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    df["country_clean"] = df["country"].replace(COUNTRY_NAME_MAP)
    df = df.drop_duplicates()

    return df

def get_top10_countries(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("country_clean", as_index=False)
        .agg(
            total_transaksi=("rental_id", "nunique"),
            total_pendapatan=("amount", "sum"),
            jumlah_pelanggan=("customer_id", "nunique"),
        )
        .sort_values("total_transaksi", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )

def filter_data(
    df: pd.DataFrame,
    selected_countries: list,
    selected_categories: list,
    date_range: tuple,
) -> pd.DataFrame:
    filtered = df.copy()
    if selected_countries:
        filtered = filtered[filtered["country_clean"].isin(selected_countries)]
    if selected_categories:
        filtered = filtered[filtered["category"].isin(selected_categories)]
    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        filtered = filtered[
            (filtered["rental_date_only"] >= start_date)
            & (filtered["rental_date_only"] <= end_date)
        ]
    return filtered

def compute_kpis(df: pd.DataFrame) -> dict:
    return {
        "total_pendapatan": float(df["amount"].sum()),
        "total_transaksi": int(df["rental_id"].nunique()),
        "total_pelanggan_aktif": int(df["customer_id"].nunique()),
    }

def get_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("bulan", as_index=False)
        .agg(
            total_pendapatan=("amount", "sum"),
            total_transaksi=("rental_id", "nunique"),
        )
        .sort_values("bulan")
    )

def get_category_performance(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("category", as_index=False)
        .agg(
            total_transaksi=("rental_id", "nunique"),
            total_pendapatan=("amount", "sum"),
        )
        .sort_values("total_transaksi", ascending=True)
    )

def get_active_customers_table(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["customer_id", "customer_name", "email", "country_clean"], as_index=False)
        .agg(
            jumlah_rental=("rental_id", "nunique"),
            total_pembayaran=("amount", "sum"),
        )
        .sort_values(["jumlah_rental", "total_pembayaran"], ascending=False)
        .rename(
            columns={
                "customer_id": "ID",
                "customer_name": "Nama Pelanggan",
                "email": "Email",
                "country_clean": "Negara",
                "jumlah_rental": "Total Rental",
                "total_pembayaran": "Total Bayar ($)",
            }
        )
    )

def get_country_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("country_clean", as_index=False)
        .agg(
            jumlah_pelanggan=("customer_id", "nunique"),
            total_transaksi=("rental_id", "nunique"),
            total_pendapatan=("amount", "sum"),
        )
        .sort_values("total_transaksi", ascending=False)
        .rename(
            columns={
                "country_clean": "Negara",
                "jumlah_pelanggan": "Pelanggan Aktif",
                "total_transaksi": "Total Transaksi",
                "total_pendapatan": "Total Pendapatan ($)",
            }
        )
    )