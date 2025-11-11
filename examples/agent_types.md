Here's a summary document explaining the ADK's workflow agents (`SequentialAgent`, `ParallelAgent`, `LoopAgent`) with examples relevant to your cognitive agent plan.

-----

### **ADK Workflow Agents: A Summary**

These agents are the "conductors" of your AI. They don't have their own LLMs, but instead, **orchestrate** the execution of other agents (like your `LlmAgent` modules) in a deterministic way. They are the key to building complex, reliable "thought processes."

-----

### 1\. `SequentialAgent`

  * **Concept:** Executes a list of sub-agents in a fixed, predefined order (A ➡️ B ➡️ C).
  * **Analogy:** An assembly line. Each station must do its job in sequence, and the output of one station becomes the input for the next.
  * **Key Use Case:** Perfect for processes where order matters. This is the **core of your ECA's cognitive loop**, as the agent must "think" before it "plans" and "plans" before it "acts."

#### Example: Your ECA Cognitive Loop

This is the exact workflow we designed. The ADK ensures the `InternalMonologueAgent` *always* finishes and writes to `Session.state` before the `ActionPlannerAgent` is even started.

```python
from google.adk.agents import SequentialAgent, LlmAgent

# --- Assume these agents are already defined ---
# 1. internal_monologue_agent (Uses fast_reflex_processor, output_key="internal_monologue")
# 2. action_planner_agent (Uses fast_reflex_processor, output_key="proposed_action")
# 3. response_generator_agent (Uses deep_reflection_processor, is the final response)

# --- The SequentialAgent ---
# This agent defines the "thought process"
cognitive_workflow_agent = SequentialAgent(
    name="ECA_Cognitive_Workflow",
    description="The main cognitive loop: think, plan, then act.",
    
    # The sub_agents list defines the exact order of execution
    sub_agents=[
        internal_monologue_agent,
        action_planner_agent,
        response_generator_agent
    ]
)

# This 'cognitive_workflow_agent' would be your 'root_agent' in the ADK config.
```

-----

### 2\. `ParallelAgent`

  * **Concept:** Executes a list of sub-agents at the same time (concurrently). It waits for all of them to finish before the workflow continues.
  * **Analogy:** A research team. You send three researchers to the library simultaneously. One fetches news, one fetches academic papers, and one fetches historical data. You don't get the final report until all three have returned.
  * **Key Use Case:** Gathering multiple, independent pieces of information *before* making a decision. This is highly efficient for I/O-bound tasks (like making multiple API calls).

#### Example: A "Data Gathering" Agent

Imagine your agent needs to check the weather and search the web before it can think. A `ParallelAgent` is perfect for this.

```python
from google.adk.agents import SequentialAgent, ParallelAgent, LlmAgent
from google.adk.tools import google_search

# --- Define tool-based agents ---
weather_tool_agent = LlmAgent(
    name="WeatherToolAgent",
    model=fast_reflex_processor,
    tools=[get_weather_tool],
    instruction="Get the weather for the user's location.",
    output_key="weather_data" # Saves to state
)

web_search_agent = LlmAgent(
    name="WebSearchAgent",
    model=fast_reflex_processor,
    tools=[google_search],
    instruction="Search the web for the user's query.",
    output_key="web_search_results" # Saves to state
)

# --- The ParallelAgent ---
# This agent runs both tool agents at the same time
data_gathering_agent = ParallelAgent(
    name="DataGatheringAgent",
    description="Gets weather and web results concurrently.",
    
    # Both agents are started at the same time
    sub_agents=[
        weather_tool_agent,
        web_search_agent
    ]
)

# You can even nest this inside your Sequential workflow:
cognitive_workflow_agent = SequentialAgent(
    sub_agents=[
        data_gathering_agent,      # 1. Gather all data (in parallel)
        internal_monologue_agent,  # 2. Think about the data
        action_planner_agent,      # 3. Plan based on the data
        response_generator_agent   # 4. Respond
    ]
)
```

-----

### 3\. `LoopAgent`

  * **Concept:** Executes an agent (or workflow) repeatedly until a specific condition is met.
  * **Analogy:** Iterative refinement. You write a draft (`Agent A`), then send it to an editor (`Agent B`). The editor sends back feedback. If the feedback is "Needs Changes," you loop back to `Agent A`. If the feedback is "Approved," the loop stops.
  * **Key Use Case:** Self-correction, iterative refinement, or polling a source until a result is available.

#### Example: A "Plan and Critic" Loop

This is a powerful pattern. An agent generates a plan, and a "critic" agent reviews it. The loop continues until the critic approves the plan.

```python
from google.adk.agents import LoopAgent, LlmAgent, SequentialAgent
from google.adk.sessions import Session

# --- Define the agents for the loop ---
plan_generator_agent = LlmAgent(
    name="PlanGeneratorAgent",
    model=fast_reflex_processor,
    instruction="Generate a step-by-step plan to solve the user's request. " \
                "If a plan exists in {plan_review_feedback}, refine it.",
    output_key="current_plan"
)

plan_critic_agent = LlmAgent(
    name="PlanCriticAgent",
    model=deep_reflection_processor, # Use a "smarter" model for critiquing
    instruction="Review the {current_plan}. " \
                "If it is perfect, output 'APPROVED'. " \
                "If not, provide specific feedback for refinement.",
    output_key="plan_review_feedback"
)

# --- Define the loop's "exit condition" ---
# This Python function checks the state and tells the loop when to stop.
def check_plan_approval(session: Session) -> bool:
    """
    Returns True to CONTINUE looping.
    Returns False to STOP looping.
    """
    feedback = session.state.get("plan_review_feedback", "")
    
    if "APPROVED" in feedback.upper():
        print("LoopAgent: Plan approved. Stopping loop.")
        return False  # Stop the loop
    
    print("LoopAgent: Plan needs refinement. Continuing loop.")
    return True  # Continue the loop

# --- The LoopAgent ---
plan_refinement_loop = LoopAgent(
    name="PlanRefinementLoop",
    description="Iteratively generates and critiques a plan until it is approved.",
    
    # This is the workflow that runs *inside* each loop
    sub_agent=SequentialAgent(sub_agents=[
        plan_generator_agent,
        plan_critic_agent
    ]),
    
    # This is the function that checks if the loop should continue
    condition_fn=check_plan_approval,
    
    # A safety mechanism to prevent infinite loops
    max_loops=5 
)
```

### Summary Table

| Agent | How It Works | Key Use Case |
| :--- | :--- | :--- |
| **`SequentialAgent`** | Runs agents A, then B, then C. | **Order is critical.** (e.g., Your main cognitive "think ➡️ plan ➡️ act" workflow). |
| **`ParallelAgent`** | Runs agents A, B, and C at the same time. | **Efficiency & Independence.** (e.g., Calling multiple APIs for data before you "think"). |
| **`LoopAgent`** | Runs agent A, checks a condition, runs A again... | **Iteration & Self-Correction.** (e.g., A "planner" and "critic" working together until a plan is "Approved"). |

-----