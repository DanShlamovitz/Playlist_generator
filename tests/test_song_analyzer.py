import sys
import asyncio
import json
sys.path.insert(0, '..')

from src.agents.song_analyzer import SongAnalyzer

async def test_song_analyzer():
    test_songs = [
        {
            "cancion": "Hey Jude",
            "artista": "The Beatles",
            "año": "1968",
            "album": "Hey Jude"
        },
        {
            "cancion": "Bad Guy",
            "artista": "Billie Eilish", 
            "año": "2019",
            "album": "When We All Fall Asleep, Where Do We Go?"
        },
        {
            "cancion": "Bohemian Rhapsody",
            "artista": "Queen",
            "año": "1975",
            "album": "A Night at the Opera"
        },
        {
            "cancion": "Tití Me Preguntó",
            "artista": "Bad Bunny",
            "año": "2022",
            "album": "Un Verano Sin Ti"
        },
        {
            "cancion": "Unknown Song",
            "artista": "Unknown Artist",
            "año": "2023",
            "album": "Unknown Album"
        }
    ]

    analyzer = SongAnalyzer()
    
    print("=== TESTING SONG ANALYZER ===\n")
    
    for song_data in test_songs:
        print(f"Song: {song_data['artista']} - {song_data['cancion']} ({song_data['año']}) - Album: {song_data['album']}")
        try:
            result = await analyzer.analyze_song(song_data)
            print("Analysis Result:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Error analyzing song: {e}")
            import traceback
            traceback.print_exc()
        print("-" * 60)

if __name__ == "__main__":
    asyncio.run(test_song_analyzer()) 