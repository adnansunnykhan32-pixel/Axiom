"""
Vector Memory Module
====================
Uses ChromaDB to store conversation messages as vectors (embeddings).
This enables semantic search — finding related concepts even with different words.
"""

import chromadb
from typing import List, Dict
import os


class VectorMemory:
    """
    A vector-based memory store using ChromaDB.
    
    Each message is converted to a vector embedding and stored.
    We can then search for semantically similar messages.
    """
    
    def __init__(self, collection_name: str = "conversations"):
        """
        Initialize the vector memory.
        
        Args:
            collection_name: Name of the ChromaDB collection.
        """
        # Create data directory for ChromaDB
        persist_dir = "data/chromadb"
        os.makedirs(persist_dir, exist_ok=True)
        
        # Initialize ChromaDB client (new API for ChromaDB 1.5+)
        self.client = chromadb.PersistentClient(path=persist_dir)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )
        
        print(f"[VectorMemory] Collection '{collection_name}' ready")
    
    def add_message(self, message_id: str, content: str, metadata: Dict = None) -> None:
        """
        Add a message to the vector store.
        
        Args:
            message_id: Unique ID for this message.
            content: The message text.
            metadata: Optional dict with extra info (role, conversation_id, etc.)
        """
        self.collection.add(
            ids=[message_id],
            documents=[content],
            metadatas=[metadata or {}]
        )
        print(f"[VectorMemory] Added message: {content[:40]}...")
    
    def search(self, query: str, n_results: int = 3) -> List[Dict]:
        """
        Search for semantically similar messages.
        
        Args:
            query: The search text.
            n_results: How many results to return.
            
        Returns:
            List of matching messages with similarity scores.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        matches = []
        for i in range(len(results["ids"][0])):
            matches.append({
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })
        
        return matches
    
    def get_collection_count(self) -> int:
        """Return total number of messages in vector store."""
        return self.collection.count()


# Default instance
vector_memory = VectorMemory()