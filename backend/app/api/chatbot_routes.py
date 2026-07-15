from datetime import datetime, timezone

from fastapi import APIRouter

from app.chatbot.chatbot_service import chatbot_service
from app.schemas.chatbot_schemas import ChatMessageRequest, ChatMessageResponse

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


@router.post("/message")
async def send_message(payload: ChatMessageRequest):
    result = chatbot_service.get_response(payload.message)
    data = ChatMessageResponse(**result)
    return {
        "success": True,
        "message": "OK",
        "data": data,
        "errors": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }