from collections.abc import Callable
from dataclasses import dataclass
from math import ceil
from typing import Any

from fastapi import Query

from app.core.enums import SortOrder
from app.core.schemas import Page


@dataclass
class ListParams:
    page: int = Query(1, ge=1)
    size: int = Query(20, ge=1, le=100)
    search: str | None = Query(None, max_length=100)
    order: SortOrder = Query(SortOrder.ASC)


def to_page(items: list, total: int, params: ListParams, mapper: Callable[[Any], Any]) -> Page:
    return Page(
        items=[mapper(item) for item in items],
        total=total,
        page=params.page,
        size=params.size,
        pages=ceil(total / params.size),
    )
