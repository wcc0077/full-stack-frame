from fastapi import APIRouter
from app.modules.user.api import router as users_router
from app.modules.auth.api import router as auth_router
from app.api.health import router as health_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)