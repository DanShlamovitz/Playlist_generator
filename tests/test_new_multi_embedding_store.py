import sys
import asyncio
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib import rcParams
import numpy as np
import seaborn as sns



# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.query_enricher import QueryEnricher
from src.agents.query_analyzer import QueryAnalyzer
from src.agents.song_analyzer import SongAnalyzer
from src.utils.new_multi_embedding_store import MultiEmbeddingStore
from src.config import SONGS_CSV_PATH
from src.utils.spotify import SpotifyPlaylistCreator

def create_cosine_similarity_graphs(similarities_by_field, query_text, query_number):
    """
    Create graphs showing cosine similarities between query embeddings and song embeddings for each field.
    
    Args:
        similarities_by_field: Dictionary with field names as keys and lists of (song_name, cosine_similarity) tuples as values
        query_text: The original query text
        query_number: The query number for file naming
    """
    # Set up the plot style
    sns.set_style("whitegrid")
    sns.set_context("notebook", font_scale=1.1)
    rcParams['font.family'] = 'sans-serif'
    rcParams['font.sans-serif'] = ['Arial']
    rcParams['font.size'] = 10
    
    # Create a figure with subplots for each field
    num_fields = len(similarities_by_field)
    if num_fields == 0:
        print("No fields to visualize")
        return
    
    # Calculate grid dimensions - adjust for fewer fields
    if num_fields == 1:
        cols, rows = 1, 1
    elif num_fields == 2:
        cols, rows = 2, 1
    else:
        cols = min(3, num_fields)
        rows = (num_fields + cols - 1) // cols
    
    # Create figure with more space for title
    fig = plt.figure(figsize=(5 * cols, 5 * rows + 1))
    
    # Create a gridspec that leaves space for the title
    gs = fig.add_gridspec(rows + 1, cols, height_ratios=[0.5] + [1] * rows)
    
    # Add overall title in the reserved space
    fig.text(0.5, 0.95, f'Query {query_number}:', 
             fontsize=14, fontweight='bold', ha='center')
    fig.text(0.5, 0.92, f'"{query_text}"',
             fontsize=12, style='italic', ha='center')
    fig.text(0.5, 0.89, 'Cosine Similarities by Relevant Fields',
             fontsize=12, ha='center')
    
    # Create axes for each field
    axes = []
    for i in range(rows):
        for j in range(cols):
            if i * cols + j < num_fields:
                ax = fig.add_subplot(gs[i + 1, j])
                axes.append(ax)
    
    # Create graphs for each field
    for idx, (field, similarities) in enumerate(similarities_by_field.items()):
        if idx >= len(axes):
            break
            
        ax = axes[idx]
        
        # Extract song names and similarities
        song_names = [item[0] for item in similarities]
        cos_similarities = [item[1] for item in similarities]
        
        # Create bar plot with gradient colors based on similarity values
        palette = sns.color_palette("RdBu_r", n_colors=len(cos_similarities))
        bars = ax.bar(range(len(song_names)), cos_similarities, 
                     color=palette, alpha=0.7)
        
        # Customize the plot
        field_name = field.replace("_", " ").title()
        ax.set_title(f'{field_name}', fontsize=12, fontweight='bold', pad=15)
        ax.set_xlabel('Songs', fontsize=10, labelpad=10)
        ax.set_ylabel('Cosine Similarity', fontsize=10, labelpad=10)
        ax.set_ylim(-1, 1)
        
        # Rotate x-axis labels for better readability
        ax.set_xticks(range(len(song_names)))
        ax.set_xticklabels(song_names, rotation=45, ha='right', fontsize=8)
        
        # Add value labels on bars with improved positioning
        for i, (bar, similarity) in enumerate(zip(bars, cos_similarities)):
            height = bar.get_height()
            label_y = height + 0.02 if height >= 0 else height - 0.06
            color = 'black' if abs(height) < 0.5 else 'white'
            ax.text(bar.get_x() + bar.get_width()/2., label_y,
                   f'{similarity:.3f}', ha='center', va='bottom', 
                   fontsize=8, color=color, fontweight='bold')
        
        # Add a horizontal line at y=0 with lower opacity
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.2, linewidth=1)
        
        # Remove top and right spines
        sns.despine(ax=ax)
        
        # Make left and bottom spines gray
        ax.spines['left'].set_color('gray')
        ax.spines['bottom'].set_color('gray')
    
    # Hide empty subplots
    for idx in range(num_fields, len(axes)):
        axes[idx].set_visible(False)
    
    # Adjust layout with more space at the top
    plt.tight_layout()
    plt.subplots_adjust(top=0.85)
    
    # Save the plot with high quality
    filename = f'cosine_similarities_query_{query_number}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"📊 Graph saved as: {filename}")
    
    # Show the plot
    plt.show()
    plt.close()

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
    
    all_songs = []

    for idx, song in songs_df.iterrows():
        song_data = song.to_dict()
        song_name = song_data.get('cancion', 'Unknown')
        artist = song_data.get('artista', 'Unknown')
        
        try:
            print(f"🎵 Processing: '{song_name}' by {artist}")
            
            # Analyze song using SongAnalyzer
            result = await analyzer.analyze_song(song_data)

            # Insert into multi embedding store
            # multi_store.insert(result)
            all_songs.append(result)
            processed_count += 1
            print(f"   ✅ Successfully processed and stored")
            
        except Exception as e:
            failed_count += 1
            print(f"   ❌ Failed to process: {e}")

    multi_store.insert_all_songs(all_songs)
    
    print(f"\n📊 PROCESSING SUMMARY:")
    print(f"   • Successfully processed: {processed_count} songs")
    print(f"   • Failed: {failed_count} songs") 
    
    return processed_count

async def test_multi_embedding_functionality():
    """Test MultiEmbeddingStore with real song data from CSV"""
    
    print("=== TESTING MULTI EMBEDDING STORE WITH REAL SONGS ===\n")
    
    # Step 1: Create MultiEmbeddingStore (automatically loads existing data)
    print("1. Creating MultiEmbeddingStore...")
    multi_store = MultiEmbeddingStore()
    print(f"✅ MultiEmbeddingStore created!")
    
    # Step 2: Load songs from CSV (like preprocess_songs.py)
    processed_songs = await process_and_load_songs(multi_store, max_songs=15)
    
    if processed_songs == 0:
        print("❌ No songs were processed. Cannot continue with search tests.")
        return
    
    # Step 3: Check vector stores status
    print(f"\n=== VECTOR STORES STATUS ===")
    total_songs = len(multi_store.song_data_by_id.keys())
    print(f"📈 Total songs in store: {total_songs}")
    
    # Step 4: Test search algorithm with multiple queries
    print(f"\n=== TESTING SEARCH WITH REAL SONG DATABASE ===\n")
    
    search_queries = [
        "Quiero que me armes una playlist de 3 canciones de rock setentero para escuchar de artistas de cualquier parte del mundo, me gusta que las canciones tengan guitarras electricas y acusticas",
    ]
    
    query_enricher = QueryEnricher()
    analyzer = QueryAnalyzer()
    
    for i, search_query in enumerate(search_queries, 1):
        print(f"\n--- BÚSQUEDA {i}: '{search_query}' ---")
        
        try:
            # Process query
            enriched_query = await query_enricher.enrich_query(search_query)
            print(f"La query enriquecida es:\n\n{enriched_query}")
            # structured_output = await analyzer.analyze_query(enriched_query)
            # print(f"La query estructurada es:\n\n{structured_output}")

            # Without query enricher
            structured_output = await analyzer.analyze_query(enriched_query)
            print(f"La query estructurada es:\n\n{structured_output}")
            
            # Add missing importance fields with default values
            importance_fields = [f"{field}_importance" for field in multi_store.fields]
            for field in importance_fields:
                if field not in structured_output:
                    structured_output[field] = 0.1
            
            number_of_songs = structured_output["number_of_requested_songs"]
            print(f"El número de canciones solicitadas es: {number_of_songs}")
            
            # Calculate cosine similarities for visualization
            print(f"📊 Calculating cosine similarities for visualization...")
            similarities_by_field = multi_store.calculate_cosine_similarities_for_visualization(structured_output)
            
            # Show which fields are being visualized
            relevant_fields = list(similarities_by_field.keys())
            if relevant_fields:
                print(f"📈 Creating visualization graphs for relevant fields: {', '.join(relevant_fields)}")
                create_cosine_similarity_graphs(similarities_by_field, search_query, i)
            else:
                print(f"📈 No relevant fields found (importance > 3) - skipping visualization")
            
            # Search for songs
            sorted_song_names = multi_store.get_k_best_songs(structured_output, min(number_of_songs, 5))

            # Convert song names to proper format for Spotify API
            songs_for_spotify = [{"song_name": song_name} for song_name in sorted_song_names]

            spotify_client = SpotifyPlaylistCreator()
            spotify_client.create_playlist(
                songs=songs_for_spotify,
                playlist_name=f"PRIMERA PLAYLIST COMPLETAMENTE AI GENERATED",
                description=search_query,
                public=True
            )
            
            # Display results
            print(f"🔍 CANCIONES ENCONTRADAS:")
            print("-" * 50)

            print(sorted_song_names)
            
            # if song_names and any(name != "Not a song" for name in song_names):
            #     for j, (song_name, score) in enumerate(zip(song_names, scores), 1):
            #         if song_name != "Not a song":
            #             # Get song details from store
            #             song_info = "Información no disponible"
            #             for song in multi_store.song_data_by_id.values():
            #                 if song["song_name"] == song_name:
            #                     artist = song.get("artist_name", "Artista desconocido")
            #                     song_info = f"Artista: {artist}"
            #                     break
                        
            #             print(f"  🎵 {j}. '{song_name}'")
            #             print(f"     {song_info}")
            #             print(f"     Puntuación: {score:.4f}")
            #             print()
            # else:
            #     print("  ❌ No se encontraron canciones relevantes")
            
        except Exception as e:
            print(f"❌ Error en búsqueda: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n🎉 Todas las búsquedas completadas!")
    print(f"📊 Base de datos final: {len(multi_store.song_data_by_id.keys())} canciones")


if __name__ == "__main__":
    asyncio.run(test_multi_embedding_functionality())


"""
Checklist de debuggeo - fijarnos las siguientes cosas:

1. Lo que devuelve el Song Analyzer en cada campo - check! devuelve lo esperado en cada campo
2. Si estamos guardando el embedding correcto en las bases vectoriales cuando preprocesamos las canciones (en la base artist_name guardamos el embedding del nombre del artista y no otro embedding) - check!
3. Si el query enricher enriquece bien la query. - check a medias, a veces agrega un poco de información de más. Por ejemplo en "canción que se podría considerar como inapropiada para un niño" condiciona los géneros a hip-hop, rock o pop. Es cierto que hay más canciones inapropiadas para niños en estos géneros, pero que sea o no inapropiada para un niño no depende del género, depende de la letra de la canción.
4. Si el query analyzer está llenando bien los campos - check!
5. Que las bases de datos que se eligen como relevantes sean efectivamente relevantes
6. Que se busque en el orden correcto
7. Que se asignen bien los scores

POSIBLES ERRORES O PROBLEMAS:

1. En el género, el query analyzer pone, por ejemplo, 'rock, pop, electronic dance music, hip-hop'. Nosotros estamos comparando el embedding
   de eso con el embedding del género de las canciones. Tal vez el embedding de 'rock, pop, electronic dance music, hip-hop' no es tan
   cercano a los embeddings de 'rock', 'pop', 'electronic dance music' y 'hip-hop' por separado. Una posible solución es que haya hasta 5
   campos de géneros (los campos son separados) en la estrucutra, y que cada campo almacene el string de un único género. Y después en el
   algoritmo comparamos los campos de género de la query con los campos de género de las canciones. Cuantos más campos coinciden, mayor score.
2. Estaba mal el orden de specificity.

"""