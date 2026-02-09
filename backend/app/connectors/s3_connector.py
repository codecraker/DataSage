"""AWS S3 connector implementation."""
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
import io

try:
    import boto3
    from botocore.exceptions import ClientError
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import pyarrow.parquet as pq
    PYARROW_AVAILABLE = True
except ImportError:
    PYARROW_AVAILABLE = False

from app.connectors.base import FileSystemConnector
from app.models.connection import ConnectionTest, ConnectionStatus
from app.models.metadata import TableMetadata, DataType, TableType, ColumnMetadata
from app.models.query import QueryResult, QueryResultColumn

logger = logging.getLogger(__name__)


class S3Connector(FileSystemConnector):
    """Connector for AWS S3 storage."""
    
    def __init__(self, connection_id: str, config: Dict[str, Any]):
        super().__init__(connection_id, config)
        details = config.get("s3_details", {})
        self.bucket = details.get("bucket", "")
        self.region = details.get("region", "us-east-1")
        self.access_key_id = details.get("access_key_id")
        self.secret_access_key = details.get("secret_access_key")
        self.session_token = details.get("session_token")
        self.endpoint_url = details.get("endpoint_url")
        self.use_iam_role = details.get("use_iam_role", False)
        self.prefix = details.get("prefix", "")
        self._s3_client = None
        self._s3_resource = None
    
    def _get_boto3_session(self):
        """Create boto3 session with appropriate credentials."""
        if self.use_iam_role:
            return boto3.Session()
        elif self.access_key_id and self.secret_access_key:
            return boto3.Session(
                aws_access_key_id=self.access_key_id,
                aws_secret_access_key=self.secret_access_key,
                aws_session_token=self.session_token,
                region_name=self.region
            )
        else:
            return boto3.Session(region_name=self.region)
    
    async def connect(self) -> bool:
        """Establish connection to S3."""
        if not BOTO3_AVAILABLE:
            self._error_message = "boto3 not installed. Run: pip install boto3"
            self._status = ConnectionStatus.ERROR
            return False
        
        try:
            session = self._get_boto3_session()
            self._s3_client = session.client(
                's3',
                endpoint_url=self.endpoint_url
            )
            self._s3_resource = session.resource(
                's3',
                endpoint_url=self.endpoint_url
            )
            self._status = ConnectionStatus.ACTIVE
            self._error_message = None
            logger.info(f"Connected to S3 bucket: {self.bucket}")
            return True
        except Exception as e:
            self._handle_error(e, "connect")
            return False
    
    async def disconnect(self) -> bool:
        """Close S3 connection."""
        self._s3_client = None
        self._s3_resource = None
        self._status = ConnectionStatus.INACTIVE
        logger.info("Disconnected from S3")
        return True
    
    async def test_connection(self) -> ConnectionTest:
        """Test S3 connection."""
        start_time = datetime.utcnow()
        try:
            if not self._s3_client:
                await self.connect()
            
            # Try to list objects in bucket
            response = self._s3_client.list_objects_v2(
                Bucket=self.bucket,
                MaxKeys=1,
                Prefix=self.prefix
            )
            
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            return ConnectionTest(
                success=True,
                message=f"Successfully connected to bucket '{self.bucket}'",
                latency_ms=latency,
                server_version="S3"
            )
        except ClientError as e:
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            error_code = e.response['Error']['Code']
            return ConnectionTest(
                success=False,
                message=f"S3 connection failed: {error_code} - {str(e)}",
                latency_ms=latency
            )
        except Exception as e:
            latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            return ConnectionTest(
                success=False,
                message=f"Connection failed: {str(e)}",
                latency_ms=latency
            )
    
    async def list_files(
        self, 
        path: str = "", 
        pattern: Optional[str] = None,
        recursive: bool = False
    ) -> List[Dict[str, Any]]:
        """List files in S3 bucket."""
        if not self._s3_client:
            await self.connect()
        
        prefix = f"{self.prefix}/{path}".strip("/")
        
        try:
            paginator = self._s3_client.get_paginator('list_objects_v2')
            pages = paginator.paginate(Bucket=self.bucket, Prefix=prefix)
            
            files = []
            for page in pages:
                for obj in page.get('Contents', []):
                    key = obj['Key']
                    
                    # Skip if not matching pattern
                    if pattern and pattern not in key:
                        continue
                    
                    # Skip directories
                    if key.endswith('/'):
                        continue
                    
                    files.append({
                        'key': key,
                        'size': obj['Size'],
                        'last_modified': obj['LastModified'],
                        'etag': obj['ETag']
                    })
            
            return files
        except Exception as e:
            logger.error(f"Failed to list files: {e}")
            raise
    
    async def read_file(
        self, 
        path: str, 
        format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """Read a file from S3 and return as query result."""
        if not self._s3_client:
            await self.connect()
        
        options = options or {}
        key = f"{self.prefix}/{path}".strip("/")
        
        try:
            response = self._s3_client.get_object(Bucket=self.bucket, Key=key)
            content = response['Body'].read()
            
            format_lower = format.lower()
            
            if format_lower == 'csv':
                return self._read_csv(content, options)
            elif format_lower == 'json':
                return self._read_json(content, options)
            elif format_lower == 'parquet':
                return self._read_parquet(content, options)
            else:
                raise ValueError(f"Unsupported format: {format}")
        
        except Exception as e:
            logger.error(f"Failed to read file {key}: {e}")
            raise
    
    def _read_csv(self, content: bytes, options: Dict[str, Any]) -> QueryResult:
        """Read CSV content."""
        if not PANDAS_AVAILABLE:
            raise ImportError("pandas required for CSV reading")
        
        delimiter = options.get('delimiter', ',')
        header = options.get('header', 0)
        
        df = pd.read_csv(
            io.BytesIO(content),
            delimiter=delimiter,
            header=header,
            nrows=options.get('limit', 1000)
        )
        
        columns = [
            QueryResultColumn(
                name=str(col),
                data_type=self._map_pandas_type(str(df[col].dtype)),
                nullable=True
            )
            for col in df.columns
        ]
        
        rows = df.to_dict('records')
        
        return QueryResult(
            columns=columns,
            rows=rows,
            total_rows=len(rows),
            truncated=len(df) >= options.get('limit', 1000),
            execution_time_ms=0,
            query_id=f"s3_read_{datetime.utcnow().timestamp()}"
        )
    
    def _read_json(self, content: bytes, options: Dict[str, Any]) -> QueryResult:
        """Read JSON content."""
        if not PANDAS_AVAILABLE:
            raise ImportError("pandas required for JSON reading")
        
        lines = options.get('lines', False)
        
        if lines:
            df = pd.read_json(io.BytesIO(content), lines=True, nrows=options.get('limit', 1000))
        else:
            df = pd.read_json(io.BytesIO(content), nrows=options.get('limit', 1000))
        
        columns = [
            QueryResultColumn(
                name=str(col),
                data_type=self._map_pandas_type(str(df[col].dtype)),
                nullable=True
            )
            for col in df.columns
        ]
        
        rows = df.to_dict('records')
        
        return QueryResult(
            columns=columns,
            rows=rows,
            total_rows=len(rows),
            truncated=len(df) >= options.get('limit', 1000),
            execution_time_ms=0,
            query_id=f"s3_read_{datetime.utcnow().timestamp()}"
        )
    
    def _read_parquet(self, content: bytes, options: Dict[str, Any]) -> QueryResult:
        """Read Parquet content."""
        if not PYARROW_AVAILABLE:
            raise ImportError("pyarrow required for Parquet reading")
        
        table = pq.read_table(io.BytesIO(content))
        df = table.to_pandas()
        
        limit = options.get('limit', 1000)
        if len(df) > limit:
            df = df.head(limit)
            truncated = True
        else:
            truncated = False
        
        columns = [
            QueryResultColumn(
                name=str(col),
                data_type=self._map_pandas_type(str(df[col].dtype)),
                nullable=True
            )
            for col in df.columns
        ]
        
        rows = df.to_dict('records')
        
        return QueryResult(
            columns=columns,
            rows=rows,
            total_rows=len(rows),
            truncated=truncated,
            execution_time_ms=0,
            query_id=f"s3_read_{datetime.utcnow().timestamp()}"
        )
    
    def _map_pandas_type(self, dtype: str) -> str:
        """Map pandas dtype to standard type."""
        if 'int' in dtype:
            return 'integer'
        elif 'float' in dtype:
            return 'float'
        elif 'bool' in dtype:
            return 'boolean'
        elif 'datetime' in dtype:
            return 'timestamp'
        else:
            return 'string'
    
    async def write_file(
        self, 
        path: str, 
        data: QueryResult,
        format: str,
        options: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Write data to S3 file."""
        if not self._s3_client:
            await self.connect()
        
        options = options or {}
        key = f"{self.prefix}/{path}".strip("/")
        
        try:
            if not PANDAS_AVAILABLE:
                raise ImportError("pandas required for file writing")
            
            df = pd.DataFrame(data.rows)
            
            format_lower = format.lower()
            buffer = io.BytesIO()
            
            if format_lower == 'csv':
                df.to_csv(buffer, index=False)
            elif format_lower == 'json':
                df.to_json(buffer, orient='records', lines=options.get('lines', False))
            elif format_lower == 'parquet':
                if not PYARROW_AVAILABLE:
                    raise ImportError("pyarrow required for Parquet writing")
                df.to_parquet(buffer, index=False)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            buffer.seek(0)
            self._s3_client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=buffer.getvalue()
            )
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to write file {key}: {e}")
            raise
    
    async def execute_query(
        self, 
        query: str, 
        parameters: Optional[Dict[str, Any]] = None,
        max_results: int = 1000,
        timeout: int = 300
    ) -> QueryResult:
        """Execute query - for S3 this reads a file."""
        # For S3, query is interpreted as a file path
        format = parameters.get('format', 'csv') if parameters else 'csv'
        options = {'limit': max_results}
        return await self.read_file(query, format, options)
    
    async def get_schemas(self) -> List:
        """Get schemas - not applicable for S3."""
        return []
    
    async def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get tables - lists files in bucket."""
        files = await self.list_files()
        return [f['key'] for f in files]
    
    async def get_table_metadata(self, table_name: str, schema: Optional[str] = None) -> TableMetadata:
        """Get metadata for a file."""
        # Infer format from extension
        if table_name.endswith('.parquet'):
            format = 'parquet'
        elif table_name.endswith('.json'):
            format = 'json'
        else:
            format = 'csv'
        
        # Read sample to get schema
        result = await self.read_file(table_name, format, {'limit': 1})
        
        columns = [
            ColumnMetadata(
                name=col.name,
                data_type=DataType.STRING,  # Simplified mapping
                original_type=col.data_type,
                nullable=col.nullable,
                position=i
            )
            for i, col in enumerate(result.columns)
        ]
        
        return TableMetadata(
            name=table_name,
            full_name=f"s3://{self.bucket}/{table_name}",
            type=TableType.EXTERNAL_TABLE,
            columns=columns,
            location=f"s3://{self.bucket}/{table_name}"
        )
