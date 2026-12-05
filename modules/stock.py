import sqlite3


def _valid_quantity(quantity):
    """Accept only positive whole-number quantities."""
    return isinstance(quantity, int) and not isinstance(quantity, bool) and quantity > 0


def stock_in(conn, material_id, quantity):
    """Increase stock and record the transaction atomically.

    Returns False for invalid quantities, missing materials, or database errors.
    """
    if not _valid_quantity(quantity):
        return False

    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE materials
            SET current_stock = current_stock + ?
            WHERE material_id = ?
            """,
            (quantity, material_id),
        )
        if cursor.rowcount != 1:
            conn.rollback()
            return False

        cursor.execute(
            """
            INSERT INTO transactions
                (material_id, transaction_type, quantity, profit)
            VALUES (?, 'IN', ?, 0)
            """,
            (material_id, quantity),
        )
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False


def stock_out(conn, material_id, quantity):
    """Decrease stock only when enough inventory exists, and record profit.

    Returns False for invalid quantities, missing materials, insufficient stock,
    or database errors.
    """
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

        cursor.execute(
            """
            UPDATE materials
            SET current_stock = current_stock - ?
            WHERE material_id = ? AND current_stock >= ?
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
            VALUES (?, 'OUT', ?, ?)
            """,
            (material_id, quantity, profit),
        )
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False
