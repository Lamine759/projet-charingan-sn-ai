from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.orchestrator.manager import OrchestratorManager
from app.schemas.agent import AgentRunRequest, AgentsListResponse, ChatResponse

router = APIRouter()
orchestrator = OrchestratorManager()


@router.get("/", response_model=AgentsListResponse)
async def list_agents():
    return {"agents": list(orchestrator.agents.keys())}


@router.post("/{agent_name}/run", response_model=ChatResponse)
async def run_specific_agent(
    agent_name: str,
    payload: AgentRunRequest,
    db: Session = Depends(get_db),
):
    if agent_name not in orchestrator.agents:
        raise HTTPException(status_code=404, detail=f"Agent inconnu : {agent_name}")
    try:
        return await orchestrator.dispatch(
            message=payload.prompt,
            session_id=payload.session_id,
            agent_name=agent_name,
            model=payload.model,
            db=db,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur lors de l'appel au modèle : {exc}") from exc
