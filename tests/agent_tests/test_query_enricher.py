import sys
import asyncio
import json
import os

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.query_enricher import QueryEnricher
from src.prompts.prompts_query_enricher import QUERY_ENRICHER_PROMPT_2

async def test_query_enricher():
    test_queries = [
        "dame una cancion para salir de fiesta",
        "musica triste porfa, del flaco si se puede",
        "canciones que sean de artistas tipo fito paez",
        "una playlsit para ir al gymnasio pesada",
        "musica falopa dale para bailar",
        "baladas en español"
    ]

    enricher = QueryEnricher(QUERY_ENRICHER_PROMPT_2)
    
    print("=== TESTING QUERY ENRICHER ===\n")
    
    for q in test_queries: 
        print(f"Original Query: {q}")
        try:
            res = await enricher.enrich_query(q)
            print("Enriched Query:")
            print(json.dumps(res, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Error enriching query: {e}")
            import traceback
            traceback.print_exc()
        print("-" * 60)

if __name__ == "__main__":
    asyncio.run(test_query_enricher())

