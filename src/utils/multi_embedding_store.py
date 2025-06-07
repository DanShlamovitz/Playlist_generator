"""
Module for managing multiple FAISS indices, one for each field in the data.
"""
import os
import faiss
import numpy as np
from typing import List, Dict, Any, Optional
import pickle
from src.models.embedding_model import LocalEmbeddingModel
from src.config import EMBEDDING_MODEL_NAME, FAISS_MULTI_VECTOR_PATH

class MultiEmbeddingStore:
    def __init__(self):
        self.embedding_model = LocalEmbeddingModel(EMBEDDING_MODEL_NAME)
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
        self.songs = []  # Store all songs data
        self.field_embeddings = {}  # Store embeddings per field
        
        # Create the multi-vector directory if it doesn't exist
        os.makedirs(FAISS_MULTI_VECTOR_PATH, exist_ok=True)
        
        # Try to load existing data
        self.load_all_vector_stores()

    def create_all_vector_stores(self): 
        """
        Create all FAISS indices and metadata for each field.
        Call this once before preprocessing data.
        """
        print("Creating all vector stores...")

        for key in self.keys: 
            print(f"Creating vector store for field: {key}")
            
            index = faiss.IndexFlatIP(self.embedding_model.embedding_dimension)
            metadata = []
            
            self.indices[key] = index
            self.metadata[key] = metadata
            self.field_embeddings[key] = []
            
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
        """
        # Store the complete song data
        song_data = {
            "song_name": json_data.get("song_name", "unknown"),
            "artist_name": json_data.get("artist_name", "unknown"),
            "data": json_data
        }
        self.songs.append(song_data)
        song_index = len(self.songs) - 1
        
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
            
            # Add to field-specific index and metadata
            self.indices[key].add(embedding_reshaped)
            self.metadata[key].append(song_index)  # Store reference to song index
            self.field_embeddings[key].append(embedding)  # Store embedding for this field
        
        # Save data to disk after insertion
        self.save_all_vector_stores()
    
    def k_nearest_songs(self, vector, field, k):
        vector = (vector / np.linalg.norm(vector)).reshape(1, -1).astype('float32')
        cos_similarities, indexes = self.indices[field].search(vector, k)
        print(f"Field: {field}, indexes: {indexes}")
        
        songs = []
        song_names = []
        valid_similarities = []
        
        for i, idx in enumerate(indexes[0]):
            if idx != -1 and idx < len(self.metadata[field]):
                song_idx = self.metadata[field][idx]
                if song_idx < len(self.songs):
                    songs.append(self.field_embeddings[field][idx])
                    song_names.append(self.songs[song_idx]["song_name"])
                    valid_similarities.append(cos_similarities[0][i])
        
        # Fill remaining slots if needed
        while len(songs) < k:
            if len(self.field_embeddings[field]) > 0:
                songs.append(np.zeros_like(self.field_embeddings[field][0]))
            else:
                songs.append(np.zeros(self.embedding_model.embedding_dimension))
            song_names.append("Not a song")
            valid_similarities.append(0.0)

        return songs, song_names, valid_similarities
    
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
        songs, song_names, valid_similarities = self.k_nearest_songs(best_field_query, best_field, k)
        for field in self.keys:
            field_query = full_query[field]
            field_query = self.embedding_model.get_embedding(field_query)
            total_scores += self.assign_scores(songs, field_query, full_query[f"{field}_importance"])

        # Sort song names by their corresponding total scores
        sorted_pairs = sorted(zip(total_scores, song_names), key=lambda x: x[0], reverse=True)
        sorted_song_names = [song_name for _, song_name in sorted_pairs]
        sorted_scores = [score for score, _ in sorted_pairs]

        return sorted_song_names, sorted_scores

    def save_all_vector_stores(self):
        """Save all FAISS indices and metadata to disk"""
        print("Saving all vector stores...")
        
        for key in self.keys:
            if key in self.indices:
                # Save FAISS index
                path_index = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".index")
                faiss.write_index(self.indices[key], path_index)
                
                # Save metadata
                path_metadata = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".pkl")
                with open(path_metadata, 'wb') as f:
                    pickle.dump(self.metadata[key], f)
                
                # Save field embeddings
                path_embeddings = os.path.join(FAISS_MULTI_VECTOR_PATH, key + "_embeddings.pkl")
                with open(path_embeddings, 'wb') as f:
                    pickle.dump(self.field_embeddings[key], f)
        
        # Save songs data
        path_songs = os.path.join(FAISS_MULTI_VECTOR_PATH, "songs.pkl")
        with open(path_songs, 'wb') as f:
            pickle.dump(self.songs, f)
        
        print("All vector stores saved successfully!")

    def load_all_vector_stores(self):
        """Load all FAISS indices and metadata from disk if they exist"""
        try:
            # Load songs data
            path_songs = os.path.join(FAISS_MULTI_VECTOR_PATH, "songs.pkl")
            if os.path.exists(path_songs):
                with open(path_songs, 'rb') as f:
                    self.songs = pickle.load(f)
                print(f"Loaded {len(self.songs)} songs")
            
            # Load indices and metadata for each field
            for key in self.keys:
                path_index = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".index")
                path_metadata = os.path.join(FAISS_MULTI_VECTOR_PATH, key + ".pkl")
                path_embeddings = os.path.join(FAISS_MULTI_VECTOR_PATH, key + "_embeddings.pkl")
                
                if os.path.exists(path_index) and os.path.exists(path_metadata):
                    # Load FAISS index
                    self.indices[key] = faiss.read_index(path_index)
                    
                    # Load metadata
                    with open(path_metadata, 'rb') as f:
                        self.metadata[key] = pickle.load(f)
                    
                    # Load field embeddings
                    if os.path.exists(path_embeddings):
                        with open(path_embeddings, 'rb') as f:
                            self.field_embeddings[key] = pickle.load(f)
                    else:
                        self.field_embeddings[key] = []
                    
                    print(f"Loaded {key}: {self.indices[key].ntotal} vectors")
                else:
                    # Initialize empty if files don't exist
                    self.indices[key] = faiss.IndexFlatIP(self.embedding_model.embedding_dimension)
                    self.metadata[key] = []
                    self.field_embeddings[key] = []
            
            print("Vector stores loaded successfully!")
            
        except Exception as e:
            print(f"Error loading vector stores: {e}")
            print("Initializing empty vector stores...")
            self.create_all_vector_stores()