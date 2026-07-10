"""
MCP (Model Context Protocol) Server for AI Hotel Receptionist.

Initializes the MCP server and registers all 6 tools with their schemas.

MCP provides a standard way for Claude to call tools:
- Type-safe tool definitions
- Structured request/response contracts
- Tool execution with validation
- Error handling and logging

Tools Registered:
1. check_availability - Check room availability for dates
2. manage_booking - Create/modify/cancel bookings
3. search_faq - Semantic search over hotel FAQs
4. recommend_room - Recommend rooms based on preferences
5. send_email - Send confirmation emails
6. get_weather - Get weather information

Architecture:
- MCP Server receives tool call requests
- Validates inputs against tool schemas
- Routes to appropriate tool handler
- Returns structured responses
- Logs all tool calls for auditing
"""

import logging
import json
from typing import Any, Dict
from mcp.server import Server
from mcp.types import Tool, TextContent
import asyncio

# Import tool handlers
from tools.availability import check_availability
from tools.booking import manage_booking
from tools.faq import search_faq
from tools.preferences import recommend_room
from tools.email import send_email
from tools.weather import get_weather

logger = logging.getLogger(__name__)

# Initialize MCP Server
server = Server("hotel-receptionist")


# ============================================================================
# TOOL SCHEMAS & DEFINITIONS
# ============================================================================

TOOLS_REGISTRY: Dict[str, Tool] = {
    "check_availability": Tool(
        name="check_availability",
        description="Check room availability for specific dates and criteria",
        inputSchema={
            "type": "object",
            "properties": {
                "check_in_date": {
                    "type": "string",
                    "description": "Check-in date (YYYY-MM-DD format)"
                },
                "check_out_date": {
                    "type": "string",
                    "description": "Check-out date (YYYY-MM-DD format)"
                },
                "room_type": {
                    "type": "string",
                    "description": "Room type: Standard, Deluxe, Suite, Presidential (optional)",
                    "enum": ["Standard", "Deluxe", "Suite", "Presidential"]
                },
                "capacity": {
                    "type": "integer",
                    "description": "Minimum guest capacity (optional)"
                },
                "max_price": {
                    "type": "number",
                    "description": "Maximum price per night (optional)"
                }
            },
            "required": ["check_in_date", "check_out_date"]
        }
    ),

    "manage_booking": Tool(
        name="manage_booking",
        description="Create, modify, or cancel hotel bookings",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Booking action",
                    "enum": ["create", "modify", "cancel", "get"]
                },
                "guest_name": {
                    "type": "string",
                    "description": "Guest name (required for create)"
                },
                "guest_email": {
                    "type": "string",
                    "description": "Guest email (required for create)"
                },
                "guest_phone": {
                    "type": "string",
                    "description": "Guest phone (optional)"
                },
                "room_id": {
                    "type": "integer",
                    "description": "Room ID (required for create)"
                },
                "check_in_date": {
                    "type": "string",
                    "description": "Check-in date YYYY-MM-DD (required for create)"
                },
                "check_out_date": {
                    "type": "string",
                    "description": "Check-out date YYYY-MM-DD (required for create)"
                },
                "number_of_guests": {
                    "type": "integer",
                    "description": "Number of guests (required for create)"
                },
                "booking_id": {
                    "type": "integer",
                    "description": "Booking ID (required for modify/cancel)"
                },
                "confirmation_code": {
                    "type": "string",
                    "description": "Confirmation code (for get/cancel)"
                },
                "notes": {
                    "type": "string",
                    "description": "Special requests or notes"
                }
            },
            "required": ["action"]
        }
    ),

    "search_faq": Tool(
        name="search_faq",
        description="Semantically search hotel FAQs for guest questions",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Guest question to search for"
                },
                "category": {
                    "type": "string",
                    "description": "Filter by FAQ category (optional)",
                    "enum": ["checkin", "checkout", "dining", "amenities", "policies", "accessibility", "services", "support", "technical", "booking"]
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return (default: 3)",
                    "default": 3
                }
            },
            "required": ["query"]
        }
    ),

    "recommend_room": Tool(
        name="recommend_room",
        description="Recommend rooms based on guest preferences and budget",
        inputSchema={
            "type": "object",
            "properties": {
                "budget_min": {
                    "type": "number",
                    "description": "Minimum budget per night (optional)"
                },
                "budget_max": {
                    "type": "number",
                    "description": "Maximum budget per night (optional)"
                },
                "party_size": {
                    "type": "integer",
                    "description": "Number of guests (optional)"
                },
                "preferred_view": {
                    "type": "string",
                    "description": "Preferred view type (optional)",
                    "enum": ["Ocean", "City", "Garden", "Courtyard", "Ocean & City"]
                },
                "prefer_quiet": {
                    "type": "boolean",
                    "description": "Prefer quiet room (optional)"
                },
                "require_accessible": {
                    "type": "boolean",
                    "description": "Require accessible room (optional)"
                },
                "smoking_preference": {
                    "type": "boolean",
                    "description": "Allow smoking (optional)"
                },
                "check_in_date": {
                    "type": "string",
                    "description": "Check-in date for availability check (YYYY-MM-DD, optional)"
                },
                "check_out_date": {
                    "type": "string",
                    "description": "Check-out date for availability check (YYYY-MM-DD, optional)"
                }
            },
            "required": []
        }
    ),

    "send_email": Tool(
        name="send_email",
        description="Send email notifications to guests (booking confirmations, etc.)",
        inputSchema={
            "type": "object",
            "properties": {
                "recipient_email": {
                    "type": "string",
                    "description": "Recipient email address"
                },
                "recipient_name": {
                    "type": "string",
                    "description": "Recipient name for greeting"
                },
                "email_type": {
                    "type": "string",
                    "description": "Type of email",
                    "enum": ["booking_confirmation", "booking_cancellation", "booking_modification", "general_inquiry"]
                },
                "booking_details": {
                    "type": "object",
                    "description": "Booking details (for booking confirmation/cancellation)"
                }
            },
            "required": ["recipient_email", "recipient_name", "email_type"]
        }
    ),

    "get_weather": Tool(
        name="get_weather",
        description="Get weather information for guest's destination",
        inputSchema={
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "Location for weather info (city, country)"
                },
                "date": {
                    "type": "string",
                    "description": "Date for weather forecast (YYYY-MM-DD, optional)"
                }
            },
            "required": ["location"]
        }
    )
}


# ============================================================================
# TOOL HANDLERS (Route tool calls to implementations)
# ============================================================================

async def handle_tool_call(tool_name: str, tool_input: Dict[str, Any]) -> str:
    """
    Route tool calls to appropriate handler.

    Args:
        tool_name: Name of the tool to call
        tool_input: Input parameters for the tool

    Returns:
        JSON string with tool execution result
    """
    logger.info(f" Executing tool: {tool_name} with input: {tool_input}")

    try:
        # Route to appropriate tool handler
        if tool_name == "check_availability":
            result = await check_availability(**tool_input)

        elif tool_name == "manage_booking":
            result = await manage_booking(**tool_input)

        elif tool_name == "search_faq":
            result = await search_faq(**tool_input)

        elif tool_name == "recommend_room":
            result = await recommend_room(**tool_input)

        elif tool_name == "send_email":
            result = await send_email(**tool_input)

        elif tool_name == "get_weather":
            result = await get_weather(**tool_input)

        else:
            return json.dumps({
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            })

        logger.info(f" Tool {tool_name} executed successfully: {result}")
        return json.dumps(result)

    except TypeError as e:
        error_msg = f"Invalid parameters for {tool_name}: {str(e)}"
        logger.error(f" {error_msg}")
        return json.dumps({"success": False, "error": error_msg})

    except ValueError as e:
        error_msg = f"Validation error in {tool_name}: {str(e)}"
        logger.error(f" {error_msg}")
        return json.dumps({"success": False, "error": error_msg})

    except Exception as e:
        error_msg = f"Unexpected error in {tool_name}: {str(e)}"
        logger.error(f" {error_msg}")
        return json.dumps({"success": False, "error": error_msg})


# ============================================================================
# MCP SERVER ENDPOINTS
# ============================================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    MCP endpoint: List all available tools.

    Called by Claude/LangGraph to discover available tools.
    """
    logger.info("📋 Listing available tools")
    return list(TOOLS_REGISTRY.values())


@server.call_tool()
async def call_tool(name: str, arguments: Dict) -> list[TextContent]:
    """
    MCP endpoint: Execute a tool.

    Called when Claude/LangGraph wants to use a tool.

    Args:
        name: Tool name
        arguments: Tool input parameters

    Returns:
        Tool execution result as TextContent
    """
    logger.info(f"📞 Tool call received: {name}")
    result = await handle_tool_call(name, arguments)
    return [TextContent(type="text", text=result)]


# ============================================================================
# SERVER INITIALIZATION
# ============================================================================

async def initialize_mcp_server():
    """Initialize and start the MCP server."""
    logger.info(" Initializing MCP Server")
    logger.info(f"📦 Registered {len(TOOLS_REGISTRY)} tools:")
    for tool_name in TOOLS_REGISTRY.keys():
        logger.info(f"    {tool_name}")
    return server


def get_mcp_server():
    """Get the MCP server instance."""
    return server
