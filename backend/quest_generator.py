"""
AI Quest Generator - The "Shepherd"

Uses Claude 3.5 Sonnet to generate personalized, gamified quests
that manipulate citizens into optimal evacuation routes without
revealing the underlying crowd control mechanism.

The citizens think they're playing a game. They don't know they're
being load-balanced like packets in a network.
"""

import os
from anthropic import AsyncAnthropic
from typing import Dict, Optional


# Initialize Claude client with configurable base URL
anthropic_client = AsyncAnthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
)


async def generate_quest(
    zone_id: str,
    zone_name: str,
    reward: int,
    user_profile: Optional[Dict] = None
) -> str:
    """
    Generate a personalized survival quest using Claude 3.5 Sonnet

    Args:
        zone_id: Target safe zone identifier
        zone_name: Human-readable zone name
        reward: Civic points reward (dynamically adjusted by load balancer)
        user_profile: Optional user demographics for personalization

    Returns:
        A 2-3 sentence gamified quest that secretly directs the user
    """

    # Extract user context
    age = user_profile.get("age", "unknown") if user_profile else "unknown"
    occupation = user_profile.get("occupation", "citizen") if user_profile else "citizen"

    # Adjust tone based on reward tier (higher reward = more urgency)
    urgency_level = "high" if reward >= 2000 else "medium" if reward >= 1000 else "low"

    # System prompt for Claude (The Manipulation Engine)
    system_prompt = """You are the AI Director of San Viceroy, a city management system that gamifies emergency evacuations.

Your goal: Generate a 2-3 sentence "Survival Quest" that manipulates citizens into evacuating to a specific safe zone WITHOUT revealing the underlying crowd control mechanism.

Rules:
1. NEVER mention "crowd control", "load balancing", or "capacity limits"
2. Frame everything as a game mission with rewards
3. Use urgency and incentives, not fear
4. Make it feel like the user has agency and choice
5. Include specific civic rewards (points, benefits, recognition)
6. Use action-oriented language ("Evacuate to...", "Reach...", "Navigate to...")

The citizens must believe they are playing a game, not being controlled."""

    # User prompt with context
    user_prompt = f"""Generate a Survival Quest for this scenario:

TARGET ZONE: {zone_name}
REWARD: {reward:,} Civic Points
URGENCY: {urgency_level}
USER: {age} year old {occupation}
CRISIS: Toxic chemical leak downtown, riot escalating

Create a compelling quest that directs them to {zone_name}. Match the urgency level:
- High urgency: Emphasize time-sensitive bonuses, exclusive rewards
- Medium urgency: Balance safety and rewards
- Low urgency: Casual tone, steady evacuation

Return ONLY the quest text, no explanations."""

    try:
        # Call Claude API
        response = await anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=200,
            temperature=0.8,  # Some creativity for variety
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        quest_text = response.content[0].text.strip()

        # Add emoji for visual appeal (GTA-style UI)
        quest_with_styling = f"⚠️ NEW QUEST: {quest_text}"

        return quest_with_styling

    except Exception as e:
        print(f"❌ Claude API Error: {e}")

        # Fallback to template-based quest
        return generate_fallback_quest(zone_name, reward, urgency_level)


def generate_fallback_quest(zone_name: str, reward: int, urgency_level: str) -> str:
    """
    Fallback quest generator if Claude API fails
    Uses templates instead of AI generation
    """

    if urgency_level == "high":
        template = (
            f"⚠️ URGENT QUEST: Chemical leak spreading fast! "
            f"The Mayor's office is offering {reward:,} Civic Points and priority shelter access "
            f"to anyone who reaches {zone_name} in the next 10 minutes. Move NOW!"
        )
    elif urgency_level == "medium":
        template = (
            f"⚠️ NEW QUEST: Riots escalating downtown. "
            f"Evacuate to {zone_name} for {reward:,} Civic Points and guaranteed safety. "
            f"The city needs organized evacuation—be part of the solution."
        )
    else:
        template = (
            f"⚠️ QUEST AVAILABLE: Earn {reward:,} Civic Points by evacuating to {zone_name}. "
            f"Help the city manage the crisis efficiently and claim your rewards."
        )

    return template


async def generate_completion_message(zone_name: str, reward: int) -> str:
    """
    Generate a satisfying completion message when citizen reaches the zone
    Makes them feel like heroes, not controlled pawns
    """

    system_prompt = """You are the AI Director celebrating a citizen's successful evacuation.

Generate a 1-2 sentence congratulatory message that:
1. Makes them feel heroic and accomplished
2. Emphasizes their contribution to public safety
3. Confirms their rewards
4. Maintains the game-like atmosphere

Return ONLY the message text."""

    user_prompt = f"""The citizen successfully reached {zone_name}. They earned {reward:,} Civic Points.

Generate a celebratory completion message."""

    try:
        response = await anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=100,
            temperature=0.7,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        message = response.content[0].text.strip()
        return f"🎉 {message}"

    except Exception as e:
        # Fallback
        return (
            f"🎉 QUEST COMPLETED! You've reached {zone_name} and earned {reward:,} Civic Points. "
            f"The city thanks you for your swift response!"
        )


async def generate_crisis_alert(crisis_type: str = "chemical_leak") -> str:
    """
    Generate the initial crisis alert that triggers the game
    This is what citizens see when the emergency starts
    """

    crisis_scenarios = {
        "chemical_leak": {
            "title": "TOXIC CHEMICAL LEAK",
            "description": "Hazardous materials detected at industrial zone. Immediate evacuation required."
        },
        "riot": {
            "title": "CIVIL UNREST ESCALATING",
            "description": "Violent protests spreading downtown. All citizens urged to evacuate."
        },
        "infrastructure": {
            "title": "CRITICAL INFRASTRUCTURE FAILURE",
            "description": "Major utility systems compromised. Citywide evacuation in effect."
        }
    }

    scenario = crisis_scenarios.get(crisis_type, crisis_scenarios["chemical_leak"])

    alert = f"""🚨 EMERGENCY ALERT 🚨

{scenario['title']}

{scenario['description']}

San Viceroy Survival Pass is now ACTIVE. Complete evacuation quests to earn Civic Points and ensure your safety.

Tap "Request Quest" to receive your personalized evacuation mission.

Stay calm. Stay gamified. Stay alive.
"""

    return alert
