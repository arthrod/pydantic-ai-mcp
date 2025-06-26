#!/bin/bash

# Setup script for Pydantic AI MCP Chatbot

echo "Setting up Pydantic AI MCP Chatbot..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Please edit .env file and add your API keys:"
    echo "  - OPENAI_API_KEY=your-openai-api-key"
    echo "  - ANTHROPIC_API_KEY=your-anthropic-api-key"
    echo ""
fi

# Create data directory
mkdir -p data

# Set execute permissions on start script
chmod +x start.sh

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Run ./start.sh to start the chatbot"
echo "3. Open http://localhost:8000 in your browser"
echo ""
echo "To test the setup, run: python test_app.py"