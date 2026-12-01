
# ==========================================
# SYNAPSE MCP SERVER
# Main Server Configuration
# ==========================================

from mcp.server import MCPServer

from synapse_mcp.tools import register_tools


# Create the MCP Server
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


# Start the server
if __name__ == "__main__":

    print("Starting SYNAPSE MCP Server...")

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000
    )
