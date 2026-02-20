# San Viceroy Survival Pass - Frontend

**GTA-Style Gamified Evacuation System**

## Quick Start

### 1. Configure .env.local

```env
NEXT_PUBLIC_WS_URL=ws://localhost:8000
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAPBOX_TOKEN=your_mapbox_token_here
```

### 2. Install & Run

```bash
npm install
npm run dev
```

Open http://localhost:3000

## Pages

- `/` - Citizen App (main game interface)
- `/dashboard` - Authority Dashboard (for judges/demo)

## Get Mapbox Token

1. Go to https://account.mapbox.com/
2. Sign up / Login
3. Copy your default public token
4. Add to `.env.local`

