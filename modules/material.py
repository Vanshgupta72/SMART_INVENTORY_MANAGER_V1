import sqlite3

def add_material(
    conn,
    material_name,
    cost_price,
    selling_price,
    current_stock
):

    cursor = conn.cursor()

    try:

        cursor.execute("""

            INSERT INTO materials(

                material_name,
                cost_price,
                selling_price,
                current_stock

            )

            VALUES(?, ?, ?, ?)

        """,
        (

            material_name,
            cost_price,
            selling_price,
            current_stock

        ))

        conn.commit()

        return True

    except sqlite3.IntegrityError:

        return False

def view_materials(conn):

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM materials
    """)

    materials = cursor.fetchall()

    return materials

    print("\n========== MATERIALS ==========\n")

    for material in materials:

        print(f"ID : {material[0]}")
        print(f"Material : {material[1]}")
        print(f"Cost Price : ₹{material[2]}")
        print(f"Selling Price : ₹{material[3]}")
        print(f"Current Stock : {material[4]}")
        print("-"*40)