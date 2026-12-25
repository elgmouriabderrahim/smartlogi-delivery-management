from fastapi import APIRouter, Depends, FastAPI

from app.core.config import settings
from app.core.logging import add_request_logging, configure_logging
from app.database import models  # noqa: F401  (registers every ORM model)
from app.dependencies.security import require_api_key
from app.exceptions.handlers import register_exception_handlers
from app.modules.chatbot.router import router as chatbot_router
from app.modules.clients.router import router as clients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.parcels.router import public_router as tracking_router
from app.modules.parcels.router import router as parcels_router
from app.modules.recipients.router import router as recipients_router
from app.modules.zones.router import router as zones_router

configure_logging(settings.LOG_LEVEL)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SmartLogi Delivery Management System API",
)
add_request_logging(app)
register_exception_handlers(app)

private = APIRouter(dependencies=[Depends(require_api_key)])
for router in (zones_router, clients_router, recipients_router, couriers_router, parcels_router):
    private.include_router(router)

app.include_router(private, prefix="/api/v1")
app.include_router(tracking_router, prefix="/api/v1")
app.include_router(chatbot_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "application": settings.APP_NAME}
