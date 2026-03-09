"""
Memory Manager - Handles short-term and long-term memory storage
Uses vector databases for semantic search
"""

import os
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
import pickle

try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

try:
    import faiss
    import numpy as np
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

from embeddings import EmbeddingGenerator


class MemoryManager:
    """
    Manages agent memory with short-term and long-term storage
    """
    
    def __init__(self, storage_type: str = "chromadb"):
        self.storage_type = storage_type
        self.embedding_generator = EmbeddingGenerator()
        
        # Short-term memory (in-memory)
        self.short_term_memory: List[Dict[str, Any]] = []
        self.max_short_term = 100
        
        # Long-term memory (persistent)
        self.long_term_storage = None
        self.memory_db_path = "memory/data"
        
        self._initialized = False
    
    async def initialize(self):
        """Initialize memory storage"""
        logger.info(f"Initializing Memory Manager with {self.storage_type}...")
        
        # Create memory directory
        os.makedirs(self.memory_db_path, exist_ok=True)
        
        # Initialize embedding generator
        await self.embedding_generator.initialize()
        
        # Initialize long-term storage
        if self.storage_type == "chromadb" and CHROMA_AVAILABLE:
            await self._initialize_chromadb()
        elif self.storage_type == "faiss" and FAISS_AVAILABLE:
            await self._initialize_faiss()
        else:
            logger.warning("Using fallback file-based storage")
            await self._initialize_fallback()
        
        self._initialized = True
        logger.info("Memory Manager initialized")
    
    def is_ready(self) -> bool:
        """Check if memory manager is ready"""
        return self._initialized
    
    async def store(self, memory: Dict[str, Any]):
        """
        Store a memory (both short-term and long-term)
        """
        
        # Add timestamp
        memory["timestamp"] = memory.get("timestamp", datetime.now().isoformat())
        memory["id"] = self._generate_id()
        
        # Store in short-term memory
        self.short_term_memory.append(memory)
        
        # Limit short-term memory size
        if len(self.short_term_memory) > self.max_short_term:
            self.short_term_memory = self.short_term_memory[-self.max_short_term:]
        
        # Store in long-term memory
        await self._store_long_term(memory)
        
        logger.debug(f"Stored memory: {memory.get('type', 'unknown')}")
    
    async def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search memories using semantic search
        """
        logger.info(f"Searching memory for: {query}")
        
        if self.storage_type == "chromadb" and CHROMA_AVAILABLE:
            results = await self._search_chromadb(query, limit)
        elif self.storage_type == "faiss" and FAISS_AVAILABLE:
            results = await self._search_faiss(query, limit)
        else:
            results = await self._search_fallback(query, limit)
        
        return results
    
    async def get_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent memories from short-term storage"""
        return self.short_term_memory[-limit:]
    
    async def get_by_type(self, memory_type: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get memories by type"""
        filtered = [m for m in self.short_term_memory if m.get("type") == memory_type]
        return filtered[-limit:]
    
    async def get_size(self) -> int:
        """Get total number of memories"""
        return len(self.short_term_memory)
    
    async def clear_short_term(self):
        """Clear short-term memory"""
        self.short_term_memory = []
        logger.info("Short-term memory cleared")
    
    # ChromaDB implementation
    async def _initialize_chromadb(self):
        """Initialize ChromaDB"""
        try:
            self.long_term_storage = chromadb.PersistentClient(
                path=self.memory_db_path,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Create or get collection
            self.collection = self.long_term_storage.get_or_create_collection(
                name="agent_memory",
                metadata={"description": "AI Virtual Engineer memory"}
            )
            
            logger.info("ChromaDB initialized")
        
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            await self._initialize_fallback()
    
    async def _store_long_term(self, memory: Dict[str, Any]):
        """Store memory in long-term storage"""
        
        try:
            # Generate embedding
            text_content = self._extract_text(memory)
            embedding = await self.embedding_generator.generate(text_content)
            
            if self.storage_type == "chromadb" and self.collection:
                # Store in ChromaDB
                self.collection.add(
                    embeddings=[embedding],
                    documents=[text_content],
                    metadatas=[{
                        "type": memory.get("type", "unknown"),
                        "timestamp": memory.get("timestamp", ""),
                        "data": json.dumps(memory)
                    }],
                    ids=[memory["id"]]
                )
            
            elif self.storage_type == "faiss":
                # Store in FAISS
                await self._add_to_faiss(embedding, memory)
            
            else:
                # Fallback storage
                await self._store_fallback(memory)
        
        except Exception as e:
            logger.error(f"Error storing long-term memory: {e}")
    
    async def _search_chromadb(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search using ChromaDB"""
        try:
            # Generate query embedding
            query_embedding = await self.embedding_generator.generate(query)
            
            # Search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit
            )
            
            # Parse results
            memories = []
            if results and results["metadatas"]:
                for metadata in results["metadatas"][0]:
                    try:
                        memory_data = json.loads(metadata.get("data", "{}"))
                        memories.append(memory_data)
                    except:
                        pass
            
            return memories
        
        except Exception as e:
            logger.error(f"ChromaDB search error: {e}")
            return []
    
    # FAISS implementation
    async def _initialize_faiss(self):
        """Initialize FAISS"""
        try:
            self.embedding_dim = 384  # sentence-transformers default
            self.faiss_index = faiss.IndexFlatL2(self.embedding_dim)
            self.faiss_memories = []
            
            # Load existing index if available
            index_path = os.path.join(self.memory_db_path, "faiss.index")
            data_path = os.path.join(self.memory_db_path, "faiss_data.pkl")
            
            if os.path.exists(index_path) and os.path.exists(data_path):
                self.faiss_index = faiss.read_index(index_path)
                with open(data_path, "rb") as f:
                    self.faiss_memories = pickle.load(f)
            
            logger.info("FAISS initialized")
        
        except Exception as e:
            logger.error(f"Failed to initialize FAISS: {e}")
            await self._initialize_fallback()
    
    async def _add_to_faiss(self, embedding: List[float], memory: Dict[str, Any]):
        """Add memory to FAISS index"""
        try:
            embedding_array = np.array([embedding]).astype('float32')
            self.faiss_index.add(embedding_array)
            self.faiss_memories.append(memory)
            
            # Save index periodically
            if len(self.faiss_memories) % 10 == 0:
                await self._save_faiss()
        
        except Exception as e:
            logger.error(f"Error adding to FAISS: {e}")
    
    async def _search_faiss(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search using FAISS"""
        try:
            query_embedding = await self.embedding_generator.generate(query)
            query_array = np.array([query_embedding]).astype('float32')
            
            # Search
            distances, indices = self.faiss_index.search(query_array, min(limit, len(self.faiss_memories)))
            
            # Return matching memories
            results = []
            for idx in indices[0]:
                if 0 <= idx < len(self.faiss_memories):
                    results.append(self.faiss_memories[idx])
            
            return results
        
        except Exception as e:
            logger.error(f"FAISS search error: {e}")
            return []
    
    async def _save_faiss(self):
        """Save FAISS index and data"""
        try:
            index_path = os.path.join(self.memory_db_path, "faiss.index")
            data_path = os.path.join(self.memory_db_path, "faiss_data.pkl")
            
            faiss.write_index(self.faiss_index, index_path)
            
            with open(data_path, "wb") as f:
                pickle.dump(self.faiss_memories, f)
        
        except Exception as e:
            logger.error(f"Error saving FAISS: {e}")
    
    # Fallback implementation (file-based)
    async def _initialize_fallback(self):
        """Initialize fallback storage"""
        self.storage_type = "fallback"
        self.fallback_file = os.path.join(self.memory_db_path, "memories.json")
        
        # Load existing memories
        if os.path.exists(self.fallback_file):
            try:
                with open(self.fallback_file, "r") as f:
                    self.fallback_memories = json.load(f)
            except:
                self.fallback_memories = []
        else:
            self.fallback_memories = []
        
        logger.info("Fallback storage initialized")
    
    async def _store_fallback(self, memory: Dict[str, Any]):
        """Store in fallback storage"""
        self.fallback_memories.append(memory)
        
        # Save to file periodically
        if len(self.fallback_memories) % 5 == 0:
            with open(self.fallback_file, "w") as f:
                json.dump(self.fallback_memories, f, indent=2)
    
    async def _search_fallback(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Simple keyword search for fallback"""
        query_lower = query.lower()
        
        results = []
        for memory in reversed(self.fallback_memories):
            text = self._extract_text(memory).lower()
            if query_lower in text:
                results.append(memory)
                if len(results) >= limit:
                    break
        
        return results
    
    def _extract_text(self, memory: Dict[str, Any]) -> str:
        """Extract searchable text from memory"""
        text_parts = []
        
        if "message" in memory:
            text_parts.append(memory["message"])
        if "response" in memory:
            text_parts.append(memory["response"])
        if "task" in memory:
            text_parts.append(memory["task"])
        if "reasoning" in memory:
            text_parts.append(memory["reasoning"])
        
        return " ".join(text_parts)
    
    def _generate_id(self) -> str:
        """Generate unique memory ID"""
        import hashlib
        import time
        
        unique_string = f"{time.time()}_{len(self.short_term_memory)}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:16]
    
    async def shutdown(self):
        """Shutdown and save state"""
        logger.info("Shutting down Memory Manager...")
        
        if self.storage_type == "faiss":
            await self._save_faiss()
        elif self.storage_type == "fallback":
            with open(self.fallback_file, "w") as f:
                json.dump(self.fallback_memories, f, indent=2)
        
        logger.info("Memory Manager shutdown complete")
