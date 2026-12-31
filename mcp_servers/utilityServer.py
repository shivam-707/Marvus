from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool() #This returns a decorator which registers a tool on MCP server which helps in giving the tool its description, etc. Decorator: when you want to do something else around your original code (kind of like a wrapper), decorator does that. There is a function called wrapper inside a decorator which does something around a tool/function and then the decorator returns that wrapper
def get_current_time():
    """Returns the current date and time as a formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives."""
    return "Shimla"

mcp.run(show_banner=False)