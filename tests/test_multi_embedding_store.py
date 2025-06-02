import sys
import asyncio
import json
import os
from src.agents.query_enricher import QueryEnricher
sys.path.insert(0, '..')

from src.agents.query_analyzer import QueryAnalyzer
from src.utils.multi_embedding_store import MultiEmbeddingStore

async def test_multi_embedding_functionality():
    """Test MultiEmbeddingStore create and insert functionality"""
    
    print("=== TESTING MULTI EMBEDDING STORE FUNCTIONALITY ===\n")
    
    # Step 1: Create MultiEmbeddingStore and initialize vector stores
    print("1. Creating MultiEmbeddingStore and vector stores...")
    multi_store = MultiEmbeddingStore()
    multi_store.create_all_vector_stores()
    print("✅ Vector stores created successfully!\n")
    
    # Step 2: Test with some query data
    test_queries = [
        "musica alegre para una fiesta",
        "canciones tristes de rock"
    ]

    analyzer = QueryAnalyzer()
    
    print("2. Testing insert functionality...")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n--- Test Case {i}: {query} ---")
        
        try:
            # Get structured data from QueryAnalyzer
            query_result = await analyzer.analyze_query(query)
            
            print("Query data to insert:")
            print(json.dumps(query_result, indent=2, ensure_ascii=False))
            
            # Show what fields will be parsed
            print("\nFields that will be inserted:")
            fields = {
                "artist_name": str(query_result.get("artist_name", "null")),
                "artist_genre": str(query_result.get("artist_genre", "null")),
                "time_period": str(query_result.get("time_period", "null")),
                "mood": str(query_result.get("mood", "null")),
                "message": str(query_result.get("message", "null")),
                "language": str(query_result.get("language", "null")),
                "locale_or_culture": str(query_result.get("locale_or_culture", "null")),
                "circumstance": str(query_result.get("circumstance", "null")),
                "length": str(query_result.get("length", "null")),
                "avoid": str(query_result.get("avoid", "null")),
            }
            
            for key, value in fields.items():
                print(f"  {key}: '{value}'")
            
            print("\n🔄 Inserting data into vector stores...")
            multi_store.insert(query_result)
            print("✅ Data inserted successfully!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    # Step 3: Check if vector stores have data
    print(f"\n3. Checking vector stores status...")
    for key in multi_store.keys:
        if key in multi_store.indices:
            count = multi_store.indices[key].ntotal
            print(f"  {key}: {count} vectors stored")
    
    print(f"\n✅ Test completed! All {len(test_queries)} queries processed.")
     
    print(f"\n4. checking pkls content")

    # ------------------------------------ TEST DEL ALGORITMO DE BUSQUEDA ----------------------------------------------

    query_enricher = QueryEnricher()
    query = "I'd love to hear some eighties pop!"
    enriched_query = await query_enricher.enrich_query(query)
    structured_output = await analyzer.analyze_query(enriched_query)
    # print("\n\n\n\n")
    # print(type(structured_output))
    # print(structured_output)

    best_songs = multi_store.get_k_best_songs(structured_output, 5)
    print(f"Best songs: \n\n{best_songs}")


if __name__ == "__main__":
    asyncio.run(test_multi_embedding_functionality())
