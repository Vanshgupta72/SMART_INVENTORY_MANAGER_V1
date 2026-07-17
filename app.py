import streamlit as st
import pandas as pd
from database.database import get_connection, create_tables
from modules.material import add_material, view_materials
from modules.stock import stock_in,stock_out
from modules.reports import view_transactions
from modules.reports import view_transactions, dashboard_summary

conn = get_connection()

create_tables(conn)

st.title(" Smart Inventory Manager V1")

st.header("➕ Add Material")

material_name = st.text_input("Material Name")

cost_price = st.number_input(
    "Cost Price",
    min_value=0.0
)

selling_price = st.number_input(
    "Selling Price",
    min_value=0.0
)

current_stock = st.number_input(
    "Opening Stock",
    min_value=0,
    step=1
)

if st.button("Add Material"):

    success = add_material(
    conn,
    material_name,
    cost_price,
    selling_price,
    current_stock
)
    
    if success:
        st.success("✅ Material Added Successfully")
    else:
        st.error("❌ Material Already Exists")

st.header("📋 Current Inventory")
materials = view_materials(conn)

df = pd.DataFrame(
    materials,
    columns=[
        "ID",
        "Material",
        "Cost Price",
        "Selling Price",
        "Current Stock"
    ]
)

st.write(f"Total Materials : {len(df)}")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True   
)

st.header("📥 Stock In")

material_options = {}

for row in materials:
    material_id = row[0]
    material_name = row[1]

    material_options[material_name] = material_id

selected_material = st.selectbox(
    "Select Material",
    list(material_options.keys())
)

stock_quantity = st.number_input(
    "Quantity",
    min_value=1,
    step=1
)

if st.button("Stock In"):

    material_id = material_options[selected_material]

    stock_in(
        conn,
        material_id,
        stock_quantity
    )

    st.success("✅ Stock Updated Successfully")

    st.rerun()

st.header("📤 Stock Out")

selected_material_out = st.selectbox(
    "Select Material",
    list(material_options.keys()),
    key="stock_out"
)

stock_out_quantity = st.number_input(
    "Quantity",
    min_value=1,
    step=1,
    key="stock_out_quantity"
)

if st.button("Stock Out"):

    material_id = material_options[selected_material_out]

    success = stock_out(
        conn,
        material_id,
        stock_out_quantity
    )

    if success:
        st.success("✅ Stock Updated Successfully")
        st.rerun()

    else:
        st.error("❌ Not Enough Stock")

st.header("📋 Transaction History")

transactions = view_transactions(conn)

df_transactions = pd.DataFrame(
    transactions,
    columns=[
        "Transaction ID",
        "Material",
        "Type",
        "Quantity",
        "Profit",
        "Date"
    ]
)

st.dataframe(
    df_transactions,
    use_container_width=True,
    hide_index=True
)

st.header("📊 Dashboard")

summary = dashboard_summary(conn)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("📦 Total Materials", summary["total_materials"])

with col2:
    st.metric("📦 Total Stock", summary["total_stock"])

with col3:
    st.metric("💰 Total Profit", f"₹ {summary['total_profit']:.2f}")

col4, col5, col6 = st.columns(3)

with col4:
    st.metric("📥 Stock In", summary["stock_in"])

with col5:
    st.metric("📤 Stock Out", summary["stock_out"])

with col6:
    st.metric("💵 Inventory Value", f"₹ {summary['inventory_value']:.2f}")