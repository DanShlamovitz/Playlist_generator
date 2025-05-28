#!/usr/bin/env python3
import os
import sys
import asyncio
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv
import json
from datetime import datetime

# Add parent directory to Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from src.config import FAISS_INDEX_PATH
from src.utils.embedding_store import EmbeddingStore
from src.utils.multi_embedding_store import MultiEmbeddingStore
from src.agents.query_analyzer import QueryAnalyzer

async def find_similar_songs(query: str, k: int = 5) -> List[Dict[str, Any]]:
    """
    Find songs similar to the query in the FAISS index.
    
    Args:
        query (str): Search query describing the desired songs
        k (int): Number of similar songs to return
        
    Returns:
        List[Dict[str, Any]]: List of similar songs with their metadata
    """
    if not os.path.exists(FAISS_INDEX_PATH):
        print("Error: FAISS index not found. Please run preprocess_songs.py first.")
        return []
    
    # First, analyze the query
    query_analyzer = QueryAnalyzer()
    structured_query = await query_analyzer.analyze_query(query)
    
    # Convert structured query to search string
    search_text = " ".join([
        str(structured_query.get('artist_name', '')),
        str(structured_query.get('artist_genre', '')),
        str(structured_query.get('time_period', '')),
        str(structured_query.get('mood', '')),
        str(structured_query.get('message', '')),
        str(structured_query.get('circumstance', ''))
    ]).strip()

    print(search_text)
    
    
    embedding_store = EmbeddingStore()
    results = embedding_store.search(search_text, k)
    
    return results

async def main():
    """Main function to find and display similar songs."""
    parser = argparse.ArgumentParser(description="Find similar songs in the FAISS database")
    parser.add_argument("query", type=str, help="Search query describing the desired songs")
    parser.add_argument("--num-results", "-n", type=int, default=1, help="Number of similar songs to return")
    
    args = parser.parse_args()
    
    similar_songs = await find_similar_songs(args.query, args.num_results)


    print("\nCanciones similares encontradas:")
    for i, song in enumerate(similar_songs):
        print(f"""
                Resultado {i + 1}:
                Artist_name: {song.get('artist_name', 'Desconocido')}
                Artis_genre: {song.get('artist_genre', 'Desconocido')}
                Time_period: {song.get('time_period', 'Desconocido')}
                Mood: {song.get('mood', 'Desconocido')}
                Mensaje: {song.get('message', 'Desconocido')}
                Circunstace: {song.get('circumstance', 'error')}
                """)

if __name__ == "__main__":
    asyncio.run(main()) 