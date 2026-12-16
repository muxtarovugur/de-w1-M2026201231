# src/step5_comparison.py
import time
import tracemalloc
import duckdb
import pandas as pd
from step3_generator import aggregate_with_generator

CSV_PATH = "data/sales_2026201231.csv"


def run_generator():
    tracemalloc.start()
    t0 = time.perf_counter()
    res, _ = aggregate_with_generator(CSV_PATH)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    clean_res = {k: round(v, 2) for k, v in res.items()}
    return clean_res, elapsed, peak / (1024 * 1024)


def run_pandas_chunks(chunksize=100_000):
    tracemalloc.start()
    t0 = time.perf_counter()
    agg_series = None

    for chunk in pd.read_csv(CSV_PATH, chunksize=chunksize):
        chunk["amount"] = chunk["amount"].astype(str).str.replace(",", ".").astype(float)
        grouped = chunk.groupby(["category", "store"])["amount"].sum()
        agg_series = grouped if agg_series is None else agg_series.add(grouped, fill_value=0.0)

    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    clean_res = {k: round(float(v), 2) for k, v in agg_series.items()}
    return clean_res, elapsed, peak / (1024 * 1024)


def run_duckdb():
    tracemalloc.start()
    t0 = time.perf_counter()
    query = f"""
        SELECT 
            category, 
            store, 
            ROUND(SUM(CAST(REPLACE(CAST(amount AS VARCHAR), ',', '.') AS DOUBLE)), 2) AS total_amount
        FROM read_csv('{CSV_PATH}', all_varchar=True)
        GROUP BY category, store
    """
    rows = duckdb.sql(query).fetchall()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    clean_res = {(r[0], r[1]): float(r[2]) for r in rows}
    return clean_res, elapsed, peak / (1024 * 1024)


if __name__ == "__main__":
    res_gen, t_gen, m_gen = run_generator()
    res_pd, t_pd, m_pd = run_pandas_chunks()
    res_ddb, t_ddb, m_ddb = run_duckdb()

    is_equal = all(
        abs(res_gen[k] - res_pd[k]) <= 0.02 and abs(res_gen[k] - res_ddb[k]) <= 0.02
        for k in res_gen
    )

    print(f"Üç üsulun nəticələri eynidirmi? -> {'BƏLİ' if is_equal else 'XEYR'}\n")
    print(f"{'Üsul':<22} | {'Müddət (san)':>14} | {'Python Peak RAM (MB)':>22}")
    print("-" * 64)
    print(f"{'Python Generator':<22} | {t_gen:>14.4f} | {m_gen:>22.4f}")
    print(f"{'Pandas (chunk=100k)':<22} | {t_pd:>14.4f} | {m_pd:>22.4f}")
    print(f"{'DuckDB SQL':<22} | {t_ddb:>14.4f} | {m_ddb:>22.4f}")
