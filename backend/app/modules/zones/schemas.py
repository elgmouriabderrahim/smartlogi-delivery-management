from datetime import datetime
from typing import Annotated, ClassVar

from pydantic import BaseModel, StringConstraints

from app.core.schemas import InputSchema, Name, UpdateSchema

PostalCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]


class ZoneCreate(InputSchema):
    nom: Name
    ville: Name
    code_postal: PostalCode
    description: str | None = None
    active: bool = True


class ZoneUpdate(UpdateSchema):
    nullable: ClassVar[set[str]] = {"description"}
    nom: Name | None = None
    ville: Name | None = None
    code_postal: PostalCode | None = None
    description: str | None = None
    active: bool | None = None


class ZoneRead(BaseModel):
    id: int
    nom: str
    ville: str
    code_postal: str
    description: str | None
    active: bool
    created_at: datetime
    updated_at: datetime
