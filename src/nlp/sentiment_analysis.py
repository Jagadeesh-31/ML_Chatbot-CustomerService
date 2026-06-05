import re


class SentimentAnalyzer:
    positive_words = {
        "good", "great", "excellent", "amazing", "love", "helpful", "happy",
        "thanks", "thank", "nice", "perfect", "fast", "satisfied"
    }
    negative_words = {
        "bad", "terrible", "poor", "angry", "late", "failed", "broken",
        "refund", "complaint", "disappointed", "slow", "wrong", "not", "issue"
    }

    def analyze_textblob(self, text):
        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            return {
                "polarity": round(float(blob.sentiment.polarity), 3),
                "subjectivity": round(float(blob.sentiment.subjectivity), 3)
            }
        except Exception:
            return self._lexicon_score(text)

    def _lexicon_score(self, text):
        words = re.findall(r"[a-z]+", text.lower())
        if not words:
            return {"polarity": 0.0, "subjectivity": 0.0}
        positives = sum(word in self.positive_words for word in words)
        negatives = sum(word in self.negative_words for word in words)
        polarity = (positives - negatives) / max(positives + negatives, 1)
        subjectivity = min((positives + negatives) / len(words), 1.0)
        return {"polarity": round(polarity, 3), "subjectivity": round(subjectivity, 3)}

    def analyze_transformer(self, text):
        return self.analyze_textblob(text)

    def analyze(self, text):
        score = self.analyze_textblob(text)
        polarity = score["polarity"]
        if polarity > 0.1:
            label = "positive"
        elif polarity < -0.1:
            label = "negative"
        else:
            label = "neutral"
        severity = "high" if abs(polarity) >= 0.6 else "normal"
        return {**score, "label": label, "severity": severity}

    def get_sentiment_response(self, sentiment, severity="normal"):
        if sentiment == "positive":
            return "Thank you! We appreciate your feedback."
        if sentiment == "negative" and severity == "high":
            return "I am sorry. I can escalate this to support if needed."
        if sentiment == "negative":
            return "I am sorry about that. How can I help fix it?"
        return "How can I assist further?"
