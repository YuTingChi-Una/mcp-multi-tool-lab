"""uk_railway: mock railway provider — 5 MCP tools over in-memory fixture data."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("uk_railway")

_TRAINS = [
    {"train_id": "GWR100", "origin": "LON", "destination": "BRI", "date": "2026-08-10", "fare": 45},
    {"train_id": "LNER200", "origin": "LON", "destination": "EDI", "date": "2026-08-12", "fare": 89},
]

_BOOKINGS = {}
_next_booking_id = 1


@mcp.tool()
def uk_railway_search_trains(origin: str, destination: str, date: str) -> list[dict]:
    """Search trains by origin/destination/date."""
    return [t for t in _TRAINS if t["origin"] == origin and t["destination"] == destination and t["date"] == date]


@mcp.tool()
def uk_railway_create_provisional_booking(train_id: str, passenger_name: str) -> dict:
    """Hold a provisional seat, unpaid."""
    global _next_booking_id
    train = next((t for t in _TRAINS if t["train_id"] == train_id), None)
    if train is None:
        return {"error": f"unknown train_id: {train_id}"}
    booking_id = f"UKR-{_next_booking_id:04d}"
    _next_booking_id += 1
    _BOOKINGS[booking_id] = {
        "booking_id": booking_id,
        "train_id": train_id,
        "passenger_name": passenger_name,
        "fare": train["fare"],
        "status": "provisional",
    }
    return _BOOKINGS[booking_id]


@mcp.tool()
def uk_railway_pay_booking(booking_id: str) -> dict:
    """Pay a provisional booking and issue the ticket."""
    booking = _BOOKINGS.get(booking_id)
    if booking is None:
        return {"error": f"unknown booking_id: {booking_id}"}
    booking["status"] = "ticketed"
    return booking


@mcp.tool()
def uk_railway_list_my_bookings(passenger_name: str) -> list[dict]:
    """List bookings for a passenger."""
    return [b for b in _BOOKINGS.values() if b["passenger_name"] == passenger_name]


@mcp.tool()
def uk_railway_dry_run_cancel(booking_id: str) -> dict:
    """Estimate the refund for cancelling a ticketed booking, without cancelling it."""
    booking = _BOOKINGS.get(booking_id)
    if booking is None:
        return {"error": f"unknown booking_id: {booking_id}"}
    refund = round(booking["fare"] * 0.5)
    return {"booking_id": booking_id, "estimated_refund": refund, "penalty": booking["fare"] - refund}
