import pandas as pd
import streamlit as st
import plotly.express as px
import json
import uuid
from pathlib import Path

from src.extract_receipt import extract_receipt

st.set_page_config(
    page_title="Personal Expense Analyzer",
    page_icon="🧾",
    layout="wide"
)

st.title("🧾 Receipt-Based Personal Expense Analyzer")

# --------------------------------
# 1. UPLOAD RECEIPTS
# --------------------------------

st.header("Upload Receipts")

uploaded_files = st.file_uploader(
    "Choose your receipts",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

if uploaded_files:

    st.success(f"{len(uploaded_files)} receipt(s) selected")

    for uploaded_file in uploaded_files:
        st.image(
            uploaded_file,
            caption=uploaded_file.name,
            width=300
        )

    if st.button("Extract Receipt Details"):

        upload_folder = Path("uploaded_receipts")
        upload_folder.mkdir(exist_ok=True)

        for uploaded_file in uploaded_files:

            try:
                image_path = upload_folder / (
                    str(uuid.uuid4()) + "_" +
                    Path(uploaded_file.name).name
                )

                with open(image_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                with st.spinner(
                    f"Processing {uploaded_file.name}..."
                ):

                    receipt = extract_receipt(str(image_path))

                if hasattr(receipt, "model_dump"):
                    receipt_data = receipt.model_dump()
                else:
                    receipt_data = receipt

                json_path = image_path.with_suffix(".json")

                with open(
                    json_path, "w", encoding="utf-8"
                ) as f:
                    json.dump(
                        receipt_data,
                        f,
                        indent=4,
                        default=str
                    )

                st.success(
                    f"{uploaded_file.name} extracted successfully!"
                )

                st.subheader("Extracted Receipt Details")
                st.json(receipt_data)

            except Exception as e:
                st.error(
                    f"Failed to process {uploaded_file.name}: {e}"
                )

# --------------------------------
# 2. LOAD EXPENSE DATA
# --------------------------------

st.header("Expense Analysis")

csv_path = Path("extracted_data/categorized_receipts.csv")

if csv_path.exists():

    category_df = pd.read_csv(csv_path)

    if not category_df.empty:

        # --------------------------------
        # 3. CATEGORY-WISE EXPENSE CHART
        # --------------------------------

        st.subheader("Category-wise Expense Distribution")

        if {"Category", "total"}.issubset(category_df.columns):

            category_spending = (
                category_df.groupby("Category")["total"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_spending,
                names="Category",
                values="total",
                title="Category-wise Expense Distribution",
                hole=0.4
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.warning("Category or total column is missing.")

        # --------------------------------
        # 4. MONTHLY EXPENSE ANALYSIS
        # --------------------------------

        st.subheader("Monthly Expense Analysis")

        if {"date", "total"}.issubset(category_df.columns):

            category_df["date"] = pd.to_datetime(
                category_df["date"],
                errors="coerce"
            )

            category_df["Month"] = (
                category_df["date"].dt.strftime("%Y-%m")
            )

            monthly_spending = (
                category_df.dropna(subset=["Month"])
                .groupby("Month")["total"]
                .sum()
                .reset_index()
            )

            fig_month = px.bar(
                monthly_spending,
                x="Month",
                y="total",
                title="Monthly Expense Analysis",
                labels={
                    "total": "Total Spending",
                    "Month": "Month"
                }
            )

            st.plotly_chart(
                fig_month,
                use_container_width=True
            )

        else:
            st.warning("Date or total column is missing.")

    else:
        st.info("No expense records found in the CSV file.")

else:
    st.warning(
        "Categorized receipts CSV not found. "
        "Please run your expense categorization program first."
    )
