"""
Crowd Load Balancer - Physical Least-Connections Algorithm for Humans

This module implements the core "puppet master" logic:
- Prevents stampedes by distributing crowds across multiple safe zones
- Uses Redis geospatial queries to count citizens heading to each zone
- Dynamically adjusts rewards to manipulate citizen behavior
"""

import json
from typing import Dict
import math


async def get_optimal_zone(redis_client, safe_zones: Dict, citizen_lat: float, citizen_lon: float) -> str:
    """
    Physical Load Balancer Algorithm

    Selects the optimal safe zone for a citizen based on:
    1. Current load (how many citizens are heading there)
    2. Capacity limits
    3. Distance from citizen's current location

    Returns: zone_id of the optimal safe zone
    """

    zone_scores = {}

    for zone_id, zone_data in safe_zones.items():
        # 1. Calculate current load (citizens within 500m heading to this zone)
        current_load = await get_zone_current_load(redis_client, zone_id, zone_data)

        # 2. Calculate capacity percentage
        capacity = int(zone_data["capacity"])
        load_percentage = current_load / capacity if capacity > 0 else 0

        # 3. Calculate distance from citizen
        distance_km = calculate_distance(
            citizen_lat, citizen_lon,
            float(zone_data["lat"]), float(zone_data["lon"])
        )

        # 4. Calculate score (lower is better)
        # Heavily penalize overloaded zones
        if load_percentage > 0.9:
            score = 9999  # Effectively block this zone
        elif load_percentage > 0.7:
            score = 1000 + (load_percentage * 500)  # Heavy penalty
        else:
            # Balance between load and distance
            load_score = load_percentage * 100
            distance_score = distance_km * 2  # Each km adds 2 points
            score = load_score + distance_score

        zone_scores[zone_id] = {
            "score": score,
            "load": current_load,
            "capacity": capacity,
            "load_percentage": load_percentage,
            "distance_km": round(distance_km, 2)
        }

        # Update zone's reward dynamically (incentivize underutilized zones)
        if load_percentage < 0.3:
            safe_zones[zone_id]["base_reward"] = 2000  # High reward
        elif load_percentage < 0.6:
            safe_zones[zone_id]["base_reward"] = 1000  # Medium reward
        else:
            safe_zones[zone_id]["base_reward"] = 500   # Low reward

    # Select zone with lowest score
    optimal_zone = min(zone_scores.items(), key=lambda x: x[1]["score"])[0]

    print(f"📊 Load Balancer Decision:")
    for zone_id, metrics in zone_scores.items():
        marker = "✅" if zone_id == optimal_zone else "  "
        print(f"{marker} {zone_id}: Load {metrics['load']}/{metrics['capacity']} "
              f"({metrics['load_percentage']:.1%}) | Dist: {metrics['distance_km']}km | Score: {metrics['score']:.1f}")

    return optimal_zone


async def get_zone_current_load(redis_client, zone_id: str, zone_data: Dict) -> int:
    """
    Count how many citizens are currently assigned to this zone
    Uses Redis to query all active citizens
    """
    # Get all active citizens
    citizen_keys = await redis_client.keys("citizen:*")

    count = 0
    for key in citizen_keys:
        citizen_data = await redis_client.get(key)
        if citizen_data:
            data = json.loads(citizen_data)
            if data.get("assigned_zone") == zone_id:
                count += 1

    return count


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two GPS coordinates using Haversine formula
    Returns distance in kilometers
    """
    R = 6371  # Earth radius in kilometers

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) *
         math.sin(delta_lon / 2) ** 2)

    c = 2 * math.asin(math.sqrt(a))

    return R * c


async def get_crowd_heatmap(redis_client, safe_zones: Dict) -> Dict:
    """
    Generate a real-time heatmap of citizen distribution
    Used for the Authority Dashboard visualization
    """
    heatmap_data = {
        "zones": {},
        "total_citizens": 0,
        "timestamp": None
    }

    for zone_id, zone_data in safe_zones.items():
        load = await get_zone_current_load(redis_client, zone_id, zone_data)
        capacity = int(zone_data["capacity"])

        heatmap_data["zones"][zone_id] = {
            "name": zone_data["name"],
            "load": load,
            "capacity": capacity,
            "load_percentage": load / capacity if capacity > 0 else 0,
            "coordinates": {
                "lat": zone_data["lat"],
                "lon": zone_data["lon"]
            }
        }

        heatmap_data["total_citizens"] += load

    from datetime import datetime
    heatmap_data["timestamp"] = datetime.now().isoformat()

    return heatmap_data
