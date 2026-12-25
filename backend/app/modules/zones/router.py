from typing import Literal

from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import ListParams, to_page
from app.core.schemas import Page
from app.dependencies.services import get_zone_service
from app.modules.zones.mapper import to_zone_read
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    return to_zone_read(service.create(data))


@router.get("", response_model=Page[ZoneRead])
def list_zones(
    ville: str | None = None,
    active: bool | None = None,
    sort_by: Literal["id", "nom", "ville", "code_postal", "created_at"] = "id",
    params: ListParams = Depends(),
    service: ZoneService = Depends(get_zone_service),
):
    filters = []
    if ville is not None:
        filters.append(Zone.ville == ville)
    if active is not None:
        filters.append(Zone.active == active)
    items, total = service.list(params, sort_by, filters)
    return to_page(items, total, params, to_zone_read)


@router.get("/{zone_id}", response_model=ZoneRead)
def get_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    return to_zone_read(service.get(zone_id))


@router.patch("/{zone_id}", response_model=ZoneRead)
def update_zone(zone_id: int, data: ZoneUpdate, service: ZoneService = Depends(get_zone_service)):
    return to_zone_read(service.update(zone_id, data))


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    service.delete(zone_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
