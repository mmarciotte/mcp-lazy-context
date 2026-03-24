import pytest
from mcp.server import Server
from server.mcp_server import LazyContextApp
import mcp.types as types
from unittest.mock import AsyncMock

@pytest.fixture
def test_app(temp_content_dir):
    return LazyContextApp(content_root=temp_content_dir)

@pytest.mark.asyncio
async def test_tools_search(test_app):
    # This tests the tool wrapper
    # we need to simulate a tool call through the mcp.server.Server
    # The server delegates calls to the registered handlers
    pass # Real integration test should probably use a mock or call handlers directly

# For testing tool decorators directly, it's easier to verify via standard MCP client
# But we can test the `LazyContextApp` state natively.
def test_resources_registered(test_app):
    assert len(test_app.skills.items) == 1
    assert len(test_app.rules.items) == 1
    assert len(test_app.agents.items) == 0

