"""
San Viceroy Survival Pass - Backend Server
The "Puppet Master" - Physical Load Balancer for Human Crowds
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as aioredis
import json
from typing import Dict, Set
import asyncio
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="San Viceroy Survival Pass")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis connection
redis_client = None

# Active WebSocket connections
active_connections: Dict[str, WebSocket] = {}

# Safe Zones configuration
SAFE_ZONES = {
    "zone_a": {
        "name": "Downtown Shelter",
        "lat": 40.7128,
        "lon": -74.0060,
        "capacity": 1000,
        "current_load": 0,
        "base_reward": 500
    },
    "zone_b": {
        "name": "North Armory",
        "lat": 40.7489,
        "lon": -73.9680,
        "capacity": 1000,
        "current_load": 0,
        "base_reward": 500
    },
    "zone_c": {
        "name": "East Community Center",
        "lat": 40.7282,
        "lon": -73.9942,
        "capacity": 1000,
        "current_load": 0,
        "base_reward": 500
    }
}

@app.on_event("startup")
async def startup_event():
    """Initialize Redis connection on startup"""
    global redis_client
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    redis_client = await aioredis.from_url(redis_url, decode_responses=True)
    print(f"✅ Connected to Redis at {redis_url}")

    # Initialize safe zones in Redis
    for zone_id, zone_data in SAFE_ZONES.items():
        await redis_client.hset(f"zone:{zone_id}", mapping={
            "name": zone_data["name"],
            "lat": zone_data["lat"],
            "lon": zone_data["lon"],
            "capacity": zone_data["capacity"],
            "current_load": 0
        })

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup Redis connection"""
    if redis_client:
        await redis_client.close()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "San Viceroy Survival Pass",
        "active_citizens": len(active_connections)
    }

@app.get("/api/zones")
async def get_zones():
    """Get all safe zones with current load"""
    zones_data = {}
    for zone_id in SAFE_ZONES.keys():
        zone_info = await redis_client.hgetall(f"zone:{zone_id}")
        zones_data[zone_id] = zone_info
    return zones_data

@app.websocket("/ws/survive/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for real-time citizen tracking
    Maintains persistent connection with every active user
    """
    await websocket.accept()
    active_connections[client_id] = websocket

    print(f"🟢 Citizen {client_id} connected. Total active: {len(active_connections)}")

    # Send welcome message
    await websocket.send_json({
        "type": "connection",
        "message": "Connected to San Viceroy Survival Pass",
        "client_id": client_id
    })

    try:
        while True:
            # Receive GPS data from citizen
            data = await websocket.receive_json()

            if data.get("type") == "location_update":
                await handle_location_update(client_id, data, websocket)

            elif data.get("type") == "request_quest":
                await handle_quest_request(client_id, data, websocket)

    except WebSocketDisconnect:
        print(f"🔴 Citizen {client_id} disconnected")
        active_connections.pop(client_id, None)

        # Remove from Redis tracking
        await redis_client.zrem("citizens_live", client_id)
        await redis_client.delete(f"citizen:{client_id}")

async def handle_location_update(client_id: str, data: dict, websocket: WebSocket):
    """
    Handle incoming GPS coordinates from citizen
    Updates Redis geospatial index for real-time tracking
    """
    lat = data.get("lat")
    lon = data.get("lon")

    if not lat or not lon:
        return

    # Update location in Redis Geospatial index
    # Format: GEOADD key longitude latitude member
    await redis_client.geoadd("citizens_live", [lon, lat, client_id])

    # Store additional citizen data with 60 second expiry
    await redis_client.setex(
        f"citizen:{client_id}",
        60,  # Expires in 60 seconds if no update
        json.dumps({
            "lat": lat,
            "lon": lon,
            "timestamp": datetime.now().isoformat(),
            "assigned_zone": data.get("assigned_zone")
        })
    )

    # Check if citizen reached their assigned safe zone
    assigned_zone = data.get("assigned_zone")
    if assigned_zone:
        await check_quest_completion(client_id, lat, lon, assigned_zone, websocket)

async def check_quest_completion(client_id: str, lat: float, lon: float, zone_id: str, websocket: WebSocket):
    """
    Check if citizen has reached their assigned Safe Zone
    Uses Redis GEODIST to calculate distance
    """
    zone_data = SAFE_ZONES.get(zone_id)
    if not zone_data:
        return

    # Calculate distance to zone (in meters)
    # Using simple distance calculation - in production use GEORADIUS
    zone_lat = zone_data["lat"]
    zone_lon = zone_data["lon"]

    # Rough distance calculation (good enough for demo)
    import math
    R = 6371000  # Earth radius in meters
    lat1, lon1 = math.radians(lat), math.radians(lon)
    lat2, lon2 = math.radians(zone_lat), math.radians(zone_lon)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    distance = R * c

    # If within 100 meters, quest completed!
    if distance < 100:
        reward = zone_data["base_reward"]
        await websocket.send_json({
            "type": "quest_completed",
            "message": f"🎉 Quest Completed! You reached {zone_data['name']}",
            "reward": reward,
            "zone": zone_id
        })

        # Clear assigned zone
        citizen_data = await redis_client.get(f"citizen:{client_id}")
        if citizen_data:
            data = json.loads(citizen_data)
            data["assigned_zone"] = None
            await redis_client.setex(f"citizen:{client_id}", 60, json.dumps(data))

async def handle_quest_request(client_id: str, data: dict, websocket: WebSocket):
    """
    Handle quest request from citizen
    This is where the "Physical Load Balancer" algorithm kicks in
    """
    lat = data.get("lat")
    lon = data.get("lon")

    # Get the optimal zone using load balancing
    from crowd_balancer import get_optimal_zone
    optimal_zone = await get_optimal_zone(redis_client, SAFE_ZONES, lat, lon)

    # Generate personalized quest using Claude AI
    from quest_generator import generate_quest
    quest_text = await generate_quest(
        zone_id=optimal_zone,
        zone_name=SAFE_ZONES[optimal_zone]["name"],
        reward=SAFE_ZONES[optimal_zone]["base_reward"],
        user_profile=data.get("profile", {})
    )

    # Send quest to citizen
    await websocket.send_json({
        "type": "new_quest",
        "quest": quest_text,
        "assigned_zone": optimal_zone,
        "zone_data": SAFE_ZONES[optimal_zone],
        "timestamp": datetime.now().isoformat()
    })

    # Update citizen's assigned zone
    citizen_data = await redis_client.get(f"citizen:{client_id}")
    if citizen_data:
        data_dict = json.loads(citizen_data)
        data_dict["assigned_zone"] = optimal_zone
        await redis_client.setex(f"citizen:{client_id}", 60, json.dumps(data_dict))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
