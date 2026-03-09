"""
Embedding Generator - Creates vector embeddings for semantic search
"""

from typing import List
from loguru import logger

try:
    from sentence_transformers import SentenceTransformer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False


class EmbeddingGenerator:
    """
    Generates embeddings for text using sentence-transformers
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize embedding model"""
        logger.info(f"Initializing Embedding Generator: {self.model_name}")
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self.model = SentenceTransformer(self.model_name)
                logger.info("Sentence Transformer model loaded")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                self.model = None
        else:
            logger.warning("sentence-transformers not available, using fallback")
        
        self._initialized = True
    
    async def generate(self, text: str) -> List[float]:
        """Generate embedding for text"""
        
        if self.model:
            try:
                embedding = self.model.encode(text, convert_to_list=True)
                return embedding
            except Exception as e:
                logger.error(f"Error generating embedding: {e}")
                return self._fallback_embedding(text)
        else:
            return self._fallback_embedding(text)
    
    async def generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        
        if self.model:
            try:
                embeddings = self.model.encode(texts, convert_to_list=True)
                return embeddings
            except Exception as e:
                logger.error(f"Error generating batch embeddings: {e}")
                return [self._fallback_embedding(text) for text in texts]
        else:
            return [self._fallback_embedding(text) for text in texts]
    
    def _fallback_embedding(self, text: str) -> List[float]:
        """
        Simple fallback embedding based on character frequencies
        This is a very basic approach - only for when transformers aren't available
        """
        import hashlib
        
        # Create a simple hash-based embedding
        hash_object = hashlib.sha256(text.encode())
        hash_hex = hash_object.hexdigest()
        
        # Convert to floats (384 dimensions to match default model)
        embedding = []
        for i in range(0, len(hash_hex), 2):
            byte_val = int(hash_hex[i:i+2], 16)
            embedding.append(float(byte_val) / 255.0)
        
        # Pad to 384 dimensions
        while len(embedding) < 384:
            embedding.append(0.0)
        
        return embedding[:384]
