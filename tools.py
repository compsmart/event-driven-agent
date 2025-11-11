"""
Tool definitions for the Event-Driven Cognitive Agent
Provides external capabilities like weather, time, calculations, etc.
"""
import json
from datetime import datetime
from typing import Dict, Any


def get_current_time() -> str:
    """
    Gets the current date and time.
    
    Returns:
        JSON string with current datetime information
    """
    now = datetime.now()
    return json.dumps({
        "datetime": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "day_of_week": now.strftime("%A"),
        "timezone": "Local"
    })


def calculate(expression: str) -> str:
    """
    Performs mathematical calculations safely.
    
    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2", "10 * 5 + 3")
        
    Returns:
        JSON string with the result or error message
    """
    try:
        # Safe evaluation - only allow basic math operations
        allowed_chars = set('0123456789+-*/.()')
        if not all(c in allowed_chars or c.isspace() for c in expression):
            return json.dumps({
                "error": "Invalid characters in expression. Only numbers and +-*/() allowed."
            })
        
        result = eval(expression)
        return json.dumps({
            "expression": expression,
            "result": result
        })
    except Exception as e:
        return json.dumps({
            "error": f"Calculation error: {str(e)}"
        })


def get_weather(location: str) -> str:
    """
    Gets the current weather for a location.
    Note: This is a mock implementation. In production, would call a real weather API.
    
    Args:
        location: City or location name
        
    Returns:
        JSON string with weather information
    """
    # Mock weather data
    # In production, this would call a real API like OpenWeatherMap
    mock_weather = {
        "Boston": {"temp": "42F", "condition": "Cloudy", "humidity": "65%"},
        "New York": {"temp": "45F", "condition": "Rainy", "humidity": "80%"},
        "San Francisco": {"temp": "62F", "condition": "Sunny", "humidity": "55%"},
        "London": {"temp": "50F", "condition": "Foggy", "humidity": "75%"},
    }
    
    weather = mock_weather.get(location.title(), {
        "temp": "Unknown",
        "condition": "Data not available",
        "humidity": "Unknown"
    })
    
    return json.dumps({
        "location": location,
        "temperature": weather["temp"],
        "condition": weather["condition"],
        "humidity": weather["humidity"],
        "note": "Mock data - real API integration needed"
    })


def search_memory(query: str, agent_memory_service) -> str:
    """
    Searches the agent's memory for relevant information.
    
    Args:
        query: Search query
        agent_memory_service: Reference to the agent's memory service
        
    Returns:
        JSON string with search results
    """
    try:
        memories = agent_memory_service.search_memories(query, max_results=3)
        
        if not memories:
            return json.dumps({
                "found": False,
                "message": "No relevant memories found"
            })
        
        return json.dumps({
            "found": True,
            "count": len(memories),
            "memories": [
                {
                    "summary": mem.get('summary', ''),
                    "importance": mem.get('importance', 0),
                    "topics": mem.get('topics', [])
                }
                for mem in memories
            ]
        })
    except Exception as e:
        return json.dumps({
            "error": f"Memory search error: {str(e)}"
        })


# Tool registry for easy access
AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "calculate": calculate,
    "get_weather": get_weather,
    "search_memory": search_memory
}


def get_tool_descriptions() -> list:
    """
    Get tool descriptions for Gemini function calling
    
    Returns:
        List of tool description dictionaries
    """
    return [
        {
            "name": "get_current_time",
            "description": "Gets the current date and time. Use this when the user asks about the current time, date, or day of the week."
        },
        {
            "name": "calculate",
            "description": "Performs mathematical calculations. Use this when the user asks for arithmetic or math operations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to evaluate (e.g., '2 + 2', '10 * 5 + 3')"
                    }
                },
                "required": ["expression"]
            }
        },
        {
            "name": "get_weather",
            "description": "Gets the current weather for a specified location. Use this when the user asks about weather conditions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City or location name (e.g., 'Boston', 'New York')"
                    }
                },
                "required": ["location"]
            }
        }
    ]

