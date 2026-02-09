# DataSage Enterprise

Production-grade AI-powered data analysis platform that connects to multiple enterprise data sources and generates SQL queries from natural language.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-teal)

## Features

### Multi-Source Connectivity
- **Relational Databases**: Oracle, Teradata, PostgreSQL, MySQL, SQLite
- **Big Data**: Apache Hive, Apache Spark
- **Cloud Storage**: AWS S3
- **Distributed File Systems**: HDFS
- **Table Formats**: Apache Iceberg, Parquet, Delta

### AI-Powered Query Generation
- Natural language to SQL conversion
- Context-aware query generation using database metadata
- Query explanation in plain English
- Visualization suggestions

### Enterprise Features
- Async query execution with timeouts
- Metadata caching and refresh
- Query history and result caching
- Connection pooling and management
- RESTful API with auto-generated docs

## Quick Start

### Prerequisites

- Python 3.8+
- pip

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the Backend with Demo Data

```bash
python startup.py
```

This will:
- Create a demo SQLite database with HR/Sales data
- Set up a connection to the demo database
- Start the FastAPI server on http://localhost:8000

### 3. Open the Frontend

Open `frontend/index.html` in your browser, or serve it:

```bash
cd frontend
python -m http.server 3000
```

Then open http://localhost:3000

## API Documentation

Once the backend is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Example Usage

### Create a Connection

```bash
curl -X POST "http://localhost:8000/api/v1/connections" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Demo Database",
    "connection_type": "sqlite",
    "sqlite_details": {"path": "demo_data.db"}
  }'
```

### Generate Query from Natural Language

```bash
curl -X POST "http://localhost:8000/api/v1/queries/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": "conn_xxx",
    "question": "What are the top 10 products by revenue?"
  }'
```

### Execute Query

```bash
curl -X POST "http://localhost:8000/api/v1/queries/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": "conn_xxx",
    "natural_language": "Show me total sales by region"
  }'
```

## Supported Data Sources

| Source | Status | Driver |
|--------|--------|--------|
| SQLite | ✅ Ready | Built-in |
| PostgreSQL | ✅ Ready | asyncpg |
| S3 | ✅ Ready | boto3 |
| MySQL | 🔄 Partial | aiomysql |
| Oracle | 📋 Planned | cx_Oracle |
| Teradata | 📋 Planned | teradatasql |
| Hive | 📋 Planned | pyhive |
| Spark | 📋 Planned | pyspark |
| HDFS | 📋 Planned | hdfs |
| Iceberg | 📋 Planned | pyiceberg |

## Architecture

```
datasage-enterprise/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── connectors/    # Data source connectors
│   │   ├── core/          # Configuration
│   │   ├── models/        # Pydantic models
│   │   └── services/      # Business logic
│   ├── demo_data.py       # Demo data generator
│   ├── startup.py         # Startup script
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── index.html         # Main HTML
│   ├── app.js             # React application
│   └── README.md          # Frontend docs
└── README.md              # This file
```

## Configuration

Create a `.env` file in the `backend` directory:

```env
# OpenAI (for AI query generation)
OPENAI_API_KEY=sk-your-api-key

# Application
DEBUG=false
MAX_QUERY_RESULTS=10000
```

## Development

### Run Backend Only

```bash
cd backend
uvicorn app.main:app --reload
```

### Run Tests

```bash
cd backend
pytest
```

### Add a New Connector

1. Create a new file in `app/connectors/`
2. Extend `BaseConnector` or appropriate base class
3. Implement required methods
4. Register in `app/connectors/__init__.py`

Example:

```python
from app.connectors.base import BaseConnector

class MyConnector(BaseConnector):
    async def connect(self) -> bool:
        # Implementation
        pass
    
    async def execute_query(self, query, ...):
        # Implementation
        pass
```

## Demo Data

The demo database includes:
- **200 employees** across 8 departments
- **35 products** in 5 categories
- **500 customers** from various cities
- **5,000 sales** transactions

Sample queries to try:
- "Show me total sales by region"
- "What are the top 10 products by revenue?"
- "List employees in the Engineering department"
- "Show sales trends by month"

## Roadmap

- [ ] Full Oracle connector with cx_Oracle
- [ ] Teradata connector with teradatasql
- [ ] Apache Hive connector with pyhive
- [ ] Apache Spark connector with pyspark
- [ ] HDFS connector with hdfs
- [ ] Apache Iceberg table support
- [ ] Query result caching with Redis
- [ ] User authentication and authorization
- [ ] Query scheduling and monitoring
- [ ] Advanced visualizations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Open an issue on GitHub
- Check the API docs at `/docs`
- Review the code in `app/` directory

---

Built with ❤️ using FastAPI, React, and OpenAI.
