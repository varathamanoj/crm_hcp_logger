"""
API surface.

POST /api/chat   - the single entry point the frontend chat calls on every
                    message. Runs the LangGraph agent and returns the full
                    updated form for Redux to patch in.
POST /api/save   - persists a validated form to the database.
GET  /api/interactions - list saved interactions (for a future history view).
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.graph.graph import crm_graph
from app.models.db_models import Interaction
from app.models.schemas import ChatRequest, ChatResponse, InteractionForm, SavedInteractionOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["crm"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    initial_state = {
        "user_message": request.message,
        "chat_history": [m.model_dump() for m in request.chat_history],
        "current_form": request.current_form.model_dump(mode="json"),
        "extracted_fields": {},
        "updated_form": request.current_form.model_dump(mode="json"),
        "validation_errors": [],
        "suggested_follow_ups": [],
        "tool_trace": [],
    }

    try:
        result = crm_graph.invoke(initial_state)
    except Exception as exc:  # noqa: BLE001
        logger.exception("LangGraph agent execution failed")
        raise HTTPException(status_code=502, detail=f"Agent error: {exc}") from exc

    updated_form = result.get("updated_form") or request.current_form.model_dump()

    return ChatResponse(
        updated_form=InteractionForm(**updated_form),
        assistant_message=result.get("assistant_message", ""),
        tool_used=result.get("tool_used", "|".join(result.get("tool_trace", []))),
        intent=result.get("intent", ""),
        validation_errors=result.get("validation_errors", []),
        suggested_follow_ups=result.get("suggested_follow_ups", []),
    )


@router.post("/save", response_model=SavedInteractionOut)
def save_interaction(form: InteractionForm, db: Session = Depends(get_db)) -> Interaction:
    if not form.hcp_name or not form.interaction_type or not form.date:
        raise HTTPException(
            status_code=400,
            detail="Cannot save: HCP Name, Interaction Type and Date are required.",
        )

    record = Interaction(
        hcp_name=form.hcp_name,
        interaction_type=form.interaction_type,
        interaction_date=form.date,
        interaction_time=form.time,
        attendees=form.attendees,
        topics_discussed=form.topics_discussed,
        materials_shared=form.materials_shared,
        samples_distributed=form.samples_distributed,
        sentiment=form.sentiment,
        outcomes=form.outcomes,
        follow_up_actions=form.follow_up_actions,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/interactions", response_model=list[SavedInteractionOut])
def list_interactions(db: Session = Depends(get_db)) -> list[Interaction]:
    return db.query(Interaction).order_by(Interaction.created_at.desc()).limit(50).all()
