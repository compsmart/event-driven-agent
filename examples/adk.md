Here are code snippet examples showing how you would build the components of your Event-Driven Cognitive Agent (ECA) using the Google ADK, specifically focusing on local model integration and state management.

The key to running local models (like from Hugging Face) is to use a server like **Ollama** and the ADK's **`LiteLlm`** model wrapper.

-----

### 1\. 🚀 Processor & Model Configuration (Local Models)

You don't define processors in a `.yaml` file for this. Instead, you define your models directly in Python using `LiteLlm`. This assumes you have **Ollama** running locally (e.g., with `ollama pull phi3` and `ollama pull llama3`).

```python
# --- agent_definitions.py ---
import os
from google.adk.agents import LlmAgent, SequentialAgent, BaseAgent, InvocationContext
from google.adk.models.lite_llm import LiteLlm
from google.adk.sessions import Session, Event
from google.genai import types as genai_types
from typing import AsyncGenerator

# --- 1. Define Your "Processors" (Models) ---

# This model object will be used for high-speed, simple tasks.
# It connects to an Ollama model named 'phi3'.
fast_reflex_processor = LiteLlm(
    model="ollama/phi3"  # Assumes 'phi3' is served by Ollama
)

# This model will be used for slower, high-quality tasks.
# It connects to an Ollama model named 'llama3'.
deep_reflection_processor = LiteLlm(
    model="ollama/llama3" # Assumes 'llama3' is served by Ollama
)

# This model is for API-based fallback or comparison
# (Requires OPENAI_API_KEY in your .env)
# gpt_4o_processor = LiteLlm(
#     model="gpt-4o"
# )
```

-----

### 2\. 🧠 InternalMonologueAgent (Fast Thinker)

This `LlmAgent` uses the "fast" processor. Its *only* job is to think and write its thought to the `Session.state`. It does not respond to the user.

```python
# --- agent_definitions.py (continued) ---

# --- 2. Define the "Internal Monologue" Agent ---

internal_monologue_agent = LlmAgent(
    name="InternalMonologueAgent",
    model=fast_reflex_processor,
    description="Analyzes the latest user input and session state to generate an internal thought.",
    
    # This instruction tells the agent *what* to do
    instruction="""
    You are the 'fast-thinking' part of a larger AI brain.
    Your goal is to have an immediate, internal reaction to the user's last message.
    Read the user's query and the current state.
    Output *only* your brief, internal thought. Do not greet the user. Do not answer the user.
    
    Example:
    User query: "What is the ADK?"
    Your Output: "User is asking for a definition of the ADK. I should propose an action to define it."
    """,
    
    # This is the key: its output is saved to 'internal_monologue' in the state
    output_key="internal_monologue"
)
```

-----

### 3\. 📝 ActionPlannerAgent & State Management

This agent reads the `internal_monologue` from the state and decides *what to do next*, writing its decision back to the state.

```python
# --- agent_definitions.py (continued) ---

# --- 3. Define the "Action Planner" Agent ---

action_planner_agent = LlmAgent(
    name="ActionPlannerAgent",
    model=fast_reflex_processor, # Also uses the fast model
    description="Reads the internal monologue and decides the next step.",
    
    # Notice how the instruction uses {internal_monologue} to read from the state
    instruction="""
    You are the "action planner". Your job is to read the {internal_monologue} and
    the user's query, then decide on a plan.
    
    Your internal thought was: {internal_monologue}
    
    Based on this, what is the best plan?
    - If the user is asking a question, plan to "RESPOND_TO_QUERY".
    - If the user is making small talk, plan to "RESPOND_TO_CHAT".
    - If the thought is inconclusive, plan to "ASK_FOR_CLARIFICATION".
    
    Output *only* the plan string (e.g., "RESPOND_TO_QUERY").
    """,
    
    # It saves its decision to 'proposed_action' in the state
    output_key="proposed_action"
)
```

-----

### 4\. 🗣️ ResponseGeneratorAgent (Slow Thinker)

This agent uses the "slow" processor for a high-quality answer. It reads the context from the state to generate the final, user-facing response.

```python
# --- agent_definitions.py (continued) ---

# --- 4. Define the "Final Response" Agent ---

response_generator_agent = LlmAgent(
    name="ResponseGeneratorAgent",
    model=deep_reflection_processor, # Uses the high-quality model
    description="Generates the final, user-facing response.",
    
    # This prompt is the most complex, combining all context from the state
    instruction="""
    You are the "voice" of the AI.
    Your internal thought was: {internal_monologue}
    Your plan is: {proposed_action}
    
    Use this context to generate a helpful, high-quality response to the user's
    last message. Be friendly and natural.
    """,
    
    # This is the final response that will be streamed to the user
)
```

-----

### 5\. 🔗 The Cognitive Workflow (Putting It All Together)

This is the **root agent** that runs your ECA pipeline. We use a `SequentialAgent` to force the "think fast, then act" logic.

```python
# --- agent_definitions.py (continued) ---

# --- 5. Define the Main Workflow ---

# This workflow defines the agent's "thought process"
cognitive_workflow_agent = SequentialAgent(
    name="ECA_Workflow",
    description="The main cognitive loop for the agent.",
    
    # Defines the exact order of operations
    sub_agents=[
        internal_monologue_agent,
        action_planner_agent,
        response_generator_agent
    ]
)
```

### 6\. 💾 MemoryConsolidationAgent (Custom Agent)

This module can't be an `LlmAgent`. We use a `CustomAgent` to run Python code. This agent runs *after* the main workflow (using a callback) to save the conversation to long-term memory.

```python
# --- agent_definitions.py (continued) ---

# --- 6. Define the "Memory" Agent (as a callback) ---

async def save_session_to_memory(context: Session.CallbackContext) -> None:
    """
    A callback function that acts as our Memory Agent.
    It runs *after* the agent replies.
    """
    print(f"\n[MemoryAgent]: Consolidating session {context.session.id}...")
    
    try:
        # 1. Get the ADK Memory service
        memory = context.services.get_memory()
        if not memory:
            print("[MemoryAgent]: Memory service not available.")
            return

        # 2. Add the entire session to memory.
        # The ADK will internally summarize and embed this.
        await memory.add_session_to_memory(session=context.session)
        
        print(f"[MemoryAgent]: Session {context.session.id} consolidated.")
        
    except Exception as e:
        print(f"[MemoryAgent]: Error during consolidation: {e}")


# --- main.py (How to run it) ---
from google.adk import run_app
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService

# This is where we register our root agent and the memory callback
APP_CONFIG = {
    "root_agent": cognitive_workflow_agent,
    "session_service": InMemorySessionService(),
    "memory_service": InMemoryMemoryService(), # Add the memory service
    "after_agent_callbacks": [
        save_session_to_memory # Register our memory function
    ],
}

if __name__ == "__main__":
    run_app(APP_CONFIG)
```

This plan shows how the ADK's `LlmAgent`, `SequentialAgent`, and `CustomAgent` (as a callback) perfectly map to your ECA's cognitive modules, with `LiteLlm` providing the crucial link to local models.

