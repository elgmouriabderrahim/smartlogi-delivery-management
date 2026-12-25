import re

from app.modules.chatbot.llm_client import LLMClient
from app.modules.chatbot.mapper import to_chat_response, to_llm_messages
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.parcels.mapper import to_tracking_read
from app.modules.parcels.service import ParcelService

TRACKING_PATTERN = re.compile(r"\bSL-[0-9A-F]{12}\b", re.IGNORECASE)


class ChatbotService:
    def __init__(self, parcels: ParcelService, llm: LLMClient) -> None:
        self.parcels = parcels
        self.llm = llm

    def ask(self, request: ChatRequest) -> ChatResponse:
        number = request.numero_suivi
        if not number and (match := TRACKING_PATTERN.search(request.message)):
            number = match.group()
        # Only the public tracking view (no personal data) is sent to the LLM.
        tracking = to_tracking_read(self.parcels.track(number)) if number else None
        self.parcels.db.close()  # do not hold a DB connection while waiting for the LLM
        answer = self.llm.complete(to_llm_messages(request.message, tracking))
        return to_chat_response(answer, tracking)
