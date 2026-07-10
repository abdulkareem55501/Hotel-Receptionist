"""
LangGraph Graph Construction

Defines the agent's execution graph using LangGraph StateGraph.

Architecture:
- Graph has nodes (computation steps)
- Graph has edges (transitions between nodes)
- Each node can call tools, update memory, or make decisions
- Graph maintains state across turns

Graph Flow:
1. input → Receive user message
2. process_message → Call agent
3. tool_routing → Decide which tools to call (optional)
4. execute_tools → Run MCP tools (optional)
5. generate_response → Create response with LLM
6. output → Return response to user

This is a simplified agentic loop - in production, could be more complex.
"""

import logging
from typing import Dict, Any
import json

from langgraph.graph import StateGraph, START, END
from memory import ConversationMemory, AgentInput, AgentOutput
from agent import get_agent

logger = logging.getLogger(__name__)


def create_hotel_receptionist_graph():
    """
    Create the LangGraph for the hotel receptionist agent.

    Returns:
        Compiled StateGraph
    """
    logger.info("🏗️  Building LangGraph...")

    # Initialize graph with ConversationMemory as state
    graph = StateGraph(ConversationMemory)

    # ========================================================================
    # NODE 1: Initialize/Load Memory
    # ========================================================================
    def node_initialize(state: ConversationMemory) -> ConversationMemory:
        """
        Initialize or load conversation memory.

        This node ensures the state is ready for processing.
        """
        logger.info(f" Initializing conversation state for session {state.session_id}")

        if state.is_new_session():
            state.agent_state = "greeting"
            logger.info("   → New session detected")
        else:
            logger.info(f"   → Continuing session (message #{len(state.conversation_history)})")

        return state

    # ========================================================================
    # NODE 2: Process Message with Agent
    # ========================================================================
    def node_process_message(state: ConversationMemory) -> ConversationMemory:
        """
        Process the user message through the agent.

        The agent handles:
        - Tool selection
        - Tool execution
        - Response generation
        - Memory updates
        """
        logger.info(f" Processing message in agent...")

        # Get the last user message
        if not state.conversation_history or state.conversation_history[-1].role != "guest":
            logger.error("No user message to process")
            return state

        user_message = state.conversation_history[-1].content

        # Get agent and process
        agent = get_agent()

        # Create input
        agent_input = AgentInput(
            session_id=state.session_id,
            user_message=user_message
        )

        # Process (note: in production, this would be async/await)
        # For now, we'll handle it synchronously
        try:
            # Process message and get output
            # Note: The agent.process_message is async, but we're in sync context
            # In FastAPI, this will be properly awaited
            import asyncio

            # Get or create event loop
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            output = loop.run_until_complete(
                agent.process_message(state.session_id, user_message)
            )

            # Update state from agent output
            state = output.memory_state
            state.agent_state = "awaiting_user_input"

            logger.info(f" Message processed by agent")

        except Exception as e:
            logger.error(f" Error processing message: {e}")
            # Keep state as-is and continue
            state.add_message("agent", f"I encountered an error: {str(e)}. Please try again.")

        return state

    # ========================================================================
    # NODE 3: Decide Next Step
    # ========================================================================
    def node_decide_next(state: ConversationMemory) -> str:
        """
        Decide what to do next based on conversation state.

        Returns: "complete" or "continue"
        """
        logger.info(f"🔀 Deciding next step (state: {state.agent_state})...")

        # Check if booking is complete
        if (state.agent_state == "booking_complete" and
            state.booking_state.confirmation_code):
            logger.info("   → Booking complete, ready to finish")
            return "complete"

        # Check if guest seems satisfied
        if len(state.conversation_history) > 0:
            last_message = state.conversation_history[-1].content.lower()
            satisfaction_keywords = ["thank you", "great", "perfect", "bye", "goodbye", "that's all"]

            if any(keyword in last_message for keyword in satisfaction_keywords):
                logger.info("   → Guest seems satisfied")
                return "complete"

        # Continue conversation
        logger.info("   → Continuing conversation")
        return "continue"

    # ========================================================================
    # NODE 4: Complete (Optional)
    # ========================================================================
    def node_complete(state: ConversationMemory) -> ConversationMemory:
        """
        Final node - prepare for session completion.

        In production, this could:
        - Save session to database
        - Send confirmation email
        - Log analytics
        """
        logger.info(f"🏁 Completing conversation for session {state.session_id}")

        if state.booking_state.confirmation_code:
            state.agent_state = "booking_complete"
            logger.info(f"    Booking confirmed: {state.booking_state.confirmation_code}")

        return state

    # ========================================================================
    # Build Graph
    # ========================================================================

    # Add nodes
    graph.add_node("initialize", node_initialize)
    graph.add_node("process_message", node_process_message)
    graph.add_node("decide_next", node_decide_next)
    graph.add_node("complete", node_complete)

    # Add edges
    # START → initialize → process_message → decide_next
    graph.add_edge(START, "initialize")
    graph.add_edge("initialize", "process_message")
    graph.add_edge("process_message", "decide_next")

    # Conditional edges from decide_next
    graph.add_conditional_edges(
        "decide_next",
        lambda x: x,  # The node returns "complete" or "continue"
        {
            "complete": "complete",
            "continue": END,
        }
    )

    # complete → END
    graph.add_edge("complete", END)

    # Compile graph
    compiled_graph = graph.compile()
    logger.info(" LangGraph compiled successfully")

    return compiled_graph


# Singleton graph instance
_graph_instance = None


def get_graph():
    """Get or create the compiled LangGraph."""
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = create_hotel_receptionist_graph()
    return _graph_instance


async def run_conversation_turn(
    session_id: str,
    user_message: str,
    initial_state: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Run one turn of conversation through the graph.

    Args:
        session_id: Conversation session ID
        user_message: Message from guest
        initial_state: Optional initial state

    Returns:
        Final state after graph execution
    """
    logger.info(f"🔄 Running conversation turn for session {session_id}")

    graph = get_graph()

    # Create or load initial state
    if initial_state:
        state = ConversationMemory(**initial_state)
    else:
        state = ConversationMemory(session_id=session_id)

    # Add user message
    state.add_message("guest", user_message)

    # Run graph
    try:
        final_state = graph.invoke(state)
        logger.info(f" Conversation turn complete")
        return final_state.dict()
    except Exception as e:
        logger.error(f" Error running graph: {e}")
        raise
