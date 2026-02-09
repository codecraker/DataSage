"""API routes for metadata management."""
from fastapi import APIRouter, HTTPException, status
from typing import Optional, List
import logging

from app.services.connection_service import get_connection_service
from app.models.metadata import DatabaseMetadata, TableMetadata, MetadataSearchResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/metadata", tags=["Metadata"])
connection_service = get_connection_service()


@router.get("/{connection_id}", response_model=DatabaseMetadata)
async def get_metadata(connection_id: str, refresh: bool = False):
    """Get metadata for a connection."""
    logger.info(f"[Metadata API] Getting metadata for connection: {connection_id}, refresh={refresh}")
    
    if refresh:
        metadata = await connection_service.refresh_metadata(connection_id)
    else:
        metadata = await connection_service.get_metadata(connection_id)
    
    if not metadata:
        logger.warning(f"[Metadata API] Metadata not found for connection: {connection_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Metadata not found for connection {connection_id}"
        )
    
    logger.info(f"[Metadata API] Successfully retrieved metadata: {metadata.total_tables} tables, {metadata.total_columns} columns")
    return metadata


@router.post("/{connection_id}/refresh", response_model=DatabaseMetadata)
async def refresh_metadata(connection_id: str):
    """Refresh metadata for a connection."""
    metadata = await connection_service.refresh_metadata(connection_id)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not refresh metadata for connection {connection_id}"
        )
    return metadata


@router.get("/{connection_id}/tables")
async def list_tables(connection_id: str, schema: Optional[str] = None):
    """List tables for a connection."""
    from app.connectors import create_connector
    
    config = connection_service._connections.get(connection_id)
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )
    
    connector = await connection_service.get_connector(connection_id)
    if not connector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to connect to data source"
        )
    
    tables = await connector.get_tables(schema)
    return {"tables": tables, "count": len(tables)}


@router.get("/{connection_id}/tables/{table_name}", response_model=TableMetadata)
async def get_table_metadata(
    connection_id: str, 
    table_name: str,
    schema: Optional[str] = None
):
    """Get metadata for a specific table."""
    connector = await connection_service.get_connector(connection_id)
    if not connector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to connect to data source"
        )
    
    try:
        metadata = await connector.get_table_metadata(table_name, schema)
        return metadata
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Table {table_name} not found: {str(e)}"
        )


@router.get("/{connection_id}/schemas")
async def list_schemas(connection_id: str):
    """List schemas for a connection."""
    connector = await connection_service.get_connector(connection_id)
    if not connector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to connect to data source"
        )
    
    schemas = await connector.get_schemas()
    return {
        "schemas": [{"name": s.name, "table_count": s.table_count} for s in schemas],
        "count": len(schemas)
    }


@router.get("/{connection_id}/search", response_model=MetadataSearchResponse)
async def search_metadata(
    connection_id: str,
    query: str,
    search_type: str = "all",
    limit: int = 20
):
    """Search metadata within a connection."""
    metadata = await connection_service.get_metadata(connection_id)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Metadata not found for connection {connection_id}"
        )
    
    from app.models.metadata import MetadataSearchResult
    
    results = []
    query_lower = query.lower()
    
    # Search tables
    if search_type in ["all", "tables"]:
        for table in metadata.tables:
            if query_lower in table.name.lower() or (table.description and query_lower in table.description.lower()):
                results.append(MetadataSearchResult(
                    type="table",
                    connection_id=connection_id,
                    connection_name=metadata.connection_name,
                    catalog_name=table.catalog_name,
                    schema_name=table.schema_name,
                    table_name=table.name,
                    full_name=table.full_name,
                    description=table.description,
                    relevance_score=0.9 if query_lower in table.name.lower() else 0.5
                ))
    
    # Search columns
    if search_type in ["all", "columns"]:
        for table in metadata.tables:
            for col in table.columns:
                if query_lower in col.name.lower() or (col.description and query_lower in col.description.lower()):
                    results.append(MetadataSearchResult(
                        type="column",
                        connection_id=connection_id,
                        connection_name=metadata.connection_name,
                        catalog_name=table.catalog_name,
                        schema_name=table.schema_name,
                        table_name=table.name,
                        column_name=col.name,
                        full_name=f"{table.full_name}.{col.name}",
                        description=col.description,
                        data_type=col.original_type,
                        relevance_score=0.8 if query_lower in col.name.lower() else 0.4
                    ))
    
    # Sort by relevance
    results.sort(key=lambda x: x.relevance_score, reverse=True)
    
    return MetadataSearchResponse(
        results=results[:limit],
        total=len(results),
        query=query
    )


@router.post("/{connection_id}/tables/{table_name}/sample")
async def get_table_sample(
    connection_id: str,
    table_name: str,
    schema: Optional[str] = None,
    sample_size: int = 100
):
    """Get sample rows from a table."""
    connector = await connection_service.get_connector(connection_id)
    if not connector:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to connect to data source"
        )
    
    try:
        # Build sample query
        full_table_name = f'"{schema}"."{table_name}"' if schema else f'"{table_name}"'
        query = f"SELECT * FROM {full_table_name} LIMIT {sample_size}"
        
        result = await connector.execute_query(query, max_results=sample_size)
        
        return {
            "table": table_name,
            "schema": schema,
            "sample_size": len(result.rows),
            "columns": [c.name for c in result.columns],
            "rows": result.rows
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sample: {str(e)}"
        )
