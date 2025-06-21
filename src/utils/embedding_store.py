import os
import faiss
import pickle
import numpy as np
from typing import List, Dict, Any
from src.config import FAISS_INDEX_PATH, METADATA_PATH, EMBEDDING_MODEL_NAME
from src.models.embedding_model import EmbeddingModel

class EmbeddingStore:
    def __init__(self):
        """Initialize the embedding store with a separate embedding model."""
        self.embedding_model = EmbeddingModel(EMBEDDING_MODEL_NAME) #estamos uasndo la clase EmbeddingModel en vez de LocalEmbeddingModel
        self.index = None
        self.metadata = []
        self._load_or_create_index()

    def _load_or_create_index(self):
        """Load existing FAISS index or create a new one."""
        if os.path.exists(FAISS_INDEX_PATH):
            self.index = faiss.read_index(FAISS_INDEX_PATH)
            with open(METADATA_PATH, 'rb') as f:
                self.metadata = pickle.load(f)
        else:
            # Initialize with dimension from the embedding model
            self.index = faiss.IndexFlatL2(self.embedding_model.embedding_dimension)

    def insert(self, json_data: Dict[str, Any]):
        """
        Insert a document into the FAISS index.
        
        Args:
            json_data (Dict[str, Any]): Document to insert
        """
        # Concatenate fields for embedding
        fields = [
            str(json_data.get("artist_name", "")),
            str(json_data.get("artist_genre", "")),
            str(json_data.get("time_period", "")),
            str(json_data.get("mood", "")),
            str(json_data.get("message", "")),
            
        ]
        text_to_embed = " ".join(fields)

        # Get embedding and add to index
        embedding = self.embedding_model.get_embedding(text_to_embed)
        self.index.add(embedding)
        self.metadata.append(json_data)

        # Save updated index and metadata
        self._save()

    def _save(self):
        """Save the current state of the index and metadata."""
        faiss.write_index(self.index, FAISS_INDEX_PATH)
        with open(METADATA_PATH, 'wb') as f:
            pickle.dump(self.metadata, f)

    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents in the index.
        
        Args:
            query (str): The search query
            k (int): Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of similar documents with their metadata
        """
        query_embedding = self.embedding_model.get_embedding(query)
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for idx in indices[0]:
            if idx != -1 and idx < len(self.metadata):  # -1 indicates no match found
                results.append(self.metadata[idx])
        
        return results 