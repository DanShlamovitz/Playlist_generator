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
from src.utils.embedding_store import EmbeddingStore
from src.utils.multi_embedding_store import MultiEmbeddingStore
from src.config import SONGS_CSV_PATH
from src.utils.logging_config import setup_logger

# Configure logging
logger = setup_logger('song_processor', 'preprocessing.log')

async def process_songs(songs_df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Process songs from DataFrame serially.
    
    Args:
        songs_df (pd.DataFrame): DataFrame containing song information
        
    Returns:
        List[Dict[str, Any]]: List of processed song data
    """
    total_songs = len(songs_df)
    logger.info(f"Iniciando procesamiento de {total_songs} canciones")
    
    analyzer = SongAnalyzer()
    processed_songs = []
    failed_songs = []
    
    for idx, song in songs_df.iterrows():
        song_data = song.to_dict()
        print("Procesando cancion: ", song['cancion'])
        
        try:
            result = await analyzer.analyze_song(song_data)
            
            if result:
                processed_songs.append(result)
                print("Se proceso bien la cancion")
            else:
                failed_songs.append(song['cancion'])
                print("Error procesando la cancion")

                
        except Exception as e:
            failed_songs.append(song['cancion'])            

    print("Procesamiento completado")    
    
    return processed_songs

async def main():
    """Main function to process songs and store embeddings."""
    parser = argparse.ArgumentParser(description="Process songs and store in FAISS database")
    args = parser.parse_args()
    
    songs_df = pd.read_csv(SONGS_CSV_PATH)
    
    processed_songs = await process_songs(songs_df)
    
    if processed_songs:
        embedding_store = EmbeddingStore()
        for song_data in processed_songs:
            embedding_store.insert(song_data)
        print("datos almacenados en el embedding store")
    else:
        print("No se procesó ninguna canción exitosamente")

if __name__ == "__main__":
    asyncio.run(main()) 