"""
Vector Memory Service for Event-Driven Cognitive Agent
Uses ChromaDB and Google embeddings for semantic memory search
"""
import os
import json
from typing import List, Dict, Optional
from datetime import datetime
import chromadb
from chromadb.config import Settings
from google import genai
from dotenv import load_dotenv

load_dotenv()


class VectorMemoryService:
    """
    Enhanced memory service using vector embeddings for semantic search
    Replaces keyword-based search with semantic similarity
    """
    
    def __init__(self, collection_name: str = "agent_memories", persist_directory: str = ".chromadb"):
        """
        Initialize vector memory service with ChromaDB
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the database
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        
        # Initialize Gemini client for embeddings
        self.client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=persist_directory)
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(name=collection_name)
            print(f"[VectorMemoryService] Loaded existing collection: {collection_name}")
        except:
            self.collection = self.chroma_client.create_collection(
                name=collection_name,
                metadata={"description": "Agent episodic memories with semantic search"}
            )
            print(f"[VectorMemoryService] Created new collection: {collection_name}")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text using Google's embedding model
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        try:
            result = self.client.models.embed_content(
                model="models/text-embedding-004",
                contents=text  # Fixed: changed from 'content' to 'contents'
            )
            return result.embeddings[0].values
        except Exception as e:
            print(f"[VectorMemoryService] Embedding error: {e}")
            # Return zero vector as fallback
            return [0.0] * 768  # text-embedding-004 produces 768-dim vectors
    
    def add_memory(self, memory: Dict) -> str:
        """
        Add a memory with semantic embedding
        
        Args:
            memory: Dictionary with summary, importance, topics, etc.
            
        Returns:
            Memory ID
        """
        summary = memory.get('summary', '')
        memory_id = memory.get('id', '')
        
        if not memory_id:
            # Generate ID from summary
            import hashlib
            memory_id = hashlib.md5(f"{summary}{datetime.now().isoformat()}".encode()).hexdigest()[:12]
            memory['id'] = memory_id
        
        # Ensure timestamp
        if 'timestamp' not in memory:
            memory['timestamp'] = datetime.now().isoformat()
        
        # Generate embedding
        embedding = self._generate_embedding(summary)
        
        # Prepare metadata (ChromaDB requires all metadata values to be simple types)
        metadata = {
            'importance': float(memory.get('importance', 0.5)),
            'timestamp': memory['timestamp'],
            'topics': json.dumps(memory.get('topics', [])),
            'user_preferences': json.dumps(memory.get('user_preferences', []))
        }
        
        # Add any additional metadata fields
        if 'metadata' in memory:
            for key, value in memory['metadata'].items():
                if isinstance(value, (str, int, float, bool)):
                    metadata[key] = value
                else:
                    metadata[key] = json.dumps(value)
        
        # Add to ChromaDB
        self.collection.add(
            embeddings=[embedding],
            documents=[summary],
            metadatas=[metadata],
            ids=[memory_id]
        )
        
        print(f"[VectorMemoryService] Added memory {memory_id}: {summary[:60]}...")
        
        return memory_id
    
    def search_memories(self, query: str, max_results: int = 3) -> List[Dict]:
        """
        Search memories using semantic similarity
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of relevant memories with similarity scores
        """
        # Generate query embedding
        query_embedding = self._generate_embedding(query)
        
        # Query ChromaDB
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=max_results
            )
            
            # Parse results
            memories = []
            if results['ids'] and results['ids'][0]:
                for i, memory_id in enumerate(results['ids'][0]):
                    memory = {
                        'id': memory_id,
                        'summary': results['documents'][0][i],
                        'importance': results['metadatas'][0][i].get('importance', 0.5),
                        'timestamp': results['metadatas'][0][i].get('timestamp', ''),
                        'topics': json.loads(results['metadatas'][0][i].get('topics', '[]')),
                        'distance': results['distances'][0][i] if 'distances' in results else 0.0
                    }
                    
                    # Add user preferences if present
                    if 'user_preferences' in results['metadatas'][0][i]:
                        memory['user_preferences'] = json.loads(results['metadatas'][0][i]['user_preferences'])
                    
                    memories.append(memory)
                
                print(f"[VectorMemoryService] Found {len(memories)} relevant memories for: {query[:50]}")
            
            return memories
            
        except Exception as e:
            print(f"[VectorMemoryService] Search error: {e}")
            return []
    
    def get_all_memories(self) -> List[Dict]:
        """Get all memories from the collection"""
        try:
            results = self.collection.get()
            
            memories = []
            if results['ids']:
                for i, memory_id in enumerate(results['ids']):
                    memory = {
                        'id': memory_id,
                        'summary': results['documents'][i],
                        'importance': results['metadatas'][i].get('importance', 0.5),
                        'timestamp': results['metadatas'][i].get('timestamp', ''),
                        'topics': json.loads(results['metadatas'][i].get('topics', '[]'))
                    }
                    memories.append(memory)
            
            return memories
        except Exception as e:
            print(f"[VectorMemoryService] Error getting memories: {e}")
            return []
    
    def clear_memories(self):
        """Clear all memories (for testing)"""
        try:
            self.chroma_client.delete_collection(name=self.collection_name)
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Agent episodic memories with semantic search"}
            )
            print("[VectorMemoryService] All memories cleared")
        except Exception as e:
            print(f"[VectorMemoryService] Error clearing memories: {e}")
    
    def get_memory_count(self) -> int:
        """Get total number of memories"""
        try:
            return self.collection.count()
        except:
            return 0

