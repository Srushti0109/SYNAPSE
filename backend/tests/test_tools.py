
import pytest


# Test that the server module can be imported
def test_server_import():
    import synapse_mcp.server as server

    assert server is not None


# Test tool listing
@pytest.mark.asyncio
async def test_tool_listing():
    from synapse_mcp.server import mcp

    tools = await mcp.list_tools()

    assert tools is not None
    assert isinstance(tools, list)


# Test that tools have names and descriptions
@pytest.mark.asyncio
async def test_tool_metadata():
    from synapse_mcp.server import mcp

    tools = await mcp.list_tools()

    for tool in tools:
        assert tool.name
        assert isinstance(tool.name, str)
        assert tool.description is not None


# Test that at least one tool is registered
@pytest.mark.asyncio
async def test_tools_registered():
    from synapse_mcp.server import mcp

    tools = await mcp.list_tools()

    assert len(tools) > 0


# Test tool names are unique
@pytest.mark.asyncio
async def test_unique_tool_names():
    from synapse_mcp.server import mcp

    tools = await mcp.list_tools()

    names = [tool.name for tool in tools]

    assert len(names) == len(set(names))
