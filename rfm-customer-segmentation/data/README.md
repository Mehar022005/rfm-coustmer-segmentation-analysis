# Dataset

This project uses the **Online Retail** dataset from the UCI Machine Learning Repository.

1. Download it from: https://archive.ics.uci.edu/dataset/352/online+retail
2. Place the Excel file here as: `data/raw/Online Retail.xlsx`

| Column      | Description        |
|-------------|--------------------|
| InvoiceNo   | Transaction ID (prefix `C` = cancellation) |
| StockCode   | Product ID         |
| Description | Product name       |
| Quantity    | Purchased quantity |
| InvoiceDate | Purchase date      |
| UnitPrice   | Price per unit     |
| CustomerID  | Customer ID        |
| Country     | Customer location  |

**No dataset handy?** Generate a synthetic file with the same schema to try the pipeline:

```bash
python src/generate_sample_data.py
```

(Synthetic numbers are for testing only. Report results from the real dataset.)
