#!/usr/bin/env python3
import os
import sys
import asyncio
import pandas as pd
from typing import List, Dict, Any
import argparse
from dotenv import load_dotenv
import logging
from datetime import datetime
import json
import time

# Load environment variables
load_dotenv()

from src.agents.song_analyzer import SongAnalyzer
from src.models.embedding_store import EmbeddingStore
from src.config import SONGS_CSV_PATH, DATA_DIR

# Configure logging
log_file = os.path.join(DATA_DIR, 'preprocess.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',  # Simplified format
    handlers=[
        logging.FileHandler(log_file, mode='w'),  # Only write to file
    ]
)
logger = logging.getLogger(__name__)

def format_song_result(song_name: str, result: Dict[str, Any], processing_time: float, needed_web_search: bool) -> str:
    """Format song processing result for logging."""
    status = "✓ Web Search" if needed_web_search else "✓ Direct Analysis"
    return f"""
            {'='*50}
            Song: {song_name}
            Status: {status}
            Time: {processing_time:.2f} seconds
            Result:
            {json.dumps(result, indent=2, ensure_ascii=False)}
            {'='*50}
    """

def handle_song_completion(task, song_name: str, start_time: float):
    """Handle song completion and log results."""
    if task.cancelled():
        return None   
    result = task.result()
    needed_web_search = result.get('thinking') == 'needs_more_info'
    logger.info(format_song_result(song_name, result, needed_web_search))
    return result

async def process_songs(songs_df: pd.DataFrame, batch_size: int = 10) -> List[Dict[str, Any]]:
    """
    Process songs from DataFrame and generate structured data.
    
    Args:
        songs_df (pd.DataFrame): DataFrame containing song information
        batch_size (int): Number of songs to process in parallel
        
    Returns:
        List[Dict[str, Any]]: List of processed song data
    """
    logger.info(f"Starting processing of {len(songs_df)} songs at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    analyzer = SongAnalyzer()
    processed_songs = []
    failed_songs = []
    
    # Process songs in batches
    for i in range(0, len(songs_df), batch_size):
        batch = songs_df.iloc[i:i+batch_size]
        batch_tasks = []
        
        for _, song in batch.iterrows():
            song_data = song.to_dict()
            task = asyncio.create_task(analyzer.analyze_song(song_data))
            batch_tasks.append(task)

        if batch_tasks:
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            # Filter out any exceptions and None results
            valid_results = [r for r in batch_results if r is not None and not isinstance(r, Exception)]
            processed_songs.extend(valid_results)

    
    # Log final summary
    logger.info(f"""
                    {'='*50}
                    Processing Summary:
                    Total processed: {len(processed_songs)}/{len(songs_df)}
                    Failed songs: {len(failed_songs)}
                    {f"Failed song names:\n" + "\n".join(f"- {song}" for song in failed_songs) if failed_songs else ""}
                    {'='*50}
                """)
    
    return processed_songs

async def main():
    """Main function to process songs and store embeddings."""
    parser = argparse.ArgumentParser(description="Process songs and store in FAISS database")
    parser.add_argument("--batch-size", type=int, default=10, help="Number of songs to process in parallel")
    
    args = parser.parse_args()
    songs_df = pd.read_csv(SONGS_CSV_PATH)
    
    processed_songs = await process_songs(songs_df, args.batch_size)
    embedding_store = EmbeddingStore()
    for song_data in processed_songs:
        embedding_store.insert(song_data)
        
    logger.info("All data stored in FAISS index.")

    return

if __name__ == "__main__":
    asyncio.run(main()) 