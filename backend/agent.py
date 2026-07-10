"""
LangGraph Agent Definition

Main agent logic for the hotel receptionist.

Architecture:
- Agent uses Claude (via google.generativeai)
- Makes decisions about which tools to call
- Maintains conversation memory
- Routes based on user intent

Flow:
User Message → Agent (with memory context) → LLM → Tool decisions → Tool execution → Response
"""

import logging
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

import google.generativeai as genai

from memory import ConversationMemory, AgentInput, AgentOutput
from prompts import (
    SYSTEM_PROMPT,
    TOOL_ROUTING_PROMPT,
    ERROR_MESSAGES,
    SUCCESS_MESSAGES,
    format_recommendations_list,
    format_rooms_list,
    format_booking_summary
)
from mcp_server import handle_tool_call
from config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")


class HotelReceptionistAgent:
    """Main agent for hotel receptionist conversations."""

    def __init__(self):
        """Initialize the agent."""
        self.model = model
        self.memory_store: Dict[str, ConversationMemory] = {}
        logger.info("Hotel Receptionist Agent initialized")

    def _get_or_create_memory(self, session_id: str) -> ConversationMemory:
        """Get or create memory for a session."""
        if session_id not in self.memory_store:
            self.memory_store[session_id] = ConversationMemory(session_id=session_id)
            logger.info(f"Created new memory for session: {session_id}")
        return self.memory_store[session_id]

    def _build_context_prompt(self, memory: ConversationMemory) -> str:
        """Build context prompt from memory for LLM."""
        context = f"""
CURRENT CONVERSATION STATE:
{memory.get_booking_info_summary()}

RECENT CONVERSATION:
{memory.get_conversation_summary(last_n=5)}

AGENT STATE: {memory.agent_state}
"""
        return context

    def _should_call_tools(self, user_message: str, memory: ConversationMemory) -> bool:
        """Determine if tools should be called for this message."""
        # Keywords that indicate tool usage
        tool_keywords = [
            "book", "booking", "available", "room", "check in", "check out",
            "dates", "price", "cost", "policy", "faq", "weather",
            "cancel", "modify", "change", "update", "confirm",
            "when", "what time", "how much", "do you have"
        ]

        message_lower = user_message.lower()
        return any(keyword in message_lower for keyword in tool_keywords)

    async def _call_tools_for_message(
        self,
        user_message: str,
        memory: ConversationMemory
    ) -> Dict[str, Any]:
        """
        Determine which tools to call based on user message.

        Returns: Dict with tool calls and results
        """
        logger.info(f"Analyzing message for tool calls: {user_message[:50]}...")

        tool_calls = []
        tool_results = []

        # Intent classification using LLM
        intent_prompt = f"""
Analyze this guest message and decide which MCP tools to call.
Return a JSON object with "tools" array.

Guest message: "{user_message}"

Conversation context:
- Guest name: {memory.guest_name or 'Unknown'}
- Check-in: {memory.check_in_date or 'Not provided'}
- Party size: {memory.party_size or 'Not provided'}

Available tools:
1. check_availability - if asking about available rooms, availability
2. manage_booking - if asking to create/modify/cancel booking
3. search_faq - if asking about policies, amenities, procedures
4. recommend_room - if asking for suggestions/recommendations
5. get_weather - if asking about weather/packing
6. send_email - if confirming booking to send email

Return ONLY valid JSON like this:
{{
  "tools": [
    {{"name": "search_faq", "params": {{"query": "check-in time"}}}},
    {{"name": "check_availability", "params": {{"check_in_date": "2026-07-15", "check_out_date": "2026-07-20"}}}}
  ]
}}

If no tools needed, return {{"tools": []}}
"""

        try:
            response = await self._call_gemini_api(intent_prompt)
            logger.info(f"Intent analysis response: {response[:100]}...")

            # Parse tool calls
            try:
                # Extract JSON from response
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    tool_decision = json.loads(json_str)
                    tool_calls = tool_decision.get("tools", [])
            except json.JSONDecodeError:
                logger.warning("Failed to parse tool decision JSON")
                tool_calls = []

        except Exception as e:
            logger.error(f"Error in intent analysis: {e}")

        # Execute tool calls
        for tool_call in tool_calls:
            tool_name = tool_call.get("name")
            params = tool_call.get("params", {})

            logger.info(f"  → Calling tool: {tool_name} with params: {params}")

            try:
                result = await handle_tool_call(tool_name, params)
                result_dict = json.loads(result) if isinstance(result, str) else result

                tool_results.append({
                    "tool": tool_name,
                    "params": params,
                    "result": result_dict
                })

                logger.info(f"   Tool result: {str(result_dict)[:100]}...")

            except Exception as e:
                logger.error(f"   Tool error: {e}")
                tool_results.append({
                    "tool": tool_name,
                    "error": str(e)
                })

        return {
            "tool_calls": tool_calls,
            "tool_results": tool_results
        }

    async def _call_gemini_api(self, prompt: str) -> str:
        """Call Gemini API with prompt."""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise

    async def _generate_response(
        self,
        user_message: str,
        memory: ConversationMemory,
        tool_results: List[Dict[str, Any]]
    ) -> str:
        """
        Generate agent response using LLM.

        Uses memory, conversation history, and tool results.
        """
        logger.info("Generating response with LLM...")

        # Build context
        context = self._build_context_prompt(memory)

        # Format tool results for prompt
        tool_results_text = ""
        if tool_results:
            tool_results_text = "\n\nTOOL RESULTS FROM THIS TURN:\n"
            for result in tool_results:
                tool_results_text += f"Tool: {result.get('tool', 'unknown')}\n"
                if result.get('error'):
                    tool_results_text += f"Error: {result.get('error')}\n"
                else:
                    tool_results_text += f"Result: {json.dumps(result.get('result', {}), indent=2)}\n\n"

        # Build response prompt
        response_prompt = f"""
{SYSTEM_PROMPT}

{context}

TOOL RESULTS:
{tool_results_text if tool_results_text else "No tools were called for this message."}

Guest just said: "{user_message}"

Generate a natural, helpful response to the guest. Follow these rules:
1. Keep response to 2-4 sentences unless providing detailed info
2. Use tool results to inform your response
3. Ask clarifying questions if needed
4. Never make up booking info - use only what tools returned
5. Always be warm and professional
6. If a tool failed, acknowledge and offer alternative help
7. Offer next steps naturally
"""

        try:
            response = await self._call_gemini_api(response_prompt)
            logger.info(f"Response generated: {response[:100]}...")
            return response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I'm having trouble processing your request right now. Could you please try again or let me know how I can help?"

    async def process_message(
        self,
        session_id: str,
        user_message: str
    ) -> AgentOutput:
        """
        Process a user message and generate response.

        Args:
            session_id: Conversation session ID
            user_message: Message from guest

        Returns:
            AgentOutput with response, tool calls, and updated memory
        """
        logger.info(f"Processing message for session {session_id}: {user_message[:50]}...")

        # Get or create memory
        memory = self._get_or_create_memory(session_id)

        # Add user message to history
        memory.add_message("guest", user_message)

        # Determine if tools should be called
        tool_results = []
        tool_calls = []

        if self._should_call_tools(user_message, memory):
            logger.info("  → Tools likely needed, analyzing intent...")
            tool_analysis = await self._call_tools_for_message(user_message, memory)
            tool_calls = tool_analysis.get("tool_calls", [])
            tool_results = tool_analysis.get("tool_results", [])
        else:
            logger.info("  → General conversation, no tools needed")

        # Generate response
        response = await self._generate_response(user_message, memory, tool_results)

        # Add agent response to history
        memory.add_message("agent", response)

        # Create output
        output = AgentOutput(
            response=response,
            tool_calls=tool_calls,
            memory_state=memory,
            session_id=session_id
        )

        logger.info(f"Message processed, response: {response[:50]}...")

        return output


# Singleton agent instance
_agent_instance = None


def get_agent() -> HotelReceptionistAgent:
    """Get or create the singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = HotelReceptionistAgent()
    return _agent_instance
