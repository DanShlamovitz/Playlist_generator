import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List

class EmbeddingModel:
    def __init__(self, model_name: str):
        """
        Initialize the embedding model.
        
        Args:
            model_name (str): Name of the sentence transformer model to use
        """
        self.model = SentenceTransformer(model_name)

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Get embedding for a single text string.
        
        Args:
            text (str): Text to embed
            
        Returns:
            np.ndarray: Embedding vector
        """
        embedding = self.model.encode([text])
        return np.array(embedding).astype('float32')

    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Get embeddings for multiple texts.
        
        Args:
            texts (List[str]): List of texts to embed
            
        Returns:
            np.ndarray: Matrix of embedding vectors
        """
        embeddings = self.model.encode(texts)
        return np.array(embeddings).astype('float32')

    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by this model."""
        return self.model.get_sentence_embedding_dimension() 