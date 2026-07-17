import sqlite3

DB_NAME = "inventory.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables(conn):

    cursor = conn.cursor()

    # -------------------------
    # Materials Table
    # -------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS materials(

            material_id INTEGER PRIMARY KEY AUTOINCREMENT,

            material_name TEXT NOT NULL UNIQUE,

            cost_price REAL NOT NULL CHECK(cost_price >= 0),

            selling_price REAL NOT NULL CHECK(selling_price >= 0),

            current_stock INTEGER NOT NULL CHECK(current_stock >= 0)

        )
    """)

    # -------------------------
    # Transactions Table
    # -------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions(

            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,

            material_id INTEGER NOT NULL,

            transaction_type TEXT NOT NULL,

            quantity INTEGER NOT NULL CHECK(quantity > 0),

            profit REAL DEFAULT 0,

            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(material_id)
            REFERENCES materials(material_id)

        )
    """)

    conn.commit()