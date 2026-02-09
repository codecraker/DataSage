# DataSage Enterprise - Quick Start Guide

Get up and running with DataSage Enterprise in under 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Web browser (Chrome, Firefox, Safari, Edge)

## Option 1: Automated Startup (Recommended)

### macOS / Linux

```bash
cd datasage-enterprise
./start.sh
```

### Windows

```cmd
cd datasage-enterprise
start.bat
```

This will:
1. Install Python dependencies
2. Create demo database with sample data
3. Start the backend API server (http://localhost:8000)
4. Start the frontend (http://localhost:3000)
5. Open your browser automatically

## Option 2: Manual Startup

### Step 1: Start the Backend

```bash
cd datasage-enterprise/backend

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run with demo data
python startup.py
```

The backend will start on http://localhost:8000

### Step 2: Start the Frontend

```bash
cd datasage-enterprise/frontend

# Option A: Open directly in browser
open index.html  # macOS
xdg-open index.html  # Linux
start index.html  # Windows

# Option B: Use a simple HTTP server
python3 -m http.server 3000
```

Then open http://localhost:3000

## First Steps

1. **Open the app** at http://localhost:3000
2. **Demo connection** is automatically created and tested
3. **Go to the Query tab** and try:
   - Natural language: "Show me total sales by region"
   - SQL: `SELECT * FROM employees LIMIT 10`
4. **Explore the Schema tab** to see all tables and columns
5. **Check Query History** to see past queries

## Demo Data

The demo database includes:
- **200 employees** in 8 departments
- **35 products** across 5 categories
- **500 customers** from various locations
- **5,000 sales** transactions

### Sample Queries to Try

**Natural Language:**
- "What are the top 10 products by revenue?"
- "Show me employee count by department"
- "List all customers in New York"
- "What were total sales in 2023?"

**SQL:**
```sql
-- Top selling products
SELECT p.product_name, SUM(s.quantity) as total_sold
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sold DESC
LIMIT 10;

-- Sales by region
SELECT region, SUM(total_amount) as revenue
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- Employee salaries by department
SELECT department, COUNT(*) as emp_count, 
       ROUND(AVG(salary), 2) as avg_salary
FROM employees
GROUP BY department;
```

## API Documentation

Once running, explore the API:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Adding Your Own Data Sources

1. Click "New" in the Connections sidebar
2. Select your connection type (PostgreSQL, S3, etc.)
3. Enter connection details
4. Click "Test Connection" to verify
5. Start querying!

### Example: Connect to PostgreSQL

```json
{
  "name": "Production DB",
  "connection_type": "postgresql",
  "postgresql_details": {
    "host": "localhost",
    "port": 5432,
    "database": "mydb",
    "username": "user",
    "password": "pass"
  }
}
```

## Troubleshooting

### Port Already in Use

If port 8000 or 3000 is in use:

```bash
# Find and kill processes
lsof -ti:8000 | xargs kill -9
lsof -ti:3000 | xargs kill -9
```

### Backend Not Responding

Check if the backend is running:

```bash
curl http://localhost:8000/health
```

If not, restart it:

```bash
cd backend
uvicorn app.main:app --reload
```

### CORS Errors

The backend is configured to allow all origins. If you see CORS errors:

1. Make sure you're accessing the frontend via http://localhost:3000
2. Check that the backend is running on port 8000

### Missing Dependencies

If you see import errors:

```bash
cd backend
pip install -r requirements.txt
```

## Configuration

### Enable AI Query Generation

To use OpenAI for natural language to SQL:

1. Get an API key from https://platform.openai.com
2. Create `.env` file in `backend/`:

```env
OPENAI_API_KEY=sk-your-api-key-here
```

3. Restart the backend

Without OpenAI, the app uses rule-based query generation (limited functionality).

## Next Steps

- Explore the [API Documentation](http://localhost:8000/docs)
- Read the [Backend README](backend/README.md)
- Read the [Frontend README](frontend/README.md)
- Check the [Main README](README.md) for architecture details

## Getting Help

- Review the API docs at `/docs`
- Check the logs in the terminal
- Open an issue on GitHub

---

**Happy querying! 🚀**
