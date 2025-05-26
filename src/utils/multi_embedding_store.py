"""
Module for managing multiple FAISS indices, one for each field in the data.
"""
import os
import faiss
import numpy as np
from typing import List, Dict, Any, Optional
import pickle
from src.models.embedding_model import EmbeddingModel

class MultiEmbeddingStore:
    """
    A vector store that maintains separate FAISS indices for each field.
    Each field has its own independent FAISS database.
    When searching, it combines results from relevant field indices.
    """
    
    # Define the fields that we know exist in our indices
    VALID_FIELDS = [
        'artist_name',
        'artist_genre',
        'year',
        'mood',
        'message',
        'thinking',
        'ammount_of_songs'
    ]
    
    # Define the fields that are specific to song metadata
    SONG_FIELDS = [
        'cancion',
        'artista',
        'album',
        'año'
    ]
    
    def __init__(self, base_path: str = 'data/indices'):
        """
        Initialize separate FAISS indices for each field.
        
        Args:
            base_path (str): Base path where to store the indices
        """
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)
        
        # Initialize embedding model
        self.embedding_model = EmbeddingModel()
        
        # Dictionary to store FAISS index for each field
        self.field_indices: Dict[str, faiss.Index] = {}
        
        # Dictionary to store metadata for each field
        self.field_metadata: Dict[str, List[Dict[str, Any]]] = {}
        
        # Set of known fields (will be populated as data is added)
        self.known_fields = set()
        
        # Try to load existing indices
        self.load_indices()
    
    def _ensure_field_index(self, field: str):
        """
        Ensure that an index exists for the given field.
        If it doesn't exist, create it.
        
        Args:
            field (str): Field name to ensure index for
        """
        if field not in self.field_indices:
            # Initialize new index for this field
            dimension = self.embedding_model.model.get_sentence_embedding_dimension()
            self.field_indices[field] = faiss.IndexFlatL2(dimension)
            self.field_metadata[field] = []
            self.known_fields.add(field)
            
    def insert(self, json_data: Dict[str, Any]):
        """
        Insert a document into the FAISS indices.
        Creates separate embeddings for each field.
        
        Args:
            json_data (Dict[str, Any]): Document to insert
        """
        # Process each field in the item
        for field, value in json_data.items():
            if value and isinstance(value, (str, int, float)):
                # Convert value to string and get embedding
                field_text = str(value)
                embedding = self.embedding_model.get_embedding(field_text)
                
                # Ensure index exists for this field
                self._ensure_field_index(field)
                
                # Add to this field's index
                self.field_indices[field].add(embedding)
                
                # Store metadata
                self.field_metadata[field].append(json_data)
        
        # Save updated indices and metadata
        self._save()
    
    def _print_song_details(self, song: Dict[str, Any], score: Optional[float] = None, index: Optional[int] = None):
        """Helper method to print song details consistently."""
        if index is not None:
            print(f"\n{index}.", end=" ")
            
        # Print basic song metadata
        for field in self.SONG_FIELDS:
            if field in song:
                print(f"{field.capitalize()}: {song.get(field, 'N/A')}")
            
        # Print field-specific metadata
        for field in self.VALID_FIELDS:
            if field in song and field not in ['thinking', 'ammount_of_songs']:
                print(f"{field}: {song.get(field, 'N/A')}")
                
        # Print similarity score if provided
        if score is not None:
            print(f"Similitud: {score:.4f}")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents across all field indices.
        Prints the results and returns the k most similar songs.
        
        Args:
            query (str): The search query
            k (int): Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of similar documents with their metadata
        """
        print(f"\nBuscando canciones similares a: '{query}'")
        print("-" * 50)
        
        # Convert the query string into a structured query using only valid fields
        structured_query = {field: query for field in self.VALID_FIELDS}
        
        # Track scores for each field
        field_results: Dict[str, List[tuple]] = {}
        
        # Only search in fields that exist in our indices
        valid_fields = [f for f in structured_query.keys() if f in self.known_fields]
        
        if not valid_fields:
            print("No se encontraron resultados.")
            return []
        
        print("\nResultados por campo:")
        print("-" * 50)
        
        # Search in each valid field's index
        for field in valid_fields:
            print(f"\nCampo: {field}")
            print("-" * 20)
            
            # Get embedding for this field's query value
            field_text = str(structured_query[field])
            embedding = self.embedding_model.get_embedding(field_text)
            
            # Search in this field's index
            D, I = self.field_indices[field].search(embedding, k)
            
            # Store results for this field
            field_results[field] = list(zip(D[0], I[0]))
            
            # Print results for this field
            for i, (score, idx) in enumerate(field_results[field], 1):
                song = self.field_metadata[field][idx]
                self._print_song_details(song, -score, i)  # Convert distance back to similarity
        
        # Combine scores across fields
        combined_scores: Dict[int, List[float]] = {}
        
        # Collect scores for each item
        for field, results in field_results.items():
            for score, idx in results:
                if idx not in combined_scores:
                    combined_scores[idx] = []
                combined_scores[idx].append(-score)  # Convert distance to similarity
        
        # Calculate mean scores and sort
        mean_scores = [
            (np.mean(scores), idx) 
            for idx, scores in combined_scores.items()
        ]
        mean_scores.sort(reverse=True)  # Sort by highest similarity
        
        # Get top k results
        results = []
        print(f"\nResultados combinados (Top {k} canciones más similares):")
        print("-" * 50)
        
        for i, (score, idx) in enumerate(mean_scores[:k], 1):
            # Get song data from first valid field's metadata
            song = self.field_metadata[valid_fields[0]][idx]
            results.append(song)
            
            # Print song details with combined score
            self._print_song_details(song, score, i)
        
        print("\n" + "-" * 50)
        return results
    
    def _save(self):
        """Save the current state of all indices and metadata."""
        for field in self.known_fields:
            # Save FAISS index
            index_path = os.path.join(self.base_path, f'{field}.index')
            faiss.write_index(self.field_indices[field], index_path)
            
            # Save metadata
            metadata_path = os.path.join(self.base_path, f'{field}.pkl')
            with open(metadata_path, 'wb') as f:
                pickle.dump(self.field_metadata[field], f)
    
    def load_indices(self):
        """Load all saved field indices and their metadata."""
        # Find all .index files in the base path
        for filename in os.listdir(self.base_path):
            if filename.endswith('.index'):
                field = filename[:-6]  # Remove .index extension
                index_path = os.path.join(self.base_path, filename)
                metadata_path = os.path.join(self.base_path, f'{field}.pkl')
                
                if os.path.exists(metadata_path):
                    # Load index and metadata
                    self.field_indices[field] = faiss.read_index(index_path)
                    with open(metadata_path, 'rb') as f:
                        self.field_metadata[field] = pickle.load(f)
                    self.known_fields.add(field) 