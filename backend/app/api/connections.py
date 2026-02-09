"""API routes for connection management."""
from fastapi import APIRouter, HTTPException, status
from typing import Optional

from app.services.connection_service import get_connection_service
from app.models.connection import (
    ConnectionCreate, ConnectionResponse, ConnectionUpdate,
    ConnectionTest, ConnectionList, ConnectionDetailResponse
)

router = APIRouter(prefix="/connections", tags=["Connections"])
connection_service = get_connection_service()


@router.post("", response_model=ConnectionResponse, status_code=status.HTTP_201_CREATED)
async def create_connection(connection: ConnectionCreate):
    """Create a new data source connection."""
    return await connection_service.create_connection(connection)


@router.get("", response_model=ConnectionList)
async def list_connections(
    connection_type: Optional[str] = None,
    active_only: bool = False
):
    """List all connections with optional filtering."""
    return await connection_service.list_connections(connection_type, active_only)


@router.get("/supported-types")
async def get_supported_types():
    """Get list of supported connection types."""
    return {"types": connection_service.get_supported_types()}


@router.get("/{connection_id}", response_model=ConnectionResponse)
async def get_connection(connection_id: str):
    """Get connection by ID."""
    connection = await connection_service.get_connection(connection_id)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )
    return connection


@router.get("/{connection_id}/detail", response_model=ConnectionDetailResponse)
async def get_connection_detail(connection_id: str):
    """Get detailed connection information."""
    connection = await connection_service.get_connection_detail(connection_id)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )
    return connection


@router.put("/{connection_id}", response_model=ConnectionResponse)
async def update_connection(connection_id: str, update: ConnectionUpdate):
    """Update an existing connection."""
    connection = await connection_service.update_connection(connection_id, update)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )
    return connection


@router.delete("/{connection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_connection(connection_id: str):
    """Delete a connection."""
    success = await connection_service.delete_connection(connection_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )


@router.post("/{connection_id}/test", response_model=ConnectionTest)
async def test_connection(connection_id: str):
    """Test a connection."""
    result = await connection_service.test_connection(connection_id)
    return result


@router.post("/{connection_id}/connect")
async def connect(connection_id: str):
    """Establish connection to data source."""
    connector = await connection_service.get_connector(connection_id)
    if not connector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to establish connection"
        )
    return {"status": "connected", "connection_id": connection_id}


@router.post("/{connection_id}/disconnect")
async def disconnect(connection_id: str):
    """Disconnect from data source."""
    success = await connection_service.disconnect_connector(connection_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to disconnect or connection not active"
        )
    return {"status": "disconnected", "connection_id": connection_id}
