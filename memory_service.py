"""
Memory Service for Event-Driven Cognitive Agent
Phase 4: Persistent memory with consolidation and recall
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import hashlib


class MemoryService:
    """
    Simple JSON-based persistent memory service
    Stores consolidated memories across sessions
    """
    
    def __init__(self, memory_file: str = "agent_memory.json"):
        self.memory_file = memory_file
        self.memories: List[Dict] = []
        self.load_memories()
        
    def load_memories(self):
        """Load memories from disk"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.memories = json.load(f)
                print(f"[MemoryService] Loaded {len(self.memories)} memories from {self.memory_file}")
            except Exception as e:
                print(f"[MemoryService] Error loading memories: {e}")
                self.memories = []
        else:
            print(f"[MemoryService] No existing memory file found, starting fresh")
            self.memories = []
    
    def save_memories(self):
        """Save memories to disk"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, indent=2, ensure_ascii=False)
            print(f"[MemoryService] Saved {len(self.memories)} memories to {self.memory_file}")
        except Exception as e:
            print(f"[MemoryService] Error saving memories: {e}")
    
    def add_memory(self, memory: Dict):
        """
        Add a new consolidated memory
        
        Args:
            memory: Dictionary with keys: summary, timestamp, importance, metadata
        """
        # Generate unique ID
        memory_id = hashlib.md5(
            f"{memory.get('summary', '')}{memory.get('timestamp', '')}".encode()
        ).hexdigest()[:12]
        
        memory['id'] = memory_id
        
        # Ensure timestamp exists
        if 'timestamp' not in memory:
            memory['timestamp'] = datetime.now().isoformat()
        
        self.memories.append(memory)
        self.save_memories()
        
        print(f"[MemoryService] Added memory {memory_id}: {memory.get('summary', '')[:50]}...")
        
        return memory_id
    
    def search_memories(self, query: str, max_results: int = 3) -> List[Dict]:
        """
        Simple keyword-based memory search
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of relevant memories
        """
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        # Score memories based on keyword overlap
        scored_memories = []
        for memory in self.memories:
            summary = memory.get('summary', '').lower()
            metadata = str(memory.get('metadata', {})).lower()
            
            # Count matching words
            summary_words = set(summary.split())
            metadata_words = set(metadata.split())
            
            score = len(query_words & summary_words) * 2  # Summary matches worth more
            score += len(query_words & metadata_words)
            
            # Boost recent memories slightly
            importance = memory.get('importance', 0.5)
            score = score * (1 + importance)
            
            if score > 0:
                scored_memories.append((score, memory))
        
        # Sort by score and return top results
        scored_memories.sort(reverse=True, key=lambda x: x[0])
        
        results = [mem for score, mem in scored_memories[:max_results]]
        
        if results:
            print(f"[MemoryService] Found {len(results)} relevant memories for: {query[:50]}")
        
        return results
    
    def get_recent_memories(self, limit: int = 5) -> List[Dict]:
        """Get the most recent memories"""
        return self.memories[-limit:] if self.memories else []
    
    def get_all_memories(self) -> List[Dict]:
        """Get all memories"""
        return self.memories
    
    def clear_memories(self):
        """Clear all memories (for testing)"""
        self.memories = []
        if os.path.exists(self.memory_file):
            os.remove(self.memory_file)
        print("[MemoryService] All memories cleared")

