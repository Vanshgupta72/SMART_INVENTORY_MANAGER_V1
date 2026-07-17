import sqlite3

def stock_in(conn, material_id, quantity):

    cursor = conn.cursor()

    # Update Stock
    cursor.execute(
        """
        UPDATE materials
        SET current_stock = current_stock + ?
        WHERE material_id = ?
        """,
        (quantity, material_id)
    )

    # Save Transaction
    cursor.execute(
        """
        INSERT INTO transactions
        (
            material_id,
            transaction_type,
            quantity,
            profit
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            material_id,
            "IN",
            quantity,
            0
        )
    )

    conn.commit()

    return True


def stock_out(conn, material_id, quantity):

    cursor = conn.cursor()

    # Get Cost Price, Selling Price and Current Stock
    cursor.execute(
        """
        SELECT
            cost_price,
            selling_price,
            current_stock
        FROM materials
        WHERE material_id = ?
        """,
        (material_id,)
    )

    result = cursor.fetchone()

    if result is None:
        return False

    cost_price = result[0]
    selling_price = result[1]
    current_stock = result[2]

    # Check Stock Availability
    if current_stock < quantity:
        return False

    # Update Stock
    cursor.execute(
        """
        UPDATE materials
        SET current_stock = current_stock - ?
        WHERE material_id = ?
        """,
        (quantity, material_id)
    )

    # Calculate Profit
    profit = (selling_price - cost_price) * quantity

    # Save Transaction
    cursor.execute(
        """
        INSERT INTO transactions
        (
            material_id,
            transaction_type,
            quantity,
            profit
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            material_id,
            "OUT",
            quantity,
            profit
        )
    )

    conn.commit()

    return True

