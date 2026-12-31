# Python AI Assistant

A Python AI assistant built from scratch with streaming chat, tool calling, MCP integration, RAG-based knowledge retrieval, and persistent conversation history.

## Features

- Streaming responses from an OpenAI-compatible model API
- Multi-step tool-calling loop with a five-call safety limit
- Local tools for weather and knowledge-base search
- MCP integration for time and user-location tools
- Retrieval-augmented generation using vector embeddings and cosine similarity
- Source-cited answers for company-policy questions
- Persistent chats with create, resume, and list commands
- Atomic chat-history writes

## Architecture

```text
User
  |
  v
simple_ai_assistant.py
  |-- OpenAI-compatible chat API
  |-- Local tools: weather, knowledge-base RAG
  |-- MCP client
          |
          v
      Utility MCP server

knowledge_base/*.txt
  -> rag.py -> embeddings -> vector_store.json -> ranked context
```

## Requirements

- Windows 10 or later
- Python 3.11+
- An OpenAI-compatible API, such as a local Ollama server
- An embedding model and chat model

## Setup

```powershell
cd "D:\shivam\AI Assistant"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `.env` with your model provider details.

For Ollama, install the models named in `.env`, then start Ollama. Example:

```powershell
ollama serve
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

Run the assistant:

```powershell
python simple_ai_assistant.py
```

## Commands

- `exit`, `quit`, or `bye`: stop the assistant
- `/new`: start a new conversation
- `/chats`: list saved conversations
- `/resume`: select a conversation to restore

## Configuration

| Variable | Purpose |
|---|---|
| `BASE_URL` | OpenAI-compatible API base URL |
| `API_KEY` | API authentication key |
| `MODEL` | Chat model name |
| `EMBED_MODEL` | Embedding model name |
| `DEBUG` | Enables tool/debug logging |
| `KB_FOLDER` | Folder containing knowledge-base text files |
| `VECTOR_STORE_FILE` | Cached embeddings file |
| `CHAT_FOLDER` | Saved chat-history folder |

## Testing

```powershell
python -m unittest discover -s tests -v
```

## Project Structure

```text
simple_ai_assistant.py       Main chat loop and agent routing
mcp_client.py                MCP client lifecycle and tool transport
tools.py                     Local weather and RAG tool definitions
memory.py                    Chat persistence
rag.py                       Chunking and vector retrieval
mcp_servers/utilityServer.py MCP utility tools
knowledge_base/              Source documents
```

## Resume Summary

Built a Python AI assistant with streaming OpenAI-compatible chat, chained local/MCP tool execution, RAG with embeddings and cosine-similarity retrieval, source-cited policy answers, and persistent chat sessions.
