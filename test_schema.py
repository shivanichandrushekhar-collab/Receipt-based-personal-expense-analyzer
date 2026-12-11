
from src.receipt_schema import ReceiptData

sample_data = {
    "merchant_name": "Tan Woon Yann",
    "receipt_number": "TD01167104",
    "date": "2018-12-25",
    "time": "20:13:39",

    "items": [
        {
            "description": "KF Modelling Clay",
            "quantity": 1,
            "unit_price": 9.00,
            "amount": 9.00
        }
    ],

    "subtotal": 9.00,
    "tax": None,
    "total": 9.00,
    "currency": "MYR"
}

receipt = ReceiptData(**sample_data)

print("SCHEMA VALIDATION SUCCESSFUL!")

print(receipt.model_dump_json(indent=4))
