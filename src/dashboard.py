import os
import uuid
import hashlib
import pandas as pd
import streamlit as st
import plotly.express as px

from src.extract_receipt import extract_receipt
from src.category_classifier import classify_expense


# ---------------------------------
# PAGE SETTINGS
# ---------------------------------

st.set_page_config(
    page_title="Expense Analyzer",
    page_icon="🧾",
    layout="wide"
)

st.title("🧾 Receipt-Based Personal Expense Analyzer")


# ---------------------------------
# FOLDERS AND FILES
# ---------------------------------

UPLOAD_FOLDER = "uploaded_receipts"
DATA_FOLDER = "extracted_data"
CSV_PATH = os.path.join(DATA_FOLDER, "receipts.csv")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)


# ---------------------------------
# LOAD AND SAVE DATA
# ---------------------------------

def load_data():
    if os.path.exists(CSV_PATH):
        try:
            return pd.read_csv(CSV_PATH)
        except Exception:
            return pd.DataFrame()

    return pd.DataFrame()


def save_data(df):
    df.to_csv(CSV_PATH, index=False)


def get_image_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "current_receipts" not in st.session_state:
    st.session_state.current_receipts = load_data()

if "display_mode" not in st.session_state:
    st.session_state.display_mode = "history"


# ---------------------------------
# SIDEBAR CONTROLS
# ---------------------------------

st.sidebar.header("Receipt Management")

if st.sidebar.button("Show All Saved Receipts", use_container_width=True):
    st.session_state.current_receipts = load_data()
    st.session_state.display_mode = "history"
    st.rerun()

if st.sidebar.button("Clear Current Display", use_container_width=True):
    st.session_state.current_receipts = pd.DataFrame()
    st.session_state.display_mode = "empty"
    st.rerun()

st.sidebar.divider()

st.sidebar.subheader("Delete All Saved Records")

confirm_delete = st.sidebar.checkbox(
    "I want to permanently delete all saved receipt records"
)

if st.sidebar.button(
    "Delete All Saved Records",
    disabled=not confirm_delete,
    use_container_width=True
):
    if os.path.exists(CSV_PATH):
        os.remove(CSV_PATH)

    st.session_state.current_receipts = pd.DataFrame()
    st.session_state.display_mode = "empty"

    st.sidebar.success("All saved records deleted.")
    st.rerun()


# ---------------------------------
# UPLOAD RECEIPTS
# ---------------------------------

st.subheader("📤 Upload Your Receipts")

uploaded_files = st.file_uploader(
    "Choose receipt images",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

if uploaded_files:
    st.write(f"Selected receipts: {len(uploaded_files)}")

    if st.button("Extract All Receipts", type="primary"):

        newly_processed = []
        progress = st.progress(0)

        for index, uploaded_file in enumerate(uploaded_files):

            try:
                file_bytes = uploaded_file.getvalue()
                image_hash = get_image_hash(file_bytes)

                # Check previously saved receipts
                all_saved = load_data()

                if (
                    not all_saved.empty
                    and "image_hash" in all_saved.columns
                ):
                    existing_hashes = (
                        all_saved["image_hash"]
                        .fillna("")
                        .astype(str)
                        .tolist()
                    )

                    if image_hash in existing_hashes:
                        st.warning(
                            f"{uploaded_file.name} is already saved. Skipped."
                        )
                        progress.progress((index + 1) / len(uploaded_files))
                        continue

                # Save uploaded image
                extension = os.path.splitext(uploaded_file.name)[1]
                image_name = f"{uuid.uuid4().hex}{extension}"
                image_path = os.path.join(UPLOAD_FOLDER, image_name)

                with open(image_path, "wb") as image_file:
                    image_file.write(file_bytes)

                # Extract receipt information
                data = extract_receipt(image_path)

                if hasattr(data, "model_dump"):
                    data = data.model_dump()

                if not isinstance(data, dict):
                    st.error(
                        f"Could not read {uploaded_file.name}."
                    )
                    progress.progress((index + 1) / len(uploaded_files))
                    continue

                # Receipt details
                merchant = data.get("merchant_name") or "Unknown"
                items = data.get("items") or []

                total_raw = data.get("total_amount")

                if total_raw is None or str(total_raw).strip() == "":
                    total_raw = data.get("total", 0)

                total = pd.to_numeric(
                    total_raw,
                    errors="coerce"
                )

                if pd.isna(total):
                    total = 0.0

                # Categorize expense
                category = classify_expense(merchant, items)

                # Convert items to readable text
                if isinstance(items, list):
                    items_text = ", ".join(
                        str(item.get("description", item))
                        if isinstance(item, dict)
                        else str(item)
                        for item in items
                    )
                else:
                    items_text = str(items)

                # Create receipt record
                new_record = {
                    "image_name": uploaded_file.name,
                    "merchant_name": merchant,
                    "receipt_number": data.get("receipt_number", ""),
                    "date": data.get("date", ""),
                    "time": data.get("time", ""),
                    "items": str(items),
                    "subtotal": data.get("subtotal", 0),
                    "tax": data.get("tax", 0),
                    "total": total,
                    "total_amount": total,
                    "currency": data.get("currency", ""),
                    "category": category,
                    "items_text": items_text,
                    "image_hash": image_hash
                }

                newly_processed.append(new_record)

                # Save permanently without deleting old records
                all_saved = load_data()

                updated_data = pd.concat(
                    [
                        all_saved,
                        pd.DataFrame([new_record])
                    ],
                    ignore_index=True
                )

                save_data(updated_data)

                st.success(
                    f"Successfully processed: {uploaded_file.name}"
                )

            except Exception as error:
                st.error(
                    f"Error processing {uploaded_file.name}: {error}"
                )

            progress.progress((index + 1) / len(uploaded_files))

        # Show ONLY the latest uploaded receipts
        if newly_processed:
            st.session_state.current_receipts = pd.DataFrame(
                newly_processed
            )

            st.session_state.display_mode = "latest_upload"

            st.success(
                f"{len(newly_processed)} new receipt(s) processed successfully!"
            )

            st.rerun()

        else:
            st.warning("No new receipts were processed.")


# ---------------------------------
# DISPLAY CURRENT RECEIPTS
# ---------------------------------

st.divider()
st.header("📊 Expense Dashboard")

if st.session_state.display_mode == "latest_upload":
    st.info("Showing only receipts from your latest upload.")

elif st.session_state.display_mode == "history":
    st.info("Showing all previously saved receipts.")

df = st.session_state.current_receipts.copy()


if df.empty:

    st.warning("No receipts to display. Please upload a receipt.")

else:

    # ---------------------------------
    # SUMMARY
    # ---------------------------------

    if "total_amount" in df.columns:
        df["total_amount"] = pd.to_numeric(
            df["total_amount"],
            errors="coerce"
        ).fillna(0)
    else:
        df["total_amount"] = 0

    total_expense = df["total_amount"].sum()
    total_receipts = len(df)

    total_categories = (
        df["category"].nunique()
        if "category" in df.columns
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Expense", f"{total_expense:.2f}")
    col2.metric("Total Receipts", total_receipts)
    col3.metric("Expense Categories", total_categories)

    st.divider()

    # ---------------------------------
    # RECEIPT DETAILS
    # ---------------------------------

    st.subheader("🧾 Receipt Details")

    display_columns = [
        "merchant_name",
        "receipt_number",
        "date",
        "time",
        "total_amount",
        "category",
        "items_text"
    ]

    available_columns = [
        col for col in display_columns
        if col in df.columns
    ]

    st.dataframe(
        df[available_columns],
        use_container_width=True,
        hide_index=True
    )

    # ---------------------------------
    # CATEGORY-WISE EXPENSE
    # ---------------------------------

    st.subheader("📌 Expense by Category")

    if "category" in df.columns:

        category_data = (
            df.groupby("category")["total_amount"]
            .sum()
            .reset_index()
        )

        if not category_data.empty:

            fig = px.pie(
                category_data,
                names="category",
                values="total_amount",
                title="Category-wise Expense Distribution",
                hole=0.4
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------------------------
    # MERCHANT-WISE EXPENSE
    # ---------------------------------

    st.subheader("🏪 Merchant-wise Expense")

    if "merchant_name" in df.columns:

        merchant_data = (
            df.groupby("merchant_name")["total_amount"]
            .sum()
            .reset_index()
            .sort_values(
                by="total_amount",
                ascending=False
            )
        )

        fig = px.bar(
            merchant_data,
            x="merchant_name",
            y="total_amount",
            title="Expense by Merchant",
            text_auto=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ---------------------------------
    # MONTHLY EXPENSE
    # ---------------------------------

    st.subheader("📅 Monthly Expense")

    if "date" in df.columns:

        df["parsed_date"] = pd.to_datetime(
            df["date"],
            errors="coerce",
            dayfirst=True
        )

        monthly_data = df.dropna(
            subset=["parsed_date"]
        ).copy()

        if not monthly_data.empty:

            monthly_data["month"] = (
                monthly_data["parsed_date"]
                .dt.to_period("M")
                .astype(str)
            )

            monthly_expense = (
                monthly_data.groupby("month")["total_amount"]
                .sum()
                .reset_index()
            )

            fig = px.bar(
                monthly_expense,
                x="month",
                y="total_amount",
                title="Monthly Expense Analysis",
                text_auto=True
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:
            st.info("No valid receipt dates available for monthly analysis.")

