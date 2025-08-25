from __future__ import annotations
from typing import TYPE_CHECKING
from fastapi import APIRouter, FastAPI
from app.config import settings
from app.api.routes import router
from app.core.db import init_db

if TYPE_CHECKING:
    from fastapi.routing import APIRoute

api_router = APIRouter()
api_router.include_router(router)

def custom_generate_unique_id(route: APIRoute) -> str:
    return f"{route.tags[0]}-{route.name}"

app = FastAPI(title=settings.PROJECT_NAME,
              openapi_url=f'{settings.API_V1_STR}/openapi.json',
              generate_unique_id_function=custom_generate_unique_id)

app.include_router(api_router, prefix=settings.API_V1_STR)
init_db()
