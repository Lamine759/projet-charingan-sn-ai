from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Message utilisateur")
    session_id: str = Field(default="session-principale", min_length=1, max_length=120)
    agent: Optional[str] = Field(default=None, description="chat | code | document | research")
    model: Optional[str] = Field(default=None, description="Nom du modèle Ollama")


class ChatResponse(BaseModel):
    session_id: str
    agent: str
    model: str
    response: str


class AgentRunRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    session_id: str = Field(default="session-principale", min_length=1, max_length=120)
    model: Optional[str] = None


class AgentsListResponse(BaseModel):
    agents: List[str]


class MessageItem(BaseModel):
    id: int
    role: str
    agent: Optional[str] = None
    model: Optional[str] = None
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SessionItem(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
