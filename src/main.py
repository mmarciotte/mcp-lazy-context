import os
import asyncio
import argparse
from pathlib import Path
import uvicorn
from mcp.server.stdio import stdio_server

from server.mcp_server import LazyContextApp
from server.transport import create_fastapi_app

async def run_stdio(mcp_app: LazyContextApp):
    async with stdio_server() as (read_stream, write_stream):
        await mcp_app.server.run(
            read_stream,
            write_stream,
            mcp_app.server.create_initialization_options()
        )

def main():
    content_root = Path(os.getcwd()) / "content"
    mcp_app = LazyContextApp(content_root=content_root)

    port = os.environ.get("PORT")
    if port:
        # Run HTTP transport
        app = create_fastapi_app(mcp_app)
        uvicorn.run(app, host="0.0.0.0", port=int(port))
    else:
        # Run stdio transport
        asyncio.run(run_stdio(mcp_app))

if __name__ == "__main__":
    main()
