"""Combine multiple provider MCP servers under one process.

Each provider is mounted at /<slug>/mcp, mirroring the
"one MCP host, many provider slugs" URL pattern:
  http://localhost:8000/eva_air/mcp
  http://localhost:8000/uk_railway/mcp
"""

from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.routing import Mount

from mcp_multi_tool_lab.providers.eva_air import mcp as eva_air_mcp
from mcp_multi_tool_lab.providers.uk_railway import mcp as uk_railway_mcp


@asynccontextmanager
async def lifespan(_app):
    # Mounting sub-apps doesn't forward their lifespan, so each provider's
    # session manager task group must be started explicitly here.
    async with eva_air_mcp.session_manager.run():
        async with uk_railway_mcp.session_manager.run():
            yield


app = Starlette(
    routes=[
        Mount("/eva_air", app=eva_air_mcp.streamable_http_app()),
        Mount("/uk_railway", app=uk_railway_mcp.streamable_http_app()),
    ],
    lifespan=lifespan,
)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
