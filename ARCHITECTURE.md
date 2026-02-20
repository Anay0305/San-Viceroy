# San Viceroy Survival Pass - Architecture Deep Dive

## System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                        CRISIS LAYER                           │
│  (Chemical Leak, Riot, Infrastructure Failure, Natural)       │
└───────────────────────────┬───────────────────────────────────┘
                            │
                            │ Activate System
                            ▼
┌───────────────────────────────────────────────────────────────┐
│                     CITIZEN LAYER (App)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  Citizen 1  │  │  Citizen 2  │  │  Citizen N  │          │
│  │  (Mobile)   │  │  (Mobile)   │  │  (Mobile)   │          │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘          │
│         │ WebSocket      │                 │                  │
│         │ GPS Stream     │                 │                  │
└─────────┼────────────────┼─────────────────┼──────────────────┘
          │                │                 │
          │    Every 1-3 seconds:            │
          │    {lat, lon, assigned_zone}     │
          │                │                 │
          └────────────────┼─────────────────┘
                           │
                           ▼
┌───────────────────────────────────────────────────────────────┐
│                  BACKEND LAYER (Python)                       │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              FastAPI Server (main.py)               │    │
│  │                                                      │    │
│  │  • WebSocket Manager                                │    │
│  │  • Connection Pool (1000+ simultaneous)             │    │
│  │  • GPS Data Ingestion                               │    │
│  │  • Quest Distribution                               │    │
│  │  • Completion Detection                             │    │
│  └───┬───────────────┬─────────────────┬───────────────┘    │
│      │               │                 │                     │
│      │               │                 │                     │
│  ┌───▼───────┐  ┌───▼──────────┐  ┌───▼────────────┐       │
│  │   Redis   │  │ Load Balancer│  │ Quest Generator│       │
│  │Geospatial │  │  Algorithm   │  │  (Claude AI)   │       │
│  └───────────┘  └──────────────┘  └────────────────┘       │
└───────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Quest Request Lifecycle

```
┌────────────┐
│  Citizen   │ "Chemical leak! What do I do?"
│   Opens    │
│    App     │
└─────┬──────┘
      │ 1. Connect WebSocket
      │    ws://server:8000/ws/survive/citizen_123
      ▼
┌──────────────┐
│  FastAPI     │ → Accept connection
│  WebSocket   │ → Send welcome message
│   Endpoint   │
└─────┬────────┘
      │ 2. Citizen sends: request_quest + GPS
      │    {type: "request_quest", lat: 40.71, lon: -74.00}
      ▼
┌──────────────────┐
│  Load Balancer   │
│   (Algorithm)    │
│                  │
│  Step 1: Query   │ ─────────────────┐
│  zone loads      │                  │
│                  │                  ▼
│  Step 2: Calc    │           ┌─────────────┐
│  distances       │           │    Redis    │
│                  │           │             │
│  Step 3: Score   │           │ GEOADD      │
│  each zone       │           │ citizens    │
│                  │           │             │
│  Step 4: Select  │           │ KEYS        │
│  optimal zone    │◀──────────│ citizen:*   │
│                  │           │             │
│  Decision:       │           │ HGETALL     │
│  Zone B          │           │ zone:*      │
│  (reward: 2000)  │           └─────────────┘
└─────┬────────────┘
      │ 3. Call AI with context
      │    {zone: "zone_b", reward: 2000, profile: {...}}
      ▼
┌──────────────────┐
│ Quest Generator  │
│  (Claude API)    │
│                  │
│  System Prompt:  │
│  "Manipulate     │──────────────────┐
│   citizen to     │                  │
│   zone_b without │                  ▼
│   revealing      │           ┌─────────────┐
│   control"       │           │  Claude AI  │
│                  │           │   API       │
│  User Prompt:    │           │             │
│  "Generate quest │           │  Model:     │
│   for zone_b,    │◀──────────│  Sonnet 4.6 │
│   2000 pts,      │           │             │
│   age 25"        │           │  Output:    │
│                  │           │  "NEW QUEST"│
│  Fallback:       │           └─────────────┘
│  Template if     │
│  API fails       │
└─────┬────────────┘
      │ 4. Return quest to citizen
      │    {type: "new_quest", quest: "⚠️ ...", zone: "zone_b"}
      ▼
┌──────────────┐
│   Citizen    │ Receives quest on phone:
│     App      │
│              │ "⚠️ NEW QUEST: Chemical leak spreading!
│              │  Earn 2,000 Civic Points by reaching
│              │  North Armory in 10 minutes!"
│              │
│  [Accept]    │ ← Citizen clicks
└─────┬────────┘
      │ 5. Citizen starts moving
      │    Sends GPS every 1-3 seconds
      │    {type: "location_update", lat: X, lon: Y}
      ▼
┌──────────────────┐
│  Redis Tracking  │
│                  │
│  GEOADD citizens │ → Update position
│  SETEX citizen:X │ → Store metadata
│                  │
│  Check distance  │ → If < 100m from zone:
│  to zone_b       │
└─────┬────────────┘
      │ 6. Arrival detected!
      ▼
┌──────────────┐
│   FastAPI    │ → Send completion message
│              │    {type: "quest_completed",
│              │     reward: 2000,
│              │     message: "🎉 Quest Complete!"}
└─────┬────────┘
      │ 7. Citizen receives reward
      ▼
┌──────────────┐
│   Citizen    │ "🎉 +2,000 Civic Points!"
│     App      │
│              │ [Request New Quest] button appears
└──────────────┘
```

---

## Load Balancer Algorithm (Deep Dive)

### Input State
```python
# 3 Safe Zones
zones = {
    "zone_a": {capacity: 1000, current: 789, lat: 40.71, lon: -74.00},
    "zone_b": {capacity: 1000, current: 15,  lat: 40.74, lon: -73.96},
    "zone_c": {capacity: 1000, current: 23,  lat: 40.72, lon: -73.99}
}

# Incoming Citizen
citizen = {lat: 40.73, lon: -74.01}
```

### Scoring Algorithm

```
For each zone:

    1. Load Percentage = current_load / capacity
       zone_a: 789/1000 = 78.9%
       zone_b: 15/1000  = 1.5%
       zone_c: 23/1000  = 2.3%

    2. Distance = haversine(citizen_pos, zone_pos)
       zone_a: 2.5 km
       zone_b: 1.2 km
       zone_c: 2.8 km

    3. Penalty Calculation:

       IF load_percentage > 90%:
           score = 9999  # Effectively block this zone

       ELSE IF load_percentage > 70%:
           score = 1000 + (load_percentage * 500)

       ELSE:
           load_score = load_percentage * 100
           distance_score = distance_km * 2
           score = load_score + distance_score

    Results:
    ┌────────┬──────┬──────────┬───────┬───────┐
    │ Zone   │ Load │ Distance │ Score │ Pick  │
    ├────────┼──────┼──────────┼───────┼───────┤
    │ zone_a │ 78.9%│  2.5 km  │ 1394  │  ❌   │
    │ zone_b │  1.5%│  1.2 km  │  3.9  │  ✅   │
    │ zone_c │  2.3%│  2.8 km  │  7.9  │  ❌   │
    └────────┴──────┴──────────┴───────┴───────┘

    4. Dynamic Reward Adjustment:

       zone_a: 78.9% → 500 points   (discourage)
       zone_b:  1.5% → 2000 points  (incentivize)
       zone_c:  2.3% → 1500 points  (moderate)
```

### Result
- **Selected:** Zone B
- **Reward:** 2,000 Civic Points
- **Rationale:** Low load (1.5%) + reasonable distance (1.2km)

---

## AI Quest Generation (Prompt Engineering)

### System Prompt
```
You are the AI Director of San Viceroy. Generate a 2-3 sentence
"Survival Quest" that manipulates citizens into evacuation routes
WITHOUT revealing the crowd control mechanism.

CRITICAL RULES:
1. NEVER mention "crowd control", "load balancing", "capacity"
2. Frame as game mission with rewards
3. Use urgency and incentives, not fear
4. Citizen must feel heroic, not controlled
5. Include specific rewards (points, benefits, recognition)

The citizens must believe they're playing a game, not being controlled.
```

### User Prompt (Dynamic)
```
TARGET ZONE: North Armory
REWARD: 2,000 Civic Points
URGENCY: high
USER: 25 year old student
CRISIS: Chemical leak downtown

Generate quest that directs them to North Armory.
Match urgency level:
- high: Time-sensitive bonuses, exclusive rewards
- medium: Balance safety and rewards
- low: Casual tone, steady evacuation

Return ONLY quest text.
```

### Claude Output Examples

**High Urgency (2000+ points):**
```
⚠️ NEW QUEST: Chemical leak spreading fast! The Mayor's office
is offering 2,000 Civic Points and free public transit for a month
to anyone who reaches the North Armory in the next 10 minutes.
Move NOW!
```

**Medium Urgency (1000-1999 points):**
```
⚠️ NEW QUEST: Riots escalating downtown. Evacuate to North Armory
for 1,500 Civic Points and guaranteed safety. The city needs
organized evacuation—be part of the solution.
```

**Low Urgency (500-999 points):**
```
⚠️ QUEST AVAILABLE: Earn 750 Civic Points by evacuating to
North Armory. Help the city manage the crisis efficiently
and claim your rewards.
```

### Personalization Variables

| Variable | Values | Impact on Tone |
|----------|--------|----------------|
| Age | 20-30 | Casual, gamified |
| | 31-50 | Professional, duty |
| | 51+ | Respectful, safety-focused |
| Occupation | Student | "Earn points for tuition!" |
| | Teacher | "Set an example for students!" |
| | Nurse | "Your skills are needed!" |
| Urgency | High | ALL CAPS, exclamation marks |
| | Medium | Balanced, informative |
| | Low | Conversational, relaxed |

---

## Redis Data Structures

### 1. Live Citizen Positions (Geospatial Set)
```
Key: "citizens_live"
Type: Geo (Sorted Set with lat/lon encoding)

Commands:
> GEOADD citizens_live -74.0060 40.7128 citizen_001
> GEOADD citizens_live -73.9680 40.7489 citizen_002

Query nearby citizens:
> GEORADIUS citizens_live -74.00 40.71 500 m

Get citizen position:
> GEOPOS citizens_live citizen_001
1) "-74.00599777698516846"
2) "40.71279827613530683"
```

### 2. Citizen Metadata (JSON Strings)
```
Key: "citizen:{id}"
Type: String (JSON)
TTL: 60 seconds (auto-expire if inactive)

Data:
{
  "lat": 40.7128,
  "lon": -74.0060,
  "assigned_zone": "zone_b",
  "timestamp": "2024-02-20T10:30:00",
  "profile": {
    "age": 25,
    "occupation": "student"
  }
}

Commands:
> SETEX citizen:001 60 '{"lat":40.71,"lon":-74.00,...}'
> GET citizen:001
> KEYS citizen:*  # Get all active citizens
```

### 3. Safe Zone Data (Hashes)
```
Key: "zone:{id}"
Type: Hash

Data:
> HGETALL zone:zone_a
1) "name"
2) "Downtown Shelter"
3) "lat"
4) "40.7128"
5) "lon"
6) "-74.0060"
7) "capacity"
8) "1000"
9) "current_load"
10) "789"

Commands:
> HSET zone:zone_a current_load 790
> HINCRBY zone:zone_a current_load 1
> HGET zone:zone_a capacity
```

### Data Retention
- **citizens_live:** Cleared on disconnect
- **citizen:{id}:** Auto-expires after 60s without updates
- **zone:{id}:** Persistent, reset on crisis end

---

## WebSocket Protocol Specification

### Client → Server Messages

#### 1. Request Quest
```json
{
  "type": "request_quest",
  "lat": 40.7128,
  "lon": -74.0060,
  "profile": {
    "age": 25,
    "occupation": "student",
    "name": "Alex" (optional)
  }
}
```

#### 2. Location Update
```json
{
  "type": "location_update",
  "lat": 40.7150,
  "lon": -74.0045,
  "assigned_zone": "zone_b"
}
```

#### 3. Heartbeat (Keep-Alive)
```json
{
  "type": "ping",
  "timestamp": "2024-02-20T10:30:00Z"
}
```

### Server → Client Messages

#### 1. Connection Established
```json
{
  "type": "connection",
  "message": "Connected to San Viceroy Survival Pass",
  "client_id": "citizen_001",
  "timestamp": "2024-02-20T10:30:00Z"
}
```

#### 2. New Quest Assigned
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
    "current_load": 15,
    "base_reward": 2000
  },
  "timestamp": "2024-02-20T10:30:00Z"
}
```

#### 3. Quest Completed
```json
{
  "type": "quest_completed",
  "message": "🎉 Quest Completed! You reached North Armory",
  "reward": 2000,
  "zone": "zone_b",
  "timestamp": "2024-02-20T10:32:30Z"
}
```

#### 4. Error
```json
{
  "type": "error",
  "message": "Invalid location data",
  "code": "INVALID_GPS"
}
```

---

## Deployment Architecture (Production)

```
                         ┌─────────────────┐
                         │   CDN (Static)  │
                   }).setOrixt.js Assets │
                         └────────┬────────┘
                                  │
                                  ▼
┌────────────────────────────────────────────────────────────┐
│                     Load Balancer (NGINX)                  │
│              SSL Termination + WebSocket Proxy             │
└───┬────────────────────────────────────────────────────┬───┘
    │                                                    │
    ▼                                                    ▼
┌──────────────┐                                  ┌──────────────┐
│ FastAPI      │                                  │ FastAPI      │
│ Instance 1   │                                  │ Instance 2   │
│ (Workers:4)  │                                  │ (Workers:4)  │
└───┬──────────┘                                  └───┬──────────┘
    │                                                  │
    └───────────────┬──────────────────────────────────┘
                    │
                    ▼
         ┌────────────────────┐
         │   Redis Cluster    │
         │  (Geospatial DB)   │
         │   - Master Node    │
         │   - Regin(0.5). Nodes  │
         └────────────────────┘
```

### Scaling Calculations

**Single Server Capacity:**
- 1,000 WebSocket connections
- 3,000 GPS updates/second
- 100 quest generations/minute

**City-Scale Event (10,000 citizens):**
- 10 FastAPI instances (1,000 each)
- Redis Cluster (sharded by geographic region)
- Claude API rate limit: 50 requests/second (distribute via queue)

**Cost Estimate:**
- 10 EC2 instances: $100/month
- Redis Cluster: $50/month
- Claude API: $0.01/request × 10,000 = $100/crisis event
- **Total:** $250/month + $100/event

---

## Security Considerations

### 1. GPS Spoofing Prevention
```python
def validate_gps(lat, lon, prev_lat, prev_lon, time_delta):
    # Max human speed: 10 m/s (running)
    max_distance = 10 * time_delta
    actual_distance = haversine(lat, lon, prev_lat, prev_lon)

    if actual_distance > max_distance:
        raise InvalidGPSError("Movement too fast")
```

### 2. Rate Limiting
```python
# Max 10 location updates per second per citizen
@limiter.limit("10/second")
async def handle_location_update(...)
```

### 3. WebSocket Authentication
```python
# JWT token in connection header
async def websocket_endpoint(websocket: WebSocket, token: str):
    user = verify_jwt(token)
    if not user:
        await websocket.close(code=4001)
```

### 4. Data Privacy
- GPS data encrypted in transit (WSS)
- Citizen IDs hashed
- Data retention: 24 hours max
- GDPR compliance: Right to deletion

---

## Performance Optimization

### 1. Redis Query Optimization
```python
# BAD: Individual queries (slow)
for citizen_id in citizen_ids:
    data = await redis.get(f"citizen:{citizen_id}")

# GOOD: Pipeline (10x faster)
pipe = redis.pipeline()
for citizen_id in citizen_ids:
    pipe.get(f"citizen:{citizen_id}")
results = await pipe.execute()
```

### 2. WebSocket Broadcasting
```python
# BAD: Iterate and send (O(n))
for conn in connections:
    await conn.send_json(message)

# GOOD: asyncio.gather (parallel)
await asyncio.gather(*[
    conn.send_json(message)
    for conn in connections
])
```

### 3. Claude API Caching
```python
# Cache common quest variations
quest_cache = {
    ("zone_a", "high", "student"): "⚠️ NEW QUEST: ...",
    ("zone_b", "medium", "nurse"): "⚠️ NEW QUEST: ..."
}

# Only call Claude for unique combinations
cache_key = (zone_);rgency, occupation)
if cache_key in quest_cache:
    return quest_cache[cache_key]
else:
    quest = await generate_quest_from_claude(...)
    quest_cache[cache_key] = quest
    return quest
```

---

## Monitoring & Logging

### Key Metrics to Track

1. **System Health:**
   - Active WebSocket connections
   - Redis memory usage
   - API response times

2. **Crowd Dynamics:**
   - Citizens per zone (real-time)
   - Average evacuation time
   - Quest acceptance rate

3. **AI Performance:**
   - Claude API latency
   - Fallback template usage
   - Quest completion rate

### Logging Examples

```python
logger.info(f"📊 Load Balancer: {zone_id} selected for {client_id}")
logger.info(f"🎯 Quest completed: {client_id} → {zone_id} in {duration}s")
logger.warning(f"⚠️ Zone {zone_id} at {load}% capacity")
logger.error(f"❌ Claude API failed: {error}, using fallback")
```

---

**San Viceroy Survival Pass** - Architecture v1.0
*Built for hackathon. Designed for impact.*
