from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.core.schemas import InputSchema

Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class ChatRequest(InputSchema):
    message: Message
    numero_suivi: str | None = Field(None, max_length=50, examples=["SL-1A2B3C4D5E6F"])


class ChatResponse(BaseModel):
    reponse: str
    numero_suivi: str | None = None
