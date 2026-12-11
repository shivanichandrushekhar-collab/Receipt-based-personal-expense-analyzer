
import os
import json
import re
import google.generativeai as genai

from PIL import Image
from dotenv import load_dotenv

from src.receipt_schema import ReceiptData

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from .env file"
    )

# Configure Gemini AI
genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(
    "gemini-3.5-flash-lite",
    generation_config={
        "response_mime_type": "application/json"
    }
)


def extract_receipt(image_path):

    try:
        # Check image
        if not os.path.exists(image_path):
            raise FileNotFoundError(
                "Receipt image not found"
            )

        # Open image
        with Image.open(image_path) as img:
            image = img.convert("RGB")

        # Extraction prompt
        prompt = """
        You are an intelligent receipt extraction system.

        Extract the following details:

        1. Merchant name
        2. Receipt number
        3. Date
        4. Total amount
        5. Purchased items
        6. Quantity
        7. Unit price
        8. Item amount

        Return only valid JSON.

        Use this format:

        {
            "merchant_name": "",
            "receipt_number": "",
            "date": "",
            "total_amount": 0,
            "items": [
                {
                    "description": "",
                    "quantity": 0,
                    "unit_price": 0,
                    "amount": 0
                }
            ]
        }

        Rules:
        - Do not guess missing information.
        - Use null for missing values.
        - Extract the actual final receipt total.
        - Do not include tax twice.
        - Return JSON only.
        """

        # Send image to Gemini
        response = model.generate_content(
            [prompt, image]
        )

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response"
            )

        result = response.text.strip()

        # Remove Markdown formatting if present
        result = re.sub(
            r"^```(?:json)?\s*",
            "",
            result
        )

        result = re.sub(
            r"\s*```$",
            "",
            result
        )

        result = result.strip()

        # Convert JSON into Python dictionary
        data = json.loads(result)

        if not isinstance(data, dict):
            raise ValueError(
                "Invalid receipt JSON format"
            )

        # Validate using Pydantic
        receipt = ReceiptData(**data)

        return receipt

    except Exception as e:
        print(
            "Receipt extraction error:",
            str(e)
        )
        raise
