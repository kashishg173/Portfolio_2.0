from fastapi import APIRouter
from pydantic import BaseModel

from app.clients import rag_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str


@router.post("")
async def chat(request: ChatRequest):
    return await rag_service.chat(request.message)
