-- Retail Sales Data Warehouse Star Schema (SQLite)

CREATE TABLE Dim_Customer (
    customer_id       TEXT PRIMARY KEY,
    customer_name     TEXT NOT NULL,
    email             TEXT,
    city              TEXT,
    state             TEXT,
    registration_date TEXT
);

CREATE TABLE Dim_Product (
    product_id    TEXT PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT,
    unit_price    REAL NOT NULL,
    supplier_name TEXT
);

CREATE TABLE Dim_Store (
    store_id      TEXT PRIMARY KEY,
    store_name    TEXT NOT NULL,
    city          TEXT,
    state         TEXT,
    store_manager TEXT
);

CREATE TABLE Dim_Date (
    date_id    INTEGER PRIMARY KEY,
    full_date  TEXT NOT NULL UNIQUE,
    day        INTEGER NOT NULL,
    month      INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    quarter    INTEGER NOT NULL,
    year       INTEGER NOT NULL
);

-- Grain: one row per product line within a sales transaction
CREATE TABLE Fact_Sales (
    transaction_id TEXT PRIMARY KEY,
    customer_id    TEXT NOT NULL,
    product_id     TEXT NOT NULL,
    store_id       TEXT NOT NULL,
    date_id        INTEGER NOT NULL,
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    unit_price     REAL NOT NULL CHECK (unit_price > 0),
    discount       REAL NOT NULL DEFAULT 0 CHECK (discount >= 0),
    net_sales      REAL NOT NULL,
    payment_mode   TEXT,
    FOREIGN KEY (customer_id) REFERENCES Dim_Customer(customer_id),
    FOREIGN KEY (product_id)  REFERENCES Dim_Product(product_id),
    FOREIGN KEY (store_id)    REFERENCES Dim_Store(store_id),
    FOREIGN KEY (date_id)     REFERENCES Dim_Date(date_id)
);
