# src/step4_formats.py
import os
import statistics
import time
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CSV_PATH = "data/sales_2026201231.csv"
JSONL_PATH = "data/sales_2026201231.jsonl"
PQ_SNAPPY_PATH = "data/sales_2026201231_snappy.parquet"
PQ_ZSTD_PATH = "data/sales_2026201231_zstd.parquet"


def load_clean_df():
    df = pd.read_csv(CSV_PATH)
    df["amount"] = df["amount"].astype(str).str.replace(",", ".").astype(float)
    return df


def benchmark(func, runs=3):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return statistics.mean(times)


def file_size_mb(path):
    return os.path.getsize(path) / (1024 * 1024)


if __name__ == "__main__":
    df = load_clean_df()
    table = pa.Table.from_pandas(df)

    # 1. Yazma müddətləri (3 ölçmənin ortası)
    w_jsonl = benchmark(lambda: df.to_json(JSONL_PATH, orient="records", lines=True, force_ascii=False))
    w_snappy = benchmark(lambda: pq.write_table(table, PQ_SNAPPY_PATH, compression="snappy"))
    w_zstd = benchmark(lambda: pq.write_table(table, PQ_ZSTD_PATH, compression="zstd"))

    # 2. Tam oxunma müddətləri
    r_full_csv = benchmark(lambda: pd.read_csv(CSV_PATH))
    r_full_jsonl = benchmark(lambda: pd.read_json(JSONL_PATH, lines=True))
    r_full_snappy = benchmark(lambda: pd.read_parquet(PQ_SNAPPY_PATH))
    r_full_zstd = benchmark(lambda: pd.read_parquet(PQ_ZSTD_PATH))

    # 3. Yalnız 'amount' sütununun oxunma müddətləri
    r_col_csv = benchmark(lambda: pd.read_csv(CSV_PATH, usecols=["amount"]))
    r_col_jsonl = benchmark(lambda: pd.read_json(JSONL_PATH, lines=True)["amount"])
    r_col_snappy = benchmark(lambda: pd.read_parquet(PQ_SNAPPY_PATH, columns=["amount"]))
    r_col_zstd = benchmark(lambda: pd.read_parquet(PQ_ZSTD_PATH, columns=["amount"]))

    print(f"{'Format':<18} | {'Ölçü (MB)':>10} | {'Yazma (s)':>10} | {'Tam oxu (s)':>12} | {'Yalnız amount (s)':>18}")
    print("-" * 78)
    print(f"{'CSV (orijinal)':<18} | {file_size_mb(CSV_PATH):>10.2f} | {'-':>10} | {r_full_csv:>12.4f} | {r_col_csv:>18.4f}")
    print(f"{'JSON Lines':<18} | {file_size_mb(JSONL_PATH):>10.2f} | {w_jsonl:>10.4f} | {r_full_jsonl:>12.4f} | {r_col_jsonl:>18.4f}")
    print(f"{'Parquet (snappy)':<18} | {file_size_mb(PQ_SNAPPY_PATH):>10.2f} | {w_snappy:>10.4f} | {r_full_snappy:>12.4f} | {r_col_snappy:>18.4f}")
    print(f"{'Parquet (zstd)':<18} | {file_size_mb(PQ_ZSTD_PATH):>10.2f} | {w_zstd:>10.4f} | {r_full_zstd:>12.4f} | {r_col_zstd:>18.4f}")

    meta = pq.ParquetFile(PQ_ZSTD_PATH).metadata
    print(f"\nParquet (zstd) Row Groups: {meta.num_row_groups}, Sətir sayı: {meta.num_rows}")
