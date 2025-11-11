"""
Event-Driven Cognitive Agent (ECA) - Main Application
Phase 2: Tiered cognition with fast and slow thinking
"""
import asyncio
import sys
from agent_definitions import (
    InternalMonologueAgent, 
    SimpleResponseAgent,
    ResponseGeneratorAgent,
    ActionPlannerAgent,
    MemoryConsolidationAgent
)
from memory_service import MemoryService


class ECAgent:
    """
    The main Event-Driven Cognitive Agent
    Phase 4: Full memory consolidation and cross-session recall
    """
    
    def __init__(self, phase: int = 4, memory_file: str = "agent_memory.json"):
        self.phase = phase
        
        # Initialize memory service (Phase 4)
        self.memory_service = MemoryService(memory_file) if phase >= 4 else None
        
        # Initialize agents
        self.internal_monologue_agent = InternalMonologueAgent()
        self.simple_response_agent = SimpleResponseAgent()  # Phase 1
        self.action_planner_agent = ActionPlannerAgent()  # Phase 3
        self.response_generator_agent = ResponseGeneratorAgent()  # Phase 2/3
        self.memory_agent = MemoryConsolidationAgent(
            memory_service=self.memory_service
        ) if phase >= 4 else None  # Phase 4
        
        # Initialize session state with full schema
        self.session_state = {
            'current_goal': 'Respond helpfully to user queries',
            'emotional_state': {'valence': 0.0, 'arousal': 0.0},
            'internal_monologue': None,
            'proposed_action': None,
            'conversation_history': [],
            'relevant_memories': []  # Phase 4
        }
        
    async def process_input(self, user_input: str) -> str:
        """
        Process user input through the cognitive pipeline
        
        Args:
            user_input: The user's message
            
        Returns:
            Agent's response
        """
        print(f"\n{'='*60}")
        print(f"[USER]: {user_input}")
        print(f"{'='*60}")
        
        # Store in conversation history
        self.session_state['conversation_history'].append({
            'role': 'user',
            'content': user_input
        })
        
        # Step 0: Memory Recall (Phase 4+)
        if self.phase >= 4 and self.memory_agent:
            relevant_memories = self.memory_agent.recall_memories(user_input, max_results=2)
            self.session_state['relevant_memories'] = relevant_memories
            
            if relevant_memories:
                print(f"\n[MemoryRecall] Found {len(relevant_memories)} relevant memories")
                for mem in relevant_memories:
                    print(f"  - {mem.get('summary', '')[:60]}...")
        
        # Step 1: Internal Monologue (Fast Thinking)
        self.session_state = await self.internal_monologue_agent.process(
            user_input, 
            self.session_state
        )
        
        # Step 2: Action Planning (Phase 3+)
        if self.phase >= 3:
            self.session_state = await self.action_planner_agent.process(
                user_input,
                self.session_state
            )
        
        # Step 3: Generate Response
        if self.phase == 1:
            # Phase 1: Simple echo response
            response = await self.simple_response_agent.process(self.session_state)
        else:
            # Phase 2+: Deep reflection response
            response = await self.response_generator_agent.process(
                user_input,
                self.session_state
            )
        
        # Store response in conversation history
        self.session_state['conversation_history'].append({
            'role': 'assistant',
            'content': response
        })
        
        return response
    
    async def end_session(self):
        """
        End the session and consolidate memories (Phase 4)
        """
        if self.phase >= 4 and self.memory_agent:
            print("\n" + "="*60)
            print("[SESSION END] Consolidating memories...")
            print("="*60)
            memory_id = await self.memory_agent.consolidate_session(self.session_state)
            if memory_id:
                print(f"[SESSION END] Memory saved with ID: {memory_id}")
            print("="*60)


async def test_phase1():
    """
    Test Phase 1: Basic reflex loop
    """
    print("\n" + "="*60)
    print("EVENT-DRIVEN COGNITIVE AGENT - PHASE 1 TEST")
    print("="*60)
    print("Testing: Basic reflex loop with internal monologue")
    print("="*60 + "\n")
    
    agent = ECAgent(phase=1)
    
    # Test cases
    test_inputs = [
        "hello",
        "What is the ADK?",
        "Tell me about cognitive agents",
    ]
    
    for test_input in test_inputs:
        response = await agent.process_input(test_input)
        print(f"\n[AGENT]: {response}\n")
        await asyncio.sleep(1)  # Small delay between tests
    
    print("\n" + "="*60)
    print("Phase 1 Test Complete!")
    print("="*60)


async def test_phase2():
    """
    Test Phase 2: Tiered cognition (fast thinking + slow response)
    """
    print("\n" + "="*60)
    print("EVENT-DRIVEN COGNITIVE AGENT - PHASE 2 TEST")
    print("="*60)
    print("Testing: Tiered cognition with fast and slow thinking")
    print("="*60 + "\n")
    
    agent = ECAgent(phase=2)
    
    # Test cases
    test_inputs = [
        "hello",
        "What is the ADK?",
        "Tell me about cognitive agents and how they work",
        "What's the difference between fast and slow thinking?",
    ]
    
    for test_input in test_inputs:
        response = await agent.process_input(test_input)
        print(f"\n[AGENT]: {response}\n")
        await asyncio.sleep(1)  # Small delay between tests
    
    print("\n" + "="*60)
    print("Phase 2 Test Complete!")
    print("="*60)


async def test_phase3():
    """
    Test Phase 3: Full state management with action planning
    """
    print("\n" + "="*60)
    print("EVENT-DRIVEN COGNITIVE AGENT - PHASE 3 TEST")
    print("="*60)
    print("Testing: State management, emotions, and action planning")
    print("="*60 + "\n")
    
    agent = ECAgent(phase=3)
    
    # Test cases that demonstrate state and emotional tracking
    test_inputs = [
        "Hi! I'm excited to test this agent!",
        "Your new goal is to be more concise in your responses",
        "What's your current goal?",
        "Tell me something interesting about cognitive science",
        "Thanks, that was helpful!",
    ]
    
    for test_input in test_inputs:
        response = await agent.process_input(test_input)
        print(f"\n[AGENT]: {response}")
        
        # Display current state
        print(f"\n[STATE UPDATE]")
        print(f"  Goal: {agent.session_state['current_goal']}")
        print(f"  Emotion: Valence={agent.session_state['emotional_state']['valence']:.2f}, "
              f"Arousal={agent.session_state['emotional_state']['arousal']:.2f}")
        print(f"  Action: {agent.session_state.get('proposed_action', {}).get('action', 'N/A')}\n")
        
        await asyncio.sleep(1.5)  # Small delay between tests
    
    print("\n" + "="*60)
    print("Phase 3 Test Complete!")
    print("="*60)


async def test_phase4():
    """
    Test Phase 4: Memory consolidation and cross-session recall
    """
    print("\n" + "="*60)
    print("EVENT-DRIVEN COGNITIVE AGENT - PHASE 4 TEST")
    print("="*60)
    print("Testing: Persistent memory and cross-session recall")
    print("="*60 + "\n")
    
    # Use a test memory file
    test_memory_file = "test_agent_memory.json"
    
    # Clear any existing test memories
    import os
    if os.path.exists(test_memory_file):
        os.remove(test_memory_file)
    
    # === SESSION 1: Learning about the user ===
    print("\n" + "="*60)
    print("SESSION 1: Teaching the agent about myself")
    print("="*60 + "\n")
    
    agent1 = ECAgent(phase=4, memory_file=test_memory_file)
    
    session1_inputs = [
        "Hi! My name is Alex and I'm a cognitive scientist",
        "I specialize in studying memory systems and neural networks",
        "My favorite topic is how the brain consolidates memories during sleep",
    ]
    
    for user_input in session1_inputs:
        response = await agent1.process_input(user_input)
        print(f"\n[AGENT]: {response}\n")
        await asyncio.sleep(1)
    
    # End session 1 and consolidate
    await agent1.end_session()
    
    print("\n\n")
    await asyncio.sleep(2)
    
    # === SESSION 2: Testing recall in a new session ===
    print("\n" + "="*60)
    print("SESSION 2: New session - testing memory recall")
    print("="*60 + "\n")
    
    # Create a completely new agent instance (simulating a new session)
    agent2 = ECAgent(phase=4, memory_file=test_memory_file)
    
    session2_inputs = [
        "Do you remember who I am?",
        "What do you know about my research interests?",
        "Tell me something about memory consolidation",
    ]
    
    for user_input in session2_inputs:
        response = await agent2.process_input(user_input)
        print(f"\n[AGENT]: {response}\n")
        await asyncio.sleep(1.5)
    
    # End session 2
    await agent2.end_session()
    
    # Show all stored memories
    print("\n" + "="*60)
    print("ALL STORED MEMORIES")
    print("="*60)
    
    from memory_service import MemoryService
    memory_service = MemoryService(test_memory_file)
    all_memories = memory_service.get_all_memories()
    
    for i, mem in enumerate(all_memories, 1):
        print(f"\nMemory {i}:")
        print(f"  ID: {mem.get('id', 'N/A')}")
        print(f"  Summary: {mem.get('summary', '')}")
        print(f"  Importance: {mem.get('importance', 0):.2f}")
        print(f"  Topics: {', '.join(mem.get('topics', []))}")
        print(f"  Timestamp: {mem.get('timestamp', 'N/A')}")
    
    print("\n" + "="*60)
    print("Phase 4 Test Complete!")
    print("="*60)


async def interactive_mode():
    """
    Interactive chat mode for testing
    """
    print("\n" + "="*60)
    print("EVENT-DRIVEN COGNITIVE AGENT - INTERACTIVE MODE")
    print("="*60)
    print("Commands: 'quit'/'exit' to stop, '!inspect' to view state")
    print("="*60 + "\n")
    
    agent = ECAgent()
    
    while True:
        try:
            user_input = input("\n[YOU]: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                # Consolidate memories before exiting
                await agent.end_session()
                break
                
            if not user_input:
                continue
            
            # Handle !inspect command
            if user_input == '!inspect':
                print("\n" + "="*60)
                print("AGENT STATE INSPECTION")
                print("="*60)
                
                import json
                
                print("\n[CURRENT STATE]")
                state_copy = {
                    'current_goal': agent.session_state.get('current_goal'),
                    'emotional_state': agent.session_state.get('emotional_state'),
                    'internal_monologue': agent.session_state.get('internal_monologue'),
                    'proposed_action': agent.session_state.get('proposed_action'),
                    'conversation_turns': len(agent.session_state.get('conversation_history', [])) // 2
                }
                print(json.dumps(state_copy, indent=2))
                
                print("\n[RECALLED MEMORIES (Last Turn)]")
                memories = agent.session_state.get('relevant_memories', [])
                if memories:
                    for i, mem in enumerate(memories, 1):
                        print(f"\n  Memory {i}:")
                        print(f"    Summary: {mem.get('summary', '')[:80]}...")
                        print(f"    Importance: {mem.get('importance', 0):.2f}")
                else:
                    print("  (No memories recalled)")
                
                print("\n" + "="*60)
                continue
                
            response = await agent.process_input(user_input)
            print(f"\n[AGENT]: {response}")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            await agent.end_session()
            break
        except Exception as e:
            print(f"\nError: {e}")


async def main():
    """
    Main entry point
    """
    if len(sys.argv) > 1:
        if sys.argv[1] == '--test-phase1':
            await test_phase1()
        elif sys.argv[1] == '--test-phase2':
            await test_phase2()
        elif sys.argv[1] == '--test-phase3':
            await test_phase3()
        elif sys.argv[1] == '--test-phase4':
            await test_phase4()
        elif sys.argv[1] == '--test':
            # Run all phases
            await test_phase1()
            print("\n\n")
            await test_phase2()
            print("\n\n")
            await test_phase3()
            print("\n\n")
            await test_phase4()
        else:
            print("Usage: python main.py [--test | --test-phase1 | --test-phase2 | --test-phase3 | --test-phase4]")
    else:
        await interactive_mode()


if __name__ == "__main__":
    asyncio.run(main())

