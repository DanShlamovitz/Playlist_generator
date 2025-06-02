import sys
import asyncio
import json
import os

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.query_analyzer import QueryAnalyzer

async def test_query_analyzer():
    test_queries = [
        "dame una cancion para salir de fiesta",
        "musica triste porfa",
        "quiero algo de rock de los 80s",
        "necesito musica relajante para estudiar",
        "algo de reggaeton para entrenar",
        "musica romantica para una cena",
        "canciones energeticas para correr"
    ]

    analyzer = QueryAnalyzer()
    
    print("=== TESTING QUERY ANALYZER ===\n")
    
    for q in test_queries: 
        print(f"Query: {q}")
        try:
            result = await analyzer.analyze_query(q)
            print("Result:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print(f"Type: {type(result)}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 60)

if __name__ == "__main__":
    asyncio.run(test_query_analyzer()) 