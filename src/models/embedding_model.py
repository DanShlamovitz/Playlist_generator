from abc import ABC, abstractmethod
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import Union, List
import os
import httpx
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class EmbeddingModel(ABC):
    """Abstract base class for embedding models."""
    
    @property
    @abstractmethod
    def embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by this model."""
        pass
    
    @abstractmethod
    def get_embedding(self, text: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """Get embeddings for a text or list of texts."""
        pass
    
    @abstractmethod
    async def get_embedding_async(self, text: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """Async version of get_embedding."""
        pass


class LocalEmbeddingModel(EmbeddingModel):
    """Local sentence-transformers embedding model implementation."""
    
    def __init__(self, model_name: str = None):
        """
        Initialize the local embedding model.
        
        Args:
            model_name (str): Name of the sentence transformer model to use
        """
        if model_name is None:
            model_name = os.getenv('EMBEDDING_MODEL_NAME', 'all-MiniLM-L6-v2')
        
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        print(f"🟢 Using local embedding model: {model_name}")
    
    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by this model."""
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
    
    async def get_embedding_async(self, text: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """
        Async version of get_embedding. For local models, this just calls the sync version.
        
        Args:
            text (str or List[str]): Text or list of texts to get embeddings for
            normalize (bool): Whether to normalize the embeddings (default: True)
            
        Returns:
            np.ndarray: Array of embeddings
        """
        return self.get_embedding(text, normalize)


class AzureEmbeddingModel(EmbeddingModel):
    """Azure OpenAI embedding model implementation."""
    
    def __init__(self, deployment_name: str = None):
        """
        Initialize the Azure OpenAI embedding model.
        
        Args:
            deployment_name (str): Name of the deployment in Azure OpenAI
        """
        self.azure_endpoint = os.getenv('EMBEDDING_ENDPOINT')
        self.azure_api_key = os.getenv('EMBEDDING_API_KEY')
        self.azure_api_version = '2024-02-15-preview'
        self.deployment_name = deployment_name or os.getenv('EMBEDDING_DEPLOYMENT')
        
        if not self.azure_endpoint or not self.azure_api_key:
            raise ValueError(
                "Azure OpenAI endpoint and API key are required. "
                "Set EMBEDDING_ENDPOINT and EMBEDDING_API_KEY environment variables."
            )
        
        # For Azure OpenAI embeddings, we'll use the standard dimension
        self._embedding_dimension = 1536  # Standard for text-embedding-ada-002
        
        print(f"🔵 Using Azure OpenAI Embedding: {self.deployment_name}")
        print(f"   Endpoint: {self.azure_endpoint}")
    
    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by this model."""
        return self._embedding_dimension
    
    async def _get_azure_embedding_async(self, texts: List[str], normalize: bool = True) -> np.ndarray:
        """
        Get embeddings from Azure OpenAI endpoint asynchronously.
        
        Args:
            texts (List[str]): List of texts to embed
            normalize (bool): Whether to normalize the embeddings (default: True)
            
        Returns:
            np.ndarray: Array of embeddings
        """
        url = f"{self.azure_endpoint}/openai/deployments/{self.deployment_name}/embeddings"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.azure_api_key
        }
        
        # Azure OpenAI expects a single string for input, not a list
        if len(texts) == 1:
            payload = {
                "input": texts[0]
            }
        else:
            payload = {
                "input": texts
            }
        
        params = {
            "api-version": self.azure_api_version
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=payload,
                    params=params
                )
                response.raise_for_status()
                
                result = response.json()
                
                # Extract embeddings from Azure OpenAI response
                if len(texts) == 1:
                    embeddings = [result["data"][0]["embedding"]]
                else:
                    embeddings = [item["embedding"] for item in result["data"]]
                
                # Convert to numpy array
                embeddings_array = np.array(embeddings, dtype=np.float32)
                
                # Apply normalization if requested
                if normalize:
                    embeddings_array = embeddings_array / np.linalg.norm(embeddings_array, axis=1, keepdims=True)
                
                return embeddings_array
                
        except Exception as e:
            print(f"Error getting embeddings from Azure OpenAI: {str(e)}")
            raise
    
    def _get_azure_embedding_sync(self, texts: List[str], normalize: bool = True) -> np.ndarray:
        """
        Synchronous wrapper for Azure OpenAI embedding calls.
        
        Args:
            texts (List[str]): List of texts to embed
            normalize (bool): Whether to normalize the embeddings (default: True)
            
        Returns:
            np.ndarray: Array of embeddings
        """
        try:
            # Try to get current event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If loop is already running, create a new one in a thread
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, self._get_azure_embedding_async(texts, normalize))
                    return future.result()
            else:
                # Use the existing loop
                return loop.run_until_complete(self._get_azure_embedding_async(texts, normalize))
        except RuntimeError:
            # No event loop, create a new one
            return asyncio.run(self._get_azure_embedding_async(texts, normalize))
    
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
        
        # Get embeddings with normalization handled internally (same as sentence-transformers)
        embeddings = self._get_azure_embedding_sync(text, normalize)
        
        # Ensure same shape behavior as sentence-transformers
        if len(text) == 1:
            return embeddings.reshape(1, -1)
        
        return embeddings
    
    async def get_embedding_async(self, text: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """
        Async version of get_embedding for better performance with Azure OpenAI.
        
        Args:
            text (str or List[str]): Text or list of texts to get embeddings for
            normalize (bool): Whether to normalize the embeddings (default: True)
            
        Returns:
            np.ndarray: Array of embeddings
        """
        if isinstance(text, str):
            text = [text]
        
        # Get embeddings with normalization handled internally (same as sentence-transformers)
        embeddings = await self._get_azure_embedding_async(text, normalize)
        
        # Ensure same shape behavior as sentence-transformers
        if len(text) == 1:
            return embeddings.reshape(1, -1)
        
        return embeddings 