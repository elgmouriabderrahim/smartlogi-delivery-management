from typing import Any, Generic, TypeVar

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.enums import SortOrder
from app.core.pagination import ListParams
from app.database.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]
    search_fields: tuple[str, ...] = ()

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, entity_id: int, *, for_update: bool = False) -> ModelT | None:
        return self.db.get(self.model, entity_id, with_for_update=for_update or None)

    def exists(self, **filters: Any) -> bool:
        return self.db.scalar(select(self.model.id).filter_by(**filters).limit(1)) is not None

    def sort_expression(self, sort_by: str) -> Any:
        return getattr(self.model, sort_by)

    def list(self, params: ListParams, sort_by: str, filters: list | None = None) -> tuple[list[ModelT], int]:
        conditions = list(filters or [])
        if params.search and self.search_fields:
            conditions.append(
                or_(
                    *(
                        getattr(self.model, field).icontains(params.search, autoescape=True)
                        for field in self.search_fields
                    )
                )
            )
        total = self.db.scalar(select(func.count()).select_from(self.model).where(*conditions)) or 0
        column = self.sort_expression(sort_by)
        direction = column.desc() if params.order == SortOrder.DESC else column.asc()
        statement = (
            select(self.model)
            .where(*conditions)
            .order_by(direction, self.model.id)
            .offset((params.page - 1) * params.size)
            .limit(params.size)
        )
        return list(self.db.scalars(statement)), total

    def add(self, entity: ModelT) -> ModelT:
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: ModelT) -> None:
        self.db.delete(entity)
        self.db.flush()
