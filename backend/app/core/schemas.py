from typing import Annotated, ClassVar, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

T = TypeVar("T")

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Address = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=255)]
Phone = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\+?[0-9 .\-]{8,20}$")]
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    ),
]


class InputSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class UpdateSchema(InputSchema):
    """Partial update: fields may be omitted, but only `nullable` ones accept null."""

    nullable: ClassVar[set[str]] = set()

    @model_validator(mode="after")
    def reject_null(self):
        invalid = [f for f in self.model_fields_set if getattr(self, f) is None and f not in self.nullable]
        if invalid:
            raise ValueError(f"These fields cannot be null: {', '.join(sorted(invalid))}")
        return self


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int = Field(ge=0)
    page: int
    size: int
    pages: int
