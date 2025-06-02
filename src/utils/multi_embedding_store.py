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
        self.embeddings = []
        
        # Create the multi-vector directory if it doesn't exist
        os.makedirs(FAISS_MULTI_VECTOR_PATH, exist_ok=True)

    def create_all_vector_stores(self): 
        """
        Create all FAISS indices and metadata for each field.
        Call this once before preprocessing data.
        """
        print("Creating all vector stores...")

        self.metadata["song_name"] = []
        for key in self.keys: 
            print(f"Creating vector store for field: {key}")
            
            index = faiss.IndexFlatIP(self.embedding_model.embedding_dimension)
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
            embedding = embedding / np.linalg.norm(embedding)
            embedding_reshaped = embedding.reshape(1, -1)
            self.indices[key].add(embedding_reshaped)
            self.metadata[key].append(json_data.get(key))
            self.metadata["song_name"].append(json_data.get("song_name"))
            self.embeddings.append(embedding)
    
    def k_nearest_songs(self, vector, field, k):
        vector = (vector / np.linalg.norm(vector)).reshape(1, -1).astype('float32')
        cos_similarities, indexes = self.indices[field].search(vector, k)
        print(f"indexes: \n\n{indexes}\n\n")
        songs =  [self.embeddings[i] for i in indexes[0] if i != -1]
        song_names = [self.metadata["song_name"][i] for i in indexes[0] if i != -1]
        cos_similarities = [sim for i, sim in zip(indexes[0], cos_similarities[0]) if i != -1]

        while len(songs) < k:
            songs.append(np.zeros_like(self.embeddings[0]))
            song_names.append("Not a song")
            cos_similarities.append(0.0)

        return songs, song_names
    
    def assign_scores(self, songs, query, weight, cos_similarities=None):
        scores = []
        if cos_similarities != None:
            for x in cos_similarities:
                scores.append(x * weight)
            return scores

        query = query / np.linalg.norm(query)
        for song in songs:
            cos_similarity = np.dot(song.flatten(), query.flatten())
            score = cos_similarity * weight
            scores.append(score)
        return np.array(scores)
    
    def get_field_ranks(self, full_query):
        importances = []
        fields = []
        for field in self.keys:
            field_importance = f"{field}_importance"
            importance = full_query[field_importance]
            fields.append(field)
            importances.append(importance)
        
        fields_by_importance = [field for _, field in sorted(zip(importances, fields), reverse=True)]
        return fields_by_importance

    #despues hacer lo de la recursividad
    def get_k_best_songs(self, full_query, k):
        total_scores = np.zeros(k)
        best_field = self.get_field_ranks(full_query)[0]
        best_field_query = full_query[best_field]
        print(f"Best Field Query: {best_field_query}")
        best_field_query = self.embedding_model.get_embedding(best_field_query)
        songs, song_names = self.k_nearest_songs(best_field_query, best_field, k)
        for field in self.keys:
            field_query = full_query[field]
            field_query = self.embedding_model.get_embedding(field_query)
            total_scores += self.assign_scores(songs, field_query, full_query[f"{field}_importance"])

        total_scores = list(total_scores)
        sorted_pairs = sorted(zip(total_scores, songs), key=lambda x: x[0], reverse=True)
        sorted_songs = [song for _, song in sorted_pairs]

        sorted_pairs = sorted(zip(total_scores, song_names), key=lambda x: x[0], reverse=True)
        sorted_song_names = [song for _, song in sorted_pairs]

        return sorted_songs, sorted_song_names