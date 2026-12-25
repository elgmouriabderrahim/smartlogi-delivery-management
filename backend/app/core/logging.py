import logging
import time

from fastapi import FastAPI, Request

logger = logging.getLogger("smartlogi")


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def add_request_logging(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        # The route template avoids logging tracking numbers and query strings.
        route = request.scope.get("route")
        logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            getattr(route, "path", "(other)"),
            response.status_code,
            (time.perf_counter() - start) * 1000,
        )
        return response
