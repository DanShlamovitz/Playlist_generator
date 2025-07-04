#!/usr/bin/env python3
import os
import sys
import asyncio
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv
import traceback

# Add parent directory to Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from src.utils.new_multi_embedding_store import MultiEmbeddingStore
from src.agents.query_enricher import QueryEnricher
from src.agents.query_analyzer import QueryAnalyzer
from src.utils.spotify import SpotifyPlaylistCreator

async def find_similar_songs(query: str, k: int = 50, create_playlist: bool = False) -> List[str]:
    """
    Find songs similar to the query using the multi-embedding approach.
    
    Args:
        query (str): Search query describing the desired songs
        k (int): Number of similar songs to return
        create_playlist (bool): Whether to create a Spotify playlist with the results
        
    Returns:
        List[str]: List of similar song names
    """
    try:
        # Step 1: Create MultiEmbeddingStore (load existing data)
        print("1. Loading MultiEmbeddingStore...")
        multi_store = MultiEmbeddingStore(load_existing=True)
        print(f"✅ MultiEmbeddingStore loaded with {len(multi_store.song_data_by_id.keys())} songs!")

        # Step 2: Process query through enricher and analyzer
        print("\n2. Processing query...")
        query_enricher = QueryEnricher()
        analyzer = QueryAnalyzer()

        # Enrich query
        print("🔍 Enriching query...")
        enriched_query = await query_enricher.enrich_query(query)
        print(f"✨ Enriched query:\n{enriched_query}\n")

        # Analyze query
        print("🧮 Analyzing query...")
        structured_output = await analyzer.analyze_query(enriched_query)
        print(f"📊 Structured query:\n{structured_output}\n")


        # Add missing importance fields with default values
        importance_fields = [f"{field}_importance" for field in multi_store.fields]
        for field in importance_fields:
            if field not in structured_output:
                structured_output[field] = 0.1

        # Get number of requested songs, default to k if not specified
        number_of_songs = structured_output.get("number_of_requested_songs", k)
        playlist_name = structured_output.get("playlist_name", "AI Generated Playlist")

        print(f"🎵 Number of songs requested: {number_of_songs}")

        # Step 3: Search for songs
        print("\n3. Searching for songs...")
        sorted_song_names = multi_store.get_k_best_songs(structured_output, min(number_of_songs, k))

        # Step 4: Create Spotify playlist if requested
        if create_playlist and sorted_song_names:
            print("\n4. Creating Spotify playlist...")
            songs_for_spotify = [{"song_name": song_name} for song_name in sorted_song_names]
            
            spotify_client = SpotifyPlaylistCreator()
            spotify_client.create_playlist(
                songs=songs_for_spotify,
                playlist_name=playlist_name,
                description=query,
                public=True
            )
            print("✅ Spotify playlist created!")

        return sorted_song_names

    except Exception as e:
        print(f"❌ Error finding similar songs: {e}")
        traceback.print_exc()
        return []
    

async def main():
    """Main function to find and display similar songs."""
    parser = argparse.ArgumentParser(description="Find similar songs using multi-embedding approach")
    parser.add_argument("query", type=str, help="Search query describing the desired songs")
    parser.add_argument("--num-results", "-n", type=int, default=5, help="Maximum number of songs to return")
    parser.add_argument("--create-playlist", "-p", action="store_true", help="Create a Spotify playlist with the results")
    parser.add_argument("--use-azure", "-a", action="store_true", help="Use Azure OpenAI embeddings")

    
    args = parser.parse_args()
    
    print("=== SONG SEARCH ===\n")
    print(f"Query: '{args.query}'\n")
    
    similar_songs = await find_similar_songs(args.query, args.num_results, args.create_playlist)
    
    if similar_songs:
        print("\n=== RESULTS ===")
        for i, song_name in enumerate(similar_songs, 1):
            print(f"{i}. {song_name}")
    else:
        print("\n❌ No songs found matching your query.")

if __name__ == "__main__":
    asyncio.run(main()) 