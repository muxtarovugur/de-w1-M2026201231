# src/step3_generator.py
import csv
import time
import tracemalloc
from collections import defaultdict

CSV_PATH = "data/sales_2026201231.csv"


def read_sales_generator(filepath):
    """Faylı sətir-sətir oxuyan və məbləği təmizləyən generator."""
    dirty_count = 0
    with open(filepath, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_amt = row["amount"]
            try:
                amount = float(raw_amt)
            except ValueError:
                dirty_count += 1
                amount = float(raw_amt.replace(",", "."))
            yield row["category"], row["store"], amount, dirty_count


def aggregate_with_generator(filepath):
    totals = defaultdict(float)
    last_dirty_count = 0
    for category, store, amount, dirty_count in read_sales_generator(filepath):
        totals[(category, store)] += amount
        last_dirty_count = dirty_count
    return totals, last_dirty_count


if __name__ == "__main__":
    tracemalloc.start()
    start_time = time.perf_counter()

    results, bad_rows = aggregate_with_generator(CSV_PATH)

    elapsed = time.perf_counter() - start_time
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"Ədədə birbaşa çevrilməyən (vergüllü) sətirlərin sayı: {bad_rows}")
    print(f"İcra müddəti: {elapsed:.4f} san")
    print(f"Maksimum yaddaş istifadəsi (Peak RAM): {peak_mem / (1024 * 1024):.4f} MB\n")

    print(f"{'Kateqoriya':<15} | {'Mağaza':<18} | {'Ümumi Məbləğ':>15}")
    print("-" * 54)
    for (cat, store), total in sorted(results.items()):
        print(f"{cat:<15} | {store:<18} | {total:>15,.2f}")
