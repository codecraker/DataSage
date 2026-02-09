"""Startup script for DataSage Enterprise backend."""
import asyncio
import os
import sys

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.connection_service import get_connection_service
from app.models.connection import ConnectionCreate, ConnectionType


async def setup_demo():
    """Set up demo connections and data."""
    print("🚀 Setting up DataSage Enterprise Demo...")
    
    # Create demo database
    from demo_data import create_demo_database
    db_path = create_demo_database("demo_data.db")
    
    # Create connection service
    service = get_connection_service()
    
    # Create SQLite demo connection
    connection = ConnectionCreate(
        name="Demo Database",
        description="Sample HR and Sales data for demonstration",
        connection_type=ConnectionType.SQLITE,
        sqlite_details={"path": db_path}
    )
    
    result = await service.create_connection(connection)
    print(f"✅ Created connection: {result.id}")
    
    # Test the connection
    test_result = await service.test_connection(result.id)
    print(f"✅ Connection test: {'PASSED' if test_result.success else 'FAILED'}")
    
    if test_result.success:
        # Get metadata
        print("📊 Fetching metadata...")
        metadata = await service.get_metadata(result.id)
        print(f"✅ Discovered {metadata.total_tables} tables with {metadata.total_columns} columns")
        
        for table in metadata.tables:
            print(f"   - {table.full_name} ({len(table.columns)} columns)")
    
    print("\n🎉 Demo setup complete!")
    print(f"\nConnection ID: {result.id}")
    print("Use this ID to execute queries via the API")
    
    return result.id


if __name__ == "__main__":
    connection_id = asyncio.run(setup_demo())
    
    print("\n" + "="*50)
    print("Starting FastAPI server...")
    print("="*50 + "\n")
    
    # Start uvicorn
    os.system("uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
