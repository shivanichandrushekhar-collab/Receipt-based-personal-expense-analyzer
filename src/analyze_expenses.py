
import pandas as pd
from pathlib import Path

CSV_FILE = Path("extracted_data/receipts.csv")


def analyze_expenses():

    if not CSV_FILE.exists():
        print("Receipts CSV file not found!")
        return

    try:
        
        df = pd.read_csv(CSV_FILE)
    except Exception as e:
        print("Error reading CSV:", e)
        return

    # Check required column
    if "total" not in df.columns:
        print("Total column not found in CSV!")
        return

    # Convert total into numeric values
    df["total"] = pd.to_numeric(
        df["total"], errors="coerce"
    )

    # Remove invalid totals
    df = df.dropna(subset=["total"])

    if df.empty:
        print("No valid receipt totals found!")
        return

    print("\n========== EXPENSE ANALYSIS ==========")

    # Total spending
    print("\nTotal Spending:", round(df["total"].sum(), 2))

    # Average spending
    print("Average Receipt Amount:", round(df["total"].mean(), 2))

    # Highest expense
    print("Highest Receipt:", round(df["total"].max(), 2))

    # Lowest expense
    print("Lowest Receipt:", round(df["total"].min(), 2))

    # Total receipts
    print("Total Receipts:", len(df))

    # Merchant-wise expenses
    if "merchant_name" in df.columns:
        print("\nMerchant-wise Expenses:")

        print(
            df.groupby("merchant_name", dropna=False)["total"]
            .sum()
            .sort_values(ascending=False)
        )

    # Create summary
    summary = {
        "total_spending": round(float(df["total"].sum()), 2),
        "average_expense": round(float(df["total"].mean()), 2),
        "highest_expense": round(float(df["total"].max()), 2),
        "lowest_expense": round(float(df["total"].min()), 2),
        "total_receipts": int(len(df))
    }

    # Save summary
    output_file = Path("extracted_data/expense_summary.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    pd.Series(summary).to_json(
        output_file,
        indent=4
    )

    print("\nSummary saved successfully:", output_file)


if __name__ == "__main__":
    analyze_expenses()
