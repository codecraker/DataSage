"""Connection management service."""
import uuid
import logging
from typing import Dict, Optional, List
from datetime import datetime

from app.connectors import create_connector, list_supported_connectors
from app.models.connection import (
    ConnectionCreate, ConnectionResponse, ConnectionUpdate, 
    ConnectionTest, ConnectionStatus, ConnectionList,
    ConnectionDetailResponse
)
from app.models.metadata import DatabaseMetadata

logger = logging.getLogger(__name__)


class ConnectionService:
    """Service for managing data source connections."""
    
    def __init__(self):
        # In-memory storage for connections (use database in production)
        self._connections: Dict[str, dict] = {}
        self._connectors: Dict[str, any] = {}
        self._metadata_cache: Dict[str, DatabaseMetadata] = {}
    
    async def create_connection(self, connection_data: ConnectionCreate) -> ConnectionResponse:
        """Create a new connection."""
        connection_id = f"conn_{uuid.uuid4().hex[:12]}"
        
        # Store connection config
        config = connection_data.dict()
        config["id"] = connection_id
        config["created_at"] = datetime.utcnow()
        config["updated_at"] = datetime.utcnow()
        config["status"] = ConnectionStatus.INACTIVE
        config["last_tested_at"] = None
        config["error_message"] = None
        
        self._connections[connection_id] = config
        
        logger.info(f"Created connection: {connection_id} ({connection_data.connection_type})")
        
        return self._to_response(config)
    
    async def get_connection(self, connection_id: str) -> Optional[ConnectionResponse]:
        """Get connection by ID."""
        config = self._connections.get(connection_id)
        if not config:
            return None
        return self._to_response(config)
    
    async def get_connection_detail(self, connection_id: str) -> Optional[ConnectionDetailResponse]:
        """Get detailed connection information."""
        config = self._connections.get(connection_id)
        if not config:
            return None
        
        # Get configuration without sensitive data
        safe_config = {k: v for k, v in config.items() 
                      if k not in ['password', 'secret_access_key', 'token']}
        
        response = self._to_response(config)
        return ConnectionDetailResponse(
            **response.dict(),
            configuration=safe_config
        )
    
    async def list_connections(
        self, 
        connection_type: Optional[str] = None,
        active_only: bool = False
    ) -> ConnectionList:
        """List all connections with optional filtering."""
        connections = []
        
        for config in self._connections.values():
            if connection_type and config.get("connection_type") != connection_type:
                continue
            if active_only and not config.get("is_active", False):
                continue
            connections.append(self._to_response(config))
        
        # Sort by created_at descending
        connections.sort(key=lambda x: x.created_at, reverse=True)
        
        return ConnectionList(
            connections=connections,
            total=len(connections)
        )
    
    async def update_connection(
        self, 
        connection_id: str, 
        update_data: ConnectionUpdate
    ) -> Optional[ConnectionResponse]:
        """Update an existing connection."""
        config = self._connections.get(connection_id)
        if not config:
            return None
        
        # Update fields
        update_dict = update_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            if value is not None:
                config[key] = value
        
        config["updated_at"] = datetime.utcnow()
        
        # Reset connector if exists
        if connection_id in self._connectors:
            del self._connectors[connection_id]
        
        logger.info(f"Updated connection: {connection_id}")
        
        return self._to_response(config)
    
    async def delete_connection(self, connection_id: str) -> bool:
        """Delete a connection."""
        if connection_id not in self._connections:
            return False
        
        # Clean up connector
        if connection_id in self._connectors:
            connector = self._connectors[connection_id]
            await connector.disconnect()
            del self._connectors[connection_id]
        
        # Clean up metadata cache
        if connection_id in self._metadata_cache:
            del self._metadata_cache[connection_id]
        
        del self._connections[connection_id]
        logger.info(f"Deleted connection: {connection_id}")
        return True
    
    async def test_connection(self, connection_id: str) -> ConnectionTest:
        """Test a connection."""
        config = self._connections.get(connection_id)
        if not config:
            return ConnectionTest(
                success=False,
                message="Connection not found"
            )
        
        config["status"] = ConnectionStatus.TESTING
        
        try:
            connector = create_connector(connection_id, config)
            if not connector:
                config["status"] = ConnectionStatus.ERROR
                config["error_message"] = "Failed to create connector"
                return ConnectionTest(
                    success=False,
                    message="Failed to create connector for this connection type"
                )
            
            result = await connector.test_connection()
            
            config["last_tested_at"] = datetime.utcnow()
            if result.success:
                config["status"] = ConnectionStatus.ACTIVE
                config["error_message"] = None
            else:
                config["status"] = ConnectionStatus.ERROR
                config["error_message"] = result.message
            
            return result
            
        except Exception as e:
            config["status"] = ConnectionStatus.ERROR
            config["error_message"] = str(e)
            config["last_tested_at"] = datetime.utcnow()
            return ConnectionTest(
                success=False,
                message=f"Test failed: {str(e)}"
            )
    
    async def get_connector(self, connection_id: str):
        """Get or create connector for a connection."""
        # Return cached connector if available and active
        if connection_id in self._connectors:
            connector = self._connectors[connection_id]
            if connector.status == ConnectionStatus.ACTIVE:
                return connector
        
        # Create new connector
        config = self._connections.get(connection_id)
        if not config:
            return None
        
        connector = create_connector(connection_id, config)
        if not connector:
            return None
        
        # Connect and cache
        success = await connector.connect()
        if success:
            self._connectors[connection_id] = connector
            config["status"] = ConnectionStatus.ACTIVE
            return connector
        else:
            config["status"] = ConnectionStatus.ERROR
            config["error_message"] = connector.error_message
            return None
    
    async def disconnect_connector(self, connection_id: str) -> bool:
        """Disconnect a connector."""
        if connection_id in self._connectors:
            connector = self._connectors[connection_id]
            await connector.disconnect()
            del self._connectors[connection_id]
            
            config = self._connections.get(connection_id)
            if config:
                config["status"] = ConnectionStatus.INACTIVE
            
            return True
        return False
    
    async def get_metadata(self, connection_id: str, use_cache: bool = True) -> Optional[DatabaseMetadata]:
        """Get metadata for a connection."""
        # Check cache
        if use_cache and connection_id in self._metadata_cache:
            logger.debug(f"Metadata cache hit for connection: {connection_id}")
            return self._metadata_cache[connection_id]
        
        logger.info(f"Fetching metadata for connection: {connection_id}")
        # Get connector and fetch metadata
        connector = await self.get_connector(connection_id)
        if not connector:
            logger.error(f"Failed to get connector for connection: {connection_id}")
            return None
        
        try:
            metadata = await connector.get_full_metadata()
            logger.info(f"Successfully retrieved metadata for {connection_id}: {metadata.total_tables} tables")
            self._metadata_cache[connection_id] = metadata
            return metadata
        except Exception as e:
            logger.error(f"Failed to get metadata for {connection_id}: {e}", exc_info=True)
            return None
    
    async def refresh_metadata(self, connection_id: str) -> Optional[DatabaseMetadata]:
        """Refresh metadata for a connection."""
        logger.info(f"Refreshing metadata for connection: {connection_id}")
        # Clear cache
        if connection_id in self._metadata_cache:
            del self._metadata_cache[connection_id]
        
        # Fetch fresh metadata
        return await self.get_metadata(connection_id, use_cache=False)
    
    def get_supported_types(self) -> List[dict]:
        """Get list of supported connection types."""
        return list_supported_connectors()
    
    def _to_response(self, config: dict) -> ConnectionResponse:
        """Convert config to response model."""
        return ConnectionResponse(
            id=config["id"],
            name=config["name"],
            description=config.get("description"),
            connection_type=config["connection_type"],
            status=config.get("status", ConnectionStatus.INACTIVE),
            is_active=config.get("is_active", True),
            created_at=config["created_at"],
            updated_at=config["updated_at"],
            last_tested_at=config.get("last_tested_at"),
            error_message=config.get("error_message"),
            connection_timeout=config.get("connection_timeout", 30),
            query_timeout=config.get("query_timeout", 300),
            max_connections=config.get("max_connections", 10)
        )


# Singleton instance
_connection_service: Optional[ConnectionService] = None


def get_connection_service() -> ConnectionService:
    """Get or create connection service singleton."""
    global _connection_service
    if _connection_service is None:
        _connection_service = ConnectionService()
    return _connection_service
