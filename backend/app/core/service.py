import logging
from typing import Any, Generic

from pydantic import BaseModel

from app.core.exceptions import NotFoundError
from app.core.pagination import ListParams
from app.core.repository import BaseRepository, ModelT

logger = logging.getLogger("smartlogi.service")


class CrudService(Generic[ModelT]):
    """Shared CRUD use cases. Modules override the hooks to add their rules."""

    resource = "Resource"

    def __init__(self, repository: BaseRepository[ModelT]) -> None:
        self.repository = repository
        self.db = repository.db

    def get(self, entity_id: int, *, for_update: bool = False) -> ModelT:
        entity = self.repository.get(entity_id, for_update=for_update)
        if entity is None:
            raise NotFoundError(f"{self.resource} {entity_id} not found.")
        return entity

    def list(self, params: ListParams, sort_by: str, filters: list | None = None) -> tuple[list[ModelT], int]:
        return self.repository.list(params, sort_by, filters)

    def create(self, data: BaseModel) -> ModelT:
        values = data.model_dump()
        self.validate(values, None)
        entity = self.repository.add(self.repository.model(**values))
        self.db.commit()
        logger.info("%s %s created", self.resource, entity.id)
        return entity

    def update(self, entity_id: int, data: BaseModel) -> ModelT:
        entity = self.get(entity_id, for_update=True)
        values = data.model_dump(exclude_unset=True)
        self.validate(values, entity)
        for field, value in values.items():
            setattr(entity, field, value)
        self.db.commit()
        logger.info("%s %s updated", self.resource, entity.id)
        return entity

    def delete(self, entity_id: int) -> None:
        entity = self.get(entity_id, for_update=True)
        self.check_deletable(entity)
        self.repository.delete(entity)
        self.db.commit()
        logger.info("%s %s deleted", self.resource, entity_id)

    def validate(self, values: dict[str, Any], entity: ModelT | None) -> None:
        """Business checks before create (entity is None) or update."""

    def check_deletable(self, entity: ModelT) -> None:
        """Raise if the entity is still referenced elsewhere."""
