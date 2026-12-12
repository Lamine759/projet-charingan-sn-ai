from app.agents.prompts import CHAT_SYSTEM_PROMPT
from app.services.ollama_service import OllamaService


class ChatAgent:
    name = "chat"

    def __init__(self, ollama: OllamaService):
        self.ollama = ollama

    async def run(self, message: str, context: str = "", model: str | None = None) -> str:
        full_prompt = f"{context}Nouvelle requête :\n{message}"
        return await self.ollama.generate(
            prompt=full_prompt,
            system_prompt=CHAT_SYSTEM_PROMPT,
            model=model,
            temperature=0.5,
        )
