from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from enum import Enum


class DataType(str, Enum):
    """Standard data types for columns."""
    STRING = "string"
    INTEGER = "integer"
    BIGINT = "bigint"
    SMALLINT = "smallint"
    DECIMAL = "decimal"
    FLOAT = "float"
    DOUBLE = "double"
    BOOLEAN = "boolean"
    DATE = "date"
    TIMESTAMP = "timestamp"
    TIME = "time"
    DATETIME = "datetime"
    BINARY = "binary"
    ARRAY = "array"
    MAP = "map"
    STRUCT = "struct"
    JSON = "json"
    XML = "xml"
    UNKNOWN = "unknown"


class ColumnStatistics(BaseModel):
    """Statistics for a column."""
    null_count: Optional[int] = None
    distinct_count: Optional[int] = None
    min_value: Optional[Union[str, int, float]] = None
    max_value: Optional[Union[str, int, float]] = None
    avg_value: Optional[float] = None
    std_dev: Optional[float] = None
    most_common_values: Optional[List[Dict[str, Any]]] = None
    histogram: Optional[Dict[str, Any]] = None


class ColumnMetadata(BaseModel):
    """Metadata for a table column."""
    name: str
    data_type: DataType
    original_type: str
    nullable: bool = True
    default_value: Optional[str] = None
    is_primary_key: bool = False
    is_foreign_key: bool = False
    is_unique: bool = False
    is_indexed: bool = False
    max_length: Optional[int] = None
    precision: Optional[int] = None
    scale: Optional[int] = None
    description: Optional[str] = None
    position: int
    statistics: Optional[ColumnStatistics] = None
    sample_values: Optional[List[Any]] = None


class TableType(str, Enum):
    """Types of tables."""
    TABLE = "table"
    VIEW = "view"
    MATERIALIZED_VIEW = "materialized_view"
    EXTERNAL_TABLE = "external_table"
    TEMPORARY_TABLE = "temporary_table"
    PARTITIONED_TABLE = "partitioned_table"
    ICEBERG_TABLE = "iceberg_table"
    DELTA_TABLE = "delta_table"
    HIVE_TABLE = "hive_table"


class TableStatistics(BaseModel):
    """Statistics for a table."""
    row_count: Optional[int] = None
    size_bytes: Optional[int] = None
    file_count: Optional[int] = None
    partition_count: Optional[int] = None
    last_analyzed: Optional[datetime] = None
    last_modified: Optional[datetime] = None
    created_at: Optional[datetime] = None


class PartitionInfo(BaseModel):
    """Partition information for partitioned tables."""
    column_name: str
    data_type: DataType
    values: Optional[List[str]] = None


class TableMetadata(BaseModel):
    """Metadata for a database table."""
    name: str
    schema_name: Optional[str] = None
    catalog_name: Optional[str] = None
    full_name: str
    type: TableType
    description: Optional[str] = None
    columns: List[ColumnMetadata] = Field(default_factory=list)
    primary_keys: List[str] = Field(default_factory=list)
    foreign_keys: List[Dict[str, Any]] = Field(default_factory=list)
    indexes: List[Dict[str, Any]] = Field(default_factory=list)
    partitions: List[PartitionInfo] = Field(default_factory=list)
    statistics: Optional[TableStatistics] = None
    properties: Dict[str, Any] = Field(default_factory=dict)
    sample_queries: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)


class SchemaMetadata(BaseModel):
    """Metadata for a database schema."""
    name: str
    catalog_name: Optional[str] = None
    description: Optional[str] = None
    table_count: int = 0
    tables: List[str] = Field(default_factory=list)
    owner: Optional[str] = None
    created_at: Optional[datetime] = None


class CatalogMetadata(BaseModel):
    """Metadata for a data catalog."""
    name: str
    description: Optional[str] = None
    schema_count: int = 0
    schemas: List[str] = Field(default_factory=list)
    connection_type: str


class DatabaseMetadata(BaseModel):
    """Complete metadata for a database connection."""
    connection_id: str
    connection_name: str
    connection_type: str
    catalogs: List[CatalogMetadata] = Field(default_factory=list)
    schemas: List[SchemaMetadata] = Field(default_factory=list)
    tables: List[TableMetadata] = Field(default_factory=list)
    total_tables: int = 0
    total_columns: int = 0
    last_refreshed: datetime = Field(default_factory=datetime.utcnow)
    refresh_duration_ms: Optional[int] = None


class MetadataRefreshRequest(BaseModel):
    """Request to refresh metadata."""
    connection_id: str
    catalog_filter: Optional[List[str]] = None
    schema_filter: Optional[List[str]] = None
    table_filter: Optional[List[str]] = None
    include_statistics: bool = True
    sample_rows: int = Field(default=100, ge=0, le=1000)
    parallel_jobs: int = Field(default=5, ge=1, le=20)


class MetadataRefreshResponse(BaseModel):
    """Response for metadata refresh."""
    refresh_id: str
    connection_id: str
    status: str
    message: str
    tables_discovered: int = 0
    columns_discovered: int = 0
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class MetadataSearchRequest(BaseModel):
    """Request to search metadata."""
    connection_id: Optional[str] = None
    query: str = Field(..., min_length=1)
    search_type: str = "all"  # all, tables, columns, schemas
    limit: int = Field(default=20, ge=1, le=100)


class MetadataSearchResult(BaseModel):
    """Search result item."""
    type: str  # table, column, schema
    connection_id: str
    connection_name: str
    catalog_name: Optional[str] = None
    schema_name: Optional[str] = None
    table_name: Optional[str] = None
    column_name: Optional[str] = None
    full_name: str
    description: Optional[str] = None
    data_type: Optional[str] = None
    relevance_score: float


class MetadataSearchResponse(BaseModel):
    """Response for metadata search."""
    results: List[MetadataSearchResult]
    total: int
    query: str


class TableLineageInfo(BaseModel):
    """Data lineage information for a table."""
    table_name: str
    upstream_tables: List[str] = Field(default_factory=list)
    downstream_tables: List[str] = Field(default_factory=list)
    column_lineage: List[Dict[str, Any]] = Field(default_factory=list)
    etl_jobs: List[str] = Field(default_factory=list)


class MetadataComparisonRequest(BaseModel):
    """Request to compare metadata between two connections or time points."""
    connection_id: str
    compare_with: Optional[str] = None  # Another connection ID or "previous"
    schema_filter: Optional[List[str]] = None


class MetadataComparisonResult(BaseModel):
    """Result of metadata comparison."""
    tables_added: List[str] = Field(default_factory=list)
    tables_removed: List[str] = Field(default_factory=list)
    tables_modified: List[Dict[str, Any]] = Field(default_factory=list)
    columns_added: List[str] = Field(default_factory=list)
    columns_removed: List[str] = Field(default_factory=list)
    columns_modified: List[Dict[str, Any]] = Field(default_factory=list)


class DataProfileRequest(BaseModel):
    """Request to profile data in a table."""
    connection_id: str
    table_name: str
    schema_name: Optional[str] = None
    column_filter: Optional[List[str]] = None
    sample_size: int = Field(default=10000, ge=100, le=1000000)
    include_histograms: bool = True


class DataProfileResponse(BaseModel):
    """Response for data profiling."""
    profile_id: str
    connection_id: str
    table_name: str
    status: str
    column_profiles: List[Dict[str, Any]] = Field(default_factory=list)
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class SuggestedJoin(BaseModel):
    """Suggested join between tables."""
    left_table: str
    right_table: str
    join_columns: List[Dict[str, str]]
    confidence_score: float
    join_type: str = "inner"


class RelationshipDiscoveryResponse(BaseModel):
    """Response for relationship discovery."""
    connection_id: str
    suggested_joins: List[SuggestedJoin]
    foreign_key_candidates: List[Dict[str, Any]]
