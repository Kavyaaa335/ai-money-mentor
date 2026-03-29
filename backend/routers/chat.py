from fastapi import APIRouter

from models.chat import ChatRequest, ChatResponse
from services.chat_service import generate_chat_reply

router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat_with_mentor(payload: ChatRequest) -> ChatResponse:
    return await generate_chat_reply(payload)
