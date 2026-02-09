@echo off
REM DataSage Enterprise - Startup Script for Windows
REM This script starts both the backend and frontend

echo.
echo  Starting DataSage Enterprise...
echo  ==================================

REM Get script directory
set "SCRIPT_DIR=%~dp0"

REM Check Python installation
echo.
echo  Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo  Python is not installed or not in PATH.
    echo  Please install Python 3.8 or higher.
    exit /b 1
)

for /f "tokens=*" %%a in ('python --version 2^>^&1') do set PYTHON_VERSION=%%a
echo  Python version: %PYTHON_VERSION%

REM Start Backend
echo.
echo  Starting Backend...
echo  -------------------

cd /d "%SCRIPT_DIR%backend"

REM Check if virtual environment exists
if not exist "venv" (
    echo  Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
if not exist ".deps_installed" (
    echo  Installing dependencies...
    pip install -q -r requirements.txt
    type nul > .deps_installed
)

REM Create demo data
echo  Setting up demo data...
python demo_data.py

REM Start backend in new window
echo  Starting FastAPI server...
start "DataSage Backend" cmd /k "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait for backend to start
echo  Waiting for backend to start...
timeout /t 5 /nobreak >nul

REM Start Frontend
echo.
echo  Starting Frontend...
echo  --------------------

cd /d "%SCRIPT_DIR%frontend"

REM Start frontend in new window
echo  Starting HTTP server...
start "DataSage Frontend" cmd /k "python -m http.server 3000"

timeout /t 2 /nobreak >nul

echo.
echo  ==================================
echo   DataSage Enterprise is running!
echo.
echo  Frontend: http://localhost:3000
echo  Backend API: http://localhost:8000
echo  API Docs: http://localhost:8000/docs
echo.
echo  Close the backend and frontend windows to stop
echo  ==================================
echo.

REM Open browser
start http://localhost:3000

pause
