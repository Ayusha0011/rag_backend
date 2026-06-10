from fastapi import APIRouter
from pydantic import BaseModel
from app.services.agent_service import chat

router = APIRouter()


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    response: str


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest) -> ChatResponse:
    response = chat(
        session_id=request.session_id,
        message=request.message
    )
    return ChatResponse(
        session_id=request.session_id,
        response=response
    )