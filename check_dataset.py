
import os
from PIL import Image

# Dataset folder
DATASET_PATH = "dataset/data"

# Get all receipt images
files = [
    f for f in os.listdir(DATASET_PATH)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
]

print("================================")
print(" RECEIPT DATASET INFORMATION")
print("================================")

print("Total receipt images:", len(files))

print("\nFirst 10 receipt details:\n")

for filename in files[:10]:

    image_path = os.path.join(DATASET_PATH, filename)

    img = Image.open(image_path)

    print("Filename:", filename)
    print("Image size:", img.size)
    print("Image format:", img.format)
    print("----------------------------")
