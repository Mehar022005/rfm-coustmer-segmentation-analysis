# Customer Segmentation Using RFM Analysis

**Python | MySQL (Advanced SQL) | Excel | Pandas | Matplotlib & Seaborn**

An end-to-end customer analytics project that scores customers on **Recency, Frequency and Monetary value (RFM)**, groups them into 7 business segments, and surfaces retention and revenue insights. The RFM logic lives in SQL (CTEs, window functions, CASE); Python orchestrates the pipeline and produces charts; Excel delivers a formula-driven report for business users.

## Business problem

A retailer wants to know **who its best customers are, who is about to churn, and where to spend retention budget.** RFM answers this using only transaction history:

| Metric | Meaning | Calculated as |
|---|---|---|
| Recency (R) | How recently a customer purchased | Days between last purchase and snapshot date |
| Frequency (F) | How often they purchase | Number of distinct invoices |
| Monetary (M) | How much they spend | Sum of `Quantity x UnitPrice` |

## Architecture

```text
Online Retail.xlsx
      |  Pandas (extract_clean.py)
      v
 Cleaned data  ->  MySQL `transactions`   (load_mysql.py)
      |  SQL (02_rfm_metrics.sql, 03_segmentation.sql)
      v
 rfm_metrics -> rfm_scores (NTILE 1-5) -> rfm_segments (CASE)
      |
      +--> 04_insights.sql  -> CSV tables      (analysis.py)
      +--> Matplotlib/Seaborn charts           (visualize.py)
      +--> Excel report with live formulas     (excel_report.py)
```

## Repository structure

```text
rfm-customer-segmentation/
├── run_pipeline.py          # one command to run everything
├── requirements.txt
├── .env.example             # copy to .env with your MySQL credentials
├── data/README.md           # how to get the dataset
├── sql/
│   ├── 01_schema.sql        # transactions table + indexes
│   ├── 02_rfm_metrics.sql   # R, F, M + NTILE scores (CTE, window functions)
│   ├── 03_segmentation.sql  # CASE-based segment rules
│   └── 04_insights.sql      # 11 business queries (joins, subqueries, HAVING, ranking)
├── src/
│   ├── config.py            # paths + DB connection
│   ├── extract_clean.py     # Modules 1-2: extract + clean
│   ├── load_mysql.py        # Module 3: load into MySQL
│   ├── build_rfm.py         # Modules 4-5: run RFM + segmentation SQL
│   ├── analysis.py          # run insight queries, export CSVs
│   ├── visualize.py         # Module 6: 7 charts
│   ├── excel_report.py      # Excel workbook (formula-driven)
│   ├── db_utils.py          # SQL file runner helpers
│   └── generate_sample_data.py  # synthetic data for testing only
└── outputs/                 # charts/, tables/, reports/ (generated)
```

## How to run

```bash
# 1. Install
pip install -r requirements.txt

# 2. Configure MySQL (8.0+ required for CTEs and window functions)
cp .env.example .env        # then edit DB_USER / DB_PASSWORD

# 3. Get the data: download "Online Retail.xlsx" into data/raw/ (see data/README.md)

# 4. Run everything
python run_pipeline.py
```

No dataset yet? `python run_pipeline.py --sample` generates a synthetic file with the same schema so you can try the pipeline first.

## Data cleaning rules

| Step | Reason |
|---|---|
| Drop exact duplicate rows | Avoid double-counting |
| Drop rows with missing `CustomerID` | Cannot attribute to a customer (guest checkouts) |
| Drop cancellations (`InvoiceNo` starts with `C`) | Returns would distort spend and frequency |
| Drop `Quantity <= 0` or `UnitPrice <= 0` | Adjustments and invalid records |
| Add `TotalPrice = Quantity x UnitPrice` | Basis for Monetary |

## Segmentation logic

Each metric is scored 1-5 with `NTILE(5)` (5 = best; for Recency, fewer days = higher score). Rules are evaluated top-down:

| Segment | Rule |
|---|---|
| Champions | R>=4, F>=4, M>=4 |
| Loyal Customers | R>=3, F>=4 |
| New Customers | R>=4, F=1 |
| Potential Loyalists | R>=3, F<=3 |
| At Risk | R<=2, F>=3 |
| Lost Customers | R=1, F<=2 |
| Hibernating | everything else (low recency, low frequency) |

## SQL concepts demonstrated

| Concept | Where |
|---|---|
| CTE | `02_rfm_metrics.sql` (snapshot date), `04_insights.sql` (Pareto) |
| Window functions (`NTILE`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, running `SUM`) | `02_rfm_metrics.sql`, `04_insights.sql` |
| CASE statements | `03_segmentation.sql`, frequency bands |
| INNER JOIN | `top_products_by_champions` |
| LEFT JOIN | `country_segment_overview` |
| Subqueries | `repeat_customers_above_average`, `top_customers_per_country` |
| GROUP BY / HAVING-style filtering, aggregates | `segment_summary`, `monthly_revenue` |
| Date functions (`DATEDIFF`, `DATE_ADD`, `DATE_FORMAT`) | `02_rfm_metrics.sql`, `monthly_revenue` |

## Outputs

- **Tables** (`outputs/tables/*.csv`): KPI summary, top 10 customers, segment summary and revenue contribution, at-risk customers, purchase-frequency distribution, top customers per country, top products bought by Champions, monthly revenue, Pareto (revenue concentration).
- **Charts** (`outputs/charts/`): customers per segment, revenue contribution, R/F/M distributions, R-vs-F heatmap, recency-vs-monetary scatter, monthly revenue, top 10 customers.
- **Excel report** (`outputs/reports/RFM_Customer_Segmentation_Report.xlsx`): Summary sheet built with live formulas (`COUNTIF`, `SUMIF`, `AVERAGEIF`) plus a revenue chart, the full customer list with filters, top 10, at-risk list, frequency analysis, monthly revenue and segment definitions.

## Results (fill in after running on the real dataset)

| Metric | Value |
|---|---|
| Customers analysed | _TBD_ |
| Total revenue | _TBD_ |
| Champions: % of customers / % of revenue | _TBD_ / _TBD_ |
| At-risk customers (and revenue tied up) | _TBD_ |

**Key insights:** _write 3 to 4 findings in your own words, e.g. which segment drives most revenue, how large the At Risk group is, which country over-indexes._

**Recommended actions:** _e.g. loyalty perks for Champions, win-back campaign for At Risk, onboarding journey for New Customers._

## Design decisions and limitations

- **Snapshot date** = day after the last transaction, so results do not depend on when the code is run.
- **NTILE and ties:** many customers share the same Frequency (e.g. 1 order), and `NTILE` splits ties by `CustomerID`. An alternative is fixed business thresholds (e.g. F=1, 2-3, 4-6...). Mentioning this trade-off is a good interview talking point.
- Segment rules are a reasonable starting point and can be tuned with business stakeholders.
- Dataset covers one UK-based online retailer (Dec 2010 - Dec 2011), so findings are illustrative.

## Author

_Your name_ | _LinkedIn_ | _Email_
