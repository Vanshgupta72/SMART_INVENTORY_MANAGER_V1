import sqlite3


def add_material(
    conn,
    material_name,
    cost_price,
    selling_price,
    current_stock,
):
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO materials (
                material_name,
                cost_price,
                selling_price,
                current_stock
            )
            VALUES (?, ?, ?, ?)
            """,
            (material_name, cost_price, selling_price, current_stock),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def view_materials(conn):
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT *
        FROM materials
        ORDER BY material_id
        """
    )
    return cursor.fetchall()
