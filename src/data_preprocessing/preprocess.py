import json
import re
from collections import Counter
from pathlib import Path


class TextPreprocessor:
    def __init__(self):
        self.word_to_index = {}
        self.index_to_word = {}
        self.stopwords = {
            "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
            "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
            "to", "was", "were", "will", "with", "you", "your", "my", "me"
        }

    def clean_text(self, text):
        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9#.$\s-]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    def tokenize(self, text):
        return self.clean_text(text).split()

    def remove_stopwords(self, tokens):
        return [token for token in tokens if token not in self.stopwords]

    def lemmatize(self, tokens):
        endings = ("ing", "ed", "es", "s")
        lemmas = []
        for token in tokens:
            lemma = token
            for ending in endings:
                if len(token) > len(ending) + 3 and token.endswith(ending):
                    lemma = token[: -len(ending)]
                    break
            lemmas.append(lemma)
        return lemmas

    def preprocess_sentence(self, sentence):
        tokens = self.tokenize(sentence)
        tokens = self.remove_stopwords(tokens)
        return self.lemmatize(tokens)

    def build_vocabulary(self, all_tokens):
        counts = Counter(token for tokens in all_tokens for token in tokens)
        words = ["<PAD>", "<UNK>"] + sorted(counts)
        self.word_to_index = {word: index for index, word in enumerate(words)}
        self.index_to_word = {index: word for word, index in self.word_to_index.items()}
        return self.word_to_index

    def convert_tokens_to_ids(self, tokens):
        unknown = self.word_to_index.get("<UNK>", 1)
        return [self.word_to_index.get(token, unknown) for token in tokens]

    def save_vocab(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(self.word_to_index, indent=2), encoding="utf-8")

    def load_vocab(self, path):
        self.word_to_index = json.loads(Path(path).read_text(encoding="utf-8"))
        self.index_to_word = {index: word for word, index in self.word_to_index.items()}
        return self.word_to_index


class IntentDataPreprocessor:
    def __init__(self, intents_path, max_length=12):
        self.intents_path = Path(intents_path)
        self.max_length = max_length
        self.text = TextPreprocessor()
        self.intents = []
        self.tags = []
        self.tag_to_index = {}

    def load_intents(self):
        data = json.loads(self.intents_path.read_text(encoding="utf-8"))
        self.intents = data["intents"]
        return self.intents

    def extract_data(self):
        if not self.intents:
            self.load_intents()
        patterns = []
        tags = []
        for intent in self.intents:
            for pattern in intent["patterns"]:
                patterns.append(pattern)
                tags.append(intent["tag"])
        self.tags = sorted(set(tags))
        self.tag_to_index = {tag: index for index, tag in enumerate(self.tags)}
        return patterns, tags

    def _pad(self, ids):
        trimmed = ids[: self.max_length]
        return trimmed + [0] * (self.max_length - len(trimmed))

    def get_training_data(self):
        patterns, tags = self.extract_data()
        tokenized = [self.text.preprocess_sentence(pattern) for pattern in patterns]
        self.text.build_vocabulary(tokenized)
        x = [self._pad(self.text.convert_tokens_to_ids(tokens)) for tokens in tokenized]
        y = [self.tag_to_index[tag] for tag in tags]
        return {
            "X": x,
            "y": y,
            "vocab_size": len(self.text.word_to_index),
            "num_classes": len(self.tag_to_index),
            "tag_to_index": self.tag_to_index
        }

    def save_preprocessed_data(self, output_dir):
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)
        data = self.get_training_data()
        (output / "training_data.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
        self.text.save_vocab(output / "vocabulary.json")
        return data
