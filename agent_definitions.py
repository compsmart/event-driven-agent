"""
Event-Driven Cognitive Agent (ECA) - Agent Definitions
Phase 4: Memory consolidation and persistent storage
"""
import os
import json
import re
from typing import Optional, List, Dict
from dotenv import load_dotenv
from google import genai
from google.genai import types
from memory_service import MemoryService

# Load environment variables
load_dotenv()

# Initialize Gemini client
client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))

# --- Model Configuration ---
# Fast reflex processor: Gemini 2.0 Flash Experimental for quick thinking
FAST_MODEL = "gemini-2.0-flash-exp"

# Deep reflection processor: Gemini 2.5 Pro for deeper reasoning (for Phase 2)
# Using the state-of-the-art thinking model for complex reasoning
DEEP_MODEL = "gemini-2.5-pro"

class InternalMonologueAgent:
    """
    The 'fast thinker' - generates immediate internal thoughts
    Phase 1: Basic implementation
    """
    
    def __init__(self, model_name: str = FAST_MODEL):
        self.model_name = model_name
        self.name = "InternalMonologueAgent"
        
    async def process(self, user_input: str, session_state: dict) -> dict:
        """
        Generates an internal thought based on user input
        
        Args:
            user_input: The user's message
            session_state: Current state dictionary
            
        Returns:
            Updated session state with internal_monologue
        """
        
        # Check for relevant memories
        relevant_memories = session_state.get('relevant_memories', [])
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\nRecalled memories from past sessions:\n"
            for mem in relevant_memories:
                memory_context += f"- {mem.get('summary', '')}\n"
        
        # Build the prompt
        prompt = f"""You are the 'fast-thinking' part of a larger AI brain.
Your goal is to have an immediate, internal reaction to the user's message.
Read the user's query and output *only* your brief, internal thought.
Do not greet the user. Do not answer the user directly.

Example:
User query: "What is the ADK?"
Your Output: "User is asking for a definition of the ADK. I should propose an action to define it."

Current context:
Current goal: {session_state.get('current_goal', '')}
Emotional state: {session_state.get('emotional_state', {})}
{memory_context}

User query: "{user_input}"

Your internal thought:"""

        try:
            # Call the model
            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            internal_thought = response.text.strip()
            
            # Update session state
            session_state['internal_monologue'] = internal_thought
            
            print(f"\n[{self.name}] Internal Thought: {internal_thought}")
            
            return session_state
            
        except Exception as e:
            print(f"[{self.name}] Error: {e}")
            session_state['internal_monologue'] = f"Error processing thought: {e}"
            return session_state


class SimpleResponseAgent:
    """
    Phase 1: Simple responder that just echoes the internal thought
    This will be replaced with a more sophisticated agent in Phase 2
    """
    
    def __init__(self):
        self.name = "SimpleResponseAgent"
        
    async def process(self, session_state: dict) -> str:
        """
        Generates a simple response based on internal monologue
        
        Args:
            session_state: Current state with internal_monologue
            
        Returns:
            Simple response string
        """
        internal_thought = session_state.get('internal_monologue', 'No thought generated')
        
        # For Phase 1, just acknowledge the thought
        response = f"[Thought]: {internal_thought}\n[Status]: Phase 1 reflex loop working!"
        
        print(f"\n[{self.name}] Response: {response}")
        
        return response


class ActionPlannerAgent:
    """
    Phase 3: The 'action planner' - decides what to do based on internal thought
    Uses fast reflex model for quick decision-making
    """
    
    def __init__(self, model_name: str = FAST_MODEL):
        self.model_name = model_name
        self.name = "ActionPlannerAgent"
        
    async def process(self, user_input: str, session_state: dict) -> dict:
        """
        Decides on the appropriate action based on internal monologue
        
        Args:
            user_input: The user's message
            session_state: Current state with internal_monologue
            
        Returns:
            Updated session state with proposed_action
        """
        
        internal_thought = session_state.get('internal_monologue', '')
        current_goal = session_state.get('current_goal', '')
        emotional_state = session_state.get('emotional_state', {})
        
        # Build the prompt for action planning
        prompt = f"""You are the "action planner" module of a cognitive agent.
Your job is to read the internal thought and decide what action to take.

Context:
- Internal thought: "{internal_thought}"
- Current goal: {current_goal}
- Emotional state: {emotional_state}
- User query: "{user_input}"

Based on this, what should the agent do? Choose ONE action type:

Actions:
- RESPOND_INFORMATIVELY: User is asking a question that needs a detailed answer
- RESPOND_CONVERSATIONALLY: User is making small talk or casual conversation
- RESPOND_WITH_CLARIFICATION: The query is unclear and needs clarification
- UPDATE_GOAL: User is setting a new goal or changing behavior
- ADJUST_EMOTION: The interaction should update the emotional state
- DO_NOTHING: No response needed

CRITICAL: Output ONLY valid JSON, no other text, no markdown, no explanations.
Use this exact structure:
{{"action": "ACTION_TYPE", "reasoning": "brief explanation", "emotion_adjustment": {{"valence": 0.0, "arousal": 0.0}}}}"""

        try:
            # Call the fast model for action planning
            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            # Parse the JSON response
            import json
            import re
            
            response_text = response.text.strip()
            
            # Try multiple extraction methods
            action_plan = None
            
            # Method 1: Extract from markdown code block
            json_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_block:
                try:
                    action_plan = json.loads(json_block.group(1))
                except:
                    pass
            
            # Method 2: Find any JSON object in the response
            if not action_plan:
                json_match = re.search(r'\{[^{}]*"action"[^{}]*\}', response_text, re.DOTALL)
                if json_match:
                    try:
                        action_plan = json.loads(json_match.group())
                    except:
                        pass
            
            # Method 3: Try to parse the entire response
            if not action_plan:
                try:
                    action_plan = json.loads(response_text)
                except:
                    pass
            
            # Fallback if all parsing fails
            if not action_plan:
                print(f"[{self.name}] Warning: Could not parse JSON, using default action")
                action_plan = {
                    "action": "RESPOND_INFORMATIVELY",
                    "reasoning": "Default action due to parsing failure",
                    "emotion_adjustment": {"valence": 0.0, "arousal": 0.0}
                }
            
            # Update session state
            session_state['proposed_action'] = action_plan
            
            # Update emotional state if specified
            if 'emotion_adjustment' in action_plan:
                current_emotion = session_state.get('emotional_state', {'valence': 0.0, 'arousal': 0.0})
                adj = action_plan['emotion_adjustment']
                session_state['emotional_state'] = {
                    'valence': max(-1.0, min(1.0, current_emotion['valence'] + adj.get('valence', 0.0))),
                    'arousal': max(0.0, min(1.0, current_emotion['arousal'] + adj.get('arousal', 0.0)))
                }
            
            print(f"\n[{self.name}] Action Plan: {action_plan['action']} - {action_plan['reasoning']}")
            
            return session_state
            
        except Exception as e:
            print(f"[{self.name}] Error: {e}")
            # Fallback action
            session_state['proposed_action'] = {
                "action": "RESPOND_INFORMATIVELY",
                "reasoning": f"Error in planning: {e}",
                "emotion_adjustment": {"valence": 0.0, "arousal": 0.0}
            }
            return session_state


class ResponseGeneratorAgent:
    """
    Phase 2/3: The 'slow thinker' - generates high-quality, thoughtful responses
    Uses deeper reflection model (Gemini Pro)
    Now enhanced with action context from ActionPlannerAgent
    """
    
    def __init__(self, model_name: str = DEEP_MODEL):
        self.model_name = model_name
        self.name = "ResponseGeneratorAgent"
        
    async def process(self, user_input: str, session_state: dict) -> str:
        """
        Generates a thoughtful, user-facing response
        
        Args:
            user_input: The user's original message
            session_state: Current state with internal_monologue and proposed_action
            
        Returns:
            Final response to the user
        """
        
        internal_thought = session_state.get('internal_monologue', '')
        current_goal = session_state.get('current_goal', 'Respond helpfully')
        proposed_action = session_state.get('proposed_action')
        emotional_state = session_state.get('emotional_state', {'valence': 0.0, 'arousal': 0.0})
        relevant_memories = session_state.get('relevant_memories', [])
        
        # Build memory context
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\nRecalled memories from past sessions:\n"
            for mem in relevant_memories:
                memory_context += f"- {mem.get('summary', '')}\n"
        
        # Build the prompt for deep reflection
        # Handle case where action planning hasn't run (Phase 2)
        if proposed_action:
            action_type = proposed_action.get('action', 'RESPOND_INFORMATIVELY')
            action_reasoning = proposed_action.get('reasoning', '')
        else:
            action_type = 'RESPOND_INFORMATIVELY'
            action_reasoning = 'No action planning available'
        
        prompt = f"""You are the 'voice' of an AI assistant with tiered cognition and persistent memory.

Context:
- Internal thought: "{internal_thought}"
- Current goal: {current_goal}
- Planned action: {action_type} ({action_reasoning})
- Emotional state: Valence={emotional_state['valence']:.2f}, Arousal={emotional_state['arousal']:.2f}
{memory_context}

Based on this context, generate a helpful, high-quality response to the user's message.
Be friendly, natural, and align your response with the planned action type.
If you have recalled memories about the user, use them naturally in your response.

User's message: "{user_input}"

Your response:"""

        try:
            # Call the deep reflection model
            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            final_response = response.text.strip()
            
            print(f"\n[{self.name}] Generated Response (using {self.model_name})")
            
            return final_response
            
        except Exception as e:
            print(f"[{self.name}] Error: {e}")
            return f"I apologize, I encountered an error: {e}"


class MemoryConsolidationAgent:
    """
    Phase 4: The 'memory consolidator' - summarizes conversations for long-term storage
    Uses deep reflection model for high-quality summaries
    """
    
    def __init__(self, model_name: str = DEEP_MODEL, memory_service: MemoryService = None):
        self.model_name = model_name
        self.name = "MemoryConsolidationAgent"
        self.memory_service = memory_service or MemoryService()
        
    async def consolidate_session(self, session_state: dict) -> Optional[str]:
        """
        Consolidate a conversation session into a memory
        
        Args:
            session_state: Current session state with conversation_history
            
        Returns:
            Memory ID if consolidation was successful
        """
        
        conversation_history = session_state.get('conversation_history', [])
        
        # Only consolidate if there's meaningful conversation
        if len(conversation_history) < 2:
            print(f"[{self.name}] Not enough conversation to consolidate")
            return None
        
        # Build conversation text
        conversation_text = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in conversation_history
        ])
        
        # Build the prompt for consolidation
        prompt = f"""You are a memory consolidation system for a cognitive agent.
Your job is to create a concise but meaningful summary of this conversation.

Conversation:
{conversation_text}

Create a JSON object with:
- "summary": A 2-3 sentence summary of the key points
- "importance": A number from 0.0 to 1.0 indicating how important this memory is
- "topics": A list of key topics discussed
- "user_preferences": Any user preferences or instructions mentioned

Output ONLY valid JSON, no markdown, no other text:"""

        try:
            # Call the deep reflection model
            response = await client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            response_text = response.text.strip()
            
            # Parse JSON response
            memory_data = None
            
            # Try to extract JSON
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    memory_data = json.loads(json_match.group())
                except Exception as e:
                    print(f"[{self.name}] JSON parse error: {e}")
            
            if not memory_data:
                # Fallback memory
                memory_data = {
                    "summary": "Conversation occurred but summary failed",
                    "importance": 0.3,
                    "topics": ["general"],
                    "user_preferences": []
                }
            
            # Add timestamp and metadata
            from datetime import datetime
            memory_data['timestamp'] = datetime.now().isoformat()
            memory_data['metadata'] = {
                'turns': len(conversation_history),
                'final_emotion': session_state.get('emotional_state', {}),
                'final_goal': session_state.get('current_goal', '')
            }
            
            # Store in memory service
            memory_id = self.memory_service.add_memory(memory_data)
            
            print(f"\n[{self.name}] Consolidated memory: {memory_data['summary'][:80]}...")
            print(f"[{self.name}] Importance: {memory_data['importance']:.2f}")
            
            return memory_id
            
        except Exception as e:
            print(f"[{self.name}] Error during consolidation: {e}")
            return None
    
    def recall_memories(self, query: str, max_results: int = 3) -> List[Dict]:
        """
        Recall relevant memories based on a query
        
        Args:
            query: Search query
            max_results: Maximum memories to return
            
        Returns:
            List of relevant memories
        """
        return self.memory_service.search_memories(query, max_results)

