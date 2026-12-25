import logging
import secrets
from datetime import datetime, timezone
from decimal import Decimal

from app.core.config import settings
from app.core.enums import PrioriteColis, StatutColis
from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.service import CrudService
from app.modules.clients.repository import ClientRepository
from app.modules.couriers.models import Livreur
from app.modules.couriers.repository import CourierRepository
from app.modules.parcels.history_models import HistoriqueLivraison
from app.modules.parcels.models import Colis
from app.modules.parcels.repository import FINAL_STATUSES, ParcelRepository
from app.modules.parcels.schemas import ParcelCreate, ParcelUpdate, StatusChange
from app.modules.recipients.repository import RecipientRepository
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository

logger = logging.getLogger("smartlogi.parcels")

S = StatutColis
ALLOWED_TRANSITIONS: dict[StatutColis, set[StatutColis]] = {
    S.CREE: {S.COLLECTE, S.ANNULE},
    S.COLLECTE: {S.STOCKE, S.ANNULE},
    S.STOCKE: {S.EN_TRANSIT, S.ANNULE},
    S.EN_TRANSIT: {S.STOCKE, S.EN_LIVRAISON, S.LIVRE, S.ECHEC_LIVRAISON},
    S.EN_LIVRAISON: {S.LIVRE, S.ECHEC_LIVRAISON},
    S.ECHEC_LIVRAISON: {S.STOCKE, S.EN_LIVRAISON, S.ANNULE},
    S.LIVRE: set(),
    S.ANNULE: set(),
}
NEEDS_COURIER = {S.COLLECTE, S.EN_TRANSIT, S.EN_LIVRAISON, S.LIVRE, S.ECHEC_LIVRAISON}
PRIORITY_FACTORS = {
    PrioriteColis.BASSE: Decimal("0.9"),
    PrioriteColis.NORMALE: Decimal("1.0"),
    PrioriteColis.HAUTE: Decimal("1.3"),
    PrioriteColis.URGENTE: Decimal("1.6"),
}


def compute_price(weight: Decimal, priority: PrioriteColis) -> Decimal:
    price = (settings.PRIX_BASE + settings.PRIX_PAR_KG * weight) * PRIORITY_FACTORS[priority]
    return price.quantize(Decimal("0.01"))


class ParcelService(CrudService[Colis]):
    resource = "Parcel"
    repository: ParcelRepository

    def create(self, data: ParcelCreate) -> Colis:
        if ClientRepository(self.db).get(data.client_expediteur_id) is None:
            raise NotFoundError(f"Sender client {data.client_expediteur_id} not found.")
        recipient = RecipientRepository(self.db).get(data.destinataire_id)
        if recipient is None:
            raise NotFoundError(f"Recipient {data.destinataire_id} not found.")

        values = data.model_dump()
        values["zone_id"] = data.zone_id if data.zone_id is not None else recipient.zone_id
        if values["zone_id"] is None:
            raise BusinessRuleError("Provide zone_id: the recipient has no default zone.")
        self._get_active_zone(values["zone_id"])
        values["ville_destination"] = data.ville_destination or recipient.ville
        if data.prix_livraison is None:
            values["prix_livraison"] = compute_price(data.poids, data.priorite)

        parcel = self.repository.add(
            Colis(**values, numero_suivi=f"SL-{secrets.token_hex(6).upper()}", statut=S.CREE)
        )
        self._record(parcel, None, "Parcel created")
        self.db.commit()
        logger.info("Parcel %s created", parcel.id)
        return parcel

    def update(self, entity_id: int, data: ParcelUpdate) -> Colis:
        parcel = self.get(entity_id, for_update=True)
        if parcel.statut in FINAL_STATUSES:
            raise ConflictError("A delivered or cancelled parcel cannot be modified.")
        values = data.model_dump(exclude_unset=True)
        zone_id = values.get("zone_id", parcel.zone_id)
        if zone_id != parcel.zone_id:
            self._get_active_zone(zone_id)
            if parcel.livreur_id is not None:
                raise ConflictError("Unassign the courier before changing the parcel zone.")
        for field, value in values.items():
            setattr(parcel, field, value)
        self.db.commit()
        return parcel

    def check_deletable(self, entity: Colis) -> None:
        if entity.statut != S.CREE:
            raise ConflictError("Only parcels still in CREE can be deleted. Cancel it instead.")

    def assign_courier(self, parcel_id: int, courier_id: int) -> Colis:
        parcel = self.get(parcel_id, for_update=True)
        if parcel.statut in FINAL_STATUSES:
            raise ConflictError("A delivered or cancelled parcel cannot be assigned.")
        courier = CourierRepository(self.db).get(courier_id, for_update=True)
        if courier is None:
            raise NotFoundError(f"Courier {courier_id} not found.")
        self._check_courier(parcel, courier)
        parcel.livreur_id = courier.id
        self.db.commit()
        logger.info("Parcel %s assigned to courier %s", parcel.id, courier.id)
        return parcel

    def unassign_courier(self, parcel_id: int) -> Colis:
        parcel = self.get(parcel_id, for_update=True)
        if parcel.statut in (*FINAL_STATUSES, S.EN_LIVRAISON):
            raise ConflictError(f"Cannot unassign a parcel in status {parcel.statut.value}.")
        parcel.livreur_id = None
        self.db.commit()
        return parcel

    def change_status(self, parcel_id: int, data: StatusChange, courier_id: int | None = None) -> Colis:
        """Apply a transition. When courier_id is given, the parcel must belong to that courier."""
        parcel = self.get(parcel_id, for_update=True)
        if courier_id is not None and parcel.livreur_id != courier_id:
            raise NotFoundError(f"Parcel {parcel_id} is not assigned to courier {courier_id}.")
        previous = parcel.statut
        if data.statut not in ALLOWED_TRANSITIONS[previous]:
            raise BusinessRuleError(f"Transition {previous.value} -> {data.statut.value} is not allowed.")
        if data.statut in NEEDS_COURIER and parcel.livreur_id is None:
            raise BusinessRuleError(f"Assign a courier before setting {data.statut.value}.")
        if data.statut == S.LIVRE and not data.preuve_livraison:
            raise BusinessRuleError("A delivery proof is required to mark a parcel as delivered.")
        if data.preuve_livraison and data.statut != S.LIVRE:
            raise BusinessRuleError("A delivery proof is only accepted with status LIVRE.")

        parcel.statut = data.statut
        now = datetime.now(timezone.utc)
        if data.statut == S.COLLECTE:
            parcel.date_collecte = now
        elif data.statut == S.LIVRE:
            parcel.date_livraison = now
            parcel.preuve_livraison = data.preuve_livraison
        self._record(parcel, previous, data.commentaire, data.localisation)
        self.db.commit()
        logger.info("Parcel %s: %s -> %s", parcel.id, previous.value, data.statut.value)
        return parcel

    def history(self, parcel_id: int) -> list[HistoriqueLivraison]:
        return list(self.get(parcel_id).historiques)

    def track(self, number: str) -> Colis:
        parcel = self.repository.get_by_tracking_number(number)
        if parcel is None:
            raise NotFoundError("No parcel found with this tracking number.")
        return parcel

    def eligible_couriers(self, parcel_id: int) -> list[Livreur]:
        parcel = self.get(parcel_id)
        return [c for c in parcel.zone.livreurs if c.disponible]

    def _record(
        self,
        parcel: Colis,
        previous: StatutColis | None,
        comment: str | None,
        location: str | None = None,
    ) -> None:
        self.repository.add_history(
            HistoriqueLivraison(
                colis_id=parcel.id,
                ancien_statut=previous,
                nouveau_statut=parcel.statut,
                commentaire=comment,
                localisation=location,
            )
        )

    def _get_active_zone(self, zone_id: int) -> Zone:
        zone = ZoneRepository(self.db).get(zone_id)
        if zone is None:
            raise NotFoundError(f"Zone {zone_id} not found.")
        if not zone.active:
            raise BusinessRuleError("This zone is inactive.")
        return zone

    @staticmethod
    def _check_courier(parcel: Colis, courier: Livreur) -> None:
        if courier.zone_id != parcel.zone_id:
            raise BusinessRuleError("The courier does not belong to the parcel's zone.")
        if not courier.disponible:
            raise BusinessRuleError("The courier is not available.")
