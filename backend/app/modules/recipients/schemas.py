from datetime import datetime
from typing import ClassVar

from pydantic import BaseModel

from app.core.schemas import Address, Email, InputSchema, Name, Phone, UpdateSchema


class RecipientCreate(InputSchema):
    nom: Name
    prenom: Name
    telephone: Phone
    email: Email | None = None
    adresse: Address
    ville: Name
    zone_id: int | None = None


class RecipientUpdate(UpdateSchema):
    nullable: ClassVar[set[str]] = {"email", "zone_id"}
    nom: Name | None = None
    prenom: Name | None = None
    telephone: Phone | None = None
    email: Email | None = None
    adresse: Address | None = None
    ville: Name | None = None
    zone_id: int | None = None


class RecipientRead(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    email: str | None
    adresse: str
    ville: str
    zone_id: int | None
    created_at: datetime
    updated_at: datetime
