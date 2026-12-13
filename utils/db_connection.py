import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()


def get_engine(db_name):
    """Membuat koneksi ke database berdasarkan data di file .env."""
    url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD") or None,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=db_name,
    )
    return create_engine(url)


def run_query(sql, db_name, params=None):
    """Menjalankan query SQL dan mengembalikan hasilnya sebagai DataFrame."""
    engine = get_engine(db_name)
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)