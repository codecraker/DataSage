"""Data source connectors for DataSage Enterprise."""
from typing import Dict, Type, Optional
import logging

from app.connectors.base import BaseConnector
from app.models.connection import ConnectionType

logger = logging.getLogger(__name__)

# Connector registry
_connectors: Dict[ConnectionType, Type[BaseConnector]] = {}


def register_connector(connection_type: ConnectionType, connector_class: Type[BaseConnector]):
    """Register a connector class for a connection type."""
    _connectors[connection_type] = connector_class
    logger.info(f"Registered connector for {connection_type}")


def get_connector(connection_type: ConnectionType) -> Optional[Type[BaseConnector]]:
    """Get connector class for a connection type."""
    return _connectors.get(connection_type)


def create_connector(connection_id: str, config: dict) -> Optional[BaseConnector]:
    """Factory function to create appropriate connector."""
    conn_type_str = config.get("connection_type", "")
    
    try:
        conn_type = ConnectionType(conn_type_str)
    except ValueError:
        logger.error(f"Unknown connection type: {conn_type_str}")
        return None
    
    connector_class = get_connector(conn_type)
    if not connector_class:
        logger.error(f"No connector registered for type: {conn_type}")
        return None
    
    return connector_class(connection_id, config)


def list_supported_connectors() -> list:
    """List all supported connection types."""
    return [
        {
            "type": ct.value,
            "name": ct.name,
            "available": ct in _connectors
        }
        for ct in ConnectionType
    ]


# Import and register connectors
try:
    from app.connectors.sqlite_connector import SQLiteConnector
    register_connector(ConnectionType.SQLITE, SQLiteConnector)
except ImportError as e:
    logger.warning(f"SQLite connector not available: {e}")

try:
    from app.connectors.postgresql_connector import PostgreSQLConnector
    register_connector(ConnectionType.POSTGRESQL, PostgreSQLConnector)
except ImportError as e:
    logger.warning(f"PostgreSQL connector not available: {e}")

try:
    from app.connectors.s3_connector import S3Connector
    register_connector(ConnectionType.S3, S3Connector)
except ImportError as e:
    logger.warning(f"S3 connector not available: {e}")

# Placeholder connectors for enterprise sources
# These will be implemented with appropriate drivers


class OracleConnectorPlaceholder(BaseConnector):
    """Placeholder for Oracle connector."""
    
    async def connect(self) -> bool:
        self._error_message = "Oracle connector requires cx_Oracle. Install: pip install cx_Oracle"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="Oracle connector not fully implemented. Requires cx_Oracle library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("Oracle connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


class TeradataConnectorPlaceholder(BaseConnector):
    """Placeholder for Teradata connector."""
    
    async def connect(self) -> bool:
        self._error_message = "Teradata connector requires teradatasql. Install: pip install teradatasql"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="Teradata connector not fully implemented. Requires teradatasql library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("Teradata connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


class HiveConnectorPlaceholder(BaseConnector):
    """Placeholder for Hive connector."""
    
    async def connect(self) -> bool:
        self._error_message = "Hive connector requires pyhive. Install: pip install pyhive[hive]"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="Hive connector not fully implemented. Requires pyhive library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("Hive connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


class SparkConnectorPlaceholder(BaseConnector):
    """Placeholder for Spark connector."""
    
    async def connect(self) -> bool:
        self._error_message = "Spark connector requires pyspark. Install: pip install pyspark"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="Spark connector not fully implemented. Requires pyspark library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("Spark connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


class HDFSConnectorPlaceholder(BaseConnector):
    """Placeholder for HDFS connector."""
    
    async def connect(self) -> bool:
        self._error_message = "HDFS connector requires hdfs or snakebite. Install: pip install hdfs"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="HDFS connector not fully implemented. Requires hdfs library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("HDFS connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


class IcebergConnectorPlaceholder(BaseConnector):
    """Placeholder for Iceberg connector."""
    
    async def connect(self) -> bool:
        self._error_message = "Iceberg connector requires pyiceberg. Install: pip install pyiceberg"
        self._status = ConnectionType.ERROR
        return False
    
    async def disconnect(self) -> bool:
        return True
    
    async def test_connection(self):
        from app.models.connection import ConnectionTest
        return ConnectionTest(
            success=False,
            message="Iceberg connector not fully implemented. Requires pyiceberg library."
        )
    
    async def execute_query(self, query, parameters=None, max_results=1000, timeout=300):
        raise NotImplementedError("Iceberg connector not implemented")
    
    async def get_schemas(self):
        return []
    
    async def get_tables(self, schema=None):
        return []
    
    async def get_table_metadata(self, table_name, schema=None):
        from app.models.metadata import TableMetadata
        return TableMetadata(name=table_name, full_name=table_name, type="table", columns=[])


# Register placeholder connectors
register_connector(ConnectionType.ORACLE, OracleConnectorPlaceholder)
register_connector(ConnectionType.TERADATA, TeradataConnectorPlaceholder)
register_connector(ConnectionType.HIVE, HiveConnectorPlaceholder)
register_connector(ConnectionType.SPARK, SparkConnectorPlaceholder)
register_connector(ConnectionType.HDFS, HDFSConnectorPlaceholder)
register_connector(ConnectionType.ICEBERG, IcebergConnectorPlaceholder)

__all__ = [
    'BaseConnector',
    'create_connector',
    'get_connector',
    'register_connector',
    'list_supported_connectors'
]
