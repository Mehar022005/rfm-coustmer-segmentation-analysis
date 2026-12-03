-- 01_schema.sql : transactions table (cleaned data is loaded here by Python)
DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    InvoiceNo   VARCHAR(20)   NOT NULL,
    StockCode   VARCHAR(20)   NOT NULL,
    Description VARCHAR(255),
    Quantity    INT           NOT NULL,
    InvoiceDate DATETIME      NOT NULL,
    UnitPrice   DECIMAL(10,2) NOT NULL,
    CustomerID  INT           NOT NULL,
    Country     VARCHAR(60),
    TotalPrice  DECIMAL(12,2) NOT NULL,
    INDEX idx_customer (CustomerID),
    INDEX idx_invoice  (InvoiceNo),
    INDEX idx_date     (InvoiceDate)
);
