#!/bin/bash

# San Viceroy Survival Pass - Demo Launcher
# Run this script to start the complete demo

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       SAN VICEROY SURVIVAL PASS - DEMO LAUNCHER           ║"
echo "║           Physical Load Balancer for Humans                ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if Redis is running
echo "🔍 Checking prerequisites..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "❌ Redis is not running"
    echo ""
    echo "Starting Redis..."
    redis-server --daemonize yes
    sleep 2

    if redis-cli ping > /dev/null 2>&1; then
        echo "✅ Redis started"
    else
        echo "❌ Failed to start Redis. Please start manually: redis-server"
        exit 1
    fi
else
    echo "✅ Redis is running"
fi

# Check if dependencies are installed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "❌ Dependencies not installed"
    echo "Installing..."
    cd backend
    pip install -r requirements.txt --quiet
    cd ..
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    DEMO SCENARIOS                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Choose a scenario:"
echo ""
echo "  1) Chemical Leak (50 citizens)"
echo "     - Spawn point: Times Square"
echo "     - Demonstrates basic load balancing"
echo "     - Runtime: ~2 minutes"
echo ""
echo "  2) Riot Escalation (100 citizens)"
echo "     - Multiple spawn clusters"
echo "     - Stress test load balancing"
echo "     - Runtime: ~3 minutes"
echo ""
echo "  3) Just start the server (manual testing)"
echo "     - Server only, no simulation"
echo "     - For custom WebSocket clients"
echo ""

read -p "Select scenario (1/2/3): " scenario

case $scenario in
    1)
        echo ""
        echo "🚀 Starting SCENARIO 1: Chemical Leak"
        echo "================================================"
        echo ""
        echo "📡 Starting FastAPI server..."
        cd backend
        python3 main.py &
        SERVER_PID=$!
        sleep 3

        echo ""
        echo "🎮 Spawning 50 citizens..."
        python3 simulator.py 1

        echo ""
        echo "Demo complete! Press any key to stop server..."
        read -n 1 -s
        kill $SERVER_PID
        ;;

    2)
        echo ""
        echo "🚀 Starting SCENARIO 2: Riot Escalation"
        echo "================================================"
        echo ""
        echo "📡 Starting FastAPI server..."
        cd backend
        python3 main.py &
        SERVER_PID=$!
        sleep 3

        echo ""
        echo "🎮 Spawning 100 citizens in 3 clusters..."
        python3 simulator.py 2

        echo ""
        echo "Demo complete! Press any key to stop server..."
        read -n 1 -s
        kill $SERVER_PID
        ;;

    3)
        echo ""
        echo "🚀 Starting server in manual mode"
        echo "================================================"
        echo ""
        cd backend
        python3 main.py
        ;;

    *)
        echo "Invalid selection"
        exit 1
        ;;
esac

echo ""
echo "✅ Demo finished"
