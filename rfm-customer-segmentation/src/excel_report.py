"""Excel report: customer data + formula-driven summary, segment table and charts.

The Summary sheet uses live Excel formulas (COUNTIF / SUMIF / AVERAGEIF) that point at the
Customers sheet, so it recalculates if the data changes.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from analysis import to_numeric
from config import REPORT_DIR, get_engine

SEGMENTS = ["Champions", "Loyal Customers", "Potential Loyalists", "New Customers",
            "At Risk", "Hibernating", "Lost Customers"]
DEFINITIONS = {
    "Champions": "R>=4, F>=4, M>=4 - recent, frequent, high spenders",
    "Loyal Customers": "R>=3, F>=4 - purchase frequently",
    "New Customers": "R>=4, F=1 - recent first-time buyers",
    "Potential Loyalists": "R>=3, F<=3 - recent customers with growth potential",
    "At Risk": "R<=2, F>=3 - previously valuable, gone quiet",
    "Lost Customers": "R=1, F<=2 - inactive, low engagement",
    "Hibernating": "All remaining low-recency, low-frequency customers",
}
FONT = "Arial"
HDR_FILL = PatternFill("solid", start_color="1F4E78")
HDR_FONT = Font(name=FONT, bold=True, color="FFFFFF")
BODY = Font(name=FONT, size=10)
BOLD = Font(name=FONT, size=10, bold=True)
TITLE = Font(name=FONT, size=14, bold=True)
THIN = Side(style="thin", color="BFBFBF")


def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def write_df(ws, df, start_row=1, formats=None):
    formats = formats or {}
    for j, col in enumerate(df.columns, 1):
        ws.cell(row=start_row, column=j, value=col)
    style_header(ws, start_row, len(df.columns))
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, v in enumerate(row, 1):
            cell = ws.cell(row=i, column=j, value=v.item() if hasattr(v, "item") else v)
            cell.font = BODY
            fmt = formats.get(df.columns[j - 1])
            if fmt:
                cell.number_format = fmt
    for j, col in enumerate(df.columns, 1):
        width = max(len(str(col)), *(len(str(x)) for x in df.iloc[:200, j - 1])) + 3
        ws.column_dimensions[get_column_letter(j)].width = min(max(width, 11), 40)


def main(results: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    seg = to_numeric(pd.read_sql(
        "SELECT CustomerID, Country, Recency, Frequency, Monetary, R_Score, F_Score, M_Score, "
        "RFM_Code, RFM_Total, Segment FROM rfm_segments ORDER BY Monetary DESC", get_engine()))
    n = len(seg)
    last = n + 1  # last data row on Customers sheet

    wb = Workbook()

    # ---------------- Summary (formulas) ----------------
    ws = wb.active
    ws.title = "Summary"
    ws["A1"] = "RFM Customer Segmentation - Summary"
    ws["A1"].font = TITLE
    ws["A2"] = "All figures below are Excel formulas pointing at the Customers sheet."
    ws["A2"].font = Font(name=FONT, size=9, italic=True, color="595959")

    kpis = [
        ("Total customers", f"=COUNTA(Customers!A2:A{last})", "#,##0"),
        ("Total revenue", f"=SUM(Customers!E2:E{last})", "#,##0.00"),
        ("Average customer spend", "=IF(B4=0,0,B5/B4)", "#,##0.00"),
        ("Average orders per customer", f"=AVERAGE(Customers!D2:D{last})", "0.00"),
        ("Average recency (days)", f"=AVERAGE(Customers!C2:C{last})", "0.0"),
    ]
    for i, (label, f, fmt) in enumerate(kpis, 4):
        ws.cell(row=i, column=1, value=label).font = BOLD
        c = ws.cell(row=i, column=2, value=f)
        c.number_format, c.font = fmt, BODY

    hdr_row = 11
    heads = ["Segment", "Customers", "% Customers", "Avg Recency", "Avg Frequency",
             "Avg Monetary", "Revenue", "% Revenue"]
    for j, h in enumerate(heads, 1):
        ws.cell(row=hdr_row, column=j, value=h)
    style_header(ws, hdr_row, len(heads))
    seg_rng = f"Customers!$K$2:$K${last}"
    for i, name in enumerate(SEGMENTS, hdr_row + 1):
        ws.cell(row=i, column=1, value=name).font = BOLD
        formulas = [
            f"=COUNTIF({seg_rng},$A{i})",
            f"=IF($B$4=0,0,B{i}/$B$4)",
            f"=IFERROR(AVERAGEIF({seg_rng},$A{i},Customers!$C$2:$C${last}),0)",
            f"=IFERROR(AVERAGEIF({seg_rng},$A{i},Customers!$D$2:$D${last}),0)",
            f"=IFERROR(AVERAGEIF({seg_rng},$A{i},Customers!$E$2:$E${last}),0)",
            f"=SUMIF({seg_rng},$A{i},Customers!$E$2:$E${last})",
            f"=IF($B$5=0,0,G{i}/$B$5)",
        ]
        fmts = ["#,##0", "0.0%", "0.0", "0.0", "#,##0.00", "#,##0.00", "0.0%"]
        for j, (f, fmt) in enumerate(zip(formulas, fmts), 2):
            c = ws.cell(row=i, column=j, value=f)
            c.number_format, c.font = fmt, BODY
    tot = hdr_row + len(SEGMENTS) + 1
    ws.cell(row=tot, column=1, value="Total").font = BOLD
    for col, fmt in [("B", "#,##0"), ("C", "0.0%"), ("G", "#,##0.00"), ("H", "0.0%")]:
        c = ws[f"{col}{tot}"]
        c.value = f"=SUM({col}{hdr_row + 1}:{col}{tot - 1})"
        c.number_format, c.font = fmt, BOLD
        c.border = Border(top=THIN)
    ws.column_dimensions["A"].width = 30
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 15

    bar = BarChart()
    bar.type, bar.title = "col", "Revenue by Segment"
    bar.add_data(Reference(ws, min_col=7, min_row=hdr_row, max_row=tot - 1), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=hdr_row + 1, max_row=tot - 1))
    bar.legend = None
    bar.roundedCorners = False
    bar.title.overlay = False
    bar.x_axis.delete = False
    bar.y_axis.delete = False
    bar.y_axis.title = "Revenue"
    bar.y_axis.title.overlay = False
    bar.height, bar.width = 8, 18
    ws.add_chart(bar, f"A{tot + 3}")

    cust = wb.create_sheet("Customers")
    write_df(cust, seg, formats={"Monetary": "#,##0.00"})
    cust.freeze_panes = "A2"
    cust.auto_filter.ref = f"A1:{get_column_letter(seg.shape[1])}{last}"

    # ---------------- SQL query results ----------------
    def add_result(title, key, formats=None, note=None):
        sh = wb.create_sheet(title)
        start = 1
        if note:
            sh["A1"] = note
            sh["A1"].font = Font(name=FONT, size=9, italic=True, color="595959")
            start = 3
        write_df(sh, results[key], start_row=start, formats=formats)
        sh.freeze_panes = f"A{start + 1}"
        return sh

    add_result("Top 10 Customers", "top10_customers", {"Monetary": "#,##0.00"}, "Source: SQL query top10_customers")
    add_result("At Risk Customers", "at_risk_customers", {"Monetary": "#,##0.00"},
               "Source: SQL query at_risk_customers (top 50 by lifetime spend) - win-back priority list")
    add_result("Frequency Analysis", "purchase_frequency_distribution", {"revenue": "#,##0.00"},
               "Source: SQL query purchase_frequency_distribution")
    mr = add_result("Monthly Revenue", "monthly_revenue", {"revenue": "#,##0.00"}, "Source: SQL query monthly_revenue")
    line = LineChart()
    line.title = "Monthly Revenue"
    line.add_data(Reference(mr, min_col=4, min_row=3, max_row=3 + len(results["monthly_revenue"])), titles_from_data=True)
    line.set_categories(Reference(mr, min_col=1, min_row=4, max_row=3 + len(results["monthly_revenue"])))
    line.legend = None
    line.roundedCorners = False
    line.title.overlay = False
    line.x_axis.delete = False
    line.y_axis.delete = False
    line.height, line.width = 8, 18
    mr.add_chart(line, "F3")

    d = wb.create_sheet("Segment Definitions")
    d["A1"], d["B1"] = "Segment", "Rule (scores are 1-5, 5 = best)"
    style_header(d, 1, 2)
    for i, name in enumerate(SEGMENTS, 2):
        d.cell(row=i, column=1, value=name).font = BOLD
        d.cell(row=i, column=2, value=DEFINITIONS[name]).font = BODY
    d.column_dimensions["A"].width = 24
    d.column_dimensions["B"].width = 70

    out = REPORT_DIR / "RFM_Customer_Segmentation_Report.xlsx"
    wb.save(out)
    print(f"  saved {out}")


if __name__ == "__main__":
    from analysis import main as run_analysis
    main(run_analysis())
