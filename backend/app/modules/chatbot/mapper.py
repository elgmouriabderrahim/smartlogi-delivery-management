from app.modules.chatbot.schemas import ChatResponse
from app.modules.parcels.schemas import TrackingRead

SYSTEM_PROMPT = (
    "You are the SmartLogi assistant, a parcel delivery company in Morocco. "
    "Answer briefly, in the user's language. Only discuss parcels and deliveries. "
    "Use only the parcel data given below; never invent a status, date or delay. "
    "If there is no parcel data, ask for the tracking number (format SL-XXXXXXXXXXXX)."
)


def to_llm_messages(message: str, tracking: TrackingRead | None) -> list[dict[str, str]]:
    context = f"Parcel data (JSON): {tracking.model_dump_json()}" if tracking else "Parcel data: none."
    return [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\n{context}"},
        {"role": "user", "content": message},
    ]


def to_chat_response(answer: str, tracking: TrackingRead | None) -> ChatResponse:
    return ChatResponse(reponse=answer, numero_suivi=tracking.numero_suivi if tracking else None)
