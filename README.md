# Smart Inventory Manager V1

[![CI](https://github.com/Vanshgupta72/SMART_INVENTORY_MANAGER_V1/actions/workflows/tests.yml/badge.svg)](https://github.com/Vanshgupta72/SMART_INVENTORY_MANAGER_V1/actions/workflows/tests.yml)

A local inventory-management application built with **Streamlit and SQLite**. It tracks materials, stock movements, transactions, and basic inventory/profit summaries.

## Features in the current implementation

- Add a material with cost price, selling price, and opening stock.
- View the current material inventory.
- Record stock-in transactions.
- Record stock-out transactions while checking available quantity.
- Calculate transaction profit from the selling-price and cost-price difference.
- View transaction history.
- Display dashboard summaries: number of materials, total stock, total profit, stock-in, stock-out, and inventory value.
- Enforce SQLite foreign-key checks on application database connections.
- Use parameterized SQL statements for material and stock operations.

## Application workflow

```mermaid
flowchart TD
    A[Streamlit user interface] --> B[Material operations]
    A --> C[Stock-in / stock-out]
    B --> D[SQLite database]
    C --> E[Quantity and material validation]
    E --> D
    D --> F[Transaction history]
    D --> G[Inventory and profit summaries]
    F --> A
    G --> A
```

The application stores data in a local SQLite database and is designed for a single local user. The diagram reflects the current modules and does not imply authentication, cloud hosting, or multi-user support.

## Technology stack

- Python
- Streamlit
- SQLite (sqlite3)
- Pandas

## Project structure

    .
    ├── app.py
    ├── database/
    │   └── database.py
    ├── modules/
    │   ├── material.py
    │   ├── stock.py
    │   └── reports.py
    ├── tests/
    │   └── test_inventory.py
    ├── requirements.txt
    └── README.md

## Setup (Windows PowerShell)

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt

## Run the application

From the repository root:

    streamlit run app.py

Streamlit will print the local URL in the terminal (usually http://localhost:8501).

## Run tests

    python -m unittest discover -s tests -v

Tests use an in-memory SQLite database or temporary database files. They cover stock-in/out behavior, insufficient stock, invalid quantities, unknown materials, duplicate material names, and application-level foreign-key enforcement.

## Data storage

The SQLite database is created locally as inventory.db in the current working directory. It stores material and transaction records. Keep your real business data private and back up the database securely.

## Current scope and limitations

- This is a single-user local learning project, not a multi-user or cloud inventory platform.
- Authentication, role-based permissions, audit exports, barcode scanning, supplier management, and automated low-stock alerts are not implemented in the current version.
- Profit figures are simple transaction estimates based on the stored cost and selling prices; they do not include taxes, discounts, shipping, or other accounting adjustments.
- Do not use the application as the only record system for a real business without adding backups, access controls, validation, and operational testing.

## Maintainer

[Vansh Gupta](https://github.com/Vanshgupta72)
