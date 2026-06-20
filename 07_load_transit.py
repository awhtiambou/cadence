import sqlite3
import pandas as pd
from pathlib import Path

GTFS_DIR = Path("data/raw/stm_gtfs")
DB = "data/transit.db"

# Only the tables our tools need (skip shapes.txt: huge and unused here)
TABLES = {
    "stops": ["stop_id", "stop_name", "stop_lat", "stop_lon", "location_type", "parent_station"],
    "routes": ["route_id", "route_short_name", "route_long_name", "route_type"],
    "trips": ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id"],
    "calendar": None,  # load all columns
    "stop_times": ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"],
}

def load():
    conn = sqlite3.connect(DB)
    for table, cols in TABLES.items():
        f = GTFS_DIR / f"{table}.txt"
        if not f.exists():
            print(f"  skip {table} (not found)")
            continue
        first, rows = True, 0
        # Chunked read keeps memory low for the big stop_times file
        for chunk in pd.read_csv(f, usecols=cols, dtype=str, chunksize=200_000):
            chunk.to_sql(table, conn, if_exists="replace" if first else "append", index=False)
            first = False
            rows += len(chunk)
        print(f"  loaded {table}: {rows} rows")

    # Indexes for fast lookups
    cur = conn.cursor()
    cur.execute("CREATE INDEX IF NOT EXISTS idx_st_stop ON stop_times(stop_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_st_trip ON stop_times(trip_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_trips_route ON trips(route_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_stops_name ON stops(stop_name)")
    conn.commit()
    conn.close()
    print(f"Done -> {DB}")

if __name__ == "__main__":
    load()