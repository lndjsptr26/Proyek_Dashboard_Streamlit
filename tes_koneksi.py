from utils.db_connection import run_query
from queries.classicmodels_queries import Q_KPI_PROFIT, Q_KPI_PENGIRIMAN

semua = {"year": None, "product_line": None, "office": None, "status": None}

print(run_query(Q_KPI_PROFIT, "classicmodels", semua))
print(run_query(Q_KPI_PENGIRIMAN, "classicmodels", semua))
