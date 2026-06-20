from mcp.server.fastmcp import FastMCP
from core.transit import find_stops, next_departures, routes_at_stop
from core.rag import answer as rag_answer

mcp = FastMCP("cadence-transit")

@mcp.tool()
def search_gtfs_spec(query: str) -> str:
    """Answer questions about the GTFS specification (fields, files, formats, rules)."""
    reply, _, _ = rag_answer(query)
    return reply

@mcp.tool()
def get_next_departures(stop_name: str, after: str = "08:00:00") -> list:
    """Upcoming scheduled STM departures at a stop for today (HH:MM:SS)."""
    return next_departures(stop_name, after)

@mcp.tool()
def get_routes_at_stop(stop_name: str) -> list:
    """List the routes/lines serving an STM stop."""
    return routes_at_stop(stop_name)

@mcp.tool()
def search_stops(name: str) -> list:
    """Find STM stops by partial name."""
    return find_stops(name)

if __name__ == "__main__":
    mcp.run()  # stdio transport