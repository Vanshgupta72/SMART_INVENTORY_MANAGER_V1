def view_transactions(conn):

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            t.transaction_id,
            m.material_name,
            t.transaction_type,
            t.quantity,
            t.profit,
            t.transaction_date
        FROM transactions t
        JOIN materials m
        ON t.material_id = m.material_id
        ORDER BY t.transaction_id DESC
        """
    )

    transactions = cursor.fetchall()

    return transactions


def dashboard_summary(conn):

    cursor = conn.cursor()

    # Total Materials
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM materials
        """
    )
    total_materials = cursor.fetchone()[0]

    # Total Stock
    cursor.execute(
        """
        SELECT IFNULL(SUM(current_stock),0)
        FROM materials
        """
    )
    total_stock = cursor.fetchone()[0]

    # Total Profit
    cursor.execute(
        """
        SELECT IFNULL(SUM(profit),0)
        FROM transactions
        """
    )
    total_profit = cursor.fetchone()[0]

    # Total Stock In
    cursor.execute(
        """
        SELECT IFNULL(SUM(quantity),0)
        FROM transactions
        WHERE transaction_type='IN'
        """
    )
    stock_in = cursor.fetchone()[0]

    # Total Stock Out
    cursor.execute(
        """
        SELECT IFNULL(SUM(quantity),0)
        FROM transactions
        WHERE transaction_type='OUT'
        """
    )
    stock_out = cursor.fetchone()[0]

    # Inventory Value
    cursor.execute(
        """
        SELECT IFNULL(SUM(cost_price * current_stock),0)
        FROM materials
        """
    )
    inventory_value = cursor.fetchone()[0]

    return {
        "total_materials": total_materials,
        "total_stock": total_stock,
        "total_profit": total_profit,
        "stock_in": stock_in,
        "stock_out": stock_out,
        "inventory_value": inventory_value
    }