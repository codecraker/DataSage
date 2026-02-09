"""API routes for query execution."""
from fastapi import APIRouter, HTTPException, status
from typing import Optional

from app.services.query_service import get_query_service
from app.models.query import (
    QueryRequest, QueryResponse, AIQueryGenerationRequest,
    AIQueryGenerationResponse, QueryValidationRequest, QueryValidationResponse,
    QueryHistoryResponse
)

router = APIRouter(prefix="/queries", tags=["Queries"])
query_service = get_query_service()


@router.post("/execute", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    """Execute a query on a data source."""
    if not request.query and not request.natural_language:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either 'query' or 'natural_language' must be provided"
        )
    
    return await query_service.execute_query(request)


@router.post("/generate", response_model=AIQueryGenerationResponse)
async def generate_query(request: AIQueryGenerationRequest):
    """Generate a query from natural language."""
    return await query_service.generate_query(request)


@router.post("/validate", response_model=QueryValidationResponse)
async def validate_query(request: QueryValidationRequest):
    """Validate a query without executing it."""
    return await query_service.validate_query(request)


@router.get("/history", response_model=QueryHistoryResponse)
async def get_query_history(
    connection_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    """Get query execution history."""
    return await query_service.get_query_history(connection_id, limit, offset)


@router.get("/{query_id}", response_model=QueryResponse)
async def get_query_status(query_id: str):
    """Get status of a query."""
    response = await query_service.get_query_status(query_id)
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Query {query_id} not found"
        )
    return response


@router.post("/{query_id}/cancel")
async def cancel_query(query_id: str):
    """Cancel a running query."""
    success = await query_service.cancel_query(query_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not cancel query {query_id} - it may not be running"
        )
    return {"status": "cancelled", "query_id": query_id}


@router.get("/{query_id}/explain")
async def explain_query(query_id: str):
    """Get natural language explanation of a query."""
    query_record = await query_service.get_query_status(query_id)
    if not query_record or not query_record.query:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Query {query_id} not found or has no query text"
        )
    
    explanation = await query_service.explain_query(
        query_record.connection_id,
        query_record.query
    )
    return {"explanation": explanation}


@router.get("/{query_id}/visualization")
async def suggest_visualization(query_id: str):
    """Get visualization suggestion for query results."""
    suggestion = await query_service.suggest_visualization(query_id)
    if not suggestion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Query {query_id} not found or has no results"
        )
    return suggestion
