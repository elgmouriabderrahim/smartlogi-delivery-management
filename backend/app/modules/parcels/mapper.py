from app.modules.parcels.history_models import HistoriqueLivraison
from app.modules.parcels.models import Colis
from app.modules.parcels.schemas import HistoryRead, ParcelRead, TrackingEvent, TrackingRead


def to_parcel_read(parcel: Colis) -> ParcelRead:
    return ParcelRead.model_validate(parcel, from_attributes=True)


def to_history_read(entry: HistoriqueLivraison) -> HistoryRead:
    return HistoryRead.model_validate(entry, from_attributes=True)


def to_tracking_read(parcel: Colis) -> TrackingRead:
    return TrackingRead(
        numero_suivi=parcel.numero_suivi,
        statut=parcel.statut,
        priorite=parcel.priorite,
        ville_destination=parcel.ville_destination,
        date_creation=parcel.date_creation,
        date_livraison=parcel.date_livraison,
        historique=[
            TrackingEvent(statut=entry.nouveau_statut, date_changement=entry.date_changement)
            for entry in parcel.historiques
        ],
    )
