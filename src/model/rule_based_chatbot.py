import json
import random
import re
from pathlib import Path


class RuleBasedChatbot:
    def __init__(self, intents_path, threshold=0.25):
        self.intents_path = Path(intents_path)
        self.threshold = threshold
        self.intents = []
        self.load_intents()

    def load_intents(self):
        data = json.loads(self.intents_path.read_text(encoding="utf-8"))
        self.intents = data["intents"]
        return self.intents

    def _tokens(self, text):
        cleaned = re.sub(r"[^a-z0-9#\s-]", " ", text.lower())
        return {token for token in cleaned.split() if token}

    def calculate_similarity(self, text1, text2):
        tokens1 = self._tokens(text1)
        tokens2 = self._tokens(text2)
        if not tokens1 or not tokens2:
            return 0.0
        return len(tokens1 & tokens2) / len(tokens1 | tokens2)

    def find_matching_intent(self, user_message):
        best_intent = None
        best_score = 0.0
        for intent in self.intents:
            for pattern in intent["patterns"]:
                score = self.calculate_similarity(user_message, pattern)
                if score > best_score:
                    best_intent = intent
                    best_score = score
        if best_intent and best_score >= self.threshold:
            return best_intent, best_score
        return None, best_score

    def get_response(self, intent):
        if not intent:
            return "I did not understand that. Could you rephrase your customer-service question?"
        return random.choice(intent["responses"])

    def chat_details(self, user_message):
        intent, confidence = self.find_matching_intent(user_message)
        return {
            "response": self.get_response(intent),
            "intent": intent["tag"] if intent else "fallback",
            "confidence": round(confidence, 3),
            "model": "rule_based"
        }

    def chat(self, user_message):
        return self.chat_details(user_message)["response"]

    def interactive_chat(self):
        print("Chatbot ready. Type 'quit' to exit.")
        while True:
            message = input("You: ").strip()
            if message.lower() in {"quit", "exit"}:
                print("Bot: Goodbye!")
                break
            print(f"Bot: {self.chat(message)}")
