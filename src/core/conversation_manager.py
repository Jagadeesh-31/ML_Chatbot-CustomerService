from dataclasses import dataclass, field
from datetime import datetime, timedelta
from uuid import uuid4


def utc_now():
    return datetime.utcnow()


class ConversationMemory:
    def __init__(self, max_messages=10):
        self.max_messages = max_messages
        self.messages = []
        self.context = {}

    def add_message(self, role, content, metadata=None):
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": utc_now().isoformat() + "Z",
            "metadata": metadata or {}
        })
        self.messages = self.messages[-self.max_messages :]

    def get_history(self):
        return list(self.messages)

    def clear(self):
        self.messages.clear()
        self.context.clear()

    def update_context(self, key, value):
        self.context[key] = value

    def get_last_user_message(self):
        for message in reversed(self.messages):
            if message["role"] == "user":
                return message
        return None


@dataclass
class ConversationSession:
    user_id: str | None = None
    session_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=utc_now)
    last_activity: datetime = field(default_factory=utc_now)
    memory: ConversationMemory = field(default_factory=ConversationMemory)
    metadata: dict = field(default_factory=dict)

    def is_active(self, timeout_minutes=30):
        return utc_now() - self.last_activity < timedelta(minutes=timeout_minutes)

    def add_interaction(self, user_message, bot_response, metadata=None):
        self.memory.add_message("user", user_message, metadata)
        self.memory.add_message("bot", bot_response, metadata)
        self.last_activity = utc_now()

    def to_dict(self):
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() + "Z",
            "last_activity": self.last_activity.isoformat() + "Z",
            "history": self.memory.get_history(),
            "metadata": self.metadata
        }


class SessionManager:
    def __init__(self, timeout_minutes=30, max_sessions=200):
        self.timeout_minutes = timeout_minutes
        self.max_sessions = max_sessions
        self.sessions = {}

    def create_session(self, user_id=None):
        self.cleanup_inactive_sessions()
        session = ConversationSession(user_id=user_id)
        self.sessions[session.session_id] = session
        return session

    def get_session(self, session_id):
        session = self.sessions.get(session_id)
        if session and session.is_active(self.timeout_minutes):
            return session
        if session_id in self.sessions:
            del self.sessions[session_id]
        return None

    def end_session(self, session_id):
        return self.sessions.pop(session_id, None)

    def cleanup_inactive_sessions(self):
        inactive = [
            session_id for session_id, session in self.sessions.items()
            if not session.is_active(self.timeout_minutes)
        ]
        for session_id in inactive:
            del self.sessions[session_id]

    def get_active_sessions_count(self):
        self.cleanup_inactive_sessions()
        return len(self.sessions)
