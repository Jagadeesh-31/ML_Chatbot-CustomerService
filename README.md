# Smart Customer Service Chatbot

This is a realtime office-style customer-service chatbot project built from the supplied research notes. It includes intent matching, conversation sessions, entity extraction, sentiment analysis, Flask APIs, a responsive web UI, and tests.

## Features

- Rule-based intent detection with 15 customer-service intents
- API session creation, message handling, feedback, history, health check, and admin session count
- Order ID, price, date, quantity, and simple product extraction
- Sentiment analysis with TextBlob fallback logic
- Browser-based chat interface with a debug panel
- Optional ML chatbot module using TF-IDF and Logistic Regression

## Project Structure

```text
data/intents.json
src/data_preprocessing/preprocess.py
src/model/rule_based_chatbot.py
src/model/ml_chatbot.py
src/nlp/entity_extraction.py
src/nlp/sentiment_analysis.py
src/core/conversation_manager.py
app.py
templates/index.html
static/css/style.css
static/js/script.js
tests/test_chatbot.py
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Run

```bash
python app.py
```

Open `http://localhost:5000`.

## API Endpoints

- `GET /health`
- `POST /chat/new-session`
- `POST /chat/message`
- `GET /chat/history/<session_id>`
- `POST /chat/feedback`
- `POST /chat/end-session/<session_id>`
- `GET /admin/sessions`

Example chat request:

```json
{
  "session_id": "your-session-id",
  "message": "Where is my order #123456?"
}
```

## Test

```bash
pytest
```

## Next Improvements

- Train and use `src/model/ml_chatbot.py` by default after installing scikit-learn
- Add RAG with a product catalog and policy documents
- Add authentication for admin endpoints
- Persist sessions and feedback in a database
- Add deployment configuration for Render, Railway, or Heroku
