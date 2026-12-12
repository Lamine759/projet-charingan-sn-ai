from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.memory.store import MemoryStore
from app.orchestrator.manager import OrchestratorManager
from app.schemas.agent import ChatRequest, ChatResponse, MessageItem, SessionItem

router = APIRouter()
orchestrator = OrchestratorManager()


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        return await orchestrator.dispatch(
            message=payload.message,
            session_id=payload.session_id,
            agent_name=payload.agent,
            model=payload.model,
            db=db,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur lors de l'appel au modèle : {exc}") from exc


@router.get("/sessions", response_model=List[SessionItem])
def list_sessions(db: Session = Depends(get_db)):
    store = MemoryStore(db)
    return store.list_sessions()


@router.get("/sessions/{session_id}/history", response_model=List[MessageItem])
def get_session_history(session_id: str, limit: int = 50, db: Session = Depends(get_db)):
    store = MemoryStore(db)
    return store.get_history(session_id=session_id, limit=limit)


@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    store = MemoryStore(db)
    deleted = store.delete_session(session_id=session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session introuvable")
    return {"deleted": True, "session_id": session_id}
