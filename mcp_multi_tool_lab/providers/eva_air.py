"""eva_air: mock airline provider — 5 MCP tools over in-memory fixture data."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("eva_air")

_FLIGHTS = [
    {"flight_id": "BR001", "origin": "TPE", "destination": "NRT", "date": "2026-08-10", "fare": 12800, "cabin": "economy"},
    {"flight_id": "BR002", "origin": "TPE", "destination": "NRT", "date": "2026-08-10", "fare": 38800, "cabin": "business"},
    {"flight_id": "BR051", "origin": "TPE", "destination": "LAX", "date": "2026-09-01", "fare": 21800, "cabin": "economy"},
]

_BOOKINGS = {}
_next_booking_id = 1


@mcp.tool()
def eva_air_search_flights(origin: str, destination: str, date: str) -> list[dict]:
    """Search flights by origin/destination/date."""
    return [f for f in _FLIGHTS if f["origin"] == origin and f["destination"] == destination and f["date"] == date]


@mcp.tool()
def eva_air_create_provisional_booking(flight_id: str, passenger_name: str) -> dict:
    """Hold a provisional booking for a flight, unpaid."""
    global _next_booking_id
    flight = next((f for f in _FLIGHTS if f["flight_id"] == flight_id), None)
    if flight is None:
        return {"error": f"unknown flight_id: {flight_id}"}
    booking_id = f"EVA-{_next_booking_id:04d}"
    _next_booking_id += 1
    _BOOKINGS[booking_id] = {
        "booking_id": booking_id,
        "flight_id": flight_id,
        "passenger_name": passenger_name,
        "fare": flight["fare"],
        "status": "provisional",
    }
    return _BOOKINGS[booking_id]


@mcp.tool()
def eva_air_pay_booking(booking_id: str) -> dict:
    """Pay a provisional booking and issue the ticket."""
    booking = _BOOKINGS.get(booking_id)
    if booking is None:
        return {"error": f"unknown booking_id: {booking_id}"}
    booking["status"] = "ticketed"
    return booking


@mcp.tool()
def eva_air_list_my_bookings(passenger_name: str) -> list[dict]:
    """List bookings for a passenger."""
    return [b for b in _BOOKINGS.values() if b["passenger_name"] == passenger_name]


@mcp.tool()
def eva_air_dry_run_cancel(booking_id: str) -> dict:
    """Estimate the refund for cancelling a ticketed booking, without cancelling it."""
    booking = _BOOKINGS.get(booking_id)
    if booking is None:
        return {"error": f"unknown booking_id: {booking_id}"}
    refund = round(booking["fare"] * 0.8)
    return {"booking_id": booking_id, "estimated_refund": refund, "penalty": booking["fare"] - refund}
