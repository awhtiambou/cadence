import sqlite3
from datetime import date
from pathlib import Path

DB = str(Path(__file__).resolve().parent.parent / "data" / "transit.db")
_WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

def _conn():
    return sqlite3.connect(DB)

def find_stops(name: str, limit: int = 5):
    """Find stops whose name matches `name` (case-insensitive). Parameterized -> injection-safe."""
    con = _conn()
    rows = con.execute(
        "SELECT stop_id, stop_name FROM stops WHERE stop_name LIKE ? LIMIT ?",
        (f"%{name}%", limit),
    ).fetchall()
    con.close()
    return [{"stop_id": r[0], "stop_name": r[1]} for r in rows]

def _active_service_ids(con):
    """Service IDs running today, from calendar.txt (weekday flag + date range)."""
    today = date.today()
    weekday_col = _WEEKDAYS[today.weekday()]
    ymd = today.strftime("%Y%m%d")
    rows = con.execute(
        f"SELECT service_id FROM calendar WHERE {weekday_col}='1' "
        "AND start_date<=? AND end_date>=?",
        (ymd, ymd),
    ).fetchall()
    return [r[0] for r in rows]

def next_departures(stop_name: str, after: str = "08:00:00", limit: int = 5):
    """Upcoming scheduled departures at a stop, for services active today."""
    con = _conn()
    stops = find_stops(stop_name, limit=10)
    if not stops:
        con.close()
        return {"error": f"No stop matches '{stop_name}'."}
    stop_ids = [s["stop_id"] for s in stops]
    services = _active_service_ids(con)
    if not services:
        con.close()
        return {"error": "No active service found for today."}

    q_stops = ",".join("?" * len(stop_ids))
    q_svc = ",".join("?" * len(services))
    rows = con.execute(
        "SELECT st.departure_time, r.route_short_name, t.trip_headsign, s.stop_name "
        "FROM stop_times st "
        "JOIN trips t ON t.trip_id = st.trip_id "
        "JOIN routes r ON r.route_id = t.route_id "
        "JOIN stops s ON s.stop_id = st.stop_id "
        f"WHERE st.stop_id IN ({q_stops}) AND t.service_id IN ({q_svc}) "
        "AND st.departure_time >= ? "
        "ORDER BY st.departure_time ASC LIMIT ?",
        stop_ids + services + [after, limit],
    ).fetchall()
    con.close()
    return [{"departure": r[0], "route": r[1], "headsign": r[2], "stop": r[3]} for r in rows]

def routes_at_stop(stop_name: str):
    """Distinct routes serving a given stop."""
    con = _conn()
    stops = find_stops(stop_name, limit=10)
    if not stops:
        con.close()
        return {"error": f"No stop matches '{stop_name}'."}
    stop_ids = [s["stop_id"] for s in stops]
    q = ",".join("?" * len(stop_ids))
    rows = con.execute(
        "SELECT DISTINCT r.route_short_name, r.route_long_name "
        "FROM stop_times st JOIN trips t ON t.trip_id = st.trip_id "
        "JOIN routes r ON r.route_id = t.route_id "
        f"WHERE st.stop_id IN ({q}) ORDER BY r.route_short_name",
        stop_ids,
    ).fetchall()
    con.close()
    return [{"route": r[0], "name": r[1]} for r in rows]