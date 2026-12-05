# Smart Inventory Manager V1

A local inventory-management application built with **Streamlit and SQLite**. It tracks materials, stock movements, transactions, and basic inventory/profit summaries.

## Features in the current implementation

- Add a material with cost price, selling price, and opening stock.
- View the current material inventory.
- Record stock-in transactions.
- Record stock-out transactions while checking available quantity.
- Calculate transaction profit from the selling-price and cost-price difference.
- View transaction history.
- Display dashboard summaries: number of materials, total stock, total profit, stock-in, stock-out, and inventory value.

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
    ├── requirements.txt
    ├── .gitignore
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

## Data storage

The SQLite database is created locally as inventory.db in the current working directory. It stores material and transaction records. Keep your real business data private and back up the database securely.

## Current scope and limitations

- This is a single-user local learning project, not a multi-user or cloud inventory platform.
- Authentication, role-based permissions, audit exports, barcode scanning, supplier management, and automated low-stock alerts are not implemented in the current version.
- Profit figures are simple transaction estimates based on the stored cost and selling prices; they do not include taxes, discounts, shipping, or other accounting adjustments.
- Do not use the application as the only record system for a real business without adding backups, access controls, validation, and operational testing.

## Maintainer

[Vansh Gupta](https://github.com/Vanshgupta72)
