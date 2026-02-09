"""AI service for query generation and natural language processing."""
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.core.config import settings
from app.models.query import GeneratedQuery, QueryLanguage
from app.models.metadata import DatabaseMetadata, TableMetadata, ColumnMetadata

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered query generation and analysis."""
    
    def __init__(self):
        self.openai_client = None
        self.model = settings.OPENAI_MODEL
        
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info(f"AI Service initialized with model: {self.model}")
        else:
            logger.warning("OpenAI not configured - using rule-based query generation")
    
    def _build_metadata_context(self, metadata: DatabaseMetadata) -> str:
        """Build context string from database metadata."""
        context_parts = []
        
        for table in metadata.tables[:20]:  # Limit to 20 tables
            table_info = f"\nTable: {table.full_name}"
            if table.description:
                table_info += f" - {table.description}"
            
            columns_info = []
            for col in table.columns[:15]:  # Limit columns per table
                col_desc = f"{col.name} ({col.original_type})"
                if col.is_primary_key:
                    col_desc += " [PK]"
                columns_info.append(col_desc)
            
            if columns_info:
                table_info += f"\n  Columns: {', '.join(columns_info)}"
            
            if table.primary_keys:
                table_info += f"\n  Primary Keys: {', '.join(table.primary_keys)}"
            
            context_parts.append(table_info)
        
        return "\n".join(context_parts)
    
    def _generate_sql_prompt(
        self, 
        question: str, 
        metadata: DatabaseMetadata,
        query_language: QueryLanguage
    ) -> str:
        """Generate the prompt for SQL query generation."""
        
        dialect_map = {
            QueryLanguage.SQL: "standard SQL",
            QueryLanguage.SPARK_SQL: "Apache Spark SQL",
            QueryLanguage.HIVE_QL: "Apache HiveQL",
            QueryLanguage.PANDAS: "pandas DataFrame operations",
            QueryLanguage.PYSPARK: "PySpark DataFrame operations"
        }
        
        dialect = dialect_map.get(query_language, "standard SQL")
        
        metadata_context = self._build_metadata_context(metadata)
        
        prompt = f"""You are an expert data analyst and SQL developer. Your task is to generate {dialect} queries based on natural language questions.

Database Schema:
{metadata_context}

User Question: {question}

Generate a {dialect} query to answer this question. Follow these guidelines:
1. Use only tables and columns that exist in the schema
2. Use appropriate JOINs when combining data from multiple tables
3. Use proper aggregation functions (SUM, AVG, COUNT, etc.) when needed
4. Add appropriate WHERE clauses for filtering
5. Use meaningful aliases for readability
6. Include comments to explain complex logic
7. Limit results to a reasonable number (e.g., 1000) unless specified otherwise

Respond in JSON format with the following structure:
{{
    "query": "the generated SQL query",
    "explanation": "brief explanation of what the query does",
    "tables_used": ["list", "of", "tables"],
    "columns_used": ["list", "of", "columns"],
    "confidence_score": 0.95,
    "suggested_visualization": "table|chart|bar|line|pie|scatter",
    "warnings": ["any warnings or notes"]
}}
"""
        return prompt
    
    async def generate_query(
        self, 
        question: str, 
        metadata: DatabaseMetadata,
        query_language: QueryLanguage = QueryLanguage.SQL,
        preferred_tables: Optional[List[str]] = None
    ) -> GeneratedQuery:
        """Generate a query from natural language using AI."""
        
        if self.openai_client:
            return await self._generate_with_openai(question, metadata, query_language)
        else:
            return await self._generate_rule_based(question, metadata, query_language)
    
    async def _generate_with_openai(
        self, 
        question: str, 
        metadata: DatabaseMetadata,
        query_language: QueryLanguage
    ) -> GeneratedQuery:
        """Generate query using OpenAI API."""
        try:
            prompt = self._generate_sql_prompt(question, metadata, query_language)
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a helpful data analyst that generates SQL queries from natural language questions."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return GeneratedQuery(
                original_question=question,
                generated_query=result.get("query", ""),
                query_language=query_language,
                explanation=result.get("explanation", ""),
                tables_used=result.get("tables_used", []),
                columns_used=result.get("columns_used", []),
                confidence_score=result.get("confidence_score", 0.8),
                suggested_visualization=result.get("suggested_visualization"),
                execution_warnings=result.get("warnings", [])
            )
            
        except Exception as e:
            logger.error(f"OpenAI query generation failed: {e}")
            # Fallback to rule-based
            return await self._generate_rule_based(question, metadata, query_language)
    
    async def _generate_rule_based(
        self, 
        question: str, 
        metadata: DatabaseMetadata,
        query_language: QueryLanguage
    ) -> GeneratedQuery:
        """Generate query using rule-based approach (fallback)."""
        
        question_lower = question.lower()
        tables = metadata.tables
        
        # Simple keyword matching for table selection
        selected_tables = []
        for table in tables:
            table_keywords = [table.name.lower()] + [col.name.lower() for col in table.columns[:5]]
            if any(kw in question_lower for kw in table_keywords if len(kw) > 3):
                selected_tables.append(table)
        
        if not selected_tables and tables:
            selected_tables = [tables[0]]
        
        # Build a simple SELECT query
        if selected_tables:
            primary_table = selected_tables[0]
            columns = [c.name for c in primary_table.columns[:5]]
            
            # Detect aggregation keywords
            agg_functions = []
            if any(word in question_lower for word in ['total', 'sum', 'amount']):
                agg_functions.append('SUM')
            if any(word in question_lower for word in ['average', 'avg', 'mean']):
                agg_functions.append('AVG')
            if any(word in question_lower for word in ['count', 'number', 'how many']):
                agg_functions.append('COUNT')
            
            # Build query
            if agg_functions and len(columns) >= 2:
                # Try to find a numeric column
                numeric_cols = [c.name for c in primary_table.columns 
                               if any(t in c.original_type.lower() for t in ['int', 'float', 'decimal', 'numeric'])]
                
                if numeric_cols:
                    agg_col = numeric_cols[0]
                    group_col = columns[0] if columns[0] != agg_col else columns[1]
                    query = f"SELECT {group_col}, {agg_functions[0]}({agg_col}) as {agg_functions[0].lower()}_{agg_col}\nFROM {primary_table.full_name}\nGROUP BY {group_col}\nLIMIT 1000"
                else:
                    query = f"SELECT {', '.join(columns)}\nFROM {primary_table.full_name}\nLIMIT 1000"
            else:
                query = f"SELECT {', '.join(columns)}\nFROM {primary_table.full_name}\nLIMIT 1000"
            
            explanation = f"Generated a SELECT query on table '{primary_table.full_name}' based on keywords found in your question."
            confidence = 0.6
        else:
            query = "-- Could not determine appropriate tables for this query\n-- Please specify table names explicitly"
            explanation = "Could not identify relevant tables. Please provide more specific information."
            confidence = 0.3
        
        return GeneratedQuery(
            original_question=question,
            generated_query=query,
            query_language=query_language,
            explanation=explanation,
            tables_used=[t.full_name for t in selected_tables],
            columns_used=columns if selected_tables else [],
            confidence_score=confidence,
            suggested_visualization="table",
            execution_warnings=["This is a rule-based query. Please review before executing."]
        )
    
    async def explain_query(
        self, 
        query: str, 
        metadata: DatabaseMetadata
    ) -> str:
        """Explain what a query does in natural language."""
        
        if not self.openai_client:
            return "Query explanation requires OpenAI API configuration."
        
        try:
            metadata_context = self._build_metadata_context(metadata)
            
            prompt = f"""Explain the following SQL query in simple, natural language:

Database Schema:
{metadata_context}

Query:
{query}

Provide a brief explanation that a non-technical person could understand."""
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful data analyst."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Query explanation failed: {e}")
            return f"Could not explain query: {str(e)}"
    
    async def suggest_visualization(
        self, 
        query: str, 
        columns: List[str],
        sample_data: List[Dict]
    ) -> Dict[str, Any]:
        """Suggest appropriate visualization for query results."""
        
        # Simple heuristic-based suggestion
        numeric_cols = []
        categorical_cols = []
        date_cols = []
        
        for col in columns:
            col_lower = col.lower()
            if any(x in col_lower for x in ['date', 'time', 'timestamp', 'created', 'updated']):
                date_cols.append(col)
            elif any(x in col_lower for x in ['count', 'sum', 'total', 'amount', 'price', 'revenue', 'sales', 'qty', 'quantity']):
                numeric_cols.append(col)
            elif any(x in col_lower for x in ['id', 'code', 'name', 'type', 'category', 'status', 'region']):
                categorical_cols.append(col)
        
        # Determine best visualization
        if len(date_cols) > 0 and len(numeric_cols) > 0:
            viz_type = "line"
            x_axis = date_cols[0]
            y_axis = numeric_cols[0]
        elif len(categorical_cols) > 0 and len(numeric_cols) > 0:
            viz_type = "bar"
            x_axis = categorical_cols[0]
            y_axis = numeric_cols[0]
        elif len(categorical_cols) == 2 and len(numeric_cols) == 0:
            viz_type = "pie"
            x_axis = categorical_cols[0]
            y_axis = categorical_cols[1]
        else:
            viz_type = "table"
            x_axis = columns[0] if columns else None
            y_axis = numeric_cols[0] if numeric_cols else (columns[1] if len(columns) > 1 else None)
        
        return {
            "type": viz_type,
            "x_axis": x_axis,
            "y_axis": y_axis,
            "title": f"Visualization of {y_axis} by {x_axis}" if x_axis and y_axis else "Query Results"
        }
