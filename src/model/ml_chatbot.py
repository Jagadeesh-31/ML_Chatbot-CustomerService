import json
import pickle
import random
from pathlib import Path


class MLChatbot:
    def __init__(self, intents_path):
        self.intents_path = Path(intents_path)
        self.intents = []
        self.pipeline = None
        self.load_intents()

    def load_intents(self):
        data = json.loads(self.intents_path.read_text(encoding="utf-8"))
        self.intents = data["intents"]
        return self.intents

    def prepare_training_data(self):
        patterns = []
        tags = []
        for intent in self.intents:
            for pattern in intent["patterns"]:
                patterns.append(pattern)
                tags.append(intent["tag"])
        return patterns, tags

    def train(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline

        patterns, tags = self.prepare_training_data()
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
            ("classifier", LogisticRegression(max_iter=1000))
        ])
        self.pipeline.fit(patterns, tags)
        return self.pipeline

    def predict_intent(self, message, threshold=0.35):
        if self.pipeline is None:
            self.train()
        probabilities = self.pipeline.predict_proba([message])[0]
        classes = self.pipeline.classes_
        best_index = probabilities.argmax()
        confidence = float(probabilities[best_index])
        if confidence < threshold:
            return "fallback", confidence
        return classes[best_index], confidence

    def get_response(self, intent_tag):
        for intent in self.intents:
            if intent["tag"] == intent_tag:
                return random.choice(intent["responses"])
        return "I did not understand that. Could you rephrase your customer-service question?"

    def chat_details(self, message, threshold=0.35):
        tag, confidence = self.predict_intent(message, threshold)
        return {
            "response": self.get_response(tag),
            "intent": tag,
            "confidence": round(confidence, 3),
            "model": "tfidf_logistic_regression"
        }

    def chat(self, message, threshold=0.35):
        return self.chat_details(message, threshold)["response"]

    def save_model(self, path):
        if self.pipeline is None:
            self.train()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with Path(path).open("wb") as file:
            pickle.dump(self.pipeline, file)

    def load_model(self, path):
        with Path(path).open("rb") as file:
            self.pipeline = pickle.load(file)
        return self.pipeline

    def evaluate(self, test_messages):
        correct = 0
        for message, expected_tag in test_messages:
            tag, _ = self.predict_intent(message)
            correct += int(tag == expected_tag)
        return correct / len(test_messages) if test_messages else 0.0
