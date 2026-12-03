"""Module 3: Create the MySQL database/schema and load the cleaned data."""
import pandas as pd
from sqlalchemy import text

from config import CLEAN_FILE, DB_NAME, SQL_DIR, get_engine
from db_utils import run_sql_file


def main() -> None:
    if not CLEAN_FILE.exists():
        raise FileNotFoundError("Run src/extract_clean.py first.")

    # create the database if needed
    with get_engine(with_database=False).begin() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`"))

    engine = get_engine()
    run_sql_file(engine, SQL_DIR / "01_schema.sql")

    df = pd.read_csv(CLEAN_FILE, parse_dates=["InvoiceDate"])
    df.to_sql("transactions", engine, if_exists="append", index=False,
              chunksize=5000, method="multi")
    with engine.connect() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM transactions")).scalar()
    print(f"Loaded {n:,} rows into {DB_NAME}.transactions")


if __name__ == "__main__":
    main()
