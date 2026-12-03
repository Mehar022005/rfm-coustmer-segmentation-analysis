"""Run the full RFM pipeline end to end.

    python run_pipeline.py            # uses data/raw/Online Retail.xlsx
    python run_pipeline.py --sample   # generate synthetic data first (for testing)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import analysis, build_rfm, excel_report, extract_clean, load_mysql, visualize  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--sample", action="store_true", help="generate a synthetic dataset first")
    args = p.parse_args()

    if args.sample:
        import generate_sample_data  # noqa: F401  (runs on import)

    print("\n== Modules 1-2: Extract & clean ==");      extract_clean.main()
    print("\n== Module 3: Load into MySQL ==");          load_mysql.main()
    print("\n== Modules 4-5: RFM + segmentation (SQL) =="); build_rfm.main()
    print("\n== Business insights (SQL) ==");            results = analysis.main()
    print("\n== Module 6: Charts ==");                   visualize.main(results)
    print("\n== Excel report ==");                       excel_report.main(results)
    print("\nDone. See outputs/charts, outputs/tables, outputs/reports.")


if __name__ == "__main__":
    main()
