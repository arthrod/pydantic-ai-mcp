@echo off
REM Start script for Pydantic AI MCP Chatbot (Windows)

echo Starting Pydantic AI MCP Chatbot...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo No .env file found. Copying from .env.example...
    copy .env.example .env
    echo Please edit .env file with your API keys before running.
    pause
    exit /b 1
)

REM Create data directory if it doesn't exist
if not exist "data" mkdir data

REM Check for API keys
findstr /C:"OPENAI_API_KEY=" /C:"ANTHROPIC_API_KEY=" .env >nul
if errorlevel 1 (
    echo Please set your API keys in the .env file
    pause
    exit /b 1
)

REM Set PYTHONPATH to current directory
set PYTHONPATH=%CD%;%PYTHONPATH%

REM Start MCP server in new window
echo Starting MCP server...
start "MCP Server" cmd /k "python server\mcp_server.py"

REM Wait for MCP server to start
timeout /t 3 /nobreak >nul

REM Start the main application
echo Starting chatbot backend...
echo.
echo Chatbot is running!
echo Open http://localhost:8000 in your browser
echo Press Ctrl+C to stop
echo.
python -m uvicorn client.app:app --host 0.0.0.0 --port 8000 --reload