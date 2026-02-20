#!/bin/bash

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       SAN VICEROY SURVIVAL PASS - BACKEND SETUP           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if Redis is running
echo "1️⃣  Checking Redis..."
if redis-cli ping > /dev/null 2>&1; then
    echo "   ✅ Redis is running"
else
    echo "   ❌ Redis is not running"
    echo "   Start it with: redis-server"
    echo ""
    read -p "   Do you want to start Redis now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        redis-server --daemonize yes
        sleep 2
        if redis-cli ping > /dev/null 2>&1; then
            echo "   ✅ Redis started successfully"
        else
            echo "   ❌ Failed to start Redis"
            exit 1
        fi
    else
        echo "   ⚠️  Please start Redis before continuing"
        exit 1
    fi
fi

# Check Python version
echo ""
echo "2️⃣  Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    echo "   ✅ Python $PYTHON_VERSION"
else
    echo "   ❌ Python 3 not found"
    exit 1
fi

# Install dependencies
echo ""
echo "3️⃣  Installing dependencies..."
pip install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "   ✅ Dependencies installed"
else
    echo "   ❌ Failed to install dependencies"
    exit 1
fi

# Check for .env file
echo ""
echo "4️⃣  Checking configuration..."
if [ -f "../.env" ]; then
    echo "   ✅ .env file found"

    # Check if API key is set
    if grep -q "your_api_key_here" ../.env; then
        echo "   ⚠️  WARNING: Please add your ANTHROPIC_API_KEY to .env"
        echo "   Edit: nano ../.env"
    else
        echo "   ✅ API key configured"
    fi
else
    echo "   ❌ .env file not found"
    echo "   Copy .env.example to .env and add your API keys"
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    SETUP COMPLETE!                         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Start the server:"
echo "   python main.py"
echo ""
echo "🎮 Run simulation:"
echo "   python simulator.py 1"
echo ""
