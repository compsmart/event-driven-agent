Event-Driven Cognitive Agent (ECA) - Blueprint
Executive Summary
This blueprint details an Event-Driven Cognitive Agent (ECA) architecture. Unlike time-cycled systems, the ECA operates on a fully asynchronous, event-based model. All cognitive functions are Subscribers that react to events on a central Event Bus. This design is highly modular, allowing for any "cognitive processor" (from a local 3B parameter SLM to a large API-based LLM) to be configured and used for different tasks (e.g., fast reflexes vs. deep reflection). The agent's "thought speed" is not predefined but emerges naturally from model inference times and hardware performance.

Core Architecture Overview
Fundamental Principles

Event-Driven: No asyncio.sleep timers. Cognitive modules are idle until an event appears on the bus. This ensures maximum performance and responsiveness.

Tiered Cognition: Uses different models for different tasks. Small, local SLMs (e.g., from Hugging Face) handle high-frequency "fast thinking" (reflexes, simple thoughts), while larger models (local or API) are reserved for "slow thinking" (deep reflection, planning).

Configurable Modularity: All models, modules, and settings are defined in a config.yaml, allowing for easy experimentation and swapping of components.

Centralized State, Decentralized Processing: The Dynamic Context Pool (DCP) and Blackboard hold the agent's "state," while modules (Subscribers) process this state in a decentralized, parallel fashion.

High-Level Architecture

┌──────────────────────────────────────────────────────────────┐
│                  CONFIGURATION (config.yaml)                 │
│      (Defines all models, modules, and parameters)           │
└──────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                    MODEL INTERFACE LAYER                     │
│  (Loads and manages all models: local SLMs, API LLMs, etc.)  │
└──────────────────────────────────────────────────────────────┘
     ▲                       │                      ▲
     │ (Processes Data)      │ (Provides Models)    │ (Processes Data)
     │                       ▼                      │
┌────┴────────────────────────────────────────────────┴───────┐
│                    EVENT BUS (Asyncio Queue)                 │
│  [Event] [Event] [Event] [Event] [Event] [Event] [Event]     │
└────┬───────────────────────┬──────────────────────┬─────────┘
     │ (Emits Events)        │ (Subscribes to Events) │
     │                       │                        │
┌────▼──────────┐  ┌────────▼───────────┐  ┌────────▼───────────┐
│ PERCEPTION    │  │ COGNITIVE MODULES  │  │ ACTION MODULES     │
│ (User Input,  │  │ (Self-Reflection,  │  │ (Text Output, API  │
│  System Data) │  │  Memory, Learning) │  │  Calls, Tools)     │
└───────────────┘  └────────┬───────────┘  └────────────────────┘
                            │
                            │ (Read/Write)
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                   STATE REPOSITORIES                         │
│   [Dynamic Context Pool]       [Blackboard System]           │
│   (Current "Self" & Focus)     (Persistent Memory)           │
└──────────────────────────────────────────────────────────────┘
Component Specifications
1. The Event Bus (The "Nervous System")
This replaces the StreamOrchestrator. It is the central communication channel.

Purpose: Manages the flow of all information. Modules put events onto the bus, and other modules get events they are subscribed to.

Implementation: A wrapper around asyncio.Queue with subscription management.

Python

# Simplified data structure for events
class CognitiveEvent:
    def __init__(self, event_type, payload, source_module, priority=5):
        self.id = uuid.uuid4()
        self.timestamp = time.time()
        self.event_type = event_type  # e.g., "USER_INPUT_TEXT", "INTERNAL_MONOLOGUE"
        self.payload = payload      # The data, e.g., {"text": "Hello"}
        self.source_module = source_module
        self.priority = priority    # For a possible PriorityQueue

class EventBus:
    def __init__(self):
        self.queue = asyncio.Queue()
        # Maps event_type -> list_of_subscriber_queues
        self.subscribers = defaultdict(list)

    async def publish(self, event: CognitiveEvent):
        # Notify specific subscribers
        for sub_queue in self.subscribers[event.event_type]:
            await sub_queue.put(event)
        # Notify "wildcard" subscribers
        for sub_queue in self.subscribers["*"]:
            await sub_queue.put(event)

    async def subscribe(self, module_name, event_type="*"):
        # A module subscribes to event types it cares about
        subscriber_queue = asyncio.Queue()
        self.subscribers[event_type].append(subscriber_queue)
        return subscriber_queue # Module will 'await' this queue
2. Model Interface Layer (Configurable Brains)
This layer abstracts all model interactions, making SLM/LLM swapping easy.

Purpose: Load, manage, and query different generative models based on the configuration file.

Implementation: A factory class that provides "processor" objects.

Python

class ModelInterface:
    def __init__(self, config):
        self.models = {}
        # Loop through config['models'] and load them
        for name, model_conf in config['models'].items():
            if model_conf['type'] == 'huggingface_local':
                # Code to load a local Hugging Face model
                # (e.g., using transformers.pipeline or AutoModelForCausalLM)
                self.models[name] = self.load_hf_model(model_conf['model_id'])
            elif model_conf['type'] == 'api':
                # Code to init an API client
                self.models[name] = self.load_api_client(model_conf)
    
    async def get_processor(self, processor_name):
        # Returns the requested model (e.g., "fast_reflex" or "deep_reflection")
        return self.models.get(processor_name)

    async def process_request(self, processor_name, prompt_template, context):
        model = await self.get_processor(processor_name)
        # ... logic to format prompt and context ...
        # ... logic for actual model call (local inference or API) ...
        return response
3. Dynamic Context Pool (DCP) (The "Self")
This is the agent's current, active state of "consciousness."

Purpose: Maintains the living state of the agent's focus, goals, and emotional tone. It renders this state into a prompt for the models.

Implementation: A class that listens for events to update its state.

Python

class DynamicContextPool:
    def __init__(self, event_bus):
        self.working_memory = CircularBuffer(capacity=20)
        self.goal_stack = PriorityQueue()
        self.emotional_state = {"valence": 0.0, "arousal": 0.0}
        self.attention_focus = None # What is the agent "thinking about"
        # Subscribes to events to update itself
        self.bus_queue = await event_bus.subscribe("DCP", "STATE_UPDATE_EVENT")
        asyncio.create_task(self.state_updater())
        
    async def state_updater(self):
        while True:
            event = await self.bus_queue.get()
            # Logic to update state based on event
            if event.type == ...:
                self.working_memory.add(event.payload)

    async def get_context_as_prompt(self):
        # **CRITICAL FUNCTION**
        # Renders the current state into a string/JSON for the model
        prompt = f"<context>\n"
        prompt += f"<goals>{self.goal_stack.get_all()}</goals>\n"
        prompt += f"<emotion>{self.emotional_state}</emotion>\n"
        prompt += f"<memory>{self.working_memory.get_recent()}</memory>\n"
        prompt += f"</context>"
        return prompt
4. Cognitive Modules (The "Subscribers")
These are the "workers." Each runs in its own asyncio task, waiting for relevant events.

Core Logic: while True: event = await self.my_event_queue.get() ... await self.process_event(event)

Examples:

Perception Module:

Function: The only module that introduces external data.

Logic: Runs a loop to check for user CLI input. When input is received, it publishes a USER_INPUT_TEXT event.

Self-Reflection Module (Metacognition):

Subscribes to: USER_INPUT_TEXT, GOAL_SET, SYSTEM_ERROR.

Logic: When it receives an event (e.g., user input), it:

Gets the get_context_as_prompt() from the DCP.

Gets the "fast_reflex" SLM from the ModelInterface.

Asks the SLM: "Based on this context, what is my immediate internal thought?"

Publishes the result as an INTERNAL_MONOLOGUE event.

Action Planning Module:

Subscribes to: INTERNAL_MONOLOGUE, GOAL_SET.

Logic: When it receives a thought, it decides if an external action is needed.

Gets context from DCP.

Gets the "fast_reflex" SLM.

Asks: "Does this thought require an action? Yes/No/Plan."

If yes, publishes an ACTION_EXECUTE_TEXT_RESPONSE event.

Memory Module:

Subscribes to: USER_INPUT_TEXT, INTERNAL_MONOLOGUE, ACTION_EXECUTED.

Logic: Receives events and adds them to a "consolidation buffer."

Periodically (e.g., after 10 events), it:

Gets the "deep_reflection" LLM from the ModelInterface.

Asks: "Summarize these 10 events into a single episodic memory."

Saves the summary to the Blackboard (e.g., a vector DB or JSON file).

Publishes a MEMORY_CONSOLIDATED event.

Development Plan (Local-First)
Phase 1: The "Heartbeat" (Weeks 1-3)

Objective: Build the core event bus and model-loading system.

Deliverables:

EventBus class.

config.yaml parser.

ModelInterface that can successfully load and run inference on one local Hugging Face SLM (e.g., microsoft/Phi-3-mini-4k-instruct).

A "ping" test: one module publishes a "PING" event, another module subscribes, receives it, and prints "PONG."

Phase 2: The "Reflex Loop" (Weeks 4-6)

Objective: Create the simplest end-to-end "thought" loop.

Deliverables:

PerceptionModule that takes user input from a terminal.

SelfReflectionModule (basic) that uses the SLM to generate a thought.

ActionPlanningModule (basic) that decides to show the thought to the user.

ActionModule that prints the response to the terminal.

Test: User types "hello" -> Agent "thinks" (using SLM) "User said hello, I should say hello back" -> Agent prints "Hello! I received your message."

Phase 3: State & Context (Weeks 7-9)

Objective: Give the agent a "self" and memory.

Deliverables:

DynamicContextPool that maintains a goal_stack and working_memory.

Integrate the DCP: The SelfReflectionModule now sends the get_context_as_prompt() to the SLM.

Blackboard and MemoryModule (basic) that save conversation history.

Test: Have a conversation. Ask "What did I just say?" The agent should be able to answer by checking its DCP's working memory.

Phase 4: Tiered Cognition & Stability (Weeks 10-12)

Objective: Implement "slow" thinking and prevent obsessive loops.

Deliverables:

Configure a second, "deep_reflection" model in the ModelInterface (can be a larger local model like Llama 3 8B or an API).

MemoryModule now uses this model for consolidation.

Event Dampening: Implement a mechanism in the EventBus or modules to prevent an event from triggering an infinite loop (e.g., a "fatigue" counter that drops events of the same type in rapid succession).

Test: test_obsessive_loop: Feed the agent a paradox. Verify it doesn't crash and eventually "gives up" by emitting a META_FATIGUE event.

Key config.yaml Example
This file is the "control panel" for your agent.

YAML

agent:
  name: "ECA-v0.1"

# Defines all models the agent can use
models:
  fast_reflex:
    type: "huggingface_local"
    model_id: "microsoft/Phi-3-mini-4k-instruct"
    # settings for local model (quantization, device_map, etc)
    device: "cuda:0" 
    
  deep_reflection:
    type: "api"
    provider: "anthropic"
    model_id: "claude-3-haiku-20240307"
    api_key: "env:ANTHROPIC_API_KEY"

  embedding_model:
    type: "huggingface_local"
    model_id: "sentence-transformers/all-MiniLM-L6-v2"
    device: "cuda:0"

# Defines which modules to load and what they subscribe to
modules:
  perception:
    enabled: true
    source: "cli"
  
  self_reflection:
    enabled: true
    processor: "fast_reflex" # Uses the 'fast_reflex' model
    subscriptions:
      - "USER_INPUT_TEXT"
      - "GOAL_CONFLICT"

  memory:
    enabled: true
    consolidation_processor: "deep_reflection"
    embedding_processor: "embedding_model"
    subscriptions:
      - "INTERNAL_MONOLOGUE"
      - "ACTION_EXECUTED"