from __future__ import annotations
from typing import TYPE_CHECKING
from fastapi import APIRouter, FastAPI, status
from fastapi.utils import generate_unique_id
from fastapi.responses import RedirectResponse
from app.config import settings
from app.api.routes import router
from app.core.db import init_db

if TYPE_CHECKING:
    from fastapi.routing import APIRoute

api_router = APIRouter()
api_router.include_router(router)

def custom_generate_unique_id(route: APIRoute) -> str:
    if route.tags:
        return f"{route.tags[0]}-{route.name}"
    else:
        return generate_unique_id(route)

app = FastAPI(title=settings.PROJECT_NAME,
              openapi_url=f'{settings.API_V1_STR}/openapi.json',
              generate_unique_id_function=custom_generate_unique_id)

@app.get("/", include_in_schema=False)
def base_url():
    return RedirectResponse(url='/docs',
                            status_code=status.HTTP_301_MOVED_PERMANENTLY)

app.include_router(api_router, prefix=settings.API_V1_STR)
init_db()
