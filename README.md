# Playlist Generator

An AI-powered playlist generator that analyzes songs using web search and natural language processing to create personalized playlists based on song characteristics, mood, and message.

## Features

- Web search-based song analysis
- AI-powered song characteristic extraction
- Natural language query analysis and structuring
- FAISS-based similarity search for playlist generation
- Spotify playlist creation integration
- Asynchronous processing for better performance
- Environment-based configuration
- Batch processing with parallel execution
- Command-line interface for preprocessing and searching

## Project Structure

```
.
├── scripts/
│   ├── preprocess_songs.py
│   └── find_similar_songs.py
├── src/
│   ├── agents/
│   │   ├── song_analyzer.py
│   │   └── query_analyzer.py
│   ├── data/
│   │   ├── songs.csv
│   │   ├── faiss_index.index
│   │   └── faiss_metadata.pkl
│   ├── models/
│   │   ├── embedding_store.py
│   │   ├── embedding_model.py
│   │   └── schema.py
│   ├── utils/
│   │   ├── web_search.py
│   │   └── spotify_client.py
│   └── config.py
├── requirements.txt
├── .env
└── README.md
```

## Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file with the following variables:
   ```env
   # Azure OpenAI Configuration
   AZURE_API_KEY=your_api_key
   AZURE_ENDPOINT=your_endpoint
   AZURE_MODEL=your_model
   AZURE_DEPLOYMENT=your_deployment

   # Model Settings
   EMBEDDING_MODEL_NAME=all-MiniLM-L6-v2
   MAX_SEARCH_RESULTS=10
   MAX_CONTEXT_SIZE=10000

   # Spotify Configuration
   SPOTIFY_CLIENT_ID=your_spotify_client_id
   SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
   SPOTIFY_REDIRECT_URI=your_spotify_redirect_uri
   ```

## Spotify Configuration

To enable Spotify playlist creation:

1. Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new application
3. Get your Client ID and Client Secret
4. Add a Redirect URI (e.g., http://localhost:8888/callback)
5. Add these credentials to your `.env` file

## Usage

### 1. Preprocessing Songs

First, you need to process your songs and store them in the FAISS database:

1. Place your songs data in `src/data/songs.csv` with the following columns:
   - cancion (song name)
   - artista (artist)
   - año (year)
   - album (album name)

2. Run the preprocessing script:
   ```bash
   python scripts/preprocess_songs.py --batch-size 10
   ```

   Options:
   - `--batch-size`: Number of songs to process in parallel (default: 10)

### 2. Finding Similar Songs and Creating Playlists

Once your songs are processed, you can search for similar songs and create Spotify playlists:

```bash
python scripts/find_similar_songs.py "happy upbeat rock songs from the 90s with themes of friendship" --num-results 5 --playlist-name "90s Rock Friendship Mix"
```

The script will:
1. Analyze your query to extract:
   - Artist types/names
   - Music genres
   - Time periods
   - Moods
   - Themes/messages
   - Number of songs requested
2. Show you the structured interpretation of your query
3. Find matching songs
4. Create a Spotify playlist with the found songs

Options:
- First argument: Your natural language query describing the desired songs
- `--num-results` or `-n`: Number of similar songs to return (default: 5)
- `--playlist-name` or `-p`: Custom name for the Spotify playlist (optional)

Example queries:
- "energetic punk rock songs about rebellion from the early 2000s"
- "calm acoustic folk songs with nature themes"
- "emotional ballads about love and loss from female artists"
- "upbeat latin pop songs for dancing"

## How it Works

1. Preprocessing (`scripts/preprocess_songs.py`):
   - Loads songs from `src/data/songs.csv`
   - Processes songs in parallel batches
   - For each song:
     - Performs web search to gather context
     - Uses AI to analyze and structure the song data
     - Stores the structured data in a FAISS index

2. Searching and Playlist Creation (`scripts/find_similar_songs.py`):
   - Takes a natural language query
   - Uses AI to analyze and structure the query
   - Converts the structured query to an embedding
   - Finds similar songs in the FAISS index
   - Creates a Spotify playlist with the found songs
   - Returns formatted results with song details and playlist URL

## Dependencies

- aiohttp
- openai
- instructor
- httpx
- beautifulsoup4
- google
- pandas
- numpy
- sentence-transformers
- faiss-cpu
- spotipy

## License

MIT
