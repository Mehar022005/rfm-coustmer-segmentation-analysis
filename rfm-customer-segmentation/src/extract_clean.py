"""Module 1 + 2: Extract the Excel dataset with Pandas and clean it."""
import pandas as pd

from config import CLEAN_FILE, RAW_FILE


def extract() -> pd.DataFrame:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"{RAW_FILE} not found. Download the dataset (see data/README.md) "
            "or run: python src/generate_sample_data.py"
        )
    print(f"[1/2] Reading {RAW_FILE.name} ...")
    return pd.read_excel(RAW_FILE, dtype={"InvoiceNo": str, "StockCode": str})


def clean(df: pd.DataFrame) -> pd.DataFrame:
    log = {"raw rows": len(df)}

    df = df.drop_duplicates()
    log["after removing duplicates"] = len(df)

    df = df.dropna(subset=["CustomerID"])
    log["after removing missing CustomerID"] = len(df)

    df = df[~df["InvoiceNo"].astype(str).str.upper().str.startswith("C")]
    log["after removing cancellations (InvoiceNo starts with C)"] = len(df)

    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    log["after removing Quantity<=0 or UnitPrice<=0"] = len(df)

    df = df.copy()
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["Description"] = df["Description"].fillna("UNKNOWN").astype(str).str.strip().str.upper()
    df["Country"] = df["Country"].astype(str).str.strip()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["TotalPrice"] = (df["Quantity"] * df["UnitPrice"]).round(2)

    print("[2/2] Cleaning summary")
    for step, n in log.items():
        print(f"      {step:<58}{n:>10,}")
    print(f"      {'final rows':<58}{len(df):>10,}")
    print(f"      {'unique customers':<58}{df['CustomerID'].nunique():>10,}")
    return df.reset_index(drop=True)


def main() -> pd.DataFrame:
    df = clean(extract())
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False)
    print(f"Saved cleaned data -> {CLEAN_FILE}")
    return df


if __name__ == "__main__":
    main()
