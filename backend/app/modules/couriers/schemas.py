from datetime import datetime
from typing import ClassVar

from pydantic import BaseModel

from app.core.schemas import Email, InputSchema, Name, Phone, UpdateSchema


class CourierCreate(InputSchema):
    nom: Name
    prenom: Name
    telephone: Phone
    email: Email | None = None
    vehicule: Name
    disponible: bool = True
    zone_id: int | None = None


class CourierUpdate(UpdateSchema):
    nullable: ClassVar[set[str]] = {"email", "zone_id"}
    nom: Name | None = None
    prenom: Name | None = None
    telephone: Phone | None = None
    email: Email | None = None
    vehicule: Name | None = None
    disponible: bool | None = None
    zone_id: int | None = None


class CourierRead(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    email: str | None
    vehicule: str
    disponible: bool
    zone_id: int | None
    created_at: datetime
    updated_at: datetime
