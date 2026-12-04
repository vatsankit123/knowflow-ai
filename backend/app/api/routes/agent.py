"""Knowledge Agent endpoint (design/api-design.md §6, FR-038..FR-043).

Read-only: never mutates article data (AI-006).
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser
from app.database.session import get_db
from app.schemas.agent import AskRequest, AskResponse
from app.services import agent_service

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/ask", response_model=AskResponse)
def ask(
    payload: AskRequest,
    db: Annotated[Session, Depends(get_db)],
    _current_user: CurrentUser,
) -> AskResponse:
    return agent_service.ask(db, payload.question)
