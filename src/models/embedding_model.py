from sentence_transformers import SentenceTransformer
import numpy as np
from typing import Union, List
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class EmbeddingModel:
    def __init__(self, model_name: str = None):
        """
        Initialize the embedding model.
        
        Args:
            model_name (str): Name of the sentence transformer model to use
        """
        if model_name is None:
            model_name = os.getenv('EMBEDDING_MODEL_NAME', 'all-MiniLM-L6-v2')
        
        self.model = SentenceTransformer(model_name)
    
    @property
    def embedding_dimension(self) -> int:
        """
        Get the dimension of the embeddings produced by this model.
        
        Returns:
            int: The embedding dimension
        """
        return self.model.get_sentence_embedding_dimension()
    
    def get_embedding(self, text: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """
        Get embeddings for a text or list of texts.
        
        Args:
            text (str or List[str]): Text or list of texts to get embeddings for
            normalize (bool): Whether to normalize the embeddings (default: True)
            
        Returns:
            np.ndarray: Array of embeddings
        """
        if isinstance(text, str):
            text = [text]
        
        embeddings = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=normalize
        )
        
        if len(text) == 1:
            return embeddings.reshape(1, -1)
        
        return embeddings 