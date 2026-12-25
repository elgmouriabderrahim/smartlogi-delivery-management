from enum import Enum


class StatutColis(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    STOCKE = "STOCKE"
    EN_TRANSIT = "EN_TRANSIT"
    EN_LIVRAISON = "EN_LIVRAISON"
    LIVRE = "LIVRE"
    ANNULE = "ANNULE"
    ECHEC_LIVRAISON = "ECHEC_LIVRAISON"


class PrioriteColis(str, Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"
    URGENTE = "URGENTE"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"
