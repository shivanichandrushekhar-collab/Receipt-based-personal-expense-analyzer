
import pandas as pd
import os

# File paths
ai_file = "extracted_data/receipts.csv"
actual_file = "extracted_data/actual_data.csv"

# Check files
import pandas as pd
import os

# File paths
ai_file = "extracted_data/receipts.csv"
actual_file = "extracted_data/actual_data.csv"

# Check files
if not os.path.exists(ai_file) or not os.path.exists(actual_file):
    print("CSV files not found! Check extracted_data folder.")
    raise SystemExit

# Read CSV files
ai = pd.read_csv(ai_file, dtype={"image_name": str})
actual = pd.read_csv(actual_file, dtype={"image_name": str})

# Clean column names
ai.columns = ai.columns.str.strip()
actual.columns = actual.columns.str.strip()

# Check required columns
ai_required = ["image_name", "merchant_name", "total"]
actual_required = ["image_name", "actual_merchant", "actual_total"]

if not all(col in ai.columns for col in ai_required):
    print("Required columns missing in receipts.csv")
    raise SystemExit

if not all(col in actual.columns for col in actual_required):
    print("Required columns missing in actual_data.csv")
    raise SystemExit

# Clean filenames
ai = ai.dropna(subset=["image_name"])
actual = actual.dropna(subset=["image_name"])

ai["image_name"] = ai["image_name"].str.strip()
actual["image_name"] = actual["image_name"].str.strip()

ai = ai[ai["image_name"] != ""]
actual = actual[actual["image_name"] != ""]

# Merge matching receipts
df = actual.merge(
    ai[["image_name", "merchant_name", "total"]],
    on="image_name",
    how="inner"
)

if df.empty:
    print("No matching receipts found!")
    print("Check image_name values in both CSV files.")
    raise SystemExit

# Clean merchant names
def clean_name(value):
    if pd.isna(value):
        return ""
    return str(value).strip().lower()

df["merchant_correct"] = (
    df["actual_merchant"].apply(clean_name)
    == df["merchant_name"].apply(clean_name)
)

# Convert amounts to numbers
df["actual_total"] = pd.to_numeric(
    df["actual_total"], errors="coerce"
)

df["total"] = pd.to_numeric(
    df["total"], errors="coerce"
)

# Compare amounts
valid_amounts = df.dropna(
    subset=["actual_total", "total"]
).copy()

valid_amounts["amount_correct"] = (
    (valid_amounts["actual_total"] -
     valid_amounts["total"]).abs() <= 0.01
)

# Calculate accuracy
merchant_accuracy = (
    df["merchant_correct"].mean() * 100
)

if not valid_amounts.empty:
    amount_accuracy = (
        valid_amounts["amount_correct"].mean() * 100
    )
else:
    amount_accuracy = 0

total_correct = (
    df["merchant_correct"].sum()
    + valid_amounts["amount_correct"].sum()
)

total_checked = len(df) + len(valid_amounts)

overall_accuracy = (
    total_correct / total_checked * 100
    if total_checked > 0 else 0
)

# Display results
print("\n========== ACCURACY RESULTS ==========")
print("Receipts matched:", len(df))
print(f"Merchant Accuracy: {merchant_accuracy:.2f}%")
print(f"Amount Accuracy: {amount_accuracy:.2f}%")
print(f"Overall Field Accuracy: {overall_accuracy:.2f}%")

# Save results
os.makedirs("extracted_data", exist_ok=True)

df.to_csv(
    "extracted_data/accuracy_results.csv",
    index=False
)

print("\nAccuracy results saved successfully!")

if not os.path.exists(ai_file) or not os.path.exists(actual_file):
    print("CSV files not found! Check extracted_data folder.")
    raise SystemExit

# Read CSV files
ai = pd.read_csv(ai_file, dtype={"image_name": str})
actual = pd.read_csv(actual_file, dtype={"image_name": str})

# Clean column names
ai.columns = ai.columns.str.strip()
actual.columns = actual.columns.str.strip()

# Check required columns
ai_required = ["image_name", "merchant_name", "total"]
actual_required = ["image_name", "actual_merchant", "actual_total"]

if not all(col in ai.columns for col in ai_required):
    print("Required columns missing in receipts.csv")
    raise SystemExit

if not all(col in actual.columns for col in actual_required):
    print("Required columns missing in actual_data.csv")
    raise SystemExit

# Clean filenames
ai = ai.dropna(subset=["image_name"])
actual = actual.dropna(subset=["image_name"])

ai["image_name"] = ai["image_name"].str.strip()
actual["image_name"] = actual["image_name"].str.strip()

ai = ai[ai["image_name"] != ""]
actual = actual[actual["image_name"] != ""]

# Merge matching receipts
df = actual.merge(
    ai[["image_name", "merchant_name", "total"]],
    on="image_name",
    how="inner"
)

if df.empty:
    print("No matching receipts found!")
    print("Check image_name values in both CSV files.")
    raise SystemExit

# Clean merchant names
def clean_name(value):
    if pd.isna(value):
        return ""
    return str(value).strip().lower()

df["merchant_correct"] = (
    df["actual_merchant"].apply(clean_name)
    == df["merchant_name"].apply(clean_name)
)

# Convert amounts to numbers
df["actual_total"] = pd.to_numeric(
    df["actual_total"], errors="coerce"
)

df["total"] = pd.to_numeric(
    df["total"], errors="coerce"
)

# Compare amounts
valid_amounts = df.dropna(
    subset=["actual_total", "total"]
).copy()

valid_amounts["amount_correct"] = (
    (valid_amounts["actual_total"] -
     valid_amounts["total"]).abs() <= 0.01
)

# Calculate accuracy
merchant_accuracy = (
    df["merchant_correct"].mean() * 100
)

if not valid_amounts.empty:
    amount_accuracy = (
        valid_amounts["amount_correct"].mean() * 100
    )
else:
    amount_accuracy = 0

total_correct = (
    df["merchant_correct"].sum()
    + valid_amounts["amount_correct"].sum()
)

total_checked = len(df) + len(valid_amounts)

overall_accuracy = (
    total_correct / total_checked * 100
    if total_checked > 0 else 0
)

# Display results
print("\n========== ACCURACY RESULTS ==========")
print("Receipts matched:", len(df))
print(f"Merchant Accuracy: {merchant_accuracy:.2f}%")
print(f"Amount Accuracy: {amount_accuracy:.2f}%")
print(f"Overall Field Accuracy: {overall_accuracy:.2f}%")

# Save results
os.makedirs("extracted_data", exist_ok=True)

df.to_csv(
    "extracted_data/accuracy_results.csv",
    index=False
)

print("\nAccuracy results saved successfully!")
