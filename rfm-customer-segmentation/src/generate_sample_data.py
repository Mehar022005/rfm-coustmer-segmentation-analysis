"""Generate a SYNTHETIC dataset with the same schema as UCI Online Retail.

For testing the pipeline only. Use the real dataset for reported results.
"""
import numpy as np
import pandas as pd

from config import RAW_FILE

rng = np.random.default_rng(42)
N_CUSTOMERS = 1500
countries = ["United Kingdom"] * 8 + ["Germany", "France", "EIRE", "Spain", "Netherlands"]
products = [(f"P{1000 + i}", f"PRODUCT {i}", round(float(rng.uniform(0.5, 25)), 2)) for i in range(150)]

rows, inv = [], 500000
start = pd.Timestamp("2010-12-01")
for cid in range(12347, 12347 + N_CUSTOMERS):
    country = rng.choice(countries)
    n_orders = int(rng.choice([1, 1, 2, 3, 4, 6, 10, 18], p=[.25, .2, .15, .12, .1, .08, .06, .04]))
    first = int(rng.integers(0, 360))
    for _ in range(n_orders):
        inv += 1
        day = min(first + int(rng.integers(0, 365 - first + 1)), 373)
        date = start + pd.Timedelta(days=day, hours=int(rng.integers(8, 18)), minutes=int(rng.integers(0, 60)))
        for code, desc, price in [products[i] for i in rng.choice(len(products), int(rng.integers(1, 7)), replace=False)]:
            rows.append([str(inv), code, desc, int(rng.integers(1, 25)), date, price, float(cid), country])

df = pd.DataFrame(rows, columns=["InvoiceNo", "StockCode", "Description", "Quantity",
                                 "InvoiceDate", "UnitPrice", "CustomerID", "Country"])

# Inject realistic dirt: guest checkouts, cancellations, bad prices, duplicates
n = len(df)
df.loc[rng.choice(n, int(n * 0.12), replace=False), "CustomerID"] = np.nan
c_idx = rng.choice(n, int(n * 0.02), replace=False)
df.loc[c_idx, "InvoiceNo"] = "C" + df.loc[c_idx, "InvoiceNo"]
df.loc[c_idx, "Quantity"] = -df.loc[c_idx, "Quantity"]
df.loc[rng.choice(n, 40, replace=False), "UnitPrice"] = 0
df = pd.concat([df, df.sample(120, random_state=1)], ignore_index=True)

RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(RAW_FILE, index=False, sheet_name="Online Retail")
print(f"Synthetic dataset saved: {RAW_FILE} ({len(df):,} rows)")
