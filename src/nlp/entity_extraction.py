import re


class EntityExtractor:
    def __init__(self):
        self.order_pattern = re.compile(r"(?:order\s*)?#?\b\d{6,10}\b", re.IGNORECASE)
        self.price_pattern = re.compile(r"(?:Rs\.?|INR|\$)\s?\d+(?:,\d{3})*(?:\.\d{1,2})?|\b\d+(?:\.\d{1,2})?\s?(?:dollars|rupees)\b", re.IGNORECASE)
        self.date_pattern = re.compile(r"\b(today|tomorrow|yesterday|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b", re.IGNORECASE)
        self.quantity_pattern = re.compile(r"\b\d+\s?(?:pcs|pieces|items|units)\b", re.IGNORECASE)

    def extract_entities(self, text):
        entities = []
        for match in self.order_pattern.finditer(text):
            entities.append({"type": "ORDER_ID", "text": match.group().strip()})
        for match in self.price_pattern.finditer(text):
            entities.append({"type": "MONEY", "text": match.group().strip()})
        for match in self.date_pattern.finditer(text):
            entities.append({"type": "DATE", "text": match.group().strip()})
        for match in self.quantity_pattern.finditer(text):
            entities.append({"type": "QUANTITY", "text": match.group().strip()})
        return entities

    def extract_product_info(self, text):
        products = []
        lowered = text.lower()
        product_words = ["laptop", "phone", "shirt", "headphones", "keyboard", "mouse", "chair", "desk", "monitor"]
        for word in product_words:
            if word in lowered:
                products.append(word)
        return {
            "products": products,
            "prices": [entity["text"] for entity in self.extract_entities(text) if entity["type"] == "MONEY"],
            "quantities": [entity["text"] for entity in self.extract_entities(text) if entity["type"] == "QUANTITY"]
        }

    def extract_dates(self, text):
        return [entity["text"] for entity in self.extract_entities(text) if entity["type"] == "DATE"]

    def get_all_entities(self, text):
        return {
            "entities": self.extract_entities(text),
            "product_info": self.extract_product_info(text),
            "dates": self.extract_dates(text)
        }
