import os
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from mcp.server.sse import SseServerTransport

from .mcp_server import LazyContextApp

def create_fastapi_app(mcp_app: LazyContextApp) -> FastAPI:
    app = FastAPI(title="MCP Lazy Context Server")

    cors_origin = os.environ.get("CORS_ORIGIN", "*")
    origins = [o.strip() for o in cors_origin.split(",") if o.strip()]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=(cors_origin != "*"),
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Note: sse path is used by SseServerTransport to construct endpoints
    sse = SseServerTransport("/mcp")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/mcp")
    async def handle_sse(request: Request):
        async with sse.connect_sse(
            request.scope, request.receive, request._send
        ) as streams:
            await mcp_app.server.run(
                streams[0], streams[1], mcp_app.server.create_initialization_options()
            )

    @app.post("/mcp")
    async def handle_messages(request: Request):
        await sse.handle_post_message(request.scope, request.receive, request._send)

    return app
