import asyncio
import json
import sys
import threading

from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from pathlib import Path
from Utilities.utilities import log

SERVER_FILE = str((Path(__file__).resolve().parent / "mcp_servers" / "utilityServer.py"))

TOOLS = []      # The MCP tools, in the format our model reads
NAMES = set()   # The names of those tools for the router

# Global variables
_loop = None
_client = None

def _run(coroutine) :       # underscore in the beginning of the methods' name means that these methods are the methods which are meant to be run in the file only. non-underscore methods means that those methods can be called by someone out side the file as well. It's just an industry standard.
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()

def _result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    return "\n".join(parts).strip()

def _to_openAI_format(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        },
    }

async def _connect():    #Makes a connection with the given MCP server and returns the client
    transport = StdioTransport(command=sys.executable, args=[SERVER_FILE], keep_alive=False)
    client    = Client(transport)
    await client.__aenter__()    #Open the connection and leave it opened
    return client

def start():
    global _loop, _client

    if _client is not None:
        return

    TOOLS.clear()
    NAMES.clear()

    _loop = asyncio.new_event_loop()
    threading.Thread(target=_loop.run_forever, daemon=True).start()

    _client = _run(_connect())

    for tool in _run(_client.list_tools()):
        TOOLS.append(_to_openAI_format(tool))
        NAMES.add(tool.name)

def run_tool(tool_call):
    func_name = tool_call.function.name

    try:
        arguments = json.loads(tool_call.function.arguments or "{}")
        log(f"[tool] {func_name}({arguments})  [Via MCP]")
        result = _run(_client.call_tool(func_name, arguments))
        if result.is_error:
            text = f"Error while running {func_name}: {_result_to_text(result)}"
        else:
            text = _result_to_text(result)
    except Exception as e:
        text = f"Error while running {func_name}: {e}"

    log(f"   -> {text}")
    return text

#Close the connection so the server stops
def stop():
    global _client

    if _client is not None:
        try:
            _run(_client.__aexit__(None, None, None))
        except Exception as e:
            log(f"Could not close the MCP connection cleany: {e}")
        _client = None