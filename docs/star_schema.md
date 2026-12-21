# Data Warehouse Architecture & Star Schema Design

## Grain & Measures
- **Fact Table Grain:** One row per product line within a sales transaction (`Fact_Sales.transaction_id`).
- **Measures:** `quantity`, `unit_price` (price at time of sale), `discount`, and `net_sales = (quantity × unit_price) − discount`.
- **Database:** SQLite (`Retail_Sales_DWH.db`) with `PRAGMA foreign_keys = ON`.

## Architecture Flow
```mermaid
flowchart LR
    A["Raw CSVs (customers, products, stores, sales)"] --> B["Python Exploration (explore.py)"]
    B --> C["Python Cleaning & Transform (clean.py)"]
    C --> D["Cleaned CSVs + Rejected Log"]
    D --> E["SQLite Star Schema (Retail_Sales_DWH.db)"]
    E --> F["SQL Analysis & Validation"]
    E --> G["Charts & HTML Dashboard (visualize.py)"]
```

## Star Schema Diagram
```mermaid
erDiagram
    Dim_Customer ||--o{ Fact_Sales : places
    Dim_Product  ||--o{ Fact_Sales : included_in
    Dim_Store    ||--o{ Fact_Sales : occurs_at
    Dim_Date     ||--o{ Fact_Sales : recorded_on

    Dim_Customer {
        TEXT customer_id PK
        TEXT customer_name
        TEXT email
        TEXT city
        TEXT state
        TEXT registration_date
    }
    Dim_Product {
        TEXT product_id PK
        TEXT product_name
        TEXT category
        REAL unit_price
        TEXT supplier_name
    }
    Dim_Store {
        TEXT store_id PK
        TEXT store_name
        TEXT city
        TEXT state
        TEXT store_manager
    }
    Dim_Date {
        INTEGER date_id PK
        TEXT full_date
        INTEGER day
        INTEGER month
        TEXT month_name
        INTEGER quarter
        INTEGER year
    }
    Fact_Sales {
        TEXT transaction_id PK
        TEXT customer_id FK
        TEXT product_id FK
        TEXT store_id FK
        INTEGER date_id FK
        INTEGER quantity
        REAL unit_price
        REAL discount
        REAL net_sales
        TEXT payment_mode
    }
```
