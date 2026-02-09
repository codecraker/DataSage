"""Base connector class for all data sources."""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, AsyncGenerator
from contextlib import asynccontextmanager
import logging

from app.models.connection import ConnectionTest, ConnectionStatus
from app.models.metadata import TableMetadata, DatabaseMetadata, SchemaMetadata
from app.models.query import QueryResult, QueryResultColumn

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Abstract base class for all data source connectors."""
    
    def __init__(self, connection_id: str, config: Dict[str, Any]):
        self.connection_id = connection_id
        self.config = config
        self._connection = None
        self._status = ConnectionStatus.INACTIVE
        self._error_message: Optional[str] = None
    
    @property
    def status(self) -> ConnectionStatus:
        """Get current connection status."""
        return self._status
    
    @property
    def error_message(self) -> Optional[str]:
        """Get last error message."""
        return self._error_message
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the data source."""
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """Close connection to the data source."""
        pass
    
    @abstractmethod
    async def test_connection(self) -> ConnectionTest:
        """Test the connection and return status."""
        pass
    
    @abstractmethod
    async def execute_query(
        self, 
        query: str, 
        parameters: Optional[Dict[str, Any]] = None,
        max_results: int = 1000,
        timeout: int = 300
    ) -> QueryResult:
        """Execute a query and return results."""
        pass
    
    @abstractmethod
    async def get_schemas(self) -> List[SchemaMetadata]:
        """Get list of schemas from the data source."""
        pass
    
    @abstractmethod
    async def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables from the data source."""
        pass
    
    @abstractmethod
    async def get_table_metadata(self, table_name: str, schema: Optional[str] = None) -> TableMetadata:
        """Get detailed metadata for a specific table."""
        pass
    
    async def get_full_metadata(self) -> DatabaseMetadata:
        """Get complete metadata for the database."""
        schemas = await self.get_schemas()
        tables = []
        
        for schema in schemas:
            schema_tables = await self.get_tables(schema.name)
            for table_name in schema_tables:
                try:
                    table_meta = await self.get_table_metadata(table_name, schema.name)
                    tables.append(table_meta)
                except Exception as e:
                    logger.warning(f"Failed to get metadata for {schema.name}.{table_name}: {e}")
        
        return DatabaseMetadata(
            connection_id=self.connection_id,
            connection_name=self.config.get("name", "Unknown"),
            connection_type=self.config.get("connection_type", "unknown"),
            schemas=schemas,
            tables=tables,
            total_tables=len(tables),
            total_columns=sum(len(t.columns) for t in tables)
        )
    
    async def validate_query(self, query: str) -> Dict[str, Any]:
        """Validate a query without executing it."""
        return {
            "valid": True,
            "errors": [],
            "warnings": []
        }
    
    async def cancel_query(self, query_id: str) -> bool:
        """Cancel a running query."""
        return False
    
    def _map_data_type(self, native_type: str) -> str:
        """Map native data type to standard data type."""
        return "string"
    
    def _handle_error(self, error: Exception, context: str = "") -> None:
        """Handle and log errors."""
        self._status = ConnectionStatus.ERROR
        self._error_message = str(error)
        logger.error(f"Connector error in {context}: {error}")
    
    @asynccontextmanager
    async def session(self):
        """Context manager for connection sessions."""
        try:
            await self.connect()
            yield self
        finally:
            await self.disconnect()


class FileSystemConnector(BaseConnector, ABC):
    """Base class for file system connectors (S3, HDFS, Local)."""
    
    @abstractmethod
    async def list_files(
        self, 
        path: str, 
        pattern: Optional[str] = None,
        recursive: bool = False
    ) -> List[Dict[str, Any]]:
        """List files in the given path."""
        pass
    
    @abstractmethod
    async def read_file(
        self, 
        path: str, 
        format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """Read a file and return as query result."""
        pass
    
    @abstractmethod
    async def write_file(
        self, 
        path: str, 
        data: QueryResult,
        format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Write data to a file."""
        pass


class JDBCConnector(BaseConnector, ABC):
    """Base class for JDBC-based connectors (Oracle, Teradata, PostgreSQL, MySQL)."""
    
    def __init__(self, connection_id: str, config: Dict[str, Any]):
        super().__init__(connection_id, config)
        self.driver_class: Optional[str] = None
        self.jdbc_url_template: Optional[str] = None
    
    def _build_jdbc_url(self) -> str:
        """Build JDBC connection URL."""
        return ""
    
    async def get_table_statistics(self, table_name: str, schema: Optional[str] = None) -> Dict[str, Any]:
        """Get statistics for a table."""
        return {}
    
    async def sample_table(
        self, 
        table_name: str, 
        schema: Optional[str] = None,
        sample_size: int = 100
    ) -> List[Dict[str, Any]]:
        """Get sample rows from a table."""
        query = f"SELECT * FROM {schema}.{table_name} LIMIT {sample_size}"
        result = await self.execute_query(query, max_results=sample_size)
        return result.rows


class SparkConnector(BaseConnector, ABC):
    """Base class for Spark-based connectors."""
    
    @abstractmethod
    async def register_temp_table(
        self, 
        name: str, 
        path: str, 
        format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Register a temporary table from a file."""
        pass
    
    @abstractmethod
    async def get_spark_session(self) -> Any:
        """Get the Spark session object."""
        pass
    
    async def execute_spark_sql(self, query: str, max_results: int = 1000) -> QueryResult:
        """Execute Spark SQL query."""
        return await self.execute_query(query, max_results=max_results)
