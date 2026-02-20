# San Viceroy Survival Pass - Backend

**The "Puppet Master"** - A physical load balancer for human crowds.

## Overview

This backend powers a gamified evacuation system that prevents stampedes during city emergencies by distributing crowds across multiple safe zones using AI-generated quests and behavioral manipulation.

## Architecture

```
┌─────────────────┐
│   Citizens App  │ (Next.js + Mapbox)
└────────┬────────┘
         │ WebSocket
         ▼
┌─────────────────┐
│  FastAPI Server │ (main.py)
└────────┬────────┘
         │
    ├────┴────┬──────────┐
    ▼         ▼          ▼
┌────────┐ ┌──────┐ ┌─────────┐
│ Redis  │ │Claude│ │ Load    │
│Geospatial│ │ AI  │ │Balancer │
└────────┘ └──────┘ └─────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Copy `.env.example` to `.env` and add your API keys:

```bash
cp ../.env.example .env
```

Edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
REDIS_URL=redis://localhost:6379
```

### 3. Start Redis

```bash
# Make sure Redis is running
redis-server
```

### 4. Run Backend Server

```bash
python main.py
```

Server will start on `http://localhost:8000`

### 5. Test with Simulated Citizens

In a separate terminal:

```bash
# Simulate 50 citizens evacuating from a chemical leak
python simulator.py 1

# Or simulate 100 citizens in riot scenario
python simulator.py 2
```

## API Endpoints

### HTTP Endpoints

- `GET /` - Health check
- `GET /api/zones` - Get all safe zones with current load

### WebSocket Endpoint

- `WS /ws/survive/{client_id}` - Real-time citizen tracking

#### WebSocket Message Types

**From Client:**

```json
{
  "type": "location_update",
  "lat": 40.7128,
  "lon": -74.0060,
  "assigned_zone": "zone_a"
}
```

```json
{
  "type": "request_quest",
  "lat": 40.7128,
  "lon": -74.0060,
  "profile": {
    "age": 25,
    "occupation": "student"
  }
}
```

**From Server:**

```json
{
  "type": "new_quest",
  "quest": "⚠️ NEW QUEST: Chemical leak spreading...",
  "assigned_zone": "zone_b",
  "zone_data": {
    "name": "North Armory",
    "lat": 40.7489,
    "lon": -73.9680,
    "capacity": 1000,
    "base_reward": 2000
  }
}
```

```json
{
  "type": "quest_completed",
  "message": "🎉 Quest Completed!",
  "reward": 2000,
  "zone": "zone_b"
}
```

## Core Modules

### `main.py`
FastAPI server with WebSocket management, Redis integration, and real-time citizen tracking.

### `crowd_balancer.py`
Physical load balancer algorithm that prevents stampedes by distributing crowds:
- Monitors zone capacity in real-time
- Calculates optimal zone based on load + distance
- Dynamically adjusts rewards to incentivize underutilized zones

### `quest_generator.py`
Claude AI integration for dynamic quest generation:
- Generates personalized evacuation missions
- Manipulates behavior without revealing control mechanism
- Creates game-like experience from emergency situations

### `simulator.py`
Citizen simulation for hackathon demos:
- Spawns 50-100 simulated citizens
- Realistic movement patterns with GPS updates
- Demonstrates load balancing in action

## How It Works

### 1. Crisis Activation
When a city emergency occurs, the system activates.

### 2. Citizens Request Quests
Citizens open the app and request an evacuation quest.

### 3. Load Balancer Assigns Zones
The algorithm evaluates:
- Current load at each safe zone
- Citizen's distance to each zone
- Zone capacity limits

It selects the optimal zone to prevent overcrowding.

### 4. AI Generates Personalized Quest
Claude 3.5 Sonnet creates a gamified mission that:
- Directs citizen to optimal zone
- Offers dynamic rewards (higher for underutilized zones)
- Uses personalization based on age/occupation
- **Never reveals the crowd control mechanism**

### 5. Real-Time Tracking
As citizens move:
- GPS updates every 1-3 seconds via WebSocket
- Redis tracks positions using geospatial indexes
- System recalculates load distribution continuously

### 6. Quest Completion
When citizen reaches their zone:
- Rewards are distributed
- They can request new quests if needed

## Redis Data Structure

```
# Live citizen positions (expires after 60s of inactivity)
citizens_live: GeoSpatial Set
  - Key: client_id
  - Value: (longitude, latitude)

# Individual citizen data
citizen:{client_id}: JSON String
  {
    "lat": 40.7128,
    "lon": -74.0060,
    "assigned_zone": "zone_a",
    "timestamp": "2024-02-20T10:30:00"
  }

# Safe zone data
zone:{zone_id}: Hash
  {
    "name": "Downtown Shelter",
    "lat": "40.7128",
    "lon": "-74.0060",
    "capacity": "1000",
    "current_load": "342"
  }
```

## Performance

- **WebSocket Connections:** 1000+ simultaneous citizens
- **Location Updates:** Sub-100ms latency
- **Redis Queries:** <5ms for geospatial lookups
- **Claude API:** ~1-2s for quest generation (cached when possible)

## Hackathon Demo Tips

1. **Start Redis** before running the backend
2. **Run simulator** to populate map with moving citizens
3. **Show Authority Dashboard** (future frontend feature) to display load balancing in real-time
4. **Trigger crisis scenarios** to demonstrate dynamic quest generation
5. **Emphasize** the "Physical Load Balancer" concept - it's the secret sauce

## Security Notes

For production deployment (not needed for hackathon):
- Implement authentication for WebSocket connections
- Add rate limiting to prevent abuse
- Validate GPS coordinates to prevent spoofing
- Use HTTPS/WSS for encrypted connections
- Sanitize user profile data

## Troubleshooting

**Redis Connection Errors:**
```bash
# Check if Redis is running
redis-cli ping
# Should return: PONG
```

**Claude API Errors:**
- Verify `ANTHROPIC_API_KEY` in `.env`
- Check API quota/credits
- System falls back to template quests if API fails

**WebSocket Disconnects:**
- Check firewall settings
- Verify client is sending heartbeat messages
- Redis auto-expires inactive citizens after 60s

## Next Steps

Build the frontend:
- Next.js app with Mapbox GL JS
- GTA-style HUD with quest notifications
- Real-time map with moving citizen dots
- Authority Dashboard for judges demo

---

**Built for San Viceroy Hackathon - Track 3: NPCs with Free Will**

*"We didn't solve traffic with more traffic lights. We solved it by hacking human behavior."*
