#!/usr/bin/env python3
import os
import sys
import asyncio
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv
import json
from datetime import datetime

# Load environment variables
load_dotenv()

from src.config import FAISS_INDEX_PATH
from src.utils.embedding_store import EmbeddingStore
from src.agents.query_analyzer import QueryAnalyzer
from src.utils.logging_config import setup_logger

# Configure logging
logger = setup_logger('similar_songs', 'search_results.log')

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
        str(structured_query.get('year', '')),
        str(structured_query.get('mood', '')),
        str(structured_query.get('message', '')),
    ]).strip()
    
    # Search using the structured query
    embedding_store = EmbeddingStore()
    results = embedding_store.search(search_text, k)
    
    # Log search results
    logger.info(f"""
            {'='*80}
            Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            Query: {query}

            Query estructurada:
            {json.dumps(structured_query, indent=2, ensure_ascii=False)}

            Resultados encontrados:
            {json.dumps(results, indent=2, ensure_ascii=False)}
            {'='*80}
            """)
    
    return results

async def main():
    """Main function to find and display similar songs."""
    parser = argparse.ArgumentParser(description="Find similar songs in the FAISS database")
    parser.add_argument("query", type=str, help="Search query describing the desired songs")
    parser.add_argument("--num-results", "-n", type=int, default=1, help="Number of similar songs to return")
    
    args = parser.parse_args()
    
    similar_songs = await find_similar_songs(args.query, args.num_results)
    
    if not similar_songs:
        print("No se encontraron canciones similares.")
        return
    
    # Print results to console
    print("\nCanciones similares encontradas:")
    for i, song in enumerate(similar_songs):
        print(f"""
                Resultado {i + 1}:
                Artista: {song.get('artist_name', 'Desconocido')}
                Género: {song.get('artist_genre', 'Desconocido')}
                Año: {song.get('year', 'Desconocido')}
                Mood: {song.get('mood', 'Desconocido')}
                Mensaje: {song.get('message', 'Desconocido')}
                """)

if __name__ == "__main__":
    asyncio.run(main()) 