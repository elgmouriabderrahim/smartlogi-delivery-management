# smartlogi-delivery-management

Système de gestion des livraisons full-stack développé avec FastAPI, PostgreSQL et React. Il propose la gestion du cycle de vie des colis, l'affectation des livreurs, l'historique de suivi, une API REST et un chatbot d'assistance client basé sur l'IA.

## Structure du projet

- `backend/` : API REST FastAPI (voir [backend/README.md](backend/README.md))
- `frontend/` : application React

## Lancer le backend

Créer `backend/.env` à partir de `backend/.env.example`, puis exécuter :

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Documentation de l'API : http://localhost:8000/docs