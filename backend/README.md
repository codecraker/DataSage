# DataSage Enterprise Backend

Production-grade AI-powered data analysis platform backend built with FastAPI.

## Features

- **Multi-Source Connectivity**: Oracle, Teradata, PostgreSQL, MySQL, Hive, Spark, S3, HDFS, Iceberg
- **AI Query Generation**: Natural language to SQL using OpenAI GPT-4
- **Metadata Management**: Automatic schema discovery and caching
- **Query Execution**: Async query execution with result caching
- **Enterprise Ready**: Support for big data processing

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables (Optional)

```bash
export OPENAI_API_KEY="your-api-key"  # For AI query generation
```

### 3. Run with Demo Data

```bash
python startup.py
```

This will:
- Create a demo SQLite database with sample HR/Sales data
- Set up a connection to the demo database
- Start the FastAPI server on http://localhost:8000

### 4. Access API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Connections
- `POST /api/v1/connections` - Create connection
- `GET /api/v1/connections` - List connections
- `GET /api/v1/connections/{id}` - Get connection
- `PUT /api/v1/connections/{id}` - Update connection
- `DELETE /api/v1/connections/{id}` - Delete connection
- `POST /api/v1/connections/{id}/test` - Test connection

### Queries
- `POST /api/v1/queries/execute` - Execute query
- `POST /api/v1/queries/generate` - Generate query from natural language
- `POST /api/v1/queries/validate` - Validate query
- `GET /api/v1/queries/history` - Query history

### Metadata
- `GET /api/v1/metadata/{connection_id}` - Get metadata
- `POST /api/v1/metadata/{connection_id}/refresh` - Refresh metadata
- `GET /api/v1/metadata/{connection_id}/tables` - List tables
- `GET /api/v1/metadata/{connection_id}/tables/{name}` - Table metadata

## Example Usage

### Create a Connection

```bash
curl -X POST "http://localhost:8000/api/v1/connections" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "PostgreSQL Production",
    "description": "Production database",
    "connection_type": "postgresql",
    "postgresql_details": {
      "host": "localhost",
      "port": 5432,
      "database": "mydb",
      "username": "user",
      "password": "pass"
    }
  }'
```

### Execute Natural Language Query

```bash
curl -X POST "http://localhost:8000/api/v1/queries/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": "conn_xxx",
    "natural_language": "Show me total sales by region for 2023",
    "max_results": 100
  }'
```

### Generate Query

```bash
curl -X POST "http://localhost:8000/api/v1/queries/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": "conn_xxx",
    "question": "What are the top 10 products by revenue?"
  }'
```

## Supported Data Sources

| Source | Status | Requirements |
|--------|--------|--------------|
| SQLite | ✅ Ready | Built-in |
| PostgreSQL | ✅ Ready | `pip install asyncpg` |
| MySQL | 🔄 Partial | `pip install aiomysql` |
| Oracle | 📋 Planned | `pip install cx_Oracle` |
| Teradata | 📋 Planned | `pip install teradatasql` |
| Hive | 📋 Planned | `pip install pyhive` |
| Spark | 📋 Planned | `pip install pyspark` |
| S3 | ✅ Ready | `pip install boto3` |
| HDFS | 📋 Planned | `pip install hdfs` |
| Iceberg | 📋 Planned | `pip install pyiceberg` |

## Architecture

```
backend/
├── app/
│   ├── api/           # API routes
│   ├── connectors/    # Data source connectors
│   ├── core/          # Configuration
│   ├── models/        # Pydantic models
│   └── services/      # Business logic
├── demo_data.py       # Demo data generator
└── startup.py         # Startup script
```

## Development

### Run Tests

```bash
pytest
```

### Format Code

```bash
black app/
isort app/
```

## License

MIT
