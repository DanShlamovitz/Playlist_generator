import sys
import asyncio
import json
sys.path.insert(0, '..')

from src.agents.query_enricher import QueryEnricher

async def test_query_enricher():
    test_querys = [
        "dame una cancion para salir de fiesta",
        "musica triste porfa"
    ]

    enricher = QueryEnricher()
    for q in test_querys: 
        print(q)
        res = await enricher.enrich_query(q)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        print("-"*50)

if __name__ == "__main__":
    asyncio.run(test_query_enricher())

