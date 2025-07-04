"""
Module for managing multiple FAISS indices, one for each field in the data.
"""
import os
import faiss
import numpy as np
from typing import List, Dict, Any, Optional
import pickle
from src.models.embedding_model import LocalEmbeddingModel, AzureEmbeddingModel
from src.config import EMBEDDING_MODEL_NAME, FAISS_MULTI_VECTOR_PATH
from dotenv import load_dotenv

load_dotenv()
EMBEDDING_DEPLOYMENT = os.getenv('EMBEDDING_DEPLOYMENT')
class MultiEmbeddingStore:
    def __init__(self, load_existing: bool = True, emb=None):
        if emb: self.embedding_model = emb
        else: self.embedding_model = AzureEmbeddingModel(EMBEDDING_DEPLOYMENT)
        self.fields = [
            "artist_name", "artist_genre", "time_period", "mood",
            "message", "language", "locale_or_culture", "circumstance",
            "length", "instrumental", "avoid",
        ]
        self.faiss_indices_by_field = {field : [] for field in self.fields}
        self.song_embeddings_by_field = {field : [] for field in self.fields}

        if load_existing:
            self._load_preprocessed_data()
    
    def insert_all_songs(self, all_analyzed_songs):
        print(f"All analyzed songs:\n\nall_analyzed_songs")
        for song in all_analyzed_songs:
            print(f"\n\n------- CANCION ANALIZADA, HACIENDO LOS EMBEDDINGS E INSERTANDO LOS CAMPOS -----------------\n\n{song}")
            for field in self.fields:
                field_embedding = self.embedding_model.get_embedding(song[field])
                self.song_embeddings_by_field[field].append(field_embedding)
        
        self.song_data_by_id = dict(zip(list(range(len(all_analyzed_songs))), all_analyzed_songs)) # dictionary with all the song info by id

        for field in self.fields:
            all_field_embeddings = np.vstack(self.song_embeddings_by_field[field]).astype('float32') # all of the song's embeddings for one field
            faiss.normalize_L2(all_field_embeddings)
            field_index = faiss.IndexFlatIP(self.embedding_model.embedding_dimension)
            field_index.add(all_field_embeddings)
            self.faiss_indices_by_field[field] = field_index

    def save_preprocessed_data(self, output_dir=FAISS_MULTI_VECTOR_PATH):
        os.makedirs(output_dir, exist_ok=True)

        # Save FAISS indices
        for field, index in self.faiss_indices_by_field.items():
            faiss.write_index(index, os.path.join(output_dir, f"{field}.index"))

        # Save embeddings and metadata with pickle
        with open(os.path.join(output_dir, "song_embeddings.pkl"), "wb") as f:
            pickle.dump(self.song_embeddings_by_field, f)
        
        with open(os.path.join(output_dir, "song_data_by_id.pkl"), "wb") as f:
            pickle.dump(self.song_data_by_id, f)

    def _load_preprocessed_data(self, input_dir=FAISS_MULTI_VECTOR_PATH):
        for field in self.fields:
            index_path = os.path.join(input_dir, f"{field}.index")
            if os.path.exists(index_path):
                self.faiss_indices_by_field[field] = faiss.read_index(index_path)
            else:
                print(f"[Warning] Index for field {field} not found.")

        with open(os.path.join(input_dir, "song_embeddings.pkl"), "rb") as f:
            self.song_embeddings_by_field = pickle.load(f)
        
        with open(os.path.join(input_dir, "song_data_by_id.pkl"), "rb") as f:
            self.song_data_by_id = pickle.load(f)

    def k_nearest_songs(self, query, field, k):
        faiss.normalize_L2(query)
        Distances, Indices = self.faiss_indices_by_field[field].search(query, k)
        return Distances, Indices[0]
    
    def assign_scores(self, songs, query, weight, cos_similarities=None):
        scores = []
        if cos_similarities != None:
            for x in cos_similarities:
                scores.append(x * weight)
            return scores

        faiss.normalize_L2(query)
        for song in songs:
            cos_similarity = np.dot(song.flatten(), query.flatten())
            score = cos_similarity * weight
            scores.append(score)
        return np.array(scores)
    
    def calculate_cosine_similarities_for_visualization(self, enriched_query):
        """
        Calculate cosine similarities between query embeddings and all song embeddings for each field.
        Only includes fields that are considered relevant (importance > 3).
        Returns a dictionary with field names as keys and lists of (song_name, cosine_similarity) tuples as values.
        """
        similarities_by_field = {}
        
        # Get relevant fields (importance > 3)
        relevant_fields = []
        for field in self.fields:
            if enriched_query.get(f"{field}_importance", 0) > 3:
                relevant_fields.append(field)
        
        for field in relevant_fields:
            if field in enriched_query:
                # Get query embedding for this field
                query_embedding = self.embedding_model.get_embedding(enriched_query[field]).astype("float32").reshape(1, -1)
                faiss.normalize_L2(query_embedding)
                
                # Calculate cosine similarities with all songs for this field
                field_similarities = []
                print(f"\n\nSong data by id: {self.song_data_by_id}\n\n")
                for song_id, song_data in self.song_data_by_id.items():
                    song_embedding = self.song_embeddings_by_field[field][song_id]
                    faiss.normalize_L2(song_embedding.reshape(1, -1))
                    
                    # Calculate cosine similarity
                    cos_similarity = np.dot(song_embedding.flatten(), query_embedding.flatten())
                    field_similarities.append((song_data["song_name"], cos_similarity))
                
                # Sort by cosine similarity (descending)
                field_similarities.sort(key=lambda x: x[1], reverse=True)
                similarities_by_field[field] = field_similarities
        
        return similarities_by_field
    
    def get_k_best_songs(self, enriched_query, k):
        total_scores = np.zeros(k)
        # Define what the relevant fields are for our query
        relevant_fields = []
        for field in self.fields:
            if enriched_query[f"{field}_importance"] > 3:
                specificity = enriched_query[f"{field}_specificity"]
                relevant_fields.append((field, specificity))

        # Order the relevant fields by specificity
        relevant_fields = sorted(relevant_fields, key=lambda x: x[1], reverse=True)
        print(f"Los campos relevantes son:\n\n{relevant_fields}")

        # Search for the k best songs in the most specific field
        most_specific_field = relevant_fields[0][0]
        most_specific_field_query = self.embedding_model.get_embedding(enriched_query[f"{most_specific_field}"]).astype("float32").reshape(1, -1)

        index = self.faiss_indices_by_field[most_specific_field]
        print("Index dim :", index.d)                       # <-- FAISS dimension
        print("query shape :", most_specific_field_query.shape)

        distances, best_song_indices = self.k_nearest_songs(most_specific_field_query, most_specific_field, k)
        song_embeddings_most_specific_field = [self.song_embeddings_by_field[most_specific_field][i] for i in best_song_indices]
        
        # Assign initial scores for the songs
        total_scores += self.assign_scores(song_embeddings_most_specific_field, most_specific_field_query, enriched_query[f"{most_specific_field}_importance"])
        
        # Update scores based on the rest of the relevant fields
        for field, _ in relevant_fields[1:]:
            query = self.embedding_model.get_embedding(enriched_query[f"{field}"]).astype("float32").reshape(1, -1)
            song_embeddings_this_field = [self.song_embeddings_by_field[field][i] for i in best_song_indices]
            if field == "avoid": # Penalize songs if they resemble what should be avoided
                total_scores -= self.assign_scores(song_embeddings_this_field, query, enriched_query[f"{field}_importance"])
            else:
                total_scores += self.assign_scores(song_embeddings_this_field, query, enriched_query[f"{field}_importance"])
        

        best_songs_by_name = [self.song_data_by_id[i]["song_name"] for i in best_song_indices]
        song_score_pairs = list(zip(best_songs_by_name, total_scores))
        sorted_song_score_pairs = sorted(song_score_pairs, key=lambda x: x[1], reverse=True)
        sorted_best_songs_by_name, sorted_scores = zip(*sorted_song_score_pairs)
        print(f"Mejores canciones: {sorted_best_songs_by_name}\nPuntajes: {sorted_scores}")
        return sorted_best_songs_by_name