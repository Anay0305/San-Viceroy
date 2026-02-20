#!/bin/bash

# San Viceroy Survival Pass - Full Demo Launcher
# Starts both backend and frontend for complete experience

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       SAN VICEROY SURVIVAL PASS - FULL DEMO LAUNCHER      ║"
echo "║           Physical Load Balancer for Humans                ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Redis
echo "1️⃣  Checking Redis..."
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}   ✅ Redis is running${NC}"
else
    echo -e "${YELLOW}   ⚠️  Redis not running. Starting...${NC}"
    redis-server --daemonize yes
    sleep 2
    if redis-cli ping > /dev/null 2>&1; then
        echo -e "${GREEN}   ✅ Redis started${NC}"
    else
        echo -e "${RED}   ❌ Failed to start Redis${NC}"
        exit 1
    fi
fi

# Check backend dependencies
echo ""
echo "2️⃣  Checking backend..."
cd backend

if [ ! -d "venv" ] && [ ! -f "../.venv/bin/python" ]; then
    if ! python3 -c "import fastapi" 2>/dev/null; then
        echo -e "${YELLOW}   ⚠️  Installing backend dependencies...${NC}"
        pip install -r requirements.txt --quiet
    fi
fi
echo -e "${GREEN}   ✅ Backend ready${NC}"

cd ..

# Check frontend dependencies
echo ""
echo "3️⃣  Checking frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}   ⚠️  Installing frontend dependencies...${NC}"
    npm install --silent
fi
echo -e "${GREEN}   ✅ Frontend ready${NC}"

cd ..

# Check for API keys
echo ""
echo "4️⃣  Checking configuration..."

if ! grep -q "sk-ant-" .env 2>/dev/null; then
    echo -e "${YELLOW}   ⚠️  Claude API key not found in .env${NC}"
    echo "   The system will use fallback quest templates"
fi

if ! grep -q "pk.eyJ" frontend/.env.local 2>/dev/null; then
    echo -e "${YELLOW}   ⚠️  Mapbox token not found in frontend/.env.local${NC}"
    echo "   Map will show a warning but won't break"
fi

# Start services
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    STARTING SERVICES                       ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Start backend
echo "🚀 Starting backend server..."
cd backend
python3 main.py > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"
cd ..

sleep 3

# Check if backend started
if ps -p $BACKEND_PID > /dev/null; then
    echo -e "${GREEN}   ✅ Backend running on http://localhost:8000${NC}"
else
    echo -e "${RED}   ❌ Backend failed to start. Check backend.log${NC}"
    exit 1
fi

# Start frontend
echo ""
echo "🎨 Starting frontend..."
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"
cd ..

sleep 5

# Check if frontend started
if ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${GREEN}   ✅ Frontend running on http://localhost:3000${NC}"
else
    echo -e "${RED}   ❌ Frontend failed to start. Check frontend.log${NC}"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Success message
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    🎉 ALL SYSTEMS GO! 🎉                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}✅ Backend:${NC}        http://localhost:8000"
echo -e "${GREEN}✅ Citizen App:${NC}    http://localhost:3000"
echo -e "${GREEN}✅ Dashboard:${NC}      http://localhost:3000/dashboard"
echo ""
echo "📋 HOW TO USE:"
echo ""
echo "   1. Open Citizen App in your browser:"
echo "      http://localhost:3000"
echo ""
echo "   2. Click 'REQUEST QUEST' button"
echo ""
echo "   3. Drag your marker towards the assigned zone"
echo ""
echo "   4. Open Dashboard on second screen (for demo):"
echo "      http://localhost:3000/dashboard"
echo ""
echo "🎮 OPTIONAL: Run citizen simulator in another terminal:"
echo "   cd backend"
echo "   python simulator.py 1    # 50 citizens"
echo "   python simulator.py 2    # 100 citizens"
echo ""
echo "📊 Monitor logs:"
echo "   tail -f backend.log"
echo "   tail -f frontend.log"
echo ""
echo "🛑 To stop all services:"
echo "   Press Ctrl+C"
echo ""

# Wait for Ctrl+C
trap "echo '' && echo '🛑 Stopping services...' && kill $BACKEND_PID $FRONTEND_PID 2>/dev/null && echo '✅ All services stopped' && exit 0" INT

echo "Press Ctrl+C to stop all services..."
echo ""

# Keep script running
wait
