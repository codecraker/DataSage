from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class ConnectionType(str, Enum):
    """Supported connection types for enterprise data sources."""
    ORACLE = "oracle"
    TERADATA = "teradata"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    HIVE = "hive"
    SPARK = "spark"
    S3 = "s3"
    HDFS = "hdfs"
    ICEBERG = "iceberg"
    SQLITE = "sqlite"


class AuthenticationType(str, Enum):
    """Authentication methods for connections."""
    BASIC = "basic"
    KERBEROS = "kerberos"
    TOKEN = "token"
    IAM = "iam"
    SSL = "ssl"


class ConnectionStatus(str, Enum):
    """Connection status states."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    TESTING = "testing"


class OracleConnectionDetails(BaseModel):
    """Oracle-specific connection details."""
    host: str
    port: int = 1521
    service_name: Optional[str] = None
    sid: Optional[str] = None
    username: str
    password: str
    wallet_location: Optional[str] = None
    ssl_mode: bool = False


class TeradataConnectionDetails(BaseModel):
    """Teradata-specific connection details."""
    host: str
    port: int = 1025
    database: str
    username: str
    password: str
    logmech: Optional[str] = "TD2"
    charset: str = "UTF8"


class PostgreSQLConnectionDetails(BaseModel):
    """PostgreSQL connection details."""
    host: str
    port: int = 5432
    database: str
    username: str
    password: str
    ssl_mode: Optional[str] = "prefer"
    schema: Optional[str] = "public"


class MySQLConnectionDetails(BaseModel):
    """MySQL connection details."""
    host: str
    port: int = 3306
    database: str
    username: str
    password: str
    ssl_ca: Optional[str] = None


class HiveConnectionDetails(BaseModel):
    """Apache Hive connection details."""
    host: str
    port: int = 10000
    database: str = "default"
    username: Optional[str] = None
    password: Optional[str] = None
    auth_mechanism: str = "NONE"
    kerberos_service_name: Optional[str] = None
    use_kerberos: bool = False


class SparkConnectionDetails(BaseModel):
    """Apache Spark connection details."""
    master_url: str
    app_name: str = "DataSage Enterprise"
    executor_memory: str = "2g"
    executor_cores: int = 2
    driver_memory: str = "1g"
    sql_warehouse_dir: Optional[str] = None
    enable_hive_support: bool = True


class S3ConnectionDetails(BaseModel):
    """AWS S3 connection details."""
    bucket: str
    region: str
    access_key_id: Optional[str] = None
    secret_access_key: Optional[str] = None
    session_token: Optional[str] = None
    endpoint_url: Optional[str] = None
    use_iam_role: bool = False
    prefix: str = ""


class HDFSConnectionDetails(BaseModel):
    """Hadoop HDFS connection details."""
    namenode_host: str
    namenode_port: int = 8020
    username: str
    kerberos_principal: Optional[str] = None
    use_kerberos: bool = False
    webhdfs_port: int = 50070
    use_webhdfs: bool = False


class IcebergConnectionDetails(BaseModel):
    """Apache Iceberg table format connection details."""
    catalog_type: str = "hive"  # hive, hadoop, glue, rest
    catalog_uri: Optional[str] = None
    warehouse_location: str
    hive_metastore_uri: Optional[str] = None
    s3_bucket: Optional[str] = None
    region: Optional[str] = None
    access_key_id: Optional[str] = None
    secret_access_key: Optional[str] = None


class SQLiteConnectionDetails(BaseModel):
    """SQLite connection details."""
    path: str = Field(..., description="Path to SQLite database file or ':memory:' for in-memory database")


class ConnectionCredentials(BaseModel):
    """Generic connection credentials wrapper."""
    auth_type: AuthenticationType = AuthenticationType.BASIC
    username: Optional[str] = None
    password: Optional[str] = None
    token: Optional[str] = None
    api_key: Optional[str] = None
    extra_params: Dict[str, Any] = Field(default_factory=dict)


class ConnectionCreate(BaseModel):
    """Request model for creating a new connection."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    connection_type: ConnectionType
    is_active: bool = True
    
    # Connection-specific details (one of these should be provided based on type)
    oracle_details: Optional[OracleConnectionDetails] = None
    teradata_details: Optional[TeradataConnectionDetails] = None
    postgresql_details: Optional[PostgreSQLConnectionDetails] = None
    mysql_details: Optional[MySQLConnectionDetails] = None
    hive_details: Optional[HiveConnectionDetails] = None
    spark_details: Optional[SparkConnectionDetails] = None
    s3_details: Optional[S3ConnectionDetails] = None
    hdfs_details: Optional[HDFSConnectionDetails] = None
    iceberg_details: Optional[IcebergConnectionDetails] = None
    sqlite_details: Optional[SQLiteConnectionDetails] = None
    
    # Advanced options
    connection_timeout: int = 30
    query_timeout: int = 300
    max_connections: int = 10
    
    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Connection name cannot be empty')
        return v.strip()


class ConnectionUpdate(BaseModel):
    """Request model for updating a connection."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    oracle_details: Optional[OracleConnectionDetails] = None
    teradata_details: Optional[TeradataConnectionDetails] = None
    postgresql_details: Optional[PostgreSQLConnectionDetails] = None
    mysql_details: Optional[MySQLConnectionDetails] = None
    hive_details: Optional[HiveConnectionDetails] = None
    spark_details: Optional[SparkConnectionDetails] = None
    s3_details: Optional[S3ConnectionDetails] = None
    hdfs_details: Optional[HDFSConnectionDetails] = None
    iceberg_details: Optional[IcebergConnectionDetails] = None
    sqlite_details: Optional[SQLiteConnectionDetails] = None
    connection_timeout: Optional[int] = None
    query_timeout: Optional[int] = None


class ConnectionResponse(BaseModel):
    """Response model for connection information."""
    id: str
    name: str
    description: Optional[str]
    connection_type: ConnectionType
    status: ConnectionStatus
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_tested_at: Optional[datetime]
    error_message: Optional[str]
    connection_timeout: int
    query_timeout: int
    max_connections: int
    
    class Config:
        from_attributes = True


class ConnectionTest(BaseModel):
    """Connection test request/response model."""
    success: bool
    message: str
    latency_ms: Optional[int] = None
    server_version: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConnectionList(BaseModel):
    """List of connections response."""
    connections: List[ConnectionResponse]
    total: int


class ConnectionDetailResponse(ConnectionResponse):
    """Detailed connection response with full configuration."""
    configuration: Dict[str, Any]
    
    
class FileFormat(str, Enum):
    """Supported file formats for data sources."""
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"
    ORC = "orc"
    AVRO = "avro"
    DELTA = "delta"
    ICEBERG = "iceberg"


class DataSourceInfo(BaseModel):
    """Information about a data source within a connection."""
    name: str
    type: str
    format: Optional[FileFormat] = None
    location: Optional[str] = None
    size_bytes: Optional[int] = None
    last_modified: Optional[datetime] = None
    partition_columns: Optional[List[str]] = None
