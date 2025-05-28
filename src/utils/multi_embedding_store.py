"""
Module for managing multiple FAISS indices, one for each field in the data.
"""
import os
import faiss
import numpy as np
from typing import List, Dict, Any, Optional
import pickle
from src.models.embedding_model import EmbeddingModel
from src.config import EMBEDDING_MODEL_NAME, FAISS_MULTI_VECTOR_PATH

class MultiEmbeddingStore:
    def __init__(self):
        self.embedding_model = EmbeddingModel(EMBEDDING_MODEL_NAME)
        self.keys = [
            "artist_name",
            "artist_genre",
            "time_period",
            "mood",
            "message",
            "language",
            "locale_or_culture",
            "circumstance",
            "length",
            "avoid"
        ]
        self.indices = {}
        self.metadata = {}
        
        # Create the multi-vector directory if it doesn't exist
        os.makedirs(FAISS_MULTI_VECTOR_PATH, exist_ok=True)

    def create_all_vector_stores(self): 
        """
        Create all FAISS indices and metadata for each field.
        Call this once before preprocessing data.
        """
        print("Creating all vector stores...")
        
        for key in self.keys: 
            print(f"Creating vector store for field: {key}")
            
            index = faiss.IndexFlatL2(self.embedding_model.embedding_dimension)
            metadata = []
            
            self.indices[key] = index
            self.metadata[key] = metadata
            
            # Save initial empty files
            path_index = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".index")
            path_metadata = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".pkl")
            
            faiss.write_index(index, path_index)
            with open(path_metadata, 'wb') as f:
                pickle.dump(metadata, f)
        
        print(f"Created {len(self.keys)} vector stores successfully!")
        
    def insert(self, json_data: Dict[str, Any]):
        """
        Insert a document into all FAISS indices.
        
        Args:
            json_data (Dict[str, Any]): Document to insert

        ACA DEBERÍAMOS VER EL TEMA DE LA PARTE RELACIOAL / BOOLEANA DESPUES
        """
        # Extract fields
        fields = {
            "artist_name": str(json_data.get("artist_name", "null")),
            "artist_genre": str(json_data.get("artist_genre", "null")),
            "time_period": str(json_data.get("time_period", "null")),
            "mood": str(json_data.get("mood", "null")),
            "message": str(json_data.get("message", "null")),
            "language": str(json_data.get("language", "null")),
            "locale_or_culture": str(json_data.get("locale_or_culture", "null")),
            "circumstance": str(json_data.get("circumstance", "null")),
            "length": str(json_data.get("length", "null")),
            "avoid": str(json_data.get("avoid", "null")),
        }

        # Insert each field into its corresponding index
        for key, field_value in fields.items():
            embedding = self.embedding_model.get_embedding(field_value)
            self.indices[key].add(embedding)
            self.metadata[key].append(json_data)


        

