from datetime import datetime

from pydantic import BaseModel

from app.core.schemas import Address, Email, InputSchema, Name, Phone, UpdateSchema


class ClientCreate(InputSchema):
    nom: Name
    prenom: Name
    email: Email
    telephone: Phone
    adresse: Address
    ville: Name


class ClientUpdate(UpdateSchema):
    nom: Name | None = None
    prenom: Name | None = None
    email: Email | None = None
    telephone: Phone | None = None
    adresse: Address | None = None
    ville: Name | None = None


class ClientRead(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
    ville: str
    created_at: datetime
    updated_at: datetime
