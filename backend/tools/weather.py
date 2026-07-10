"""
Weather Information Tool

Retrieves weather information for guest's destination.

Key Features:
- Gets current weather and forecast
- Helpful for guest trip planning
- Mocked for this assessment (no external API dependency)
- Returns temperature, conditions, recommendations

Production Note:
In production, integrate with:
- OpenWeatherMap API
- Weather.com API
- National Weather Service (US)
- Local weather APIs

For assessment: Mock realistic data based on location
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import random

logger = logging.getLogger(__name__)

# Mock weather data by location
MOCK_WEATHER_DATA = {
    "san francisco": {
        "temp_f": 62,
        "condition": "Partly Cloudy",
        "humidity": 70,
        "wind_mph": 12,
        "uv_index": 4,
        "rain_chance": 20,
        "recommendations": [
            "🧥 Light jacket recommended",
            "☀️ Sun protection advised (UV index 4)",
            "🌊 Perfect weather for sightseeing"
        ]
    },
    "los angeles": {
        "temp_f": 75,
        "condition": "Sunny",
        "humidity": 50,
        "wind_mph": 8,
        "uv_index": 8,
        "rain_chance": 5,
        "recommendations": [
            "☀️ High UV index - bring sunscreen (SPF 30+)",
            "🕶️ Sunglasses and hat recommended",
            "💧 Stay hydrated in the heat"
        ]
    },
    "new york": {
        "temp_f": 55,
        "condition": "Rainy",
        "humidity": 85,
        "wind_mph": 18,
        "uv_index": 2,
        "rain_chance": 80,
        "recommendations": [
            "☔ Umbrella essential",
            "🧥 Warm layers recommended",
            "👟 Waterproof shoes suggested"
        ]
    },
    "miami": {
        "temp_f": 82,
        "condition": "Tropical",
        "humidity": 80,
        "wind_mph": 15,
        "uv_index": 9,
        "rain_chance": 40,
        "recommendations": [
            "☀️ Extreme UV index - sunscreen critical",
            "🏖️ Perfect beach weather (if not raining)",
            "💧 Drink lots of water",
            "⛈️ Afternoon thunderstorms possible"
        ]
    },
    "denver": {
        "temp_f": 50,
        "condition": "Clear",
        "humidity": 35,
        "wind_mph": 10,
        "uv_index": 6,
        "rain_chance": 10,
        "recommendations": [
            "🏔️ Thin air - drink extra water",
            "☀️ High altitude UV - use sunscreen",
            "🧥 Temperature drops significantly at night"
        ]
    }
}


def _get_location_weather(location: str) -> Dict[str, Any]:
    """Get mock weather data for a location."""
    location_lower = location.lower()

    # Try exact match
    if location_lower in MOCK_WEATHER_DATA:
        return MOCK_WEATHER_DATA[location_lower].copy()

    # Try partial match
    for city, data in MOCK_WEATHER_DATA.items():
        if city in location_lower or location_lower in city:
            return data.copy()

    # Default: random weather
    default_weather = {
        "temp_f": random.randint(50, 85),
        "condition": random.choice(["Sunny", "Cloudy", "Rainy", "Partly Cloudy"]),
        "humidity": random.randint(30, 90),
        "wind_mph": random.randint(5, 25),
        "uv_index": random.randint(1, 10),
        "rain_chance": random.randint(10, 80),
        "recommendations": [
            "☀️ Check UV index for sun protection",
            "🌤️ Weather can change - check updates",
            "💧 Stay hydrated"
        ]
    }
    return default_weather


def _get_forecast_data() -> list[Dict[str, Any]]:
    """Generate mock 5-day forecast."""
    forecast = []
    base_date = datetime.now()

    for i in range(5):
        forecast_date = base_date + timedelta(days=i+1)
        forecast.append({
            "date": forecast_date.strftime("%Y-%m-%d"),
            "high_f": random.randint(60, 85),
            "low_f": random.randint(45, 70),
            "condition": random.choice(["Sunny", "Cloudy", "Partly Cloudy", "Rainy"]),
            "rain_chance": random.randint(10, 80)
        })

    return forecast


async def get_weather(
    location: str,
    date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get weather information for a location.

    Args:
        location: City or location name
        date: Specific date for forecast (YYYY-MM-DD, optional)

    Returns:
        Dictionary with:
        - success: True if weather retrieved
        - current_weather: Current conditions
        - forecast: 5-day forecast
        - recommendations: Guest recommendations
        - error: Error message if failed
    """
    logger.info(f"🌤️  Getting weather for {location}")

    try:
        # Validate location
        if not location or len(location.strip()) == 0:
            return {
                "success": False,
                "error": "Location is required"
            }

        # Get weather data
        weather = _get_location_weather(location)

        # Get forecast
        forecast = _get_forecast_data()

        # Calculate comfort index (1-10)
        comfort = 0
        if 65 <= weather["temp_f"] <= 75:
            comfort += 3
        if weather["humidity"] < 70:
            comfort += 2
        if weather["wind_mph"] < 15:
            comfort += 2
        if weather["rain_chance"] < 40:
            comfort += 2
        if weather["uv_index"] < 6:
            comfort += 1

        logger.info(f"✅ Weather retrieved for {location}")

        return {
            "success": True,
            "location": location,
            "current_weather": {
                "temperature_f": weather["temp_f"],
                "condition": weather["condition"],
                "humidity_percent": weather["humidity"],
                "wind_mph": weather["wind_mph"],
                "uv_index": weather["uv_index"],
                "rain_chance_percent": weather["rain_chance"],
                "comfort_index": comfort
            },
            "forecast_5day": forecast,
            "packing_recommendations": weather["recommendations"],
            "last_updated": datetime.now().isoformat(),
            "note": "Forecast based on historical patterns (mocked data)"
        }

    except Exception as e:
        logger.error(f"❌ Weather retrieval failed: {str(e)}")
        return {
            "success": False,
            "error": f"Weather service error: {str(e)}"
        }
