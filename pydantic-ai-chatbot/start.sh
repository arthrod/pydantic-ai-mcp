#!/bin/bash

# Start script for Pydantic AI MCP Chatbot

echo "Starting Pydantic AI MCP Chatbot..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f .env ]; then
    echo "No .env file found. Copying from .env.example..."
    cp .env.example .env
    echo "Please edit .env file with your API keys before running."
    exit 1
fi

# Create data directory if it doesn't exist
mkdir -p data

# Check for API keys
if ! grep -q "OPENAI_API_KEY=\|ANTHROPIC_API_KEY=" .env || grep -q "your-.*-api-key" .env; then
    echo "Please set your API keys in the .env file"
    exit 1
fi

# Set PYTHONPATH to current directory
export PYTHONPATH="${PWD}:${PYTHONPATH}"

# Start MCP server in background
echo "Starting MCP server..."
python server/mcp_server.py &
MCP_PID=$!

# Wait for MCP server to start
sleep 3

# Check if MCP server is running
if ! kill -0 $MCP_PID 2>/dev/null; then
    echo "Failed to start MCP server"
    exit 1
fi

# Start the main application
echo "Starting chatbot backend..."
python -m uvicorn client.app:app --host 0.0.0.0 --port 8000 --reload &
APP_PID=$!

# Function to cleanup on exit
cleanup() {
    echo "Shutting down..."
    kill $MCP_PID 2>/dev/null
    kill $APP_PID 2>/dev/null
    exit
}

# Set up trap to cleanup on script exit
trap cleanup EXIT INT TERM

echo "Chatbot is running!"
echo "Open http://localhost:8000 in your browser"
echo "Press Ctrl+C to stop"

# Wait for both processes
wait