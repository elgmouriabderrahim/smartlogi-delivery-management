import secrets

from fastapi import Security
from fastapi.security import APIKeyHeader

from app.core.config import settings
from app.core.exceptions import AuthenticationError

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(api_key: str | None = Security(api_key_header)) -> None:
    expected = settings.API_KEY.get_secret_value()
    if expected and not secrets.compare_digest((api_key or "").encode(), expected.encode()):
        raise AuthenticationError("Missing or invalid API key.")
