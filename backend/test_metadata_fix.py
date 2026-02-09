#!/usr/bin/env python3
"""Test script to verify metadata fixes work correctly."""
import asyncio
import sys
sys.path.insert(0, '.')

from app.connectors.sqlite_connector import SQLiteConnector
from app.services.connection_service import get_connection_service

async def test_scenarios():
    """Test different scenarios."""
    
    print("\n" + "="*60)
    print("Testing SQLite Metadata Fixes")
    print("="*60)
    
    # Scenario 1: Non-existent file
    print("\n[Test 1] Connecting to non-existent file...")
    config1 = {
        "id": "test1",
        "name": "Test - Non-existent",
        "connection_type": "sqlite",
        "sqlite_details": {"path": "/path/that/does/not/exist.db"}
    }
    connector1 = SQLiteConnector("test1", config1)
    success1 = await connector1.connect()
    print(f"Result: {success1}")
    print(f"Status: {connector1.status}")
    print(f"Error: {connector1.error_message}")
    assert not success1, "Should fail for non-existent file"
    assert connector1.error_message, "Should have error message"
    print("✓ PASS: Non-existent file properly rejected\n")
    
    # Scenario 2: Valid demo database
    print("[Test 2] Connecting to valid demo database...")
    db_path = '/home/oh20210736-ud/Documents/AI_Data_Query_Engine/datasage-enterprise/backend/demo_data.db'
    config2 = {
        "id": "test2",
        "name": "Test - Demo DB",
        "connection_type": "sqlite",
        "sqlite_details": {"path": db_path}
    }
    connector2 = SQLiteConnector("test2", config2)
    success2 = await connector2.connect()
    print(f"Result: {success2}")
    print(f"Status: {connector2.status}")
    
    assert success2, "Should connect to valid database"
    assert connector2.error_message is None, "Should have no error message"
    print("✓ PASS: Valid database connected successfully\n")
    
    # Test metadata retrieval
    print("[Test 3] Retrieving metadata from demo database...")
    metadata = await connector2.get_full_metadata()
    print(f"Total tables: {metadata.total_tables}")
    print(f"Total columns: {metadata.total_columns}")
    print(f"Tables: {[t.name for t in metadata.tables]}")
    
    assert metadata.total_tables == 5, f"Expected 5 tables, got {metadata.total_tables}"
    assert metadata.total_columns == 38, f"Expected 38 columns, got {metadata.total_columns}"
    
    table_names = [t.name for t in metadata.tables]
    expected_tables = ['customers', 'departments', 'employees', 'products', 'sales']
    assert table_names == expected_tables, f"Expected {expected_tables}, got {table_names}"
    print("✓ PASS: Metadata retrieved correctly\n")
    
    # Scenario 3: In-memory database (empty)
    print("[Test 4] Connecting to in-memory database...")
    config3 = {
        "id": "test3",
        "name": "Test - In-Memory",
        "connection_type": "sqlite",
        "sqlite_details": {"path": ":memory:"}
    }
    connector3 = SQLiteConnector("test3", config3)
    success3 = await connector3.connect()
    print(f"Result: {success3}")
    print(f"Status: {connector3.status}")
    
    assert success3, "Should connect to in-memory database"
    
    metadata3 = await connector3.get_full_metadata()
    print(f"Total tables: {metadata3.total_tables}")
    assert metadata3.total_tables == 0, "In-memory database should have 0 tables"
    print("✓ PASS: In-memory database (empty) handled correctly\n")
    
    # Scenario 4: Test via connection service
    print("[Test 5] Testing via ConnectionService...")
    service = get_connection_service()
    
    # Create connection
    from app.models.connection import ConnectionCreate
    conn_data = ConnectionCreate(
        name="Test Service Connection",
        connection_type="sqlite",
        sqlite_details={"path": db_path}
    )
    created = await service.create_connection(conn_data)
    print(f"Created connection: {created.id}")
    
    # Get metadata
    metadata = await service.get_metadata(created.id)
    print(f"Metadata via service: {metadata.total_tables} tables")
    assert metadata.total_tables == 5, "Service should return metadata"
    print("✓ PASS: ConnectionService metadata retrieval works\n")
    
    print("="*60)
    print("All tests passed! ✓")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        asyncio.run(test_scenarios())
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
