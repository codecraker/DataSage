"""DataSage Enterprise - AI-Powered Data Analysis Platform"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time

from app.core.config import settings
from app.api import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    DataSage Enterprise is a production-grade AI-powered data analysis platform.
    
    ## Features
    
    * **Multi-Source Connectivity**: Connect to Oracle, Teradata, PostgreSQL, MySQL, Hive, Spark, S3, HDFS, Iceberg
    * **AI Query Generation**: Generate SQL from natural language questions
    * **Metadata Management**: Automatic schema discovery and metadata caching
    * **Query Execution**: Execute queries with caching and result limits
    * **Enterprise Ready**: Support for big data processing with Spark
    
    ## Supported Data Sources
    
    * Relational: Oracle, Teradata, PostgreSQL, MySQL, SQLite
    * Big Data: Apache Hive, Apache Spark
    * Cloud Storage: AWS S3
    * Distributed File Systems: HDFS
    * Table Formats: Apache Iceberg, Parquet
    """,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.DEBUG else "An unexpected error occurred"
        }
    )


# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": time.time()
    }


@app.get("/info")
async def get_info():
    """Get application information and supported features."""
    from app.connectors import list_supported_connectors
    
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "features": [
            "multi-source-connectivity",
            "ai-query-generation",
            "metadata-management",
            "query-caching",
            "result-export"
        ],
        "supported_sources": list_supported_connectors(),
        "api_version": "v1",
        "docs_url": "/docs"
    }


# Startup event
@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # Log supported connectors
    from app.connectors import list_supported_connectors
    sources = list_supported_connectors()
    available = [s for s in sources if s["available"]]
    logger.info(f"Available connectors: {[s['type'] for s in available]}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info(f"Shutting down {settings.APP_NAME}")
    
    # Clean up connections
    from app.services.connection_service import get_connection_service
    service = get_connection_service()
    
    for conn_id in list(service._connectors.keys()):
        await service.disconnect_connector(conn_id)
        logger.info(f"Disconnected: {conn_id}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
