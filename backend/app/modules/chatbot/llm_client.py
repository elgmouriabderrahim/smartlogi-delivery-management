"""HTTP access to the deployed LLM. Adapt this file if your API uses another format."""

import logging

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError, ServiceUnavailableError

logger = logging.getLogger("smartlogi.llm")


class LLMClient:
    def __init__(self, transport: httpx.BaseTransport | None = None) -> None:
        self.transport = transport

    def complete(self, messages: list[dict[str, str]]) -> str:
        if not settings.LLM_API_URL:
            raise ServiceUnavailableError("The chatbot is not configured (LLM_API_URL is empty).")
        key = settings.LLM_API_KEY.get_secret_value()
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        payload: dict = {"messages": messages, "temperature": 0.2, "max_tokens": 300}
        if settings.LLM_MODEL:
            payload["model"] = settings.LLM_MODEL

        try:
            with httpx.Client(timeout=settings.LLM_TIMEOUT, transport=self.transport) as client:
                response = client.post(settings.LLM_API_URL, json=payload, headers=headers)
                response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"]
        except httpx.TimeoutException as exc:
            logger.warning("LLM request timed out")
            raise ServiceUnavailableError("The chatbot took too long to answer.") from exc
        except httpx.HTTPError as exc:
            logger.warning("LLM request failed: %s", type(exc).__name__)
            raise ExternalServiceError("The chatbot service is unreachable or returned an error.") from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            logger.warning("Unexpected LLM response format")
            raise ExternalServiceError("The chatbot returned an unexpected response.") from exc

        if not isinstance(answer, str) or not answer.strip():
            raise ExternalServiceError("The chatbot returned an empty response.")
        return answer.strip()
