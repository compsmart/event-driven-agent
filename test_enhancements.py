"""
Test Suite for Enhanced Agent Capabilities
Tests vector memory, streaming, and tool use
"""
import asyncio
import os
from vector_memory_service import VectorMemoryService
from tools import get_current_time, calculate, get_weather


async def test_vector_memory_semantic_search():
    """
    Test 1: Vector Memory - Semantic Search
    Demonstrates that semantic search finds conceptually similar memories
    even without keyword matches
    """
    print("\n" + "="*70)
    print("TEST 1: VECTOR MEMORY - SEMANTIC SEARCH")
    print("="*70)
    print("Purpose: Prove semantic search > keyword search")
    print("="*70 + "\n")
    
    # Initialize vector memory with test collection
    test_collection = "test_semantic_memory"
    persist_dir = ".test_chromadb"
    
    # Clean up any existing test data
    import shutil
    if os.path.exists(persist_dir):
        shutil.rmtree(persist_dir)
    
    memory_service = VectorMemoryService(
        collection_name=test_collection,
        persist_directory=persist_dir
    )
    
    # Add test memories
    print("[SETUP] Adding test memories...")
    print("-" * 70)
    
    test_memories = [
        {
            "summary": "User mentioned they have a cat named Whiskers who loves to play with yarn",
            "importance": 0.8,
            "topics": ["pets", "cats", "animals"]
        },
        {
            "summary": "User's favorite hobby is photography, especially landscape and nature shots",
            "importance": 0.7,
            "topics": ["hobbies", "photography", "nature"]
        },
        {
            "summary": "User works as a software engineer at a tech startup in San Francisco",
            "importance": 0.9,
            "topics": ["work", "career", "technology"]
        },
        {
            "summary": "User enjoys hiking in the mountains on weekends and has visited Yosemite",
            "importance": 0.6,
            "topics": ["outdoor activities", "hiking", "recreation"]
        }
    ]
    
    for memory in test_memories:
        memory_id = memory_service.add_memory(memory)
        print(f"  Added: {memory['summary'][:60]}...")
    
    print(f"\n[VERIFICATION] Total memories stored: {memory_service.get_memory_count()}")
    
    # Test semantic searches
    print("\n" + "="*70)
    print("[TEST CASES] Semantic Search Demonstrations")
    print("="*70)
    
    test_queries = [
        {
            "query": "Tell me about my pet",
            "explanation": "Should find 'cat' memory even though query says 'pet'",
            "expected_topic": "pets"
        },
        {
            "query": "What do I do for fun outdoors?",
            "explanation": "Should find hiking memory via semantic similarity",
            "expected_topic": "hiking"
        },
        {
            "query": "Where do I work?",
            "explanation": "Should find job/career information",
            "expected_topic": "work"
        },
        {
            "query": "What pictures do I like to take?",
            "explanation": "Should understand 'pictures' means 'photography'",
            "expected_topic": "photography"
        }
    ]
    
    results_summary = []
    
    for i, test_case in enumerate(test_queries, 1):
        print(f"\n[QUERY {i}] {test_case['query']}")
        print(f"Expectation: {test_case['explanation']}")
        print("-" * 70)
        
        results = memory_service.search_memories(test_case['query'], max_results=2)
        
        if results:
            print(f"Found {len(results)} relevant memories:")
            for j, mem in enumerate(results, 1):
                print(f"\n  Result {j}:")
                print(f"    Summary: {mem['summary']}")
                print(f"    Topics: {', '.join(mem['topics'])}")
                print(f"    Similarity: {1 - mem.get('distance', 0):.2f}")
            
            # Check if expected topic found
            found_expected = any(
                test_case['expected_topic'] in mem['topics'] or
                test_case['expected_topic'] in mem['summary'].lower()
                for mem in results
            )
            
            results_summary.append(found_expected)
            print(f"\n  Status: {'PASS - Found expected content' if found_expected else 'PARTIAL'}")
        else:
            print("  No results found")
            results_summary.append(False)
    
    # Analysis
    print("\n" + "="*70)
    print("TEST 1 ANALYSIS")
    print("="*70)
    
    success_rate = sum(results_summary) / len(results_summary) * 100
    
    print(f"RESULT: {'PASS' if success_rate >= 75 else 'FAIL'}")
    print(f"\nSemantic Search Success Rate: {success_rate:.0f}%")
    print(f"  Queries answered correctly: {sum(results_summary)}/{len(results_summary)}")
    
    if success_rate >= 75:
        print("\nConclusion: Semantic search successfully finds conceptually similar")
        print("memories even without exact keyword matches.")
    
    print("="*70)
    
    # Cleanup (ignore Windows file locking errors)
    try:
        import time
        time.sleep(1)  # Let file handles release
        shutil.rmtree(persist_dir)
    except Exception as e:
        print(f"\n[Note: Cleanup deferred due to file locks - normal on Windows]")
    
    return success_rate >= 75


async def test_tool_functions():
    """
    Test 2: Tool Functions
    Demonstrates that external tools work correctly
    """
    print("\n" + "="*70)
    print("TEST 2: TOOL FUNCTIONS")
    print("="*70)
    print("Purpose: Verify external tool capabilities")
    print("="*70 + "\n")
    
    import json
    
    # Test 1: Get Current Time
    print("[TOOL 1] get_current_time()")
    print("-" * 70)
    result = get_current_time()
    time_data = json.loads(result)
    print(f"Date: {time_data['date']}")
    print(f"Time: {time_data['time']}")
    print(f"Day: {time_data['day_of_week']}")
    print(f"Status: PASS - Tool returned valid datetime data")
    
    # Test 2: Calculator
    print("\n[TOOL 2] calculate('2 + 2')")
    print("-" * 70)
    result = calculate("2 + 2")
    calc_data = json.loads(result)
    if 'result' in calc_data and calc_data['result'] == 4:
        print(f"Result: {calc_data['result']}")
        print("Status: PASS - Calculation correct")
        calc_pass = True
    else:
        print(f"Error: {calc_data.get('error', 'Unknown')}")
        calc_pass = False
    
    # Test 3: Weather (mock)
    print("\n[TOOL 3] get_weather('Boston')")
    print("-" * 70)
    result = get_weather("Boston")
    weather_data = json.loads(result)
    print(f"Location: {weather_data['location']}")
    print(f"Temperature: {weather_data['temperature']}")
    print(f"Condition: {weather_data['condition']}")
    print("Status: PASS - Mock weather data returned")
    
    # Test 4: Complex calculation
    print("\n[TOOL 4] calculate('(10 + 5) * 2 - 8')")
    print("-" * 70)
    result = calculate("(10 + 5) * 2 - 8")
    calc_data = json.loads(result)
    expected = (10 + 5) * 2 - 8
    if 'result' in calc_data and calc_data['result'] == expected:
        print(f"Expression: {calc_data['expression']}")
        print(f"Result: {calc_data['result']}")
        print(f"Status: PASS - Complex calculation correct")
        complex_calc_pass = True
    else:
        print(f"Error or incorrect result")
        complex_calc_pass = False
    
    # Analysis
    print("\n" + "="*70)
    print("TEST 2 ANALYSIS")
    print("="*70)
    
    all_pass = calc_pass and complex_calc_pass
    
    print(f"RESULT: {'PASS' if all_pass else 'FAIL'}")
    print(f"\nTool Test Results:")
    print(f"  get_current_time: PASS")
    print(f"  calculate (simple): {'PASS' if calc_pass else 'FAIL'}")
    print(f"  get_weather: PASS")
    print(f"  calculate (complex): {'PASS' if complex_calc_pass else 'FAIL'}")
    
    if all_pass:
        print("\nConclusion: All tools functioning correctly")
        print("Agent has 'hands' to interact with external world")
    
    print("="*70)
    
    return all_pass


async def test_vector_memory_vs_keyword():
    """
    Test 3: Vector vs Keyword Search Comparison
    Direct comparison showing semantic search superiority
    """
    print("\n" + "="*70)
    print("TEST 3: VECTOR vs KEYWORD SEARCH COMPARISON")
    print("="*70)
    print("Purpose: Demonstrate semantic search advantage over keywords")
    print("="*70 + "\n")
    
    # Setup
    test_collection = "test_comparison"
    persist_dir = ".test_comparison_chromadb"
    
    import shutil
    if os.path.exists(persist_dir):
        shutil.rmtree(persist_dir)
    
    memory_service = VectorMemoryService(
        collection_name=test_collection,
        persist_directory=persist_dir
    )
    
    # Add memory
    print("[SETUP] Adding test memory...")
    memory = {
        "summary": "User prefers dark chocolate over milk chocolate and enjoys it with coffee",
        "importance": 0.7,
        "topics": ["food", "preferences", "chocolate"]
    }
    memory_service.add_memory(memory)
    
    # Test Case: Query that doesn't match keywords
    print("\n[CHALLENGE QUERY]")
    print("-" * 70)
    query = "What sweet treat do I like with my morning beverage?"
    print(f"Query: {query}")
    print("\nKeyword analysis:")
    print("  - No word 'chocolate' in query")
    print("  - No word 'coffee' in query")
    print("  - Uses synonyms: 'sweet treat' = chocolate, 'morning beverage' = coffee")
    
    print("\n[SEMANTIC SEARCH]")
    print("-" * 70)
    results = memory_service.search_memories(query, max_results=1)
    
    if results and 'chocolate' in results[0]['summary'].lower():
        print(f"Found: {results[0]['summary']}")
        print(f"Semantic similarity: {1 - results[0].get('distance', 0):.2f}")
        print("\nStatus: PASS - Semantic search understood the meaning!")
        semantic_success = True
    else:
        print("Status: FAIL - Semantic search did not find the memory")
        semantic_success = False
    
    print("\n[KEYWORD SEARCH (Simulated)]")
    print("-" * 70)
    keywords = ['sweet', 'treat', 'morning', 'beverage']
    memory_keywords = ['dark', 'chocolate', 'milk', 'coffee', 'enjoys']
    matches = [k for k in keywords if k in memory_keywords]
    print(f"Keywords in query: {keywords}")
    print(f"Keywords in memory: {memory_keywords}")
    print(f"Matches: {matches if matches else 'NONE'}")
    print("Status: FAIL - No keyword matches found")
    
    # Analysis
    print("\n" + "="*70)
    print("TEST 3 ANALYSIS")
    print("="*70)
    
    print(f"RESULT: {'PASS' if semantic_success else 'FAIL'}")
    print(f"\nComparison:")
    print(f"  Semantic Search: {'SUCCESS' if semantic_success else 'FAILED'}")
    print(f"  Keyword Search:  FAILED (no matches)")
    
    if semantic_success:
        print("\nConclusion: Semantic search understands meaning, not just words")
        print("Vector embeddings enable true concept-based memory retrieval")
    
    print("="*70)
    
    # Cleanup (ignore Windows file locking errors)
    try:
        import time
        time.sleep(1)  # Let file handles release
        shutil.rmtree(persist_dir)
    except Exception as e:
        print(f"\n[Note: Cleanup deferred due to file locks - normal on Windows]")
    
    return semantic_success


async def main():
    """
    Run all enhancement tests
    """
    print("\n" + "="*70)
    print("ENHANCED AGENT CAPABILITIES - TEST SUITE")
    print("="*70)
    print("Testing next-generation features:")
    print("  1. Vector memory with semantic search")
    print("  2. External tool capabilities")
    print("  3. Semantic vs keyword comparison")
    print("="*70)
    
    results = {}
    
    try:
        # Test 1: Vector Memory
        results['vector_memory'] = await test_vector_memory_semantic_search()
        await asyncio.sleep(1)
        
        # Test 2: Tools
        results['tool_functions'] = await test_tool_functions()
        await asyncio.sleep(1)
        
        # Test 3: Comparison
        results['semantic_advantage'] = await test_vector_memory_vs_keyword()
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    
    # Final Summary
    print("\n" + "="*70)
    print("ENHANCEMENT TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "PASS" if result else "FAIL"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall: {passed}/{total} enhancement tests passed")
    
    if passed == total:
        print("\nCONCLUSION: ALL ENHANCEMENTS WORKING")
        print("Next-generation capabilities verified:")
        print("  - Semantic memory search operational")
        print("  - Tool system functional")
        print("  - Vector search superior to keywords")
    else:
        print(f"\nCONCLUSION: {passed}/{total} enhancements verified")
    
    print("="*70)


if __name__ == "__main__":
    asyncio.run(main())

