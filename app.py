import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Sales Tracking System", layout="wide")

FILE = "sales.csv"

columns = ["Product", "Cost", "Selling", "Stock", "Sold", "Remaining"]

# Create CSV if not exists
if not os.path.exists(FILE):
    pd.DataFrame(columns=columns).to_csv(FILE, index=False)

# Load CSV
try:
    df = pd.read_csv(FILE)
except:
    df = pd.DataFrame(columns=columns)

# Fix structure
if any(col not in df.columns for col in columns):
    df = pd.DataFrame(columns=columns)
    df.to_csv(FILE, index=False)

df = pd.read_csv(FILE).dropna(how="all")

# Convert numeric columns
numeric_columns = ["Cost", "Selling", "Stock", "Sold", "Remaining"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna()

if not df.empty:
    df[numeric_columns[:2]] = df[numeric_columns[:2]].astype(float)
    df[numeric_columns[2:]] = df[numeric_columns[2:]].astype(int)

# ---------------- TITLE ---------------- #

st.title("📊 Sales Tracking & Profit Analysis System")
st.markdown("---")

# ---------------- ADD PRODUCT ---------------- #

st.subheader("➕ Add Product")

col1, col2 = st.columns(2)

with col1:
    product = st.text_input("Product Name")
    cost = st.number_input("Cost Price", min_value=0.0, format="%.2f")
    stock = st.number_input("Total Stock", min_value=1, step=1)

with col2:
    selling = st.number_input("Selling Price", min_value=0.0, format="%.2f")
    sold = st.number_input("Quantity Sold", min_value=0, step=1)

remaining = stock - sold

if st.button("Add Product"):

    if product.strip() == "":
        st.error("Product name is required")

    elif sold > stock:
        st.error("Sold quantity cannot exceed stock")

    elif product in df["Product"].values:
        st.error("Product already exists")

    else:
        df.loc[len(df)] = [
            product,
            float(cost),
            float(selling),
            int(stock),
            int(sold),
            int(remaining)
        ]

        df.to_csv(FILE, index=False)

        st.success("✅ Product added successfully!")

# ---------------- VIEW RECORDS ---------------- #

st.markdown("---")
st.subheader("📋 All Records")

if df.empty:
    st.warning("No records available")
else:
    st.dataframe(df, width="stretch")

# ---------------- SEARCH ---------------- #

st.markdown("---")
st.subheader("🔍 Search Product")

search = st.text_input("Enter product name")

if search:

    result = df[
        df["Product"].str.contains(search, case=False, na=False)
    ]

    if not result.empty:
        st.dataframe(result, width="stretch")
    else:
        st.warning("No product found")

# ---------------- UPDATE ---------------- #

st.markdown("---")
st.subheader("✏️ Update Product")

if not df.empty:

    selected = st.selectbox(
        "Select product to update",
        df["Product"]
    )

    record = df[df["Product"] == selected].iloc[0]

    new_cost = st.number_input(
        "New Cost Price",
        value=float(record["Cost"]),
        format="%.2f"
    )

    new_selling = st.number_input(
        "New Selling Price",
        value=float(record["Selling"]),
        format="%.2f"
    )

    new_stock = st.number_input(
        "New Stock",
        value=int(record["Stock"]),
        step=1
    )

    new_sold = st.number_input(
        "New Sold Quantity",
        value=int(record["Sold"]),
        step=1
    )

    if st.button("Update Product"):

        if new_sold > new_stock:

            st.error("Sold quantity cannot exceed stock")

        else:

            df.loc[
                df["Product"] == selected,
                ["Cost", "Selling", "Stock", "Sold", "Remaining"]
            ] = [
                float(new_cost),
                float(new_selling),
                int(new_stock),
                int(new_sold),
                int(new_stock - new_sold)
            ]

            df.to_csv(FILE, index=False)

            st.success("✅ Product updated successfully!")

# ---------------- DELETE ---------------- #

st.markdown("---")
st.subheader("🗑️ Delete Product")

if not df.empty:

    delete_product = st.selectbox(
        "Select product to delete",
        df["Product"],
        key="delete"
    )

    if st.button("Delete Product"):

        df = df[df["Product"] != delete_product]

        df.to_csv(FILE, index=False)

        st.warning("🗑️ Product deleted successfully!")

# ---------------- ANALYSIS ---------------- #

st.markdown("---")
st.subheader("📈 Sales Analysis")

if not df.empty:

    df["Sales"] = df["Selling"] * df["Sold"]

    df["Profit"] = (
        (df["Selling"] - df["Cost"]) * df["Sold"]
    )

    def profit_status(value):
        return (
            "Profit" if value > 0
            else "Loss" if value < 0
            else "No Profit No Loss"
        )

    df["Status"] = df["Profit"].apply(profit_status)

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    total_stock = df["Stock"].sum()
    total_sold = df["Sold"].sum()
    total_remaining = df["Remaining"].sum()

    most_sold = df.loc[df["Sold"].idxmax()]

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Products", len(df))
    col2.metric("Stock", int(total_stock))
    col3.metric("Sold", int(total_sold))
    col4.metric("Remaining", int(total_remaining))
    col5.metric("Profit", f"{total_profit:.2f}")

    st.markdown("---")

    st.subheader("🏆 Most Sold Product")

    st.success(
        f"{most_sold['Product']} "
        f"(Sold: {int(most_sold['Sold'])})"
    )

    st.subheader("💰 Profit / Loss Analysis")

    st.dataframe(
        df[["Product", "Sales", "Profit", "Status"]],
        width="stretch"
    )

# ---------------- LOW STOCK ---------------- #

st.markdown("---")
st.subheader("📦 Low Stock Analysis")

if not df.empty:

    low_stock = df[df["Remaining"] < 5]

    if not low_stock.empty:
        st.warning("⚠️ Low Stock Products")
        st.dataframe(low_stock, width="stretch")
    else:
        st.success("✅ Stock levels are good")

# ---------------- SALES CHART ---------------- #

st.markdown("---")
st.subheader("📊 Sales Chart")

if not df.empty:
    st.bar_chart(df.set_index("Product")["Sold"])

# ---------------- EXPORT ---------------- #

st.markdown("---")
st.subheader("📥 Export CSV Report")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv,
    file_name="sales_report.csv",
    mime="text/csv"
)

# ---------------- TXT REPORT ---------------- #

st.subheader("📄 Generate TXT Financial Report")

if not df.empty and st.button("Generate TXT Report"):

    report = f"""
===== Financial Report =====

Total Products : {len(df)}
Total Stock : {int(total_stock)}
Total Sold : {int(total_sold)}
Remaining Stock : {int(total_remaining)}
Total Sales : {total_sales:.2f}
Total Profit : {total_profit:.2f}
Most Sold Product : {most_sold['Product']}

=================================
"""

    with open("financial_report.txt", "w") as file:
        file.write(report)

    st.success("✅ TXT Report Generated Successfully!")

# ---------------- FOOTER ---------------- #

st.markdown("---")
st.caption("Shah Newaj Ahshan Mazumder | 2026")