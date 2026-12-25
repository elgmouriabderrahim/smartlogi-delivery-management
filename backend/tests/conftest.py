import os

# Tests never touch your real database: SQLite in memory unless TEST_DATABASE_URL is set.
# WARNING: every table in TEST_DATABASE_URL is dropped after each test.
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", "sqlite://")
os.environ["API_KEY"] = ""
os.environ["DEBUG"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.dependencies.database import get_db
from app.main import app


@pytest.fixture
def client():
    url = os.environ["DATABASE_URL"]
    options = {"connect_args": {"check_same_thread": False}, "poolclass": StaticPool} if url == "sqlite://" else {}
    engine = create_engine(url, **options)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def data(client):
    """One zone, one sender, one recipient, one courier in the zone and one outside."""

    def post(path, body):
        response = client.post(f"/api/v1/{path}", json=body)
        assert response.status_code == 201, response.text
        return response.json()

    person = {"nom": "Alami", "prenom": "Sara", "telephone": "0600000000"}
    address = {"adresse": "12 rue Atlas", "ville": "Marrakech"}
    zone = post("zones", {"nom": "Gueliz", "ville": "Marrakech", "code_postal": "40000"})
    other = post("zones", {"nom": "Maarif", "ville": "Casablanca", "code_postal": "20000"})
    sender = post("clients", {**person, **address, "email": "sender@example.com"})
    recipient = post("recipients", {**person, **address, "zone_id": zone["id"]})
    courier = post("couriers", {**person, "vehicule": "Moto", "zone_id": zone["id"]})
    outsider = post("couriers", {**person, "vehicule": "Van", "zone_id": other["id"]})
    return {
        "zone": zone,
        "other_zone": other,
        "sender": sender,
        "recipient": recipient,
        "courier": courier,
        "outsider": outsider,
    }


@pytest.fixture
def parcel(client, data):
    response = client.post(
        f"/api/v1/clients/{data['sender']['id']}/parcels",
        json={"description": "Books", "poids": "2.00", "destinataire_id": data["recipient"]["id"]},
    )
    assert response.status_code == 201, response.text
    return response.json()
