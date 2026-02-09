from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from enum import Enum


class QueryLanguage(str, Enum):
    """Supported query languages."""
    SQL = "sql"
    SPARK_SQL = "spark_sql"
    HIVE_QL = "hive_ql"
    PANDAS = "pandas"
    PYSPARK = "pyspark"


class QueryExecutionStatus(str, Enum):
    """Query execution status states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class QueryRequest(BaseModel):
    """Request model for executing a query."""
    connection_id: str
    query: Optional[str] = None
    natural_language: Optional[str] = None
    query_language: QueryLanguage = QueryLanguage.SQL
    max_results: int = Field(default=1000, ge=1, le=100000)
    timeout_seconds: int = Field(default=300, ge=10, le=3600)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    use_cache: bool = True
    cache_ttl_seconds: int = 300
    
    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": "conn_123",
                "natural_language": "Show me total sales by region for last quarter",
                "query_language": "sql",
                "max_results": 1000,
                "timeout_seconds": 300
            }
        }


class GeneratedQuery(BaseModel):
    """AI-generated query information."""
    original_question: str
    generated_query: str
    query_language: QueryLanguage
    explanation: str
    tables_used: List[str]
    columns_used: List[str]
    confidence_score: float = Field(..., ge=0, le=1)
    suggested_visualization: Optional[str] = None
    execution_warnings: List[str] = Field(default_factory=list)


class QueryResultColumn(BaseModel):
    """Column metadata for query results."""
    name: str
    data_type: str
    nullable: bool = True


class QueryResult(BaseModel):
    """Query execution results."""
    columns: List[QueryResultColumn]
    rows: List[Dict[str, Any]]
    total_rows: int
    truncated: bool
    execution_time_ms: int
    query_id: str


class QueryResponse(BaseModel):
    """Response model for query execution."""
    query_id: str
    status: QueryExecutionStatus
    connection_id: str
    query: Optional[str] = None
    generated_query: Optional[GeneratedQuery] = None
    result: Optional[QueryResult] = None
    error_message: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    rows_affected: Optional[int] = None
    
    class Config:
        from_attributes = True


class QueryHistoryItem(BaseModel):
    """Item in query history."""
    query_id: str
    connection_id: str
    connection_name: str
    query_preview: str
    status: QueryExecutionStatus
    executed_at: datetime
    execution_time_ms: Optional[int]
    rows_returned: Optional[int]
    is_natural_language: bool


class QueryHistoryResponse(BaseModel):
    """Query history response."""
    queries: List[QueryHistoryItem]
    total: int
    page: int
    page_size: int


class AIQueryGenerationRequest(BaseModel):
    """Request for AI-powered query generation."""
    connection_id: str
    question: str = Field(..., min_length=5)
    context: Optional[str] = None
    preferred_tables: Optional[List[str]] = None
    query_language: QueryLanguage = QueryLanguage.SQL
    include_explanation: bool = True
    
    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": "conn_123",
                "question": "What were the top 10 products by revenue in 2023?",
                "query_language": "sql",
                "include_explanation": True
            }
        }


class AIQueryGenerationResponse(BaseModel):
    """Response for AI-powered query generation."""
    success: bool
    query: Optional[GeneratedQuery] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class QueryValidationRequest(BaseModel):
    """Request to validate a query."""
    connection_id: str
    query: str
    query_language: QueryLanguage = QueryLanguage.SQL


class QueryValidationResponse(BaseModel):
    """Response for query validation."""
    valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    estimated_rows: Optional[int] = None
    estimated_cost: Optional[str] = None
    tables_referenced: List[str] = Field(default_factory=list)


class ExportFormat(str, Enum):
    """Supported export formats."""
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"
    EXCEL = "excel"
    PDF = "pdf"


class ExportQueryResultRequest(BaseModel):
    """Request to export query results."""
    query_id: str
    format: ExportFormat
    include_headers: bool = True
    delimiter: Optional[str] = ","
    compression: Optional[str] = None


class ExportQueryResultResponse(BaseModel):
    """Response for export request."""
    export_id: str
    status: QueryExecutionStatus
    download_url: Optional[str] = None
    file_size_bytes: Optional[int] = None
    expires_at: Optional[datetime] = None
    error_message: Optional[str] = None


class QueryCancellationRequest(BaseModel):
    """Request to cancel a running query."""
    query_id: str
    reason: Optional[str] = None


class QueryCancellationResponse(BaseModel):
    """Response for query cancellation."""
    success: bool
    query_id: str
    previous_status: QueryExecutionStatus
    message: str


class BatchQueryRequest(BaseModel):
    """Request for batch query execution."""
    connection_id: str
    queries: List[str]
    continue_on_error: bool = False
    max_parallel: int = Field(default=3, ge=1, le=10)


class BatchQueryResultItem(BaseModel):
    """Result item for batch query execution."""
    query_index: int
    query: str
    status: QueryExecutionStatus
    result: Optional[QueryResult] = None
    error_message: Optional[str] = None
    execution_time_ms: Optional[int] = None


class BatchQueryResponse(BaseModel):
    """Response for batch query execution."""
    batch_id: str
    results: List[BatchQueryResultItem]
    total_queries: int
    successful: int
    failed: int
    started_at: datetime
    completed_at: Optional[datetime] = None
