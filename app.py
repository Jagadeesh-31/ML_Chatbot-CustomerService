from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request

try:
    from flask_cors import CORS
except Exception:
    CORS = None

from src.core.conversation_manager import SessionManager
from src.model.rule_based_chatbot import RuleBasedChatbot
from src.nlp.entity_extraction import EntityExtractor
from src.nlp.sentiment_analysis import SentimentAnalyzer


BASE_DIR = Path(__file__).resolve().parent
INTENTS_PATH = BASE_DIR / "data" / "intents.json"

app = Flask(__name__)
if CORS:
    CORS(app)

session_manager = SessionManager()
chatbot = RuleBasedChatbot(INTENTS_PATH)
entity_extractor = EntityExtractor()
sentiment_analyzer = SentimentAnalyzer()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "active_sessions": session_manager.get_active_sessions_count()
    })


@app.post("/chat/new-session")
def new_session():
    payload = request.get_json(silent=True) or {}
    session = session_manager.create_session(user_id=payload.get("user_id"))
    return jsonify({
        "session_id": session.session_id,
        "message": "New chat session created."
    }), 201


@app.post("/chat/message")
def chat_message():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("session_id")
    message = (payload.get("message") or "").strip()

    if not session_id:
        return jsonify({"error": "session_id is required"}), 400
    if not message:
        return jsonify({"error": "message is required"}), 400

    session = session_manager.get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404

    chat_result = chatbot.chat_details(message)
    entities = entity_extractor.get_all_entities(message)
    sentiment = sentiment_analyzer.analyze(message)
    metadata = {
        "intent": chat_result["intent"],
        "confidence": chat_result["confidence"],
        "entities": entities,
        "sentiment": sentiment
    }
    session.add_interaction(message, chat_result["response"], metadata)

    return jsonify({
        "session_id": session_id,
        "response": chat_result["response"],
        "intent": chat_result["intent"],
        "confidence": chat_result["confidence"],
        "model": chat_result["model"],
        "entities": entities,
        "sentiment": sentiment
    })


@app.get("/chat/history/<session_id>")
def chat_history(session_id):
    session = session_manager.get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404
    history = session.memory.get_history()
    return jsonify({
        "session_id": session_id,
        "history": history,
        "count": len(history)
    })


@app.post("/chat/feedback")
def chat_feedback():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("session_id")
    rating = payload.get("rating")
    comment = payload.get("comment", "")

    session = session_manager.get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404
    if not isinstance(rating, int) or not 1 <= rating <= 5:
        return jsonify({"error": "rating must be an integer from 1 to 5"}), 400

    session.metadata.setdefault("feedback", []).append({
        "rating": rating,
        "comment": comment,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })
    return jsonify({"message": "Feedback saved.", "session_id": session_id})


@app.post("/chat/end-session/<session_id>")
def end_session(session_id):
    session = session_manager.end_session(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify({
        "message": "Session ended.",
        "session_data": session.to_dict()
    })


@app.get("/admin/sessions")
def admin_sessions():
    return jsonify({
        "active_sessions": session_manager.get_active_sessions_count(),
        "max_sessions": session_manager.max_sessions
    })


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(_error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
