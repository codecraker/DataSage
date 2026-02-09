"""API routes for DataSage Enterprise."""
from fastapi import APIRouter

from app.api.connections import router as connections_router
from app.api.queries import router as queries_router
from app.api.metadata import router as metadata_router

api_router = APIRouter()
api_router.include_router(connections_router)
api_router.include_router(queries_router)
api_router.include_router(metadata_router)

__all__ = ['api_router']
