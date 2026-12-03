"""Module 4 + 5: Calculate RFM metrics, scores and segments with SQL."""
from config import SQL_DIR, get_engine
from db_utils import run_sql_file


def main() -> None:
    engine = get_engine()
    run_sql_file(engine, SQL_DIR / "02_rfm_metrics.sql")    # R, F, M + 1-5 scores
    run_sql_file(engine, SQL_DIR / "03_segmentation.sql")   # business segments


if __name__ == "__main__":
    main()
