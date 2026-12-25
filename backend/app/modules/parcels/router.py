from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import ListParams, to_page
from app.core.schemas import Page
from app.dependencies.services import get_parcel_service
from app.modules.couriers.mapper import to_courier_read
from app.modules.couriers.schemas import CourierRead
from app.modules.parcels.filters import ParcelFilters, ParcelSort
from app.modules.parcels.mapper import to_history_read, to_parcel_read, to_tracking_read
from app.modules.parcels.schemas import (
    AssignCourier,
    HistoryRead,
    ParcelCreate,
    ParcelRead,
    ParcelUpdate,
    StatusChange,
    TrackingRead,
)
from app.modules.parcels.service import ParcelService

router = APIRouter(prefix="/parcels", tags=["Parcels"])
public_router = APIRouter(prefix="/tracking", tags=["Public tracking"])


@router.post("", response_model=ParcelRead, status_code=status.HTTP_201_CREATED)
def create_parcel(data: ParcelCreate, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.create(data))


@router.get("", response_model=Page[ParcelRead])
def list_parcels(
    sort_by: ParcelSort = "id",
    filters: ParcelFilters = Depends(),
    params: ListParams = Depends(),
    service: ParcelService = Depends(get_parcel_service),
):
    items, total = service.list(params, sort_by, filters.conditions())
    return to_page(items, total, params, to_parcel_read)


@router.get("/{parcel_id}", response_model=ParcelRead)
def get_parcel(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.get(parcel_id))


@router.patch("/{parcel_id}", response_model=ParcelRead)
def update_parcel(parcel_id: int, data: ParcelUpdate, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.update(parcel_id, data))


@router.delete("/{parcel_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_parcel(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    service.delete(parcel_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{parcel_id}/eligible-couriers", response_model=list[CourierRead])
def eligible_couriers(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return [to_courier_read(c) for c in service.eligible_couriers(parcel_id)]


@router.put("/{parcel_id}/courier", response_model=ParcelRead)
def assign_courier(parcel_id: int, data: AssignCourier, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.assign_courier(parcel_id, data.livreur_id))


@router.delete("/{parcel_id}/courier", response_model=ParcelRead)
def unassign_courier(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.unassign_courier(parcel_id))


@router.patch("/{parcel_id}/status", response_model=ParcelRead)
def change_status(parcel_id: int, data: StatusChange, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.change_status(parcel_id, data))


@router.get("/{parcel_id}/history", response_model=list[HistoryRead])
def parcel_history(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return [to_history_read(entry) for entry in service.history(parcel_id)]


@public_router.get("/{numero_suivi}", response_model=TrackingRead)
def track_parcel(numero_suivi: str, service: ParcelService = Depends(get_parcel_service)):
    return to_tracking_read(service.track(numero_suivi))
