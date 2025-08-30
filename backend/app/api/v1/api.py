from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    leads,
    appointments,
    users,
    business,
    notifications,
    analytics,
    gdpr,
    ml
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(appointments.router, prefix="/appointments", tags=["appointments"])
api_router.include_router(business.router, prefix="/business", tags=["business"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(gdpr.router, prefix="/gdpr", tags=["gdpr"])
api_router.include_router(ml.router, prefix="/ml", tags=["machine-learning"])
