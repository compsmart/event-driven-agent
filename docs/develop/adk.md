Here is a complete, new development plan for the Event-Driven Cognitive Agent (ECA), redesigned to be built using Google's Agent Development Kit (ADK).

This plan leverages the ADK's native features to handle orchestration, state, and memory, allowing you to focus on the cognitive logic.

-----

### **ECA-ADK: Development Plan**

### 1\. Executive Summary

This blueprint outlines the development of the **Event-Driven Cognitive Agent (ECA)**, implemented on the **Google Agent Development Kit (ADK)**. This approach replaces the need to build a custom `asyncio` event bus and state management system.

Instead, we will use the ADK's production-ready **Orchestrator**, **State Management (`Session.state`)**, and **Memory** services. The ECA's core concept of **tiered cognition** (fast SLMs vs. slow LLMs) will be implemented by configuring multiple "processors" within the ADK, which our agents can then select for different tasks (e.t., "fast reflex" vs. "deep reflection").

### 2\. Core Architecture: Mapping ECA to ADK

Our original ECA concepts map directly to ADK primitives:

| ECA Concept | ADK Implementation |
| :--- | :--- |
| **Event Bus** | The **ADK Orchestrator** & `LiveRequestQueue`. This is the `asyncio` core that routes events and manages agent execution. We don't build this; we use it. |
| **Model Interface Layer** | **ADK `config` Processors**. We will define named processors (e.g., `fast_reflex`, `deep_reflection`) that point to different models (local SLMs, API LLMs). |
| **Dynamic Context Pool** | **ADK `Session.state`**. This is the "live scratchpad" for the current interaction. We will use it to store the agent's `current_goal`, `emotional_state`, and `internal_monologue`. |
| **Working Memory** | **ADK `Session.history`**. The ADK automatically tracks the full log of events, which serves as our short-term working memory. |
| **Blackboard (Long-Term)** | **ADK `Memory` Service**. This is the persistent, cross-session vector store for episodic and semantic memories. |
| **Cognitive Modules** | **ADK `Agents`**. Our modules (`SelfReflection`, `Memory`) will be implemented as different types of ADK agents (`LlmAgent`, `CustomAgent`, `WorkflowAgent`). |

### 3\. Component Specifications (ADK-Native)

#### 3.1. Processors (Model Configuration)

Defined in the ADK's `config`, we will instantiate our tiered cognition:

  * **`fast_reflex_processor`**:
      * **Model:** A local, quantized SLM (e.g., `microsoft/Phi-3-mini-4k-instruct`).
      * **Use:** Internal monologue, action planning, simple classification.
  * **`deep_reflection_processor`**:
      * **Model:** A larger local model (e.g., `Llama-3-8B-Instruct`) or an API (e.g., Claude 3 Haiku).
      * **Use:** Final response generation, memory consolidation, complex reasoning.
  * **`embedding_processor`**:
      * **Model:** A local embedding model (e.g., `all-MiniLM-L6-v2`).
      * **Use:** For the `Memory` service.

#### 3.2. State Schema (`Session.state`)

We will enforce a schema for our "Dynamic Context Pool" within the ADK's `state` object:

```python
# The structure we will maintain in Session.state
{
    "current_goal": "Answer the user's questions clearly.",
    "emotional_state": {"valence": 0.1, "arousal": 0.2},
    "internal_monologue": "User seems curious about the ADK. I should be specific.",
    "proposed_action": {"type": "GENERATE_RESPONSE", "topic": "ADK benefits"}
}
```

#### 3.3. Cognitive Agents (The Modules)

We will build a primary `CognitiveWorkflowAgent` that orchestrates several sub-agents.

**1. `InternalMonologueAgent` (The "Fast Thinker")**

  * **Type:** `LlmAgent`
  * **Processor:** `fast_reflex_processor`
  * **Trigger:** Runs first in the sequence on any user input.
  * **Logic:**
    1.  Reads `Session.history` and `Session.state`.
    2.  **Prompt:** "Given the context, what is your immediate internal thought?"
    3.  **Action:** Writes its output to `Session.state['internal_monologue']`.

**2. `ActionPlannerAgent` (The "Reflex")**

  * **Type:** `LlmAgent`
  * **Processor:** `fast_reflex_processor`
  * **Trigger:** Runs after `InternalMonologueAgent`.
  * **Logic:**
    1.  Reads `Session.state['internal_monologue']`.
    2.  **Prompt:** "Based on this thought, what is the required action? (e.g., RESPOND, GET\_MEMORY, DO\_NOTHING). Output JSON."
    3.  **Action:** Writes its output to `Session.state['proposed_action']`.

**3. `ResponseGeneratorAgent` (The "Slow Thinker" / Speaker)**

  * **Type:** `LlmAgent`
  * **Processor:** `deep_reflection_processor`
  * **Trigger:** Runs after `ActionPlannerAgent`, *if* `proposed_action` is "RESPOND".
  * **Logic:**
    1.  Reads `Session.history`, `Session.state['internal_monologue']`, and `Session.state['proposed_action']`.
    2.  **Prompt:** "You are an AI assistant. Your internal thought was: '{...}'. Formulate a comprehensive, helpful response to the user."
    3.  **Action:** Generates the final user-facing response.

**4. `MemoryConsolidationAgent` (The "Dreamer")**

  * **Type:** `CustomAgent` (written in Python)
  * **Trigger:** Runs at the *end* of the workflow (e.g., via `after_agent_callback`).
  * **Logic:**
    1.  Reads `Session.history`.
    2.  Uses the `deep_reflection_processor` (called manually) to summarize the interaction.
    3.  Uses the `embedding_processor` (called manually) to create embeddings.
    4.  Calls the ADK's `memory.add_document()` tool to save the summary to long-term `Memory`.

### 4\. Phased Development Plan

#### Phase 1: Foundation & The "Reflex Loop" (Weeks 1-2)

  * **Objective:** Set up the ADK environment and get a single "thought" loop working.
  * **Tasks:**
    1.  Install ADK and its dependencies.
    2.  Configure `config.yaml` to load **one** local SLM (the `fast_reflex_processor`).
    3.  Implement a *single* `LlmAgent` (the `InternalMonologueAgent`).
    4.  Run the agent using the ADK's local web UI.
  * **Test:** User types "hello". The agent's `Session.state` in the debugger shows: `{'internal_monologue': 'The user said hello.'}`.

#### Phase 2: Tiered Cognition & Conversation (Weeks 3-4)

  * **Objective:** Implement the full "think fast, speak slow" loop.
  * **Tasks:**
    1.  Configure the `deep_reflection_processor` in the `config.yaml`.
    2.  Implement the `ResponseGeneratorAgent` (using the deep model).
    3.  Create a `SequentialAgent` workflow that runs `InternalMonologueAgent` -\> `ResponseGeneratorAgent`.
  * **Test:** User types "hello". The agent now responds: "Hello\! How can I help you today?". The debugger shows the SLM's "thought" followed by the LLM's "response".

#### Phase 3: State & Contextual "Self" (Weeks 5-6)

  * **Objective:** Give the agent a persistent "self" using state.
  * **Tasks:**
    1.  Implement the full state schema (`current_goal`, `emotional_state`).
    2.  Implement the `ActionPlannerAgent` to sit between the other two.
    3.  Modify all agent prompts to **read from and update** the `Session.state`.
  * **Test:**
    1.  User: "Your new goal is to be sarcastic."
    2.  Agent's `Session.state` updates: `{'current_goal': 'Be sarcastic'}`.
    3.  User: "What's the weather?"
    4.  Agent: "Like I'd know. Go look out the window." (Response is guided by the `current_goal` in `state`).

#### Phase 4: Persistent Memory (The "Blackboard") (Weeks 7-8)

  * **Objective:** Enable the agent to learn and recall information across sessions.
  * **Tasks:**
    1.  Configure the `embedding_processor` and a local `Memory` service (e.g., ChromaDB).
    2.  Implement the `MemoryConsolidationAgent` as a `CustomAgent` and add it as a callback.
    3.  Add a `memory.search()` tool call to the `InternalMonologueAgent` to retrieve relevant memories *before* thinking.
  * **Test:**
    1.  **Session 1:** User: "My cat's name is Fluffy." (Agent consolidates this).
    2.  **Session 2 (New Session):** User: "Do I have any pets?"
    3.  **Agent:** (Retrieves memory "User has cat named Fluffy") -\> "Yes, you mentioned you have a cat named Fluffy."

-----

This ADK-based plan accelerates development by providing the core infrastructure, allowing you to build your complex cognitive architecture as a set of interoperable, state-sharing agents.