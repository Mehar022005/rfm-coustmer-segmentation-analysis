"""Central configuration: paths and database connection."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

RAW_FILE = ROOT / "data" / "raw" / "Online Retail.xlsx"
CLEAN_FILE = ROOT / "data" / "processed" / "clean_transactions.csv"
SQL_DIR = ROOT / "sql"
CHART_DIR = ROOT / "outputs" / "charts"
TABLE_DIR = ROOT / "outputs" / "tables"
REPORT_DIR = ROOT / "outputs" / "reports"

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "rfm_project")


def get_engine(with_database: bool = True):
    """Return a SQLAlchemy engine for MySQL (optionally without selecting a DB)."""
    url = URL.create(
        "mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME if with_database else None,
    )
    return create_engine(url, pool_pre_ping=True)
