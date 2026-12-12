from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.agents import router as agents_router
from app.api.chat import router as chat_router
from app.core.config import settings
from app.database.session import init_db
from app.services.ollama_service import OllamaService


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="API FastAPI multi-agents (chat, code, document, research) avec mémoire persistante et Ollama",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api/chat", tags=["Chat"])
app.include_router(agents_router, prefix="/api/agents", tags=["Agents"])


@app.get("/health")
async def health_check():
    ollama = OllamaService()
    ollama_ok = await ollama.is_reachable()
    models = await ollama.list_models() if ollama_ok else []
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
        "default_model": settings.ollama_default_model,
        "ollama_reachable": ollama_ok,
        "available_models": models,
    }
