#!/bin/bash

# Script to install virtual environment for Pydantic AI MCP Chatbot

echo "=== Installing Virtual Environment for Pydantic AI MCP Chatbot ==="
echo

# Check Python version
echo "Checking Python version..."
python3 --version

# Install python venv package if needed
echo
echo "Installing python3-venv package (requires sudo)..."
echo "Please enter your password when prompted:"
sudo apt update
sudo apt install python3-venv python3-pip -y

# Create virtual environment
echo
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo
echo "Installing requirements..."
pip install -r requirements.txt

echo
echo "=== Installation Complete! ==="
echo
echo "Virtual environment has been created and dependencies installed."
echo
echo "To activate the virtual environment manually, run:"
echo "  source venv/bin/activate"
echo
echo "To deactivate, run:"
echo "  deactivate"
echo
echo "Next steps:"
echo "1. Copy .env.example to .env and add your API keys"
echo "2. Run ./start.sh to start the chatbot"