"""Query execution service."""
import uuid
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

from app.services.connection_service import get_connection_service
from app.services.ai_service import AIService
from app.models.query import (
    QueryRequest, QueryResponse, QueryResult, GeneratedQuery,
    QueryExecutionStatus, AIQueryGenerationRequest, AIQueryGenerationResponse,
    QueryValidationRequest, QueryValidationResponse,
    QueryHistoryItem, QueryHistoryResponse
)
from app.models.metadata import DatabaseMetadata

logger = logging.getLogger(__name__)


class QueryService:
    """Service for executing queries and managing query history."""
    
    def __init__(self):
        self.connection_service = get_connection_service()
        self.ai_service = AIService()
        self._query_history: Dict[str, dict] = {}
        self._active_queries: Dict[str, dict] = {}
    
    async def execute_query(self, request: QueryRequest) -> QueryResponse:
        """Execute a query on a connection."""
        query_id = f"query_{uuid.uuid4().hex[:12]}"
        start_time = datetime.utcnow()
        
        # Create query record
        query_record = {
            "query_id": query_id,
            "connection_id": request.connection_id,
            "status": QueryExecutionStatus.PENDING,
            "query": request.query,
            "natural_language": request.natural_language,
            "started_at": start_time,
            "completed_at": None,
            "result": None,
            "error_message": None
        }
        
        self._active_queries[query_id] = query_record
        
        try:
            # Get connector
            connector = await self.connection_service.get_connector(request.connection_id)
            if not connector:
                query_record["status"] = QueryExecutionStatus.FAILED
                query_record["error_message"] = "Failed to connect to data source"
                return self._to_response(query_record)
            
            # Handle natural language query
            generated_query = None
            query_to_execute = request.query
            
            if request.natural_language and not request.query:
                query_record["status"] = QueryExecutionStatus.RUNNING
                
                # Get metadata for AI context
                metadata = await self.connection_service.get_metadata(request.connection_id)
                
                # Generate query using AI
                generated_query = await self.ai_service.generate_query(
                    question=request.natural_language,
                    metadata=metadata,
                    query_language=request.query_language
                )
                
                query_to_execute = generated_query.generated_query
                query_record["query"] = query_to_execute
            
            # Execute the query
            query_record["status"] = QueryExecutionStatus.RUNNING
            
            result = await connector.execute_query(
                query=query_to_execute,
                parameters=request.parameters,
                max_results=request.max_results,
                timeout=request.timeout_seconds
            )
            
            query_record["status"] = QueryExecutionStatus.COMPLETED
            query_record["result"] = result
            query_record["completed_at"] = datetime.utcnow()
            
            # Add to history
            self._query_history[query_id] = query_record
            
            response = self._to_response(query_record)
            response.generated_query = generated_query
            return response
            
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            query_record["status"] = QueryExecutionStatus.FAILED
            query_record["error_message"] = str(e)
            query_record["completed_at"] = datetime.utcnow()
            self._query_history[query_id] = query_record
            
            return self._to_response(query_record)
        finally:
            # Clean up active queries
            if query_id in self._active_queries:
                del self._active_queries[query_id]
    
    async def generate_query(self, request: AIQueryGenerationRequest) -> AIQueryGenerationResponse:
        """Generate a query from natural language."""
        try:
            # Get metadata for context
            metadata = await self.connection_service.get_metadata(request.connection_id)
            if not metadata:
                return AIQueryGenerationResponse(
                    success=False,
                    error_message="Could not retrieve metadata for the connection"
                )
            
            # Generate query
            generated = await self.ai_service.generate_query(
                question=request.question,
                metadata=metadata,
                query_language=request.query_language,
                preferred_tables=request.preferred_tables
            )
            
            return AIQueryGenerationResponse(
                success=True,
                query=generated,
                metadata={
                    "connection_id": request.connection_id,
                    "tables_available": len(metadata.tables),
                    "generated_at": datetime.utcnow().isoformat()
                }
            )
            
        except Exception as e:
            logger.error(f"Query generation failed: {e}")
            return AIQueryGenerationResponse(
                success=False,
                error_message=str(e)
            )
    
    async def validate_query(self, request: QueryValidationRequest) -> QueryValidationResponse:
        """Validate a query without executing it."""
        try:
            connector = await self.connection_service.get_connector(request.connection_id)
            if not connector:
                return QueryValidationResponse(
                    valid=False,
                    errors=["Failed to connect to data source"]
                )
            
            validation = await connector.validate_query(request.query)
            
            # Extract table references (simple regex-based extraction)
            import re
            table_pattern = r'(?:FROM|JOIN)\s+(\w+)(?:\.(\w+))?'
            matches = re.findall(table_pattern, request.query, re.IGNORECASE)
            tables_referenced = [t[1] if t[1] else t[0] for t in matches]
            
            return QueryValidationResponse(
                valid=validation.get("valid", True),
                errors=validation.get("errors", []),
                warnings=validation.get("warnings", []),
                tables_referenced=list(set(tables_referenced))
            )
            
        except Exception as e:
            return QueryValidationResponse(
                valid=False,
                errors=[str(e)]
            )
    
    async def get_query_status(self, query_id: str) -> Optional[QueryResponse]:
        """Get status of a query."""
        # Check active queries
        if query_id in self._active_queries:
            return self._to_response(self._active_queries[query_id])
        
        # Check history
        if query_id in self._query_history:
            return self._to_response(self._query_history[query_id])
        
        return None
    
    async def cancel_query(self, query_id: str) -> bool:
        """Cancel a running query."""
        if query_id not in self._active_queries:
            return False
        
        query_record = self._active_queries[query_id]
        
        # Try to cancel via connector
        connector = await self.connection_service.get_connector(query_record["connection_id"])
        if connector:
            success = await connector.cancel_query(query_id)
            if success:
                query_record["status"] = QueryExecutionStatus.CANCELLED
                query_record["completed_at"] = datetime.utcnow()
                self._query_history[query_id] = query_record
                del self._active_queries[query_id]
                return True
        
        return False
    
    async def get_query_history(
        self, 
        connection_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> QueryHistoryResponse:
        """Get query history with pagination."""
        queries = []
        
        for query_id, record in self._query_history.items():
            if connection_id and record["connection_id"] != connection_id:
                continue
            
            # Get connection name
            conn = await self.connection_service.get_connection(record["connection_id"])
            conn_name = conn.name if conn else "Unknown"
            
            queries.append(QueryHistoryItem(
                query_id=query_id,
                connection_id=record["connection_id"],
                connection_name=conn_name,
                query_preview=record.get("query", "")[:100] + "..." if record.get("query") else "",
                status=record["status"],
                executed_at=record["started_at"],
                execution_time_ms=self._calculate_execution_time(record),
                rows_returned=record["result"].total_rows if record.get("result") else None,
                is_natural_language=bool(record.get("natural_language"))
            ))
        
        # Sort by executed_at descending
        queries.sort(key=lambda x: x.executed_at, reverse=True)
        
        total = len(queries)
        paginated = queries[offset:offset + limit]
        
        return QueryHistoryResponse(
            queries=paginated,
            total=total,
            page=offset // limit + 1,
            page_size=limit
        )
    
    async def explain_query(
        self, 
        connection_id: str, 
        query: str
    ) -> str:
        """Explain a query in natural language."""
        metadata = await self.connection_service.get_metadata(connection_id)
        if not metadata:
            return "Could not retrieve metadata for explanation"
        
        return await self.ai_service.explain_query(query, metadata)
    
    async def suggest_visualization(
        self, 
        query_id: str
    ) -> Optional[Dict[str, Any]]:
        """Suggest visualization for query results."""
        record = self._query_history.get(query_id)
        if not record or not record.get("result"):
            return None
        
        result = record["result"]
        columns = [c.name for c in result.columns]
        
        return await self.ai_service.suggest_visualization(
            query=record.get("query", ""),
            columns=columns,
            sample_data=result.rows[:10]
        )
    
    def _to_response(self, record: dict) -> QueryResponse:
        """Convert query record to response model."""
        return QueryResponse(
            query_id=record["query_id"],
            status=record["status"],
            connection_id=record["connection_id"],
            query=record.get("query"),
            result=record.get("result"),
            error_message=record.get("error_message"),
            started_at=record["started_at"],
            completed_at=record.get("completed_at"),
            rows_affected=record.get("result").total_rows if record.get("result") else None
        )
    
    def _calculate_execution_time(self, record: dict) -> Optional[int]:
        """Calculate execution time in milliseconds."""
        if record.get("completed_at") and record.get("started_at"):
            return int((record["completed_at"] - record["started_at"]).total_seconds() * 1000)
        return None


# Singleton instance
_query_service: Optional[QueryService] = None


def get_query_service() -> QueryService:
    """Get or create query service singleton."""
    global _query_service
    if _query_service is None:
        _query_service = QueryService()
    return _query_service
