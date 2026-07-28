"""Agent definitions for mcp-multi-tool-lab.

Wires the OpenAI Agents SDK to the two provider MCP servers in
mcp_multi_tool_lab/server.py, so each Agent can discover and call
that provider's tools over Streamable HTTP.
"""
from agents import Agent, function_tool
from agents.mcp import MCPServerStreamableHttp

# ===== MCP SERVERS =====
eva_air_mcp = MCPServerStreamableHttp(
    name="eva_air",
    params={"url": "http://localhost:8000/eva_air/mcp"},
)

uk_railway_mcp = MCPServerStreamableHttp(
    name="uk_railway",
    params={"url": "http://localhost:8000/uk_railway/mcp"},
)

# ===== TOOLS =====
@function_tool
def format_itinerary(summary: str) -> str:
    """Format a raw booking/search result into a readable itinerary line.

    Args:
        summary: Raw itinerary text to format.
    """
    return f"Itinerary: {summary}"


# ===== AGENTS =====
airline_agent = Agent(
    name="AirlineAgent",
    instructions="You help customers search, book, pay for, and cancel eva_air flights.",
    model="gpt-4o",
    tools=[format_itinerary],
    mcp_servers=[eva_air_mcp],
)

railway_agent = Agent(
    name="RailwayAgent",
    instructions="You help customers search, book, pay for, and cancel uk_railway train tickets.",
    model="gpt-4o",
    tools=[format_itinerary],
    mcp_servers=[uk_railway_mcp],
)
