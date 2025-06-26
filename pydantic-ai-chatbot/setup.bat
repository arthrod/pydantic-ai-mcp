@echo off
REM Setup script for Pydantic AI MCP Chatbot (Windows)

echo Setting up Pydantic AI MCP Chatbot...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env file and add your API keys:
    echo   - OPENAI_API_KEY=your-openai-api-key
    echo   - ANTHROPIC_API_KEY=your-anthropic-api-key
    echo.
)

REM Create data directory
if not exist "data" mkdir data

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file with your API keys
echo 2. Run start.bat to start the chatbot
echo 3. Open http://localhost:8000 in your browser
echo.
echo To test the setup, run: python test_app.py
echo.
pause