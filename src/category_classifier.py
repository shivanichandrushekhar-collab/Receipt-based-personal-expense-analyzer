
import ast
import re


def classify_expense(merchant, items=None):
    merchant = str(merchant or "").lower()

    # Convert extracted items into readable text
    if isinstance(items, str):
        try:
            items = ast.literal_eval(items)
        except (ValueError, SyntaxError):
            pass

    if isinstance(items, list):
        item_text = " ".join(
            str(item.get("description", "")) if isinstance(item, dict)
            else str(item)
            for item in items
        ).lower()
    else:
        item_text = str(items or "").lower()

    text = re.sub(r"[^a-z0-9 ]", " ", merchant + " " + item_text)
    text = " ".join(text.split())

    # Merchant-based classification
    if any(x in merchant for x in [
        "mcdonald", "restaurant", "restoran", "bistro",
        "warakuya", "roasted delights", "cafe"
    ]):
        return "Food"

    if any(x in merchant for x in [
        "book talk", "stationery", "teo heng", "school"
    ]):
        return "Education"

    if any(x in merchant for x in [
        "shell", "petronas", "petrol", "fuel", "motor"
    ]):
        return "Transport"

    if any(x in merchant for x in [
        "pharmacy", "hospital", "clinic", "medical"
    ]):
        return "Healthcare"

    if any(x in merchant for x in [
        "hardware", "machinery", "mr d.i.y", "mr diy",
        "indah gift", "home deco", "lightroom gallery"
    ]):
        return "Shopping"

    # Item-based classification
    rules = {
        "Food": [
            "rice", "chicken", "pork", "meat", "vegetable",
            "fruit", "bread", "milk", "tea", "coffee",
            "burger", "pizza", "noodle", "udon", "salmon",
            "makanan", "yoghurt", "tempura"
        ],
        "Education": [
            "book", "pen", "pencil", "ruler", "notebook",
            "school bag", "stationery", "foolscap", "paper"
        ],
        "Transport": [
            "petrol", "diesel", "fuel", "engine oil",
            "tyre", "tire", "motor tube"
        ],
        "Healthcare": [
            "medicine", "tablet", "vitamin", "medical"
        ],
        "Shopping": [
            "lamp", "gift", "decoration", "clothes", "shirt",
            "shoes", "plastic", "chopping board", "garbage bag",
            "handkerchief", "tape", "glue", "soap", "shampoo",
            "light", "led", "sprayer"
        ],
        "Hardware & Maintenance": [
            "wrench", "grease", "spanner", "screw", "drill",
            "adaptor", "cutting disc", "starter handle",
            "repair", "machinery", "tool"
        ]
    }

    scores = {}
    for category, keywords in rules.items():
        scores[category] = sum(
            1 for keyword in keywords
            if keyword in text
        )

    best_category = max(scores, key=scores.get)

    if scores[best_category] > 0:
        return best_category

    return "Others"
