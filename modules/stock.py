import sqlite3


def _valid_quantity(quantity):
    return (
        isinstance(quantity, int)
        and not isinstance(quantity, bool)
        and quantity > 0
    )


def stock_in(conn, material_id, quantity):
    """Increase stock and record its transaction as one atomic operation."""
    if not _valid_quantity(quantity):
        return False

    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT 1 FROM materials WHERE material_id = ?",
            (material_id,),
        )
        if cursor.fetchone() is None:
            return False

        cursor.execute(
            """
            UPDATE materials
            SET current_stock = current_stock + ?
            WHERE material_id = ?
            """,
            (quantity, material_id),
        )
        cursor.execute(
            """
            INSERT INTO transactions
                (material_id, transaction_type, quantity, profit)
            VALUES (?, ?, ?, ?)
            """,
            (material_id, "IN", quantity, 0),
        )
        conn.commit()
        return True
    except sqlite3.DatabaseError:
        conn.rollback()
        return False


def stock_out(conn, material_id, quantity):
    """Decrease stock and record profit atomically when stock is sufficient."""
    if not _valid_quantity(quantity):
        return False

    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT cost_price, selling_price, current_stock
            FROM materials
            WHERE material_id = ?
            """,
            (material_id,),
        )
        result = cursor.fetchone()
        if result is None:
            return False

        cost_price, selling_price, current_stock = result
        if current_stock < quantity:
            return False

        # Keep the stock check inside the UPDATE itself. This makes the
        # decrement conditional at the database boundary and prevents an
        # overdraw if another request changes stock between the read and write.
        cursor.execute(
            """
            UPDATE materials
            SET current_stock = current_stock - ?
            WHERE material_id = ?
              AND current_stock >= ?
            """,
            (quantity, material_id, quantity),
        )
        if cursor.rowcount != 1:
            conn.rollback()
            return False

        profit = (selling_price - cost_price) * quantity
        cursor.execute(
            """
            INSERT INTO transactions
                (material_id, transaction_type, quantity, profit)
            VALUES (?, ?, ?, ?)
            """,
            (material_id, "OUT", quantity, profit),
        )
        conn.commit()
        return True
    except sqlite3.DatabaseError:
        conn.rollback()
        return False
