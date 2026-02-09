# DataSage Enterprise Frontend

React-based frontend for DataSage Enterprise - AI-Powered Data Analysis Platform.

## Features

- **Modern React UI**: Built with React 18 and Tailwind CSS
- **Connection Management**: Create, test, and manage data source connections
- **AI Query Generation**: Natural language to SQL with OpenAI integration
- **Schema Browser**: Visual exploration of database schemas
- **Query Editor**: Execute SQL queries with syntax highlighting
- **Results Viewer**: View and export query results

## Quick Start

### 1. Start the Backend

```bash
cd ../backend
python startup.py
```

### 2. Open the Frontend

Simply open `index.html` in your browser:

```bash
# On macOS
open index.html

# On Linux
xdg-open index.html

# On Windows
start index.html
```

Or serve it with a simple HTTP server:

```bash
python -m http.server 3000
```

Then open http://localhost:3000

## Development

### Project Structure

```
frontend/
├── index.html      # Main HTML file
├── app.js          # React application
└── README.md       # This file
```

### CDN Dependencies

- React 18 - UI library
- Tailwind CSS - Styling
- Font Awesome - Icons
- Chart.js - Charts (for future use)

### Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## API Integration

The frontend communicates with the FastAPI backend at `http://localhost:8000/api/v1`.

### Key Endpoints

- `GET /connections` - List connections
- `POST /queries/execute` - Execute query
- `POST /queries/generate` - Generate query from natural language
- `GET /metadata/{id}` - Get database metadata

## Troubleshooting

### CORS Issues

If you see CORS errors, make sure the backend is running and CORS is configured:

```python
# In backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Backend Not Found

Ensure the backend is running on port 8000:

```bash
curl http://localhost:8000/health
```

## License

MIT
