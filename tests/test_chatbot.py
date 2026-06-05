from pathlib import Path

from src.core.conversation_manager import SessionManager
from src.model.rule_based_chatbot import RuleBasedChatbot
from src.nlp.entity_extraction import EntityExtractor
from src.nlp.sentiment_analysis import SentimentAnalyzer


ROOT = Path(__file__).resolve().parents[1]
INTENTS = ROOT / "data" / "intents.json"


def test_rule_based_chatbot_detects_order_status():
    bot = RuleBasedChatbot(INTENTS)
    result = bot.chat_details("Where is my order #123456")
    assert result["intent"] == "order_status"
    assert result["confidence"] > 0
    assert result["response"]


def test_entity_extractor_finds_order_price_and_date():
    extractor = EntityExtractor()
    result = extractor.get_all_entities("Track order #123456 for Rs 2500 tomorrow")
    entity_types = {entity["type"] for entity in result["entities"]}
    assert "ORDER_ID" in entity_types
    assert "MONEY" in entity_types
    assert "DATE" in entity_types


def test_sentiment_analyzer_labels_negative_text():
    analyzer = SentimentAnalyzer()
    result = analyzer.analyze("This is a bad and terrible service issue")
    assert result["label"] == "negative"


def test_session_manager_stores_interaction():
    manager = SessionManager()
    session = manager.create_session(user_id="demo")
    session.add_interaction("Hi", "Hello", {"intent": "greeting"})
    assert manager.get_active_sessions_count() == 1
    assert len(session.memory.get_history()) == 2
