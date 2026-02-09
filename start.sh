#!/bin/bash

# DataSage Enterprise - Startup Script (Fixed Version)
# This script starts both the backend and frontend with proper error handling

set -e

echo "🚀 Starting DataSage Enterprise..."
echo "=================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Variables to track running processes
BACKEND_PID=""
FRONTEND_PID=""

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Function to check if a port is in use (more portable)
check_port() {
    local port=$1
    if command -v lsof &> /dev/null; then
        lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1
    elif command -v netstat &> /dev/null; then
        netstat -tuln 2>/dev/null | grep ":$port " >/dev/null
    else
        # Fallback: try to connect to the port
        timeout 1 bash -c "echo >/dev/tcp/127.0.0.1/$port" 2>/dev/null
    fi
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Cleaning up...${NC}"
    
    if [ -n "$BACKEND_PID" ] && kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo "Stopping backend (PID: $BACKEND_PID)..."
        kill -TERM "$BACKEND_PID" 2>/dev/null || true
        sleep 1
        kill -9 "$BACKEND_PID" 2>/dev/null || true
    fi
    
    if [ -n "$FRONTEND_PID" ] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
        echo "Stopping frontend (PID: $FRONTEND_PID)..."
        kill -TERM "$FRONTEND_PID" 2>/dev/null || true
        sleep 1
        kill -9 "$FRONTEND_PID" 2>/dev/null || true
    fi
    
    echo -e "${GREEN}Services stopped.${NC}"
}

# Set up trap to handle Ctrl+C and script exit
trap cleanup INT TERM EXIT

# Check required directories exist
echo -e "${BLUE}Validating directory structure...${NC}"
if [ ! -d "$SCRIPT_DIR/backend" ]; then
    echo -e "${RED}❌ Backend directory not found at $SCRIPT_DIR/backend${NC}"
    exit 1
fi
if [ ! -d "$SCRIPT_DIR/frontend" ]; then
    echo -e "${RED}❌ Frontend directory not found at $SCRIPT_DIR/frontend${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Directory structure validated${NC}"

# Check Python installation
echo -e "${BLUE}Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python version: $PYTHON_VERSION${NC}"

# Start Backend
echo ""
echo -e "${BLUE}Starting Backend...${NC}"
echo "-------------------"

cd "$SCRIPT_DIR/backend"

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f ".deps_installed" ] || [ "requirements.txt" -nt ".deps_installed" ]; then
    echo "Installing dependencies..."
    pip install -q -r requirements.txt
    touch .deps_installed
fi

# Check if backend port is already in use
if check_port 8000 2>/dev/null; then
    echo -e "${YELLOW}⚠ Port 8000 is already in use. Skipping backend start.${NC}"
    BACKEND_PID=""
else
    # Create demo data and start backend
    if [ -f "demo_data.py" ]; then
        echo "Setting up demo data..."
        python3 demo_data.py || echo -e "${YELLOW}⚠ Warning: demo_data.py failed to execute${NC}"
    fi
    
    echo "Starting FastAPI server..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > /tmp/backend.log 2>&1 &
    BACKEND_PID=$!
    echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"
    
    # Wait for backend to be ready
    echo "Waiting for backend to start..."
    MAX_ATTEMPTS=60
    ATTEMPTS=0
    while [ $ATTEMPTS -lt $MAX_ATTEMPTS ]; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Backend is ready on http://localhost:8000${NC}"
            break
        fi
        ATTEMPTS=$((ATTEMPTS + 1))
        sleep 1
    done
    
    if [ $ATTEMPTS -eq $MAX_ATTEMPTS ]; then
        echo -e "${YELLOW}⚠ Warning: Backend health check timed out. It may still be starting.${NC}"
    fi
fi

# Start Frontend
echo ""
echo -e "${BLUE}Starting Frontend...${NC}"
echo "--------------------"

cd "$SCRIPT_DIR/frontend"

# Check if frontend port is already in use
if check_port 3000 2>/dev/null; then
    echo -e "${YELLOW}⚠ Port 3000 is already in use. Skipping frontend start.${NC}"
    FRONTEND_PID=""
else
    # Check if there's a package.json (Node.js frontend)
    if [ -f "package.json" ]; then
        echo "Detected Node.js frontend. Starting npm server..."
        if ! command -v npm &> /dev/null; then
            echo -e "${YELLOW}⚠ npm not found. Falling back to Python http.server${NC}"
            python3 -m http.server 3000 > /tmp/frontend.log 2>&1 &
        else
            npm start > /tmp/frontend.log 2>&1 &
        fi
    else
        # Fallback to Python http server for static files
        echo "Starting Python HTTP server for static files..."
        python3 -m http.server 3000 > /tmp/frontend.log 2>&1 &
    fi
    
    FRONTEND_PID=$!
    echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"
    
    # Wait for frontend to be accessible
    sleep 2
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Frontend is accessible on http://localhost:3000${NC}"
    else
        echo -e "${YELLOW}⚠ Warning: Frontend may not be ready yet${NC}"
    fi
fi

# Display running services
echo ""
echo "=================================="
echo -e "${GREEN}🎉 DataSage Enterprise is running!${NC}"
echo ""
if [ -n "$BACKEND_PID" ]; then
    echo -e "${BLUE}Backend:${NC} http://localhost:8000 (PID: $BACKEND_PID)"
    echo -e "${BLUE}API Docs:${NC} http://localhost:8000/docs"
else
    echo -e "${BLUE}Backend:${NC} Already running on http://localhost:8000"
fi

if [ -n "$FRONTEND_PID" ]; then
    echo -e "${BLUE}Frontend:${NC} http://localhost:3000 (PID: $FRONTEND_PID)"
else
    echo -e "${BLUE}Frontend:${NC} Already running on http://localhost:3000"
fi

echo ""
echo "Press Ctrl+C to stop all services"
echo "Logs:"
if [ -n "$BACKEND_PID" ]; then
    echo "  Backend: /tmp/backend.log"
fi
if [ -n "$FRONTEND_PID" ]; then
    echo "  Frontend: /tmp/frontend.log"
fi
echo "=================================="

# Wait indefinitely (trap will handle cleanup)
wait
