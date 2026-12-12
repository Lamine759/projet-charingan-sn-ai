from fastapi.testclient import TestClient

from app.api import agents as agents_api
from app.api import chat as chat_api
from app.database.session import init_db
from main import app


class FakeOllamaService:
    default_model = "fake-llama3.2"

    async def generate(self, prompt: str, system_prompt=None, model=None, temperature: float = 0.3) -> str:
        return f"[SIMULATION:{model or self.default_model}] Réponse générée pour : {prompt[-60:]}"

    async def is_reachable(self) -> bool:
        return True

    async def list_models(self):
        return ["fake-llama3.2", "qwen2.5-coder:7b"]


def setup_function():
    init_db()
    fake = FakeOllamaService()
    chat_api.orchestrator.ollama = fake
    for agent in chat_api.orchestrator.agents.values():
        agent.ollama = fake
    agents_api.orchestrator.ollama = fake
    for agent in agents_api.orchestrator.agents.values():
        agent.ollama = fake


client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_list_agents():
    res = client.get("/api/agents/")
    assert res.status_code == 200
    assert set(res.json()["agents"]) == {"chat", "code", "document", "research"}


def test_chat_and_history():
    session_id = "test-session-01"
    res = client.post(
        "/api/chat/",
        json={"message": "Écris un script Python rapide", "session_id": session_id},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["agent"] == "code"
    assert data["session_id"] == session_id

    hist = client.get(f"/api/chat/sessions/{session_id}/history")
    assert hist.status_code == 200
    assert len(hist.json()) >= 2
