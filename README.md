# Event-Driven Cognitive Agent (ECA)

## ✅ PROJECT COMPLETE

A fully functional event-driven cognitive agent built with Google's Gemini API, featuring tiered cognition, state management, and persistent cross-session memory.

## 🎯 Key Features

- **Tiered Cognition**: Dual-process thinking with fast (Gemini 2.0 Flash) and slow (Gemini 2.5 Pro) models
- **State Management**: Full emotional tracking, goal management, and action planning
- **Persistent Memory**: Cross-session memory consolidation and recall
- **Event-Driven Architecture**: Fully asynchronous cognitive pipeline
- **Natural Conversations**: Contextually aware, personalized responses

## 📊 Development Phases

### Phase 1: Foundation & Reflex Loop ✅
- Basic event loop with internal monologue
- Fast thinking with Gemini 2.0 Flash
- Simple reflex: Input → Thought → Response

### Phase 2: Tiered Cognition ✅
- Response generation with Gemini 2.5 Pro
- "Think fast, speak slow" architecture
- High-quality, detailed responses

### Phase 3: State & Context ✅
- Full state schema (goals, emotions, attention)
- Action planning module
- Emotional state tracking (valence & arousal)
- Conversation history management

### Phase 4: Persistent Memory ✅
- Memory consolidation agent
- JSON-based persistent storage
- Cross-session recall
- Keyword-based memory search

## 🚀 Quick Start

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your API key:
```
GOOGLE_API_KEY=your_gemini_api_key_here
```

### Usage

**Interactive Mode** (Full experience):
```bash
python main.py
```

**Test Individual Phases**:
```bash
python main.py --test-phase1  # Basic reflex loop
python main.py --test-phase2  # Tiered cognition
python main.py --test-phase3  # State & emotions
python main.py --test-phase4  # Cross-session memory
```

**Test All Phases**:
```bash
python main.py --test
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      USER INPUT                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         Memory Recall (Gemini 2.5 Pro)                       │
│         Search past sessions for relevant context            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│    InternalMonologueAgent (Fast - Gemini 2.0 Flash)         │
│         Quick internal thought generation                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│      ActionPlannerAgent (Fast - Gemini 2.0 Flash)           │
│      Decide action type & update emotional state             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│   ResponseGeneratorAgent (Slow - Gemini 2.5 Pro)            │
│   High-quality, contextual response generation               │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              SESSION STATE UPDATED                           │
│   (Goals, Emotions, History, Memories)                       │
└─────────────────────────────────────────────────────────────┘
```

## 🧠 Cognitive Modules

### 1. InternalMonologueAgent
- **Model**: Gemini 2.0 Flash (fast)
- **Purpose**: Generate immediate internal thoughts
- **Speed**: < 1 second

### 2. ActionPlannerAgent
- **Model**: Gemini 2.0 Flash (fast)
- **Purpose**: Decide response strategy
- **Actions**: RESPOND_INFORMATIVELY, RESPOND_CONVERSATIONALLY, UPDATE_GOAL, etc.

### 3. ResponseGeneratorAgent
- **Model**: Gemini 2.5 Pro (slow, high-quality)
- **Purpose**: Generate final user-facing responses
- **Quality**: Detailed, contextually aware, personalized

### 4. MemoryConsolidationAgent
- **Model**: Gemini 2.5 Pro (slow, high-quality)
- **Purpose**: Summarize sessions into persistent memories
- **Storage**: JSON-based with metadata

## 📁 Project Structure

```
eda/
├── agent_definitions.py      # All cognitive agents
├── memory_service.py          # Persistent memory management
├── main.py                    # Main application & tests
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── PROJECT_SUMMARY.md         # Detailed project summary
├── .env                       # API keys (not in repo)
├── agent_memory.json          # Production memory storage
└── docs/                      # Documentation
    ├── plan.md               # Original plan
    └── adk.md                # ADK integration notes
```

## ✅ Testing Results

All phases tested and verified working:

- ✅ Phase 1: Basic reflex loop functional
- ✅ Phase 2: Tiered cognition producing high-quality responses
- ✅ Phase 3: State and emotional tracking working correctly
- ✅ Phase 4: Cross-session memory recall successfully demonstrated

**Cross-Session Memory Demo**:
- Session 1: User introduces themselves as "Alex, a cognitive scientist"
- Session 2: Agent successfully recalls and uses this information
- Memory persists across agent restarts

## 🔍 Example Interaction

```
User: Hi! My name is Alex and I'm a cognitive scientist
Agent: Hi Alex, it's great to meet you! A cognitive scientist—
       that's a fascinating field...

[Session ends, memory consolidated]

[New session starts]

User: Do you remember who I am?
Agent: [Recalls memory from previous session]
       Yes, Alex! You're a cognitive scientist specializing 
       in memory systems...
```

## 🎓 Key Achievements

1. **Tiered Cognition**: Successfully demonstrated fast/slow dual-process thinking
2. **State Management**: Full emotional and goal tracking
3. **Persistent Memory**: Cross-session memory that survives restarts
4. **Memory Integration**: Recalled memories naturally incorporated into responses
5. **Action Planning**: Intelligent action selection based on context
6. **Conversation Quality**: High-quality, contextually aware responses

## 📚 Documentation

- `PROJECT_SUMMARY.md` - Complete project overview and results
- `docs/plan.md` - Original architectural plan
- `docs/adk.md` - ADK integration notes
- `examples/` - Example implementations and patterns

## 🔧 Technologies

- **Python 3.13** with asyncio
- **Google Gemini API**:
  - gemini-2.0-flash-exp (fast thinking)
  - gemini-2.5-pro (deep reflection)
- **JSON-based persistence**
- **Modular agent architecture**

## 🚀 Future Enhancements

- Vector embeddings for semantic memory search
- Multiple memory types (episodic, semantic, procedural)
- Memory importance decay over time
- Streaming responses
- Tool use and external API integration
- Multi-agent collaboration

## 📝 License

This project is for educational and research purposes.

## 🙏 Acknowledgments

Built following the Event-Driven Cognitive Agent (ECA) architecture, inspired by cognitive science principles and human dual-process thinking.

