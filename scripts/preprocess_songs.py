#!/usr/bin/env python3
import os
import sys
import asyncio
import pandas as pd
from typing import List, Dict, Any
import argparse
from dotenv import load_dotenv
import traceback

# Add parent directory to Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

from src.agents.song_analyzer import SongAnalyzer
from src.utils.new_multi_embedding_store import MultiEmbeddingStore
from src.config import SONGS_CSV_PATH

async def process_songs(songs_df: pd.DataFrame, max_songs: int = None) -> List[Dict[str, Any]]:
    """
    Process songs from DataFrame serially.
    
    Args:
        songs_df (pd.DataFrame): DataFrame containing song information
        max_songs (int, optional): Maximum number of songs to process
        
    Returns:
        List[Dict[str, Any]]: List of processed song data
    """
    print("=== LOADING SONGS FROM DATABASE ===\n")
    
    # Limit number of songs if specified
    if max_songs:
        songs_df = songs_df.head(max_songs)
        print(f"🔢 Processing first {len(songs_df)} songs\n")
    else:
        print(f"📁 Processing all {len(songs_df)} songs\n")
    
    analyzer = SongAnalyzer()
    all_songs = []
    processed_count = 0
    failed_count = 0

    for idx, song in songs_df.iterrows():
        song_data = song.to_dict()
        song_name = song_data.get('cancion', 'Unknown')
        artist = song_data.get('artista', 'Unknown')
        
        try:
            print(f"🎵 Processing: '{song_name}' by {artist}")
            
            # Analyze song using SongAnalyzer
            result = await analyzer.analyze_song(song_data)
            all_songs.append(result)
            processed_count += 1
            print(f"   ✅ Successfully processed and stored")
            
        except Exception as e:
            failed_count += 1
            print(f"   ❌ Failed to process: {e}")
            traceback.print_exc()
    
    print(f"\n📊 PROCESSING SUMMARY:")
    print(f"   • Successfully processed: {processed_count} songs")
    print(f"   • Failed: {failed_count} songs")
    
    return all_songs

async def main():
    """Main function to process songs and store embeddings."""
    parser = argparse.ArgumentParser(description="Process songs and store in vector databases")
    parser.add_argument("--max-songs", type=int, help="Maximum number of songs to process")
    args = parser.parse_args()
    
    try:
        # Load songs from CSV
        print("📁 Loading songs from CSV...")
        songs_df = pd.read_csv(SONGS_CSV_PATH)
        print(f"✅ Loaded {len(songs_df)} songs from CSV\n")
        
        # Process songs
        processed_songs = await process_songs(songs_df, args.max_songs)
        
        if processed_songs:
            print("\n💾 Creating MultiEmbeddingStore and storing songs...")
            # Create new store without loading existing data
            embedding_store = MultiEmbeddingStore(load_existing=False)
            # Insert all songs at once for better performance
            embedding_store.insert_all_songs(processed_songs)
            # Save the preprocessed data
            embedding_store.save_preprocessed_data()
            print("✅ All songs processed and stored successfully!")
        else:
            print("❌ No songs were processed successfully.")
            
    except Exception as e:
        print(f"❌ Error in main process: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main()) 