import sys
import asyncio
import json
import os
import pandas as pd

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.query_enricher import QueryEnricher
from src.agents.query_analyzer import QueryAnalyzer
from src.agents.song_analyzer import SongAnalyzer
from src.utils.multi_embedding_store import MultiEmbeddingStore
from src.config import SONGS_CSV_PATH

async def process_and_load_songs(multi_store, max_songs=10):
    """
    Process songs from CSV and load them into the multi embedding store.
    Based on preprocess_songs.py logic.
    """
    print("=== LOADING SONGS FROM DATABASE ===\n")
    
    # Load songs from CSV
    try:
        songs_df = pd.read_csv(SONGS_CSV_PATH)
        print(f"📁 Loaded {len(songs_df)} songs from CSV")
        
        # Limit number of songs for testing
        songs_df = songs_df.head(max_songs)
        print(f"🔢 Processing first {len(songs_df)} songs for testing\n")
        
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return 0
    
    # Process songs using SongAnalyzer
    analyzer = SongAnalyzer()
    processed_count = 0
    failed_count = 0
    
    initial_song_count = len(multi_store.songs)
    
    for idx, song in songs_df.iterrows():
        song_data = song.to_dict()
        song_name = song_data.get('cancion', 'Unknown')
        artist = song_data.get('artista', 'Unknown')
        
        try:
            print(f"🎵 Processing: '{song_name}' by {artist}")
            
            # Analyze song using SongAnalyzer
            result = await analyzer.analyze_song(song_data)
            
            # Insert into multi embedding store
            multi_store.insert(result)
            processed_count += 1
            print(f"   ✅ Successfully processed and stored")
            
        except Exception as e:
            failed_count += 1
            print(f"   ❌ Failed to process: {e}")
    
    final_song_count = len(multi_store.songs)
    new_songs = final_song_count - initial_song_count
    
    print(f"\n📊 PROCESSING SUMMARY:")
    print(f"   • Successfully processed: {processed_count} songs")
    print(f"   • Failed: {failed_count} songs") 
    print(f"   • New songs in store: {new_songs}")
    print(f"   • Total songs in store: {final_song_count}")
    
    return processed_count

async def test_multi_embedding_functionality():
    """Test MultiEmbeddingStore with real song data from CSV"""
    
    print("=== TESTING MULTI EMBEDDING STORE WITH REAL SONGS ===\n")
    
    # Step 1: Create MultiEmbeddingStore (automatically loads existing data)
    print("1. Creating MultiEmbeddingStore...")
    multi_store = MultiEmbeddingStore()
    print(f"✅ MultiEmbeddingStore created! Found {len(multi_store.songs)} existing songs\n")
    
    # Step 2: Load songs from CSV (like preprocess_songs.py)
    processed_songs = await process_and_load_songs(multi_store, max_songs=15)
    
    if processed_songs == 0:
        print("❌ No songs were processed. Cannot continue with search tests.")
        return
    
    # Step 3: Check vector stores status
    print(f"\n=== VECTOR STORES STATUS ===")
    total_songs = len(multi_store.songs)
    print(f"📈 Total songs in store: {total_songs}")
    
    for key in multi_store.keys:
        if key in multi_store.indices:
            count = multi_store.indices[key].ntotal
            embeddings_count = len(multi_store.field_embeddings[key])
            metadata_count = len(multi_store.metadata[key])
            print(f"  {key}: {count} vectors (embeddings: {embeddings_count}, metadata: {metadata_count})")
    
    # Step 4: Test search algorithm with multiple queries
    print(f"\n=== TESTING SEARCH WITH REAL SONG DATABASE ===\n")
    
    search_queries = [
        "Cancion que se podría considerar como inapropiada para un niño",
        "Cancion para pensar en mi ex novia",
        "upbeat songs for workout",
        "me voy al bolo chat, dame una playlist",
        "una cancion para el auto",
        "una playlist de canciones que me saquen el llanto"
    ]
    
    query_enricher = QueryEnricher()
    analyzer = QueryAnalyzer()
    
    for i, search_query in enumerate(search_queries, 1):
        print(f"\n--- BÚSQUEDA {i}: '{search_query}' ---")
        
        try:
            # Process query
            enriched_query = await query_enricher.enrich_query(search_query)
            structured_output = await analyzer.analyze_query(enriched_query)
            
            # Add missing importance fields with default values
            importance_fields = [f"{key}_importance" for key in multi_store.keys]
            for field in importance_fields:
                if field not in structured_output:
                    structured_output[field] = 0.1
            
            # Search for songs
            song_names, scores = multi_store.get_k_best_songs(structured_output, 5)
            
            # Display results
            print(f"🔍 CANCIONES ENCONTRADAS:")
            print("-" * 50)
            
            if song_names and any(name != "Not a song" for name in song_names):
                for j, (song_name, score) in enumerate(zip(song_names, scores), 1):
                    if song_name != "Not a song":
                        # Get song details from store
                        song_info = "Información no disponible"
                        for song in multi_store.songs:
                            if song["song_name"] == song_name:
                                artist = song.get("artist_name", "Artista desconocido")
                                song_info = f"Artista: {artist}"
                                break
                        
                        print(f"  🎵 {j}. '{song_name}'")
                        print(f"     {song_info}")
                        print(f"     Puntuación: {score:.4f}")
                        print()
            else:
                print("  ❌ No se encontraron canciones relevantes")
            
        except Exception as e:
            print(f"❌ Error en búsqueda: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n🎉 Todas las búsquedas completadas!")
    print(f"📊 Base de datos final: {len(multi_store.songs)} canciones")


if __name__ == "__main__":
    asyncio.run(test_multi_embedding_functionality())
