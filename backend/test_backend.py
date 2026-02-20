#!/usr/bin/env python3
"""
Quick test script for backend components
Tests each module independently before full integration
"""

import asyncio
import sys


def test_imports():
    """Test if all dependencies are installed"""
    print("🧪 Testing imports...")

    try:
        import fastapi
        print("   ✅ FastAPI")
    except ImportError:
        print("   ❌ FastAPI not installed")
        return False

    try:
        import redis.asyncio as aioredis
        print("   ✅ Redis client")
    except ImportError:
        print("   ❌ Redis client not installed")
        return False

    try:
        import anthropic
        print("   ✅ Anthropic client")
    except ImportError:
        print("   ❌ Anthropic client not installed")
        return False

    try:
        import websockets
        print("   ✅ WebSockets")
    except ImportError:
        print("   ❌ WebSockets not installed")
        return False

    return True


async def test_redis_connection():
    """Test Redis connection"""
    print("\n🧪 Testing Redis connection...")

    try:
        import redis.asyncio as aioredis
        redis_client = await aioredis.from_url("redis://localhost:6379")
        await redis_client.ping()
        print("   ✅ Redis connection successful")
        await redis_client.close()
        return True
    except Exception as e:
        print(f"   ❌ Redis connection failed: {e}")
        print("   💡 Start Redis with: redis-server")
        return False


async def test_claude_api():
    """Test Claude API key"""
    print("\n🧪 Testing Claude API...")

    try:
        import os
        from dotenv import load_dotenv

        load_dotenv("../.env")
        api_key = os.getenv("ANTHROPIC_API_KEY")

        if not api_key or api_key == "your_api_key_here":
            print("   ❌ ANTHROPIC_API_KEY not configured")
            print("   💡 Add your API key to .env file")
            return False

        from anthropic import AsyncAnthropic
        client = AsyncAnthropic(api_key=api_key)

        # Quick test call
        response = await client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=50,
            messages=[
                {"role": "user", "content": "Say 'API test successful' in 3 words"}
            ]
        )

        print(f"   ✅ Claude API working: {response.content[0].text}")
        return True

    except Exception as e:
        print(f"   ❌ Claude API failed: {e}")
        return False


def test_module_imports():
    """Test if our custom modules can be imported"""
    print("\n🧪 Testing custom modules...")

    try:
        import crowd_balancer
        print("   ✅ crowd_balancer.py")
    except Exception as e:
        print(f"   ❌ crowd_balancer.py: {e}")
        return False

    try:
        import quest_generator
        print("   ✅ quest_generator.py")
    except Exception as e:
        print(f"   ❌ quest_generator.py: {e}")
        return False

    try:
        import simulator
        print("   ✅ simulator.py")
    except Exception as e:
        print(f"   ❌ simulator.py: {e}")
        return False

    return True


async def test_load_balancer_logic():
    """Test the load balancer algorithm"""
    print("\n🧪 Testing load balancer logic...")

    try:
        from crowd_balancer import calculate_distance

        # Test distance calculation (NYC to Brooklyn)
        distance = calculate_distance(40.7128, -74.0060, 40.6782, -73.9442)
        expected = 8.5  # Approximately 8.5 km

        if abs(distance - expected) < 1:
            print(f"   ✅ Distance calculation: {distance:.2f}km")
            return True
        else:
            print(f"   ❌ Distance calculation incorrect: {distance:.2f}km (expected ~{expected}km)")
            return False

    except Exception as e:
        print(f"   ❌ Load balancer test failed: {e}")
        return False


async def run_all_tests():
    """Run all tests"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║       SAN VICEROY SURVIVAL PASS - BACKEND TESTS           ║")
    print("╚════════════════════════════════════════════════════════════╝\n")

    results = []

    # Test 1: Imports
    results.append(test_imports())

    # Test 2: Module imports
    results.append(test_module_imports())

    # Test 3: Load balancer logic
    results.append(await test_load_balancer_logic())

    # Test 4: Redis (optional)
    redis_ok = await test_redis_connection()
    # Don't fail on Redis for now

    # Test 5: Claude API (optional)
    claude_ok = await test_claude_api()
    # Don't fail on Claude for now

    print("\n" + "=" * 60)

    if all(results):
        print("✅ CORE TESTS PASSED")
    else:
        print("❌ SOME CORE TESTS FAILED")
        sys.exit(1)

    if not redis_ok:
        print("⚠️  Redis not running (required for full functionality)")

    if not claude_ok:
        print("⚠️  Claude API not configured (will use fallback templates)")

    print("\n🚀 Backend is ready to run!")
    print("   Start server: python main.py")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
