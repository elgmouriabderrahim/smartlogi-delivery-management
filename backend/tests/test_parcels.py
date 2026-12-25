def url(parcel, suffix=""):
    return f"/api/v1/parcels/{parcel['id']}{suffix}"


def test_creation_computes_price_and_records_history(client, parcel):
    assert parcel["statut"] == "CREE"
    assert parcel["prix_livraison"] == "30.00"
    assert parcel["ville_destination"] == "Marrakech"
    history = client.get(url(parcel, "/history")).json()
    assert [(h["ancien_statut"], h["nouveau_statut"]) for h in history] == [(None, "CREE")]


def test_courier_must_belong_to_parcel_zone(client, data, parcel):
    refused = client.put(url(parcel, "/courier"), json={"livreur_id": data["outsider"]["id"]})
    assert refused.status_code == 422
    accepted = client.put(url(parcel, "/courier"), json={"livreur_id": data["courier"]["id"]})
    assert accepted.status_code == 200
    eligible = client.get(url(parcel, "/eligible-couriers")).json()
    assert [c["id"] for c in eligible] == [data["courier"]["id"]]


def test_full_lifecycle_requires_delivery_proof(client, data, parcel):
    courier_id = data["courier"]["id"]
    client.put(url(parcel, "/courier"), json={"livreur_id": courier_id})
    status_url = f"/api/v1/couriers/{courier_id}/parcels/{parcel['id']}/status"
    for step in ("COLLECTE", "STOCKE", "EN_TRANSIT"):
        assert client.patch(status_url, json={"statut": step}).status_code == 200
    assert client.patch(status_url, json={"statut": "LIVRE"}).status_code == 422
    done = client.patch(status_url, json={"statut": "LIVRE", "preuve_livraison": "signature-001"})
    assert done.status_code == 200
    assert done.json()["date_livraison"]
    assert len(client.get(url(parcel, "/history")).json()) == 5


def test_invalid_transition_and_wrong_courier_are_refused(client, data, parcel):
    assert client.patch(url(parcel, "/status"), json={"statut": "LIVRE"}).status_code == 422
    other = f"/api/v1/couriers/{data['outsider']['id']}/parcels/{parcel['id']}/status"
    assert client.patch(other, json={"statut": "ANNULE"}).status_code == 404
    assert len(client.get(url(parcel, "/history")).json()) == 1


def test_zone_changes_cannot_break_assignment(client, data, parcel):
    client.put(url(parcel, "/courier"), json={"livreur_id": data["courier"]["id"]})
    new_zone = {"zone_id": data["other_zone"]["id"]}
    assert client.patch(url(parcel), json=new_zone).status_code == 409
    assert client.patch(f"/api/v1/couriers/{data['courier']['id']}", json=new_zone).status_code == 409


def test_referenced_records_cannot_be_deleted(client, data, parcel):
    for path, key in (("zones", "zone"), ("clients", "sender"), ("recipients", "recipient")):
        assert client.delete(f"/api/v1/{path}/{data[key]['id']}").status_code == 409


def test_search_filter_sort_and_pagination(client, data, parcel):
    client.post(
        f"/api/v1/clients/{data['sender']['id']}/parcels",
        json={"description": "Laptop", "poids": 3, "priorite": "URGENTE", "destinataire_id": data["recipient"]["id"]},
    )
    page = client.get("/api/v1/parcels", params={"size": 1, "sort_by": "priorite", "order": "desc"}).json()
    assert (page["total"], page["pages"], page["items"][0]["description"]) == (2, 2, "Laptop")
    assert client.get("/api/v1/parcels", params={"search": "book"}).json()["total"] == 1
    assert client.get("/api/v1/parcels", params={"priorite": "URGENTE"}).json()["total"] == 1
    assert client.get("/api/v1/parcels", params={"search": "%"}).json()["total"] == 0


def test_validation_and_duplicates(client, data):
    sender = {k: data["sender"][k] for k in ("nom", "prenom", "email", "telephone", "adresse", "ville")}
    assert client.post("/api/v1/clients", json=sender).status_code == 409
    assert client.patch(f"/api/v1/clients/{data['sender']['id']}", json={"nom": None}).status_code == 422
    assert client.get("/api/v1/parcels/999").status_code == 404


def test_public_tracking_hides_personal_data(client, parcel):
    body = client.get(f"/api/v1/tracking/{parcel['numero_suivi']}").json()
    assert body["statut"] == "CREE"
    assert not {"client_expediteur_id", "destinataire_id", "preuve_livraison"} & body.keys()
