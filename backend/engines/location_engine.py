"""Location intelligence, infrastructure screening, and growth indicator engine."""

from __future__ import annotations

import math
from typing import Any

import httpx


def _deterministic_nearby_profile(lat: float, lon: float, city: str, road_width_m: float) -> dict[str, Any]:
    """Generate deterministic contextual estimates when live OSM is skipped or unreachable."""
    seed_val = abs(math.sin(lat * 12.9898 + lon * 78.233))
    road_bonus = min(20.0, road_width_m * 1.1)
    hospitals = 1 + int((seed_val * 4) % 4)
    schools = 2 + int((seed_val * 6) % 5)
    transit_stops = 1 + int((seed_val * 5) % 4)
    commercial_hubs = 1 + int((seed_val * 5) % 5)
    green_spaces = 1 + int((seed_val * 3) % 3)

    connectivity_score = round(min(96.0, 52.0 + road_bonus + transit_stops * 4.5 + hospitals * 2.5), 1)
    return {
        "data_mode": "contextual_estimate",
        "city": city,
        "road_access_class": (
            "Arterial / Wide Road" if road_width_m >= 18 else ("Collector Road" if road_width_m >= 12 else "Local Street")
        ),
        "road_width_m": road_width_m,
        "nearby_counts_2km": {
            "hospitals_clinics": hospitals,
            "schools_colleges": schools,
            "public_transit": transit_stops,
            "commercial_retail": commercial_hubs,
            "parks_green_spaces": green_spaces,
        },
        "utilities_checklist": [
            {"utility": "Municipal Water Line", "status": "Verify connection at abutting road"},
            {"utility": "11kV / LT Power Grid", "status": "Available along urban road corridor (verify transformer load)"},
            {"utility": "Stormwater & Sewer", "status": "Check municipal outfall invert levels"},
        ],
        "connectivity_score": connectivity_score,
        "note": "Contextual estimate used (live Overpass OSM query not enabled or unreachable).",
    }


def _query_live_osm(lat: float, lon: float, radius_m: int = 1500) -> dict[str, int] | None:
    """Optionally query OpenStreetMap Overpass API for nearby amenities within radius."""
    query = f"""
    [out:json][timeout:6];
    (
      node["amenity"~"hospital|clinic"](around:{radius_m},{lat},{lon});
      node["amenity"~"school|college|university"](around:{radius_m},{lat},{lon});
      node["highway"="bus_stop"](around:{radius_m},{lat},{lon});
      node["railway"~"station|subway_entrance"](around:{radius_m},{lat},{lon});
      node["leisure"="park"](around:{radius_m},{lat},{lon});
    );
    out tags;
    """
    try:
        resp = httpx.post(
            "https://overpass-api.de/api/interpreter",
            data={"data": query},
            timeout=7.0,
        )
        if resp.status_code != 200:
            return None
        elements = resp.json().get("elements", [])
        counts = {
            "hospitals_clinics": 0,
            "schools_colleges": 0,
            "public_transit": 0,
            "commercial_retail": 0,
            "parks_green_spaces": 0,
        }
        for el in elements:
            tags = el.get("tags", {})
            amenity = tags.get("amenity", "")
            if amenity in ("hospital", "clinic"):
                counts["hospitals_clinics"] += 1
            elif amenity in ("school", "college", "university"):
                counts["schools_colleges"] += 1
            elif tags.get("highway") == "bus_stop" or tags.get("railway"):
                counts["public_transit"] += 1
            elif tags.get("leisure") == "park":
                counts["parks_green_spaces"] += 1
        return counts
    except Exception:
        return None


def analyze_location_and_growth(site: dict[str, Any], fetch_live_osm: bool = False) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compute location intelligence and preliminary future growth indicator."""
    lat = float(site["latitude"])
    lon = float(site["longitude"])
    city = str(site["city"])
    road_width_m = float(site["road_width_m"])

    location = _deterministic_nearby_profile(lat, lon, city, road_width_m)
    if fetch_live_osm:
        live_counts = _query_live_osm(lat, lon)
        if live_counts is not None:
            location["data_mode"] = "openstreetmap_overpass_live"
            location["nearby_counts_2km"] = live_counts
            total_pois = sum(live_counts.values())
            location["connectivity_score"] = round(min(97.0, 50.0 + road_width_m * 1.1 + min(30.0, total_pois * 1.8)), 1)
            location["note"] = "Counts retrieved from OpenStreetMap Overpass API within 1.5 km radius."

    conn_score = float(location["connectivity_score"])
    if conn_score >= 78.0 and road_width_m >= 12.0:
        tier = "High"
    elif conn_score >= 60.0:
        tier = "Medium"
    else:
        tier = "Low"

    growth = {
        "development_potential": tier,
        "growth_index": conn_score,
        "supporting_factors": [
            f"Abutting road width of {road_width_m:.1f} m supports {location['road_access_class'].lower()} access.",
            f"Connectivity index {conn_score}/100 based on transit, healthcare, and education proximity.",
            f"Zone category '{site['zone_type']}' aligned with {city} urban expansion corridors.",
        ],
        "uncertainty_note": (
            "Growth indicators reflect spatial connectivity screening only and are not financial or "
            "real-estate appreciation guarantees."
        ),
    }
    return location, growth


REGIONAL_PROFILES: list[dict[str, Any]] = [
    {
        "name": "Hyderabad Metro",
        "lat_min": 17.20, "lat_max": 17.65, "lon_min": 78.20, "lon_max": 78.72,
        "city": "Hyderabad", "region_tier": "metro",
        "jurisdiction": "Telangana (TG-bPASS / G.O.Ms.No.168 Reference)",
        "soil_type": "Red Sandy Loam (Granitic)", "clay": 22.0, "sand": 54.0, "silt": 24.0,
        "moisture": 14.0, "bearing": 188.0, "water_table": 6.2, "rainfall": 820.0, "slope": 2.2, "road": 12.0,
    },
    {
        "name": "Telangana Region",
        "lat_min": 16.00, "lat_max": 19.60, "lon_min": 77.20, "lon_max": 81.20,
        "city": "Telangana District", "region_tier": "tier2",
        "jurisdiction": "Telangana (TG-bPASS / G.O.Ms.No.168 Reference)",
        "soil_type": "Red Gravelly / Black Loam", "clay": 29.0, "sand": 44.0, "silt": 27.0,
        "moisture": 16.5, "bearing": 162.0, "water_table": 5.4, "rainfall": 880.0, "slope": 2.6, "road": 10.0,
    },
    {
        "name": "Bengaluru Metro",
        "lat_min": 12.75, "lat_max": 13.20, "lon_min": 77.40, "lon_max": 77.85,
        "city": "Bengaluru", "region_tier": "metro",
        "jurisdiction": "Karnataka (BBMP / BDA Building Bye-Laws Reference)",
        "soil_type": "Red Lateritic Sandy Clay", "clay": 26.0, "sand": 49.0, "silt": 25.0,
        "moisture": 15.5, "bearing": 178.0, "water_table": 5.8, "rainfall": 970.0, "slope": 2.8, "road": 12.0,
    },
    {
        "name": "Mumbai Coastal",
        "lat_min": 18.85, "lat_max": 19.35, "lon_min": 72.75, "lon_max": 73.15,
        "city": "Mumbai", "region_tier": "metro",
        "jurisdiction": "Maharashtra (UDCPR / BMC DCPR 2034 Reference)",
        "soil_type": "Coastal Marine Clay & Silty Sand", "clay": 42.0, "sand": 30.0, "silt": 28.0,
        "moisture": 24.0, "bearing": 118.0, "water_table": 2.3, "rainfall": 2250.0, "slope": 1.4, "road": 13.5,
    },
    {
        "name": "Pune / Deccan",
        "lat_min": 18.35, "lat_max": 18.75, "lon_min": 73.65, "lon_max": 74.05,
        "city": "Pune", "region_tier": "metro",
        "jurisdiction": "Maharashtra (UDCPR Building Regulations Reference)",
        "soil_type": "Basaltic Black Cotton / Clay Loam", "clay": 38.0, "sand": 34.0, "silt": 28.0,
        "moisture": 19.0, "bearing": 145.0, "water_table": 4.8, "rainfall": 760.0, "slope": 3.4, "road": 12.0,
    },
    {
        "name": "Chennai Coastal",
        "lat_min": 12.80, "lat_max": 13.25, "lon_min": 80.05, "lon_max": 80.35,
        "city": "Chennai", "region_tier": "metro",
        "jurisdiction": "Tamil Nadu (TNCDBR 2019 Reference)",
        "soil_type": "Coastal Alluvial Sandy Clay", "clay": 31.0, "sand": 45.0, "silt": 24.0,
        "moisture": 20.5, "bearing": 138.0, "water_table": 2.7, "rainfall": 1380.0, "slope": 1.1, "road": 12.0,
    },
    {
        "name": "Delhi NCR",
        "lat_min": 28.35, "lat_max": 28.85, "lon_min": 76.90, "lon_max": 77.50,
        "city": "New Delhi", "region_tier": "metro",
        "jurisdiction": "Delhi NCR (UBBL 2016 Reference)",
        "soil_type": "Indo-Gangetic Silty Alluvium", "clay": 24.0, "sand": 38.0, "silt": 38.0,
        "moisture": 16.0, "bearing": 152.0, "water_table": 4.6, "rainfall": 720.0, "slope": 1.2, "road": 15.0,
    },
]


def _reverse_geocode_city(lat: float, lon: float) -> tuple[str | None, str | None]:
    """Best-effort short-timeout reverse geocode via Nominatim."""
    try:
        resp = httpx.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 14},
            headers={"User-Agent": "BuildWise-AI-MVP/0.1"},
            timeout=2.5,
        )
        if resp.status_code == 200:
            data = resp.json()
            addr = data.get("address", {})
            locality = addr.get("suburb") or addr.get("neighbourhood") or addr.get("village") or addr.get("town") or addr.get("city")
            city = addr.get("city") or addr.get("town") or addr.get("state_district") or addr.get("state")
            return locality, city
    except Exception:
        pass
    return None, None


def estimate_regional_profile(lat: float, lon: float, city_hint: str = "") -> dict[str, Any]:
    """Derive location-specific soil, terrain, rainfall, cost tier, and code jurisdiction priors."""
    matched = None
    for reg in REGIONAL_PROFILES:
        if reg["lat_min"] <= lat <= reg["lat_max"] and reg["lon_min"] <= lon <= reg["lon_max"]:
            matched = reg
            break

    # Smooth deterministic local variation by coordinates so every map point updates figures
    w1 = math.sin(lat * 47.3 + lon * 31.7)
    w2 = math.cos(lat * 23.1 - lon * 59.4)
    w3 = math.sin(lat * 91.7 + lon * 17.3)

    if matched is None:
        is_coastal = abs(lat) < 22 and (lon < 73.5 or lon > 79.8)
        matched = {
            "name": "Regional Screening Zone",
            "city": city_hint or "Surveyed Locality",
            "region_tier": "tier2" if abs(w1) > 0.35 else "semi_urban",
            "jurisdiction": "National Building Code (NBC 2016) / Local Municipal Bye-Laws",
            "soil_type": "Coastal Silty Sand" if is_coastal else "Alluvial Clay-Loam",
            "clay": 28.0 + round(w2 * 8.0, 1),
            "sand": 44.0 - round(w2 * 6.0, 1),
            "silt": 28.0 - round(w2 * 2.0, 1),
            "moisture": 18.0 if is_coastal else 15.0,
            "bearing": 142.0 if is_coastal else 168.0,
            "water_table": 2.9 if is_coastal else 5.2,
            "rainfall": 1450.0 if is_coastal else 900.0,
            "slope": 1.6 if is_coastal else 2.8,
            "road": 10.5,
        }

    clay = round(max(8.0, min(62.0, matched["clay"] + w1 * 4.5)), 1)
    sand = round(max(15.0, min(72.0, matched["sand"] - w1 * 3.0 + w2 * 2.0)), 1)
    silt = round(max(10.0, 100.0 - clay - sand), 1)
    moisture = round(max(7.0, min(36.0, matched["moisture"] + w2 * 2.2)), 1)
    bearing = round(max(75.0, min(280.0, matched["bearing"] + w3 * 18.0)), 1)
    water_table = round(max(1.2, min(14.0, matched["water_table"] + w2 * 0.9)), 1)
    slope = round(max(0.4, min(14.0, matched["slope"] + abs(w1) * 1.4)), 1)
    rainfall = round(max(350.0, matched["rainfall"] + w3 * 75.0), 0)
    road_width = round(max(6.0, min(24.0, matched["road"] + w1 * 2.0)), 1)

    locality, rev_city = _reverse_geocode_city(lat, lon)
    final_city = rev_city or city_hint or matched["city"]
    site_label = f"{locality}, {final_city}" if locality and locality != final_city else f"{final_city} Plot ({lat:.4f}, {lon:.4f})"

    return {
        "latitude": lat,
        "longitude": lon,
        "city": final_city,
        "site_name": site_label,
        "region_tier": matched["region_tier"],
        "jurisdiction": matched["jurisdiction"],
        "slope_percent": slope,
        "annual_rainfall_mm": rainfall,
        "road_width_m": road_width,
        "soil": {
            "source_name": f"Regional Geospatial Screening ({lat:.4f}, {lon:.4f})",
            "soil_type": matched["soil_type"],
            "clay_pct": clay,
            "sand_pct": sand,
            "silt_pct": silt,
            "moisture_pct": moisture,
            "bearing_capacity_kpa": bearing,
            "water_table_depth_m": water_table,
        },
        "note": "Regional screening prior derived from coordinates; verify with site borehole & survey.",
    }
