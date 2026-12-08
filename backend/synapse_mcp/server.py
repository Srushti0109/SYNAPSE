# ==========================================
# SYNAPSE MCP SERVER
# Main Server Configuration
# ==========================================

import os

from mcp.server import MCPServer
from synapse_mcp.tools import register_tools


mcp = MCPServer(
    "SYNAPSE MCP Server",
    instructions=(
        "SYNAPSE is a multi-agent AI system. "
        "This MCP server allows external AI assistants "
        "to submit tasks, check task status, view agent "
        "traces and retrieve final results."
    )
)

# Register all six MCP tools
register_tools(mcp)


if __name__ == "__main__":

    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8000"))

    print("Starting SYNAPSE MCP Server...")
    print(f"Host: {host}")
    print(f"Port: {port}")

    mcp.run(
        transport="streamable-http",
        host=host,
        port=port
    )
