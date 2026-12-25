from fastapi import APIRouter, Depends

from app.dependencies.services import get_chatbot_service
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chat", tags=["Chatbot"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, service: ChatbotService = Depends(get_chatbot_service)):
    return service.ask(request)
