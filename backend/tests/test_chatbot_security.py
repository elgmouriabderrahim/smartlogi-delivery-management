import json

import httpx
import pytest
from pydantic import SecretStr

from app.core.config import settings
from app.dependencies.services import get_llm_client
from app.main import app
from app.modules.chatbot.llm_client import LLMClient


@pytest.fixture
def llm(monkeypatch):
    """Fake LLM server: records requests and returns `state['status']`."""
    state = {"status": 200, "requests": []}

    def handler(request: httpx.Request) -> httpx.Response:
        state["requests"].append(json.loads(request.content))
        return httpx.Response(state["status"], json={"choices": [{"message": {"content": "Bonjour"}}]})

    monkeypatch.setattr(settings, "LLM_API_URL", "http://llm.test/v1/chat/completions")
    app.dependency_overrides[get_llm_client] = lambda: LLMClient(transport=httpx.MockTransport(handler))
    return state


def test_chatbot_uses_parcel_status_without_personal_data(client, llm, parcel):
    response = client.post("/api/v1/chat", json={"message": f"Où est {parcel['numero_suivi']} ?"})
    assert response.json() == {"reponse": "Bonjour", "numero_suivi": parcel["numero_suivi"]}
    prompt = llm["requests"][0]["messages"][0]["content"]
    assert '"statut":"CREE"' in prompt
    assert "Alami" not in prompt and "rue Atlas" not in prompt


def test_chatbot_llm_failure_returns_502(client, llm):
    llm["status"] = 500
    assert client.post("/api/v1/chat", json={"message": "Salut"}).status_code == 502


def test_api_key_protects_management_routes_only(client, monkeypatch, parcel):
    monkeypatch.setattr(settings, "API_KEY", SecretStr("secret"))
    assert client.get("/api/v1/parcels").status_code == 401
    assert client.get("/api/v1/parcels", headers={"X-API-Key": "secret"}).status_code == 200
    assert client.get(f"/api/v1/tracking/{parcel['numero_suivi']}").status_code == 200
