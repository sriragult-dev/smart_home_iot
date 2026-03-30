# gps.py — Stores latest GPS per family member + Haversine geofence check

import math
import config

# Latest GPS positions: { "MemberName": {"lat": float, "lon": float, "inside": bool} }
_member_positions = {}

def update_position(name: str, lat: float, lon: float):
    """Store the latest GPS position for a family member and check geofence."""
    inside = is_inside_geofence(lat, lon)
    _member_positions[name] = {
        "lat": lat,
        "lon": lon,
        "inside": inside
    }
    status = "INSIDE" if inside else "OUTSIDE"
    print(f"[GPS] {name}: ({lat:.5f}, {lon:.5f}) → {status} geofence")
    return inside

def is_inside_geofence(lat: float, lon: float) -> bool:
    """Check if coordinates are within the configured home geofence."""
    distance = haversine(lat, lon, config.HOME_LAT, config.HOME_LON)
    return distance <= config.GEOFENCE_RADIUS_KM

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance between two GPS points (in km).
    Uses the Haversine formula.
    """
    R = 6371.0  # Earth's radius in kilometres
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lon2 - lon1)

    a = math.sin(d_phi / 2) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def anyone_home() -> bool:
    """Return True if ANY family member is inside the geofence."""
    return any(member["inside"] for member in _member_positions.values())

def get_all_positions() -> dict:
    """Return all stored member positions."""
    return dict(_member_positions)

def get_member_count() -> dict:
    """Return count of members inside vs outside."""
    inside = sum(1 for m in _member_positions.values() if m["inside"])
    outside = len(_member_positions) - inside
    return {"total": len(_member_positions), "inside": inside, "outside": outside}
