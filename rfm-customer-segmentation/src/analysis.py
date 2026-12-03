"""Run the business-insight SQL queries and export each result to CSV."""
import pandas as pd

from config import SQL_DIR, TABLE_DIR, get_engine
from db_utils import run_named_queries

NUMERIC_HINTS = ("revenue", "monetary", "spend", "pct", "avg", "recency", "units")


def to_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """MySQL DECIMAL columns arrive as Python Decimal objects; convert to float."""
    for col in df.columns:
        if df[col].dtype == object:
            try:
                df[col] = pd.to_numeric(df[col])
            except (ValueError, TypeError):
                pass
    return df


def main() -> dict:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    results = {k: to_numeric(v) for k, v in run_named_queries(get_engine(), SQL_DIR / "04_insights.sql").items()}
    for name, df in results.items():
        df.to_csv(TABLE_DIR / f"{name}.csv", index=False)
        print(f"  {name:<36}{len(df):>6} rows")

    kpi = results["kpi_summary"].iloc[0]
    print("\n=== KEY NUMBERS ===")
    print(f"Total customers      : {int(kpi.total_customers):,}")
    print(f"Total revenue        : {kpi.total_revenue:,.2f}")
    print(f"Avg customer spend   : {kpi.avg_customer_spend:,.2f}")
    print("\nSegment summary:")
    print(results["segment_summary"].to_string(index=False))
    return results


if __name__ == "__main__":
    main()
