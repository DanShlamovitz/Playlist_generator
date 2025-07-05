#!/usr/bin/env python3
import os
import sys
import asyncio
import argparse
from typing import List, Dict, Any, Tuple, Optional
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

async def find_similar_songs(
    query: str, 
    k: int = 50, 
    create_playlist: bool = False,
    conversation_history: List[str] = None,
    interactive_callback: Optional[callable] = None
) -> Tuple[List[str], str, bool]:
    """
    Find songs similar to the query using the multi-embedding approach.
    
    Args:
        query (str): Search query describing the desired songs
        k (int): Number of similar songs to return
        create_playlist (bool): Whether to create a Spotify playlist with the results
        conversation_history (List[str]): Previous conversation messages
        interactive_callback (callable): Optional callback function to handle interactive enrichment
        
    Returns:
        Tuple[List[str], str, bool]: 
            - List of similar song names
            - Next question to ask (if any)
            - Whether the search was completed
    """
    try:
        # Step 1: Create MultiEmbeddingStore (load existing data)
        print("1. Loading MultiEmbeddingStore...")
        multi_store = MultiEmbeddingStore(load_existing=True)
        print(f"✅ MultiEmbeddingStore loaded with {len(multi_store.song_data_by_id.keys())} songs!")

        # Step 2: Process query through enricher and analyzer
        print("\n2. Processing query...")
        query_enricher = QueryEnricher()

        # Start interactive enrichment if callback is provided
        current_query = query
        next_question = ""
        
        # Check if we need more specificity
        current_query, next_question = await query_enricher.interactive_enrichment(query, conversation_history)
        
        # If we have a question, return it without processing further
        if next_question:
            return [], next_question, False

        # If no more questions, proceed with enrichment and search
        print("🔍 Enriching query...")
        enriched_query = await query_enricher.enrich_query(current_query, conversation_history)
        print(f"✨ Enriched query:\n{enriched_query}\n")

        # Analyze query
        analyzer = QueryAnalyzer()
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

        return sorted_song_names, "", True

    except Exception as e:
        print(f"❌ Error finding similar songs: {e}")
        traceback.print_exc()
        return [], "", False

async def main():
    """Main function to find and display similar songs."""
    parser = argparse.ArgumentParser(description="Find similar songs using multi-embedding approach")
    parser.add_argument("query", type=str, help="Search query describing the desired songs")
    parser.add_argument("--num-results", "-n", type=int, default=5, help="Maximum number of songs to return")
    parser.add_argument("--create-playlist", "-p", action="store_true", help="Create a Spotify playlist with the results")
    parser.add_argument("--use-azure", "-a", action="store_true", help="Use Azure OpenAI embeddings")

    args = parser.parse_args()
    
    print("=== SONG SEARCH ===\n")
    
    # Initialize conversation history
    conversation_history = []
    current_query = args.query
    
    while True:
        print(f"\nQuery: '{current_query}'\n")
        
        # Try to find songs
        similar_songs, next_question, is_complete = await find_similar_songs(
            current_query,
            args.num_results,
            args.create_playlist,
            conversation_history
        )
        
        # If we have a next question, ask it and continue
        if next_question:
            print(f"\n{next_question}")
            conversation_history.append(current_query)
            current_query = input("Your answer: ")
            continue
            
        # If we have results, show them
        if similar_songs:
            print("\n=== RESULTS ===")
            for i, song_name in enumerate(similar_songs, 1):
                print(f"{i}. {song_name}")
            break
        elif is_complete:
            print("\n❌ No songs found matching your query.")
            break
        else:
            print("\n❌ An error occurred. Please try again.")
            break

if __name__ == "__main__":
    asyncio.run(main()) 