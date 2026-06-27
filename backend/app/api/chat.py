from fastapi import APIRouter, Depends, HTTPException

from app.schemas.chat import AskRequest, AskResponse
from app.services.dependencies import get_rag_service
from app.services.rag_service import RAGService


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    rag_service: RAGService = Depends(get_rag_service),
) -> AskResponse:
    try:
        return rag_service.ask(question=request.question, top_k=request.top_k)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"chat failed: {exc}") from exc

