import pandas as pd
import streamlit as st

from database.database import create_tables, get_connection
from modules.material import add_material, view_materials
from modules.reports import dashboard_summary, view_transactions
from modules.stock import stock_in, stock_out


def main():
    conn = get_connection()
    create_tables(conn)

    st.title("Smart Inventory Manager V1")

    st.header("Add Material")
    material_name = st.text_input("Material Name")
    cost_price = st.number_input("Cost Price", min_value=0.0, step=0.01)
    selling_price = st.number_input("Selling Price", min_value=0.0, step=0.01)
    opening_stock = st.number_input("Opening Stock", min_value=0, step=1)

    if st.button("Add Material"):
        if not material_name.strip():
            st.error("Please enter a material name.")
        else:
            success = add_material(
                conn,
                material_name.strip(),
                cost_price,
                selling_price,
                opening_stock,
            )
            if success:
                st.success("Material added successfully.")
                st.rerun()
            else:
                st.error("Material could not be added. Check that the name is unique.")

    materials = view_materials(conn)
    material_df = pd.DataFrame(
        materials,
        columns=["ID", "Material", "Cost Price", "Selling Price", "Current Stock"],
    )

    st.header("Current Inventory")
    st.metric("Total Materials", len(material_df))
    st.dataframe(material_df, use_container_width=True, hide_index=True)

    if not materials:
        st.info("Add your first material to enable stock-in and stock-out operations.")
    else:
        material_options = {row[1]: row[0] for row in materials}
        material_names = list(material_options)

        st.header("Stock In")
        selected_in = st.selectbox("Select Material", material_names, key="stock_in_material")
        quantity_in = st.number_input(
            "Quantity to add", min_value=1, step=1, key="stock_in_quantity"
        )
        if st.button("Stock In"):
            if stock_in(conn, material_options[selected_in], quantity_in):
                st.success("Stock updated successfully.")
                st.rerun()
            else:
                st.error("Stock-in failed. Check the selected material and quantity.")

        st.header("Stock Out")
        selected_out = st.selectbox(
            "Select Material", material_names, key="stock_out_material"
        )
        quantity_out = st.number_input(
            "Quantity to remove", min_value=1, step=1, key="stock_out_quantity"
        )
        if st.button("Stock Out"):
            if stock_out(conn, material_options[selected_out], quantity_out):
                st.success("Stock updated successfully.")
                st.rerun()
            else:
                st.error("Stock-out failed. Check available stock and quantity.")

    st.header("Transaction History")
    transactions = view_transactions(conn)
    transaction_df = pd.DataFrame(
        transactions,
        columns=["Transaction ID", "Material", "Type", "Quantity", "Profit", "Date"],
    )
    st.dataframe(transaction_df, use_container_width=True, hide_index=True)

    st.header("Dashboard")
    summary = dashboard_summary(conn)
    first_row = st.columns(3)
    first_row[0].metric("Total Materials", summary["total_materials"])
    first_row[1].metric("Total Stock", summary["total_stock"])
    first_row[2].metric("Total Profit", f"₹ {summary['total_profit']:.2f}")

    second_row = st.columns(3)
    second_row[0].metric("Stock In", summary["stock_in"])
    second_row[1].metric("Stock Out", summary["stock_out"])
    second_row[2].metric("Inventory Value", f"₹ {summary['inventory_value']:.2f}")

    conn.close()


if __name__ == "__main__":
    main()
