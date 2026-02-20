"""
Citizen Simulator - For Hackathon Demo

Simulates 50-100 citizens with realistic movement patterns
to demonstrate the crowd load balancing in action.

Run this alongside your backend to populate the map with moving dots.
"""

import asyncio
import websockets
import json
import random
from datetime import datetime
import math


class SimulatedCitizen:
    """Represents a single simulated citizen"""

    def __init__(self, citizen_id: str, start_lat: float, start_lon: float):
        self.citizen_id = citizen_id
        self.lat = start_lat
        self.lon = start_lon
        self.assigned_zone = None
        self.target_lat = None
        self.target_lon = None
        self.speed = random.uniform(0.0001, 0.0003)  # Degrees per update (~10-30m per second)

        # Random profile for personalization
        self.profile = {
            "age": random.choice([20, 25, 30, 35, 40, 50, 60]),
            "occupation": random.choice(["student", "teacher", "engineer", "nurse", "officer"])
        }

    async def connect_and_move(self, server_url: str):
        """Connect to WebSocket server and simulate movement"""
        uri = f"{server_url}/ws/survive/{self.citizen_id}"

        try:
            async with websockets.connect(uri) as websocket:
                print(f"✅ {self.citizen_id} connected")

                # Receive welcome message
                welcome = await websocket.recv()
                print(f"   {json.loads(welcome)['message']}")

                # Request initial quest
                await websocket.send(json.dumps({
                    "type": "request_quest",
                    "lat": self.lat,
                    "lon": self.lon,
                    "profile": self.profile
                }))

                # Receive quest
                quest_response = await websocket.recv()
                quest_data = json.loads(quest_response)

                if quest_data["type"] == "new_quest":
                    self.assigned_zone = quest_data["assigned_zone"]
                    zone_data = quest_data["zone_data"]
                    self.target_lat = float(zone_data["lat"])
                    self.target_lon = float(zone_data["lon"])

                    print(f"📋 {self.citizen_id} received quest: {quest_data['assigned_zone']}")

                    # Start moving towards target
                    await self.move_to_target(websocket)

        except Exception as e:
            print(f"❌ {self.citizen_id} error: {e}")

    async def move_to_target(self, websocket):
        """Simulate realistic movement towards target zone"""
        while True:
            # Calculate direction to target
            delta_lat = self.target_lat - self.lat
            delta_lon = self.target_lon - self.lon

            # Calculate distance remaining
            distance = math.sqrt(delta_lat**2 + delta_lon**2)

            # If within threshold, stop
            if distance < 0.001:  # ~100 meters
                print(f"🎯 {self.citizen_id} reached destination!")
                break

            # Move towards target with some randomness (realistic wandering)
            move_lat = delta_lat * self.speed * random.uniform(0.8, 1.2)
            move_lon = delta_lon * self.speed * random.uniform(0.8, 1.2)

            self.lat += move_lat
            self.lon += move_lon

            # Send location update
            await websocket.send(json.dumps({
                "type": "location_update",
                "lat": self.lat,
                "lon": self.lon,
                "assigned_zone": self.assigned_zone
            }))

            # Wait before next update (simulate real-time movement)
            await asyncio.sleep(1)  # Update every 1 second


async def spawn_citizen_wave(
    server_url: str,
    num_citizens: int,
    center_lat: float,
    center_lon: float,
    radius: float = 0.02
):
    """
    Spawn a wave of simulated citizens in a geographic area

    Args:
        server_url: WebSocket server URL (e.g., "ws://localhost:8000")
        num_citizens: Number of citizens to spawn
        center_lat: Center latitude of spawn area
        center_lon: Center longitude of spawn area
        radius: Spawn radius in degrees (~0.02 = ~2km)
    """
    print(f"🚀 Spawning {num_citizens} citizens...")

    citizens = []
    tasks = []

    for i in range(num_citizens):
        # Random position within radius
        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(0, radius)

        start_lat = center_lat + (r * math.cos(angle))
        start_lon = center_lon + (r * math.sin(angle))

        citizen = SimulatedCitizen(f"sim_citizen_{i:03d}", start_lat, start_lon)
        citizens.append(citizen)

        # Create async task for this citizen
        task = asyncio.create_task(citizen.connect_and_move(server_url))
        tasks.append(task)

        # Stagger spawns slightly to avoid overwhelming server
        await asyncio.sleep(0.1)

    # Wait for all citizens to complete their journeys
    await asyncio.gather(*tasks)

    print(f"✅ All {num_citizens} citizens completed simulation")


async def demo_scenario_1():
    """
    Demo Scenario 1: Chemical Leak in Downtown Manhattan
    50 citizens spawn near the leak and evacuate
    """
    print("=" * 60)
    print("DEMO SCENARIO 1: Chemical Leak")
    print("=" * 60)

    SERVER_URL = "ws://localhost:8000"

    # Spawn citizens near Times Square (toxic leak origin)
    await spawn_citizen_wave(
        server_url=SERVER_URL,
        num_citizens=50,
        center_lat=40.7580,  # Times Square
        center_lon=-73.9855,
        radius=0.01  # ~1km radius
    )


async def demo_scenario_2():
    """
    Demo Scenario 2: Riot Escalation
    100 citizens in multiple clusters evacuate to distributed zones
    """
    print("=" * 60)
    print("DEMO SCENARIO 2: Riot Escalation")
    print("=" * 60)

    SERVER_URL = "ws://localhost:8000"

    # Spawn three clusters of citizens
    clusters = [
        (40.7580, -73.9855, 30),  # Times Square - 30 citizens
        (40.7489, -73.9680, 40),  # Grand Central - 40 citizens
        (40.7589, -73.9851, 30),  # Near Columbus Circle - 30 citizens
    ]

    tasks = []
    for lat, lon, count in clusters:
        task = spawn_citizen_wave(
            server_url=SERVER_URL,
            num_citizens=count,
            center_lat=lat,
            center_lon=lon,
            radius=0.005
        )
        tasks.append(task)

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════╗
║       SAN VICEROY SURVIVAL PASS - CITIZEN SIMULATOR       ║
║                                                            ║
║  This script simulates citizens for hackathon demo        ║
║  Make sure your backend is running on localhost:8000      ║
╚════════════════════════════════════════════════════════════╝
    """)

    import sys

    if len(sys.argv) > 1:
        scenario = sys.argv[1]
        if scenario == "1":
            asyncio.run(demo_scenario_1())
        elif scenario == "2":
            asyncio.run(demo_scenario_2())
        else:
            print("Usage: python simulator.py [1|2]")
            print("  1 - Chemical Leak (50 citizens)")
            print("  2 - Riot Escalation (100 citizens)")
    else:
        # Default to scenario 1
        asyncio.run(demo_scenario_1())
