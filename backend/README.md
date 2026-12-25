# SmartLogi Delivery Management System (SDMS)

API REST de gestion et de suivi des livraisons, avec un chatbot connecté à un LLM.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env            # puis renseigner DATABASE_URL, API_KEY et LLM_*
createdb smartlogi              # ou via pgAdmin
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger : http://localhost:8000/docs (bouton **Authorize** pour saisir la clé API).

## Tests

```bash
python -m pytest
```

Les tests utilisent SQLite en mémoire et un faux LLM. Pour les lancer sur PostgreSQL, définir
`TEST_DATABASE_URL` vers une base **dédiée** (ses tables sont supprimées).

## Architecture

Monolithe modulaire par fonctionnalité : `Router → Service → Repository → Base de données`.

| Dossier | Rôle |
|---|---|
| `app/core` | configuration, enums, exceptions, logging, pagination, classes CRUD communes |
| `app/modules/<module>` | router, schemas, models, repository, service, mapper |
| `app/dependencies` | injection avec `Depends()`, clé API |
| `app/exceptions` | traduction des exceptions en réponses HTTP |

```mermaid
erDiagram
    ZONE ||--o{ LIVREUR : couvre
    ZONE ||--o{ COLIS : concerne
    ZONE ||--o{ DESTINATAIRE : situe
    CLIENT_EXPEDITEUR ||--o{ COLIS : envoie
    DESTINATAIRE ||--o{ COLIS : recoit
    LIVREUR |o--o{ COLIS : transporte
    COLIS ||--o{ HISTORIQUE_LIVRAISON : trace
```

## Cycle de vie d'un colis

```mermaid
stateDiagram-v2
    [*] --> CREE
    CREE --> COLLECTE
    COLLECTE --> STOCKE
    STOCKE --> EN_TRANSIT
    EN_TRANSIT --> STOCKE
    EN_TRANSIT --> EN_LIVRAISON
    EN_TRANSIT --> LIVRE
    EN_TRANSIT --> ECHEC_LIVRAISON
    EN_LIVRAISON --> LIVRE
    EN_LIVRAISON --> ECHEC_LIVRAISON
    ECHEC_LIVRAISON --> STOCKE
    ECHEC_LIVRAISON --> EN_LIVRAISON
    CREE --> ANNULE
    COLLECTE --> ANNULE
    STOCKE --> ANNULE
    ECHEC_LIVRAISON --> ANNULE
```

## Règles métier

- Création et changement de statut écrivent l'historique dans la même transaction.
- `LIVRE` exige `preuve_livraison` (vérifié par le service et par la base).
- Un livreur n'est affecté que s'il est disponible et dans la zone du colis.
- Un livreur est obligatoire pour la collecte, le transit et la livraison.
- Seul un colis `CREE` peut être supprimé ; ensuite on l'annule.

## User stories → endpoints (préfixe `/api/v1`)

| Utilisateur | Endpoints |
|---|---|
| Gestionnaire | CRUD `/zones`, `/clients`, `/recipients`, `/couriers`, `/parcels` ; `PUT /parcels/{id}/courier` ; `GET /parcels/{id}/history` |
| Livreur | `GET /couriers/{id}/parcels` ; `PATCH /couriers/{id}/parcels/{parcel_id}/status` |
| Client expéditeur | `POST` et `GET /clients/{id}/parcels` |
| Destinataire | `GET /tracking/{numero_suivi}` ; `POST /chat` |

## Sécurité et limites

- Les routes de gestion exigent `X-API-Key`. Le suivi et le chatbot sont publics.
- La clé est unique : il n'y a pas de comptes ni de rôles par utilisateur.
- Le suivi public et le contexte envoyé au LLM excluent noms, téléphones et adresses.
  Le message tapé par l'utilisateur est transmis tel quel au LLM.
- Pas de limitation de débit sur le chatbot.
