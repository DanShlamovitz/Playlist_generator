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
    Process songs from DataFrame serially and generate structured data.
    
    Args:
        songs_df (pd.DataFrame): DataFrame containing song information
        
    Returns:
        List[Dict[str, Any]]: List of processed song data
    """
    total_songs = len(songs_df)
    logger.info(f"Iniciando procesamiento de {total_songs} canciones\n{'='*80}")
    
    analyzer = SongAnalyzer()
    processed_songs = []
    failed_songs = []
    
    for idx, song in songs_df.iterrows():
        song_data = song.to_dict()
        start_time = time.time()
        
        try:
            logger.info(f"Procesando canción {idx + 1}/{total_songs}: {song['cancion']}")
            result = await analyzer.analyze_song(song_data)
            
            if result:
                processed_songs.append(result)
            else:
                failed_songs.append(song['cancion'])
                logger.error(f"Error: No se pudo procesar la canción: {song['cancion']}")
                
        except Exception as e:
            failed_songs.append(song['cancion'])
            logger.error(f"Error procesando canción {song['cancion']}: {str(e)}")
            
        # Add a small delay between songs to avoid rate limiting
        await asyncio.sleep(1)
    
    # Log final summary
    logger.info(f"""
{'='*80}
Resumen del procesamiento
{'='*80}
Total de canciones procesadas: {len(processed_songs)}/{total_songs}
Tiempo total de ejecución: {time.time() - start_time:.2f} segundos

Canciones fallidas: {len(failed_songs)}
{chr(10).join(f"• {song}" for song in failed_songs) if failed_songs else "Ninguna"}
{'='*80}
""")
    
    return processed_songs

async def main():
    """Main function to process songs and store embeddings."""
    parser = argparse.ArgumentParser(description="Process songs and store in FAISS database")
    args = parser.parse_args()
    
    songs_df = pd.read_csv(SONGS_CSV_PATH)
    logger.info(f"Cargadas {len(songs_df)} canciones del CSV")
    
    processed_songs = await process_songs(songs_df)
    
    if processed_songs:
        embedding_store = MultiEmbeddingStore()
        for song_data in processed_songs:
            embedding_store.insert(song_data)
        logger.info("Proceso completado: datos almacenados en índice FAISS\n" + "="*80)
    else:
        logger.error("No se procesó ninguna canción exitosamente")

if __name__ == "__main__":
    asyncio.run(main()) 