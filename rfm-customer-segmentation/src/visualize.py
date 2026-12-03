"""Module 6: Matplotlib / Seaborn charts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from analysis import to_numeric
from config import CHART_DIR, get_engine

SEGMENT_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "New Customers",
                 "At Risk", "Hibernating", "Lost Customers"]
PALETTE = dict(zip(SEGMENT_ORDER, ["#1b9e77", "#66a61e", "#7570b3", "#4c9fd6", "#e6ab02", "#d95f02", "#a6a6a6"]))
sns.set_theme(style="whitegrid", font_scale=1.0)


def _save(fig, name):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / name, dpi=150)
    plt.close(fig)
    print(f"  saved {name}")


def main(results: dict) -> None:
    seg = to_numeric(pd.read_sql("SELECT * FROM rfm_segments", get_engine()))
    summ = results["segment_summary"].set_index("Segment").reindex(SEGMENT_ORDER).dropna(how="all").reset_index()
    colors = [PALETTE[s] for s in summ["Segment"]]

    # 1. customers per segment
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(summ["Segment"], summ["customers"], color=colors)
    for i, v in enumerate(summ["customers"]):
        ax.text(i, v, f"{int(v):,}", ha="center", va="bottom", fontsize=9)
    ax.set(title="Customers per Segment", ylabel="Customers")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    _save(fig, "01_customers_per_segment.png")

    # 2. revenue contribution
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(summ["Segment"], summ["pct_revenue"], color=colors)
    for i, v in enumerate(summ["pct_revenue"]):
        ax.text(i, v, f"{v:.1f}%", ha="center", va="bottom", fontsize=9)
    ax.set(title="Revenue Contribution by Segment", ylabel="% of total revenue")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    _save(fig, "02_revenue_by_segment.png")

    # 3. R, F, M distributions
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, col, label in zip(axes, ["Recency", "Frequency", "Monetary"],
                              ["Recency (days)", "Frequency (orders)", "Monetary (spend)"]):
        sns.histplot(seg[col].clip(upper=seg[col].quantile(0.99)), bins=40, ax=ax, color="#4c72b0")
        ax.set(title=f"Distribution of {col}", xlabel=label)
    _save(fig, "03_rfm_distributions.png")

    # 4. heatmap: avg spend by R and F score
    pivot = seg.pivot_table(index="R_Score", columns="F_Score", values="Monetary", aggfunc="mean").sort_index(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 5.5))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax, cbar_kws={"label": "Avg spend"})
    ax.set(title="Average Spend by Recency and Frequency Score")
    _save(fig, "04_rf_heatmap.png")

    # 5. recency vs monetary scatter
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=seg, x="Recency", y="Monetary", hue="Segment", hue_order=SEGMENT_ORDER,
                    palette=PALETTE, alpha=0.6, s=25, ax=ax)
    ax.set_yscale("log")
    ax.set(title="Recency vs Monetary by Segment (log scale)", xlabel="Days since last purchase")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    _save(fig, "05_recency_vs_monetary.png")

    # 6. monthly revenue
    m = results["monthly_revenue"]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(m["month"], m["revenue"], marker="o", color="#2a6f97")
    ax.set(title="Monthly Revenue", ylabel="Revenue")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    _save(fig, "06_monthly_revenue.png")

    # 7. top 10 customers
    t = results["top10_customers"].sort_values("Monetary")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(t["CustomerID"].astype(str), t["Monetary"], color=[PALETTE.get(s, "#4c72b0") for s in t["Segment"]])
    ax.set(title="Top 10 Customers by Revenue", xlabel="Revenue", ylabel="CustomerID")
    _save(fig, "07_top10_customers.png")


if __name__ == "__main__":
    from analysis import main as run_analysis
    main(run_analysis())
