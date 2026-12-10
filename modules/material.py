import math
import sqlite3


def add_material(
    conn,
    material_name,
    cost_price,
    selling_price,
    current_stock,
):
    """Insert a material only after validating values at the data boundary."""
    if not isinstance(material_name, str) or not material_name.strip():
        return False
    if len(material_name.strip()) > 120:
        return False

    for price in (cost_price, selling_price):
        if (isinstance(price, bool) or not isinstance(price, (int, float))
                or not math.isfinite(float(price)) or price < 0):
            return False

    if (isinstance(current_stock, bool) or not isinstance(current_stock, int)
            or current_stock < 0):
        return False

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
            (material_name.strip(), float(cost_price), float(selling_price), current_stock),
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
