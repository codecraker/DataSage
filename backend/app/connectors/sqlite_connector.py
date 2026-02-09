"""SQLite connector implementation."""
import sqlite3
import asyncio
import os
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

from app.connectors.base import BaseConnector
from app.models.connection import ConnectionTest, ConnectionStatus
from app.models.metadata import (
    TableMetadata, ColumnMetadata, SchemaMetadata, DatabaseMetadata,
    DataType, TableType, TableStatistics, ColumnStatistics
)
from app.models.query import QueryResult, QueryResultColumn

logger = logging.getLogger(__name__)


class SQLiteConnector(BaseConnector):
    """Connector for SQLite databases."""
    
    def __init__(self, connection_id: str, config: Dict[str, Any]):
        super().__init__(connection_id, config)
        self.db_path = config.get("sqlite_details", {}).get("path", ":memory:")
        self._cursor = None
    
    def _map_sqlite_type(self, sqlite_type: str) -> DataType:
        """Map SQLite type to standard data type."""
        type_mapping = {
            "INTEGER": DataType.INTEGER,
            "REAL": DataType.FLOAT,
            "TEXT": DataType.STRING,
            "BLOB": DataType.BINARY,
            "NUMERIC": DataType.DECIMAL,
            "BOOLEAN": DataType.BOOLEAN,
            "DATETIME": DataType.DATETIME,
            "DATE": DataType.DATE,
            "TIME": DataType.TIME,
        }
        return type_mapping.get(sqlite_type.upper(), DataType.STRING)
    
    async def connect(self) -> bool:
        """Establish connection to SQLite database."""
        try:
            # Validate file path for non-memory databases
            if self.db_path != ":memory:":
                if not os.path.exists(self.db_path):
                    error_msg = f"Database file not found: {self.db_path}"
                    logger.error(error_msg)
                    self._status = ConnectionStatus.ERROR
                    self._error_message = error_msg
                    return False
                
                # Check if file is readable
                if not os.access(self.db_path, os.R_OK):
                    error_msg = f"Database file is not readable: {self.db_path} (Permission denied)"
                    logger.error(error_msg)
                    self._status = ConnectionStatus.ERROR
                    self._error_message = error_msg
                    return False
            
            self._connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
            self._cursor = self._connection.cursor()
            self._status = ConnectionStatus.ACTIVE
            self._error_message = None
            logger.info(f"Connected to SQLite database: {self.db_path}")
            return True
        except Exception as e:
            self._handle_error(e, "connect")
            return False
    
    async def disconnect(self) -> bool:
        """Close SQLite connection."""
        try:
            if self._cursor:
                self._cursor.close()
            if self._connection:
                self._connection.close()
            self._status = ConnectionStatus.INACTIVE
            self._cursor = None
            self._connection = None
            logger.info("Disconnected from SQLite database")
            return True
        except Exception as e:
            self._handle_error(e, "disconnect")
            return False
    
    async def test_connection(self) -> ConnectionTest:
        """Test SQLite connection."""
        start_time = datetime.utcnow()
        try:
            if not self._connection:
                await self.connect()
            
            self._cursor.execute("SELECT sqlite_version()")
            version = self._cursor.fetchone()[0]
            
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            return ConnectionTest(
                success=True,
                message="Connection successful",
                latency_ms=latency,
                server_version=version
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
        """Execute SQL query on SQLite database."""
        if not self._connection:
            await self.connect()
        
        try:
            # Convert named parameters to SQLite format
            if parameters:
                sqlite_params = {f":{k}": v for k, v in parameters.items()}
                self._cursor.execute(query, sqlite_params)
            else:
                self._cursor.execute(query)
            
            # Check if query returns results
            if self._cursor.description:
                columns = [
                    QueryResultColumn(
                        name=desc[0],
                        data_type=self._map_sqlite_type(desc[1]).value if desc[1] else "string",
                        nullable=True
                    )
                    for desc in self._cursor.description
                ]
                
                rows = []
                for i, row in enumerate(self._cursor.fetchall()):
                    if i >= max_results:
                        break
                    rows.append(dict(row))
                
                total_rows = len(rows)
                truncated = total_rows >= max_results
                
                return QueryResult(
                    columns=columns,
                    rows=rows,
                    total_rows=total_rows,
                    truncated=truncated,
                    execution_time_ms=0,
                    query_id=f"query_{datetime.utcnow().timestamp()}"
                )
            else:
                # Non-SELECT query
                self._connection.commit()
                return QueryResult(
                    columns=[QueryResultColumn(name="rows_affected", data_type="integer", nullable=False)],
                    rows=[{"rows_affected": self._cursor.rowcount}],
                    total_rows=1,
                    truncated=False,
                    execution_time_ms=0,
                    query_id=f"query_{datetime.utcnow().timestamp()}"
                )
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    async def get_schemas(self) -> List[SchemaMetadata]:
        """Get schemas (SQLite uses 'main' as default)."""
        return [
            SchemaMetadata(
                name="main",
                description="Default SQLite schema"
            )
        ]
    
    async def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables."""
        if not self._connection:
            await self.connect()
        
        self._cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        return [row[0] for row in self._cursor.fetchall()]
    
    async def get_table_metadata(self, table_name: str, schema: Optional[str] = None) -> TableMetadata:
        """Get metadata for a table."""
        if not self._connection:
            await self.connect()
        
        # Get column information
        self._cursor.execute(f"PRAGMA table_info({table_name})")
        columns_info = self._cursor.fetchall()
        
        columns = []
        for i, col in enumerate(columns_info):
            columns.append(ColumnMetadata(
                name=col[1],
                data_type=self._map_sqlite_type(col[2]),
                original_type=col[2],
                nullable=not col[3],
                default_value=str(col[4]) if col[4] else None,
                is_primary_key=bool(col[5]),
                position=i
            ))
        
        # Get row count
        try:
            self._cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = self._cursor.fetchone()[0]
        except:
            row_count = 0
        
        # Get table info
        self._cursor.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        create_sql = self._cursor.fetchone()
        
        return TableMetadata(
            name=table_name,
            schema_name=schema or "main",
            full_name=f"{schema or 'main'}.{table_name}",
            type=TableType.TABLE,
            columns=columns,
            primary_keys=[c.name for c in columns if c.is_primary_key],
            statistics=TableStatistics(row_count=row_count)
        )
    
    async def get_full_metadata(self) -> DatabaseMetadata:
        """Get complete database metadata."""
        tables = []
        table_names = await self.get_tables()
        
        for table_name in table_names:
            try:
                table_meta = await self.get_table_metadata(table_name)
                tables.append(table_meta)
            except Exception as e:
                logger.warning(f"Failed to get metadata for {table_name}: {e}")
        
        return DatabaseMetadata(
            connection_id=self.connection_id,
            connection_name=self.config.get("name", "SQLite"),
            connection_type="sqlite",
            schemas=[SchemaMetadata(name="main", table_count=len(tables))],
            tables=tables,
            total_tables=len(tables),
            total_columns=sum(len(t.columns) for t in tables)
        )
