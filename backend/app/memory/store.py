from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session

from app.database.session import ChatSession, ConversationMessage


class MemoryStore:
    def __init__(self, db: Session):
        self.db = db

    def ensure_session(self, session_id: str, title: str | None = None) -> ChatSession:
        session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if session is None:
            session = ChatSession(
                id=session_id,
                title=(title or session_id)[:255],
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
        return session

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        agent: str | None = None,
        model: str | None = None,
    ) -> ConversationMessage:
        session = self.ensure_session(session_id=session_id, title=content[:60] if role == "user" else session_id)
        session.updated_at = datetime.now(timezone.utc)
        entry = ConversationMessage(
            session_id=session_id,
            role=role,
            content=content,
            agent=agent,
            model=model,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def get_history(self, session_id: str, limit: int = 20) -> List[ConversationMessage]:
        rows = (
            self.db.query(ConversationMessage)
            .filter(ConversationMessage.session_id == session_id)
            .order_by(ConversationMessage.id.desc())
            .limit(limit)
            .all()
        )
        return list(reversed(rows))

    def list_sessions(self) -> List[ChatSession]:
        return self.db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()

    def delete_session(self, session_id: str) -> bool:
        session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if session is None:
            return False
        self.db.delete(session)
        self.db.commit()
        return True

    def format_context(self, session_id: str, limit: int = 6) -> str:
        history = self.get_history(session_id=session_id, limit=limit)
        if not history:
            return ""
        lines = [f"{item.role.upper()}: {item.content}" for item in history]
        return "Historique récent de la conversation :\n" + "\n".join(lines) + "\n\n"
