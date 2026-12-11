

from pathlib import Path

from src.extract_receipt import extract_receipt

# Dataset folder
DATASET_FOLDER = Path("dataset/data")


def test_receipt():

    if not DATASET_FOLDER.exists():
        print("Dataset folder not found!")
        return

    # Find receipt images
    images = []

    for extension in ["*.jpg", "*.jpeg", "*.png"]:
        images.extend(DATASET_FOLDER.glob(extension))

    if not images:
        print("No receipt images found!")
        return

    # Select first receipt
    image = sorted(images)[0]

    print("Testing receipt:", image.name)

    try:

        receipt = extract_receipt(str(image))

        print("\nEXTRACTED RECEIPT DATA:")

        if hasattr(receipt, "model_dump_json"):
            print(receipt.model_dump_json(indent=4))
        else:
            print(receipt)

        print("\nReceipt extraction successful!")

    except Exception as error:

        print("\nERROR:", error)


if __name__ == "__main__":
    test_receipt()
