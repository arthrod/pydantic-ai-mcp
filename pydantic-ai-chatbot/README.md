# Pydantic AI MCP Chatbot

A complete chatbot implementation using Pydantic AI with Model Context Protocol (MCP) for extensible tool integration.

## Architecture

- **MCP Server**: Provides tools and functions accessible via HTTP/SSE
- **Pydantic AI Client**: Manages AI agent interactions with MCP servers
- **FastAPI Backend**: Handles chat API and manages conversation history
- **Frontend**: Simple web interface for chatting

## Features

- Multi-tool support via MCP protocol (calculator, weather, web search, notes, datetime)
- Chat history persistence with SQLite
- Streaming responses via WebSocket
- Session management
- Extensible tool system
- Docker support
- Virtual environment setup

## Prerequisites

- Python 3.8 or higher
- pip package manager
- An API key from OpenAI or Anthropic

### WSL (Windows Subsystem for Linux) Users

If you're using WSL, you may need to:
1. Ensure Python is installed in your WSL environment: `sudo apt update && sudo apt install python3 python3-pip python3-venv`
2. Access the application from Windows browser using `localhost` or your WSL IP address
3. If you encounter permission issues, use `chmod +x *.sh` to make scripts executable

For detailed WSL setup instructions, see [documentation/wsl-guide.md](documentation/wsl-guide.md)

## Installation

### Method 1: Automated Setup (Recommended)

1. Clone or download this repository
2. Navigate to the project directory
3. Run the setup script:

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows:**
```batch
setup.bat
```

4. Edit the `.env` file with your API keys:
```env
OPENAI_API_KEY=your-openai-api-key
# or
ANTHROPIC_API_KEY=your-anthropic-api-key
```

### Method 2: Manual Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:

**Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```batch
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy the environment template:
```bash
cp .env.example .env
```

5. Edit `.env` with your API keys

## Running the Application

### Quick Start

**Linux/macOS/WSL:**
```bash
./start.sh
```

**Windows (Command Prompt/PowerShell):**
```batch
start.bat
```

**WSL Note:** If running in WSL, the application will be accessible from your Windows browser at http://localhost:8000

This will:
- Activate the virtual environment
- Start the MCP server on port 8001
- Start the chatbot backend on port 8000
- Open http://localhost:8000 in your browser

### Manual Start

1. Start the MCP server:
```bash
python server/mcp_server.py
```

2. In a new terminal, start the backend:
```bash
python -m uvicorn client.app:app --reload
```

3. Open http://localhost:8000 in your browser

## Testing

Run the test suite to verify everything is working:

```bash
python test_app.py
```

This will check:
- API key configuration
- MCP server connectivity
- Chat API functionality
- Frontend availability

## Docker Deployment

1. Build and run with Docker Compose:
```bash
docker-compose up
```

2. For production with Nginx:
```bash
docker-compose --profile production up
```

## Available Tools

The MCP server provides these tools:

1. **Calculator**: Evaluate mathematical expressions
   - Example: "Calculate sqrt(16) + 2^3"

2. **Current Time**: Get current date/time
   - Example: "What time is it?"

3. **Weather**: Get weather information (mock data)
   - Example: "What's the weather in New York?"

4. **Web Search**: Search the web for information
   - Example: "Search for Python tutorials"

5. **Note Taking**: Save and retrieve notes
   - Example: "Save a note about our meeting"

## Project Structure

```
pydantic-ai-chatbot/
├── server/
│   ├── __init__.py
│   └── mcp_server.py         # MCP server implementation
├── client/
│   ├── __init__.py
│   ├── agent.py              # Pydantic AI agent
│   ├── app.py                # FastAPI backend
│   ├── config.py             # Configuration
│   └── database.py           # Chat history storage
├── frontend/
│   └── index.html            # Web UI
├── documentation/
│   ├── implementation-summary.md
│   └── wsl-guide.md          # WSL-specific setup guide
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Docker orchestration
├── Dockerfile               # Container image
├── nginx.conf               # Reverse proxy config
├── setup.sh                 # Setup script (Linux/macOS)
├── setup.bat                # Setup script (Windows)
├── start.sh                 # Start script (Linux/macOS)
├── start.bat                # Start script (Windows)
├── test_app.py              # Test suite
├── .env.example             # Environment template
├── .dockerignore            # Docker ignore file
└── README.md                # This file
```

## Configuration

Edit `client/config.py` to customize:
- AI model provider and model selection
- MCP server settings
- Database location
- System prompt
- Chat history limits

## Troubleshooting

### "No API keys found"
- Make sure you've copied `.env.example` to `.env`
- Add your OpenAI or Anthropic API key to the `.env` file

### "MCP Server is not running"
- Ensure the MCP server is started before the main application
- Check that port 8001 is not already in use

### "Module not found" errors
- Make sure you're in the virtual environment
- Run `pip install -r requirements.txt` again

### Frontend not loading
- Check that you're accessing http://localhost:8000 (not 8001)
- Ensure the FastAPI backend is running

### WSL-Specific Issues

#### "Permission denied" when running scripts
```bash
chmod +x setup.sh start.sh
```

#### Cannot access from Windows browser
- Ensure WSL2 is being used (not WSL1)
- Try accessing via `http://localhost:8000` or `http://127.0.0.1:8000`
- Check Windows Firewall settings if still having issues

#### Python not found
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

#### Slow performance
- WSL2 performs better than WSL1 for this application
- Store the project in the WSL filesystem (e.g., ~/projects/) rather than /mnt/d/ for better performance

## Development

To add new tools to the MCP server:

1. Edit `server/mcp_server.py`
2. Add a new function decorated with `@mcp.tool()`
3. Restart the MCP server

Example:
```python
@mcp.tool()
async def my_new_tool(param: str) -> Dict[str, Any]:
    """Tool description"""
    return {"result": f"Processed: {param}"}
```

## License

This project is provided as-is for educational and development purposes.