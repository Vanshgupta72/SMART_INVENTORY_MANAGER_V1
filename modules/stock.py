def stock_in(conn, material_id, quantity):
    """Increase stock only for an existing material and a positive quantity."""
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False

    cursor = conn.cursor()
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


def stock_out(conn, material_id, quantity):
    """Decrease stock only when the material exists and stock is sufficient."""
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False

    cursor = conn.cursor()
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
        WHERE material_id = ?
        """,
        (quantity, material_id),
    )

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
