from typing import Optional
from sqlalchemy.orm import Session

from app.agents.chat_agent import ChatAgent
from app.agents.code_agent import CodeAgent
from app.agents.document_agent import DocumentAgent
from app.agents.research_agent import ResearchAgent
from app.memory.store import MemoryStore
from app.services.ollama_service import OllamaService


class OrchestratorManager:
    def __init__(self, ollama: Optional[OllamaService] = None):
        self.ollama = ollama or OllamaService()
        self.agents = {
            "chat": ChatAgent(self.ollama),
            "code": CodeAgent(self.ollama),
            "document": DocumentAgent(self.ollama),
            "research": ResearchAgent(self.ollama),
        }

    def detect_agent(self, message: str) -> str:
        text = message.lower()
        if any(
            kw in text
            for kw in ("code", "python", "sql", "bug", "fonction", "api", "script", "powershell", "bash", "docker")
        ):
            return "code"
        if any(
            kw in text
            for kw in ("résume", "résumé", "document", "texte", "pdf", "extrait", "synthèse", "rapport")
        ):
            return "document"
        if any(
            kw in text
            for kw in ("compare", "analyse", "recherche", "architecture", "pourquoi", "avantage")
        ):
            return "research"
        return "chat"

    async def dispatch(
        self,
        message: str,
        session_id: str = "session-principale",
        agent_name: Optional[str] = None,
        model: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> dict:
        selected = agent_name if agent_name in self.agents else self.detect_agent(message)
        agent = self.agents[selected]
        chosen_model = model or self.ollama.default_model

        context = ""
        memory = MemoryStore(db) if db is not None else None
        if memory is not None:
            context = memory.format_context(session_id=session_id, limit=6)
            memory.add_message(
                session_id=session_id,
                role="user",
                content=message,
                agent=selected,
                model=chosen_model,
            )

        reply = await agent.run(message=message, context=context, model=chosen_model)

        if memory is not None:
            memory.add_message(
                session_id=session_id,
                role="assistant",
                content=reply,
                agent=selected,
                model=chosen_model,
            )

        return {
            "session_id": session_id,
            "agent": selected,
            "model": chosen_model,
            "response": reply,
        }
