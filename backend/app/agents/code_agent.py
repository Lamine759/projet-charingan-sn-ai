from app.agents.prompts import CODE_SYSTEM_PROMPT
from app.services.ollama_service import OllamaService


class CodeAgent:
    name = "code"

    def __init__(self, ollama: OllamaService):
        self.ollama = ollama

    async def run(self, message: str, context: str = "", model: str | None = None) -> str:
        full_prompt = f"{context}Demande technique :\n{message}"
        return await self.ollama.generate(
            prompt=full_prompt,
            system_prompt=CODE_SYSTEM_PROMPT,
            model=model,
            temperature=0.2,
        )
