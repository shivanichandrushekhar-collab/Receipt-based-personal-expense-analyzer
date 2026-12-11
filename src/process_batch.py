

import json
import time
from pathlib import Path

import pandas as pd

from src.extract_receipt import extract_receipt


DATASET_FOLDER = Path("dataset/data")
JSON_FOLDER = Path("extracted_data/json")
CSV_FILE = Path("extracted_data/receipts.csv")
ERROR_FILE = Path("extracted_data/errors.txt")

# Process 5 receipts
MAX_RECEIPTS = 5


def main():

    # Create folders
    JSON_FOLDER.mkdir(parents=True, exist_ok=True)
    CSV_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Find receipt images
    images = []

    for extension in ["*.jpg", "*.jpeg", "*.png"]:
        images.extend(DATASET_FOLDER.glob(extension))

    images = sorted(images)[:MAX_RECEIPTS]

    if not images:
        print("No receipt images found!")
        print("Check dataset/data folder.")
        return

    successful = []
    failed = []

    print("\nTotal receipts found:", len(images))

    # Process receipts
    for index, image_path in enumerate(images, start=1):

        print(
            f"\nProcessing {index}/{len(images)}: "
            f"{image_path.name}"
        )

        try:

            receipt = extract_receipt(str(image_path))

            if hasattr(receipt, "model_dump"):
                receipt_data = receipt.model_dump()
            else:
                receipt_data = receipt

            # Save individual JSON
            json_path = JSON_FOLDER / (
                image_path.stem + ".json"
            )

            with open(
                json_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    receipt_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            # Save CSV record
            successful.append({
                "image_name": image_path.name,
                "merchant_name": receipt_data.get(
                    "merchant_name", "Unknown"
                ),
                "receipt_number": receipt_data.get(
                    "receipt_number"
                ),
                "date": receipt_data.get("date"),
                "total": receipt_data.get(
                    "total_amount", 0
                ),
                "items": json.dumps(
                    receipt_data.get("items", []),
                    ensure_ascii=False
                )
            })

            print("SUCCESS!")

        except Exception as error:

            failed.append({
                "image_name": image_path.name,
                "error": str(error)
            })

            print("FAILED:", error)

        # Avoid excessive API requests
        time.sleep(2)

    # Save successful records
    if successful:

        df = pd.DataFrame(successful)

        df.to_csv(
            CSV_FILE,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nCSV saved:", CSV_FILE)

    # Save failed records
    with open(
        ERROR_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for item in failed:

            file.write(
                f"{item['image_name']}: "
                f"{item['error']}\n"
            )

    # Final report
    print("\n========== BATCH COMPLETE ==========")

    print("Total receipts:", len(images))
    print("Successful:", len(successful))
    print("Failed:", len(failed))


if __name__ == "__main__":
    main()
