"""PostgreSQL connector implementation using asyncpg."""
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
import asyncio

try:
    import asyncpg
    ASYNCPG_AVAILABLE = True
except ImportError:
    ASYNCPG_AVAILABLE = False

from app.connectors.base import JDBCConnector
from app.models.connection import ConnectionTest, ConnectionStatus
from app.models.metadata import (
    TableMetadata, ColumnMetadata, SchemaMetadata,
    DataType, TableType, TableStatistics
)
from app.models.query import QueryResult, QueryResultColumn

logger = logging.getLogger(__name__)


class PostgreSQLConnector(JDBCConnector):
    """Connector for PostgreSQL databases."""
    
    def __init__(self, connection_id: str, config: Dict[str, Any]):
        super().__init__(connection_id, config)
        details = config.get("postgresql_details", {})
        self.host = details.get("host", "localhost")
        self.port = details.get("port", 5432)
        self.database = details.get("database", "postgres")
        self.username = details.get("username", "")
        self.password = details.get("password", "")
        self.schema = details.get("schema", "public")
        self.ssl_mode = details.get("ssl_mode", "prefer")
    
    def _map_postgres_type(self, pg_type: str) -> DataType:
        """Map PostgreSQL type to standard data type."""
        type_mapping = {
            "bigint": DataType.BIGINT,
            "bigserial": DataType.BIGINT,
            "bit": DataType.BINARY,
            "bit varying": DataType.BINARY,
            "boolean": DataType.BOOLEAN,
            "box": DataType.STRING,
            "bytea": DataType.BINARY,
            "character": DataType.STRING,
            "character varying": DataType.STRING,
            "cidr": DataType.STRING,
            "circle": DataType.STRING,
            "date": DataType.DATE,
            "double precision": DataType.DOUBLE,
            "inet": DataType.STRING,
            "integer": DataType.INTEGER,
            "interval": DataType.STRING,
            "json": DataType.JSON,
            "jsonb": DataType.JSON,
            "line": DataType.STRING,
            "lseg": DataType.STRING,
            "macaddr": DataType.STRING,
            "macaddr8": DataType.STRING,
            "money": DataType.DECIMAL,
            "numeric": DataType.DECIMAL,
            "path": DataType.STRING,
            "pg_lsn": DataType.STRING,
            "pg_snapshot": DataType.STRING,
            "point": DataType.STRING,
            "polygon": DataType.STRING,
            "real": DataType.FLOAT,
            "smallint": DataType.SMALLINT,
            "smallserial": DataType.SMALLINT,
            "serial": DataType.INTEGER,
            "text": DataType.STRING,
            "time": DataType.TIME,
            "time with time zone": DataType.TIME,
            "timestamp": DataType.TIMESTAMP,
            "timestamp with time zone": DataType.TIMESTAMP,
            "tsquery": DataType.STRING,
            "tsvector": DataType.STRING,
            "txid_snapshot": DataType.STRING,
            "uuid": DataType.STRING,
            "xml": DataType.XML,
            "ARRAY": DataType.ARRAY,
        }
        return type_mapping.get(pg_type.lower(), DataType.STRING)
    
    async def connect(self) -> bool:
        """Establish connection to PostgreSQL database."""
        if not ASYNCPG_AVAILABLE:
            self._error_message = "asyncpg not installed. Run: pip install asyncpg"
            self._status = ConnectionStatus.ERROR
            return False
        
        try:
            ssl = self.ssl_mode if self.ssl_mode != "disable" else None
            self._connection = await asyncpg.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password,
                ssl=ssl
            )
            self._status = ConnectionStatus.ACTIVE
            self._error_message = None
            logger.info(f"Connected to PostgreSQL: {self.host}:{self.port}/{self.database}")
            return True
        except Exception as e:
            self._handle_error(e, "connect")
            return False
    
    async def disconnect(self) -> bool:
        """Close PostgreSQL connection."""
        try:
            if self._connection:
                await self._connection.close()
            self._status = ConnectionStatus.INACTIVE
            self._connection = None
            logger.info("Disconnected from PostgreSQL")
            return True
        except Exception as e:
            self._handle_error(e, "disconnect")
            return False
    
    async def test_connection(self) -> ConnectionTest:
        """Test PostgreSQL connection."""
        start_time = datetime.utcnow()
        try:
            if not self._connection:
                await self.connect()
            
            version = await self._connection.fetchval("SELECT version()")
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            return ConnectionTest(
                success=True,
                message="Connection successful",
                latency_ms=latency,
                server_version=version.split()[1] if version else None
            )
        except Exception as e:
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            return ConnectionTest(
                success=False,
                message=f"Connection failed: {str(e)}",
                latency_ms=latency
            )
    
    async def execute_query(
        self, 
        query: str, 
        parameters: Optional[Dict[str, Any]] = None,
        max_results: int = 1000,
        timeout: int = 300
    ) -> QueryResult:
        """Execute SQL query on PostgreSQL database."""
        if not self._connection:
            await self.connect()
        
        try:
            start_time = datetime.utcnow()
            
            # Add LIMIT if not present for SELECT queries
            if query.strip().upper().startswith("SELECT") and "LIMIT" not in query.upper():
                query = f"{query} LIMIT {max_results + 1}"
            
            if parameters:
                rows = await self._connection.fetch(query, *parameters.values())
            else:
                rows = await self._connection.fetch(query)
            
            execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            if rows:
                # Get column info from first row
                columns = [
                    QueryResultColumn(
                        name=key,
                        data_type=self._map_postgres_type(str(type(value).__name__)).value,
                        nullable=True
                    )
                    for key, value in dict(rows[0]).items()
                ]
                
                result_rows = [dict(row) for row in rows[:max_results]]
                truncated = len(rows) > max_results
                
                return QueryResult(
                    columns=columns,
                    rows=result_rows,
                    total_rows=len(result_rows),
                    truncated=truncated,
                    execution_time_ms=execution_time,
                    query_id=f"query_{datetime.utcnow().timestamp()}"
                )
            else:
                return QueryResult(
                    columns=[],
                    rows=[],
                    total_rows=0,
                    truncated=False,
                    execution_time_ms=execution_time,
                    query_id=f"query_{datetime.utcnow().timestamp()}"
                )
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    async def get_schemas(self) -> List[SchemaMetadata]:
        """Get list of schemas."""
        if not self._connection:
            await self.connect()
        
        query = """
            SELECT schema_name 
            FROM information_schema.schemata 
            WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast')
            ORDER BY schema_name
        """
        rows = await self._connection.fetch(query)
        
        schemas = []
        for row in rows:
            schema_name = row["schema_name"]
            table_count = await self._connection.fetchval(
                "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = $1",
                schema_name
            )
            schemas.append(SchemaMetadata(
                name=schema_name,
                table_count=table_count
            ))
        
        return schemas
    
    async def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables."""
        if not self._connection:
            await self.connect()
        
        target_schema = schema or self.schema
        query = """
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = $1 AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """
        rows = await self._connection.fetch(query, target_schema)
        return [row["table_name"] for row in rows]
    
    async def get_table_metadata(self, table_name: str, schema: Optional[str] = None) -> TableMetadata:
        """Get metadata for a table."""
        if not self._connection:
            await self.connect()
        
        target_schema = schema or self.schema
        
        # Get columns
        column_query = """
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default,
                character_maximum_length,
                numeric_precision,
                numeric_scale,
                ordinal_position
            FROM information_schema.columns
            WHERE table_schema = $1 AND table_name = $2
            ORDER BY ordinal_position
        """
        column_rows = await self._connection.fetch(column_query, target_schema, table_name)
        
        columns = []
        for row in column_rows:
            columns.append(ColumnMetadata(
                name=row["column_name"],
                data_type=self._map_postgres_type(row["data_type"]),
                original_type=row["data_type"],
                nullable=row["is_nullable"] == "YES",
                default_value=row["column_default"],
                max_length=row["character_maximum_length"],
                precision=row["numeric_precision"],
                scale=row["numeric_scale"],
                position=row["ordinal_position"]
            ))
        
        # Get primary keys
        pk_query = """
            SELECT kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu 
                ON tc.constraint_name = kcu.constraint_name
            WHERE tc.table_schema = $1 AND tc.table_name = $2
                AND tc.constraint_type = 'PRIMARY KEY'
        """
        pk_rows = await self._connection.fetch(pk_query, target_schema, table_name)
        primary_keys = [row["column_name"] for row in pk_rows]
        
        # Get row count
        try:
            count_query = f'SELECT COUNT(*) FROM "{target_schema}"."{table_name}"'
            row_count = await self._connection.fetchval(count_query)
        except Exception as e:
            logger.warning(f"Could not get row count: {e}")
            row_count = None
        
        return TableMetadata(
            name=table_name,
            schema_name=target_schema,
            full_name=f"{target_schema}.{table_name}",
            type=TableType.TABLE,
            columns=columns,
            primary_keys=primary_keys,
            statistics=TableStatistics(row_count=row_count)
        )
