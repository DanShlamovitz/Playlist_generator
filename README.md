# Playlist Generator

A sophisticated playlist generator that uses Azure OpenAI and natural language processing to find similar songs based on user queries. The project analyzes songs using various attributes including mood, genre, message, and musical characteristics.

## Features

- Natural language query processing
- Song analysis using Azure OpenAI
- Semantic search using FAISS embeddings
- Query enrichment with musical context
- Docker support for easy deployment

## Prerequisites

- Docker installed on your system
- Azure OpenAI API credentials

## Project Structure

```
.
├── src/
│   ├── agents/         # Query and song analysis components
│   ├── models/         # Data models and embedding store
│   └── utils/          # Helper utilities
├── scripts/            # Main execution scripts
│   ├── preprocess_songs.py    # Process and store songs in FAISS
│   └── find_similar_songs.py  # Find similar songs based on queries
├── tests/              # Test files for all components
│   ├── test_query_enricher.py    # Tests query enrichment
│   ├── test_query_analyzer.py    # Tests query analysis  
│   ├── test_song_analyzer.py     # Tests song analysis
│   └── README.md               # Test documentation
├── data/
│   ├── processed/      # Processed song data
│   └── raw/           # Raw song data
├── Dockerfile         # Docker configuration
├── Makefile          # Build and run commands
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Quick Start with Docker

1. Build and access the container terminal:
```bash
make terminal
```

2. Once inside the container, run queries:
```bash
python scripts/find_similar_songs.py "happy upbeat songs"
```

## Available Make Commands

- `make build` - Build the Docker image
- `make shell` - Start an interactive shell in a new container
- `make run query="your query"` - Run the playlist generator with a specific query
- `make clean` - Remove containers and images
- `make terminal` - Build (or rebuild) and access container terminal
- `make help` - Show all available commands

## Environment Variables

The following environment variables are required:

```
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT=your_deployment_name
AZURE_OPENAI_MODEL=your_model_name
```

These are configured in the Dockerfile for development purposes. For production, use secure environment variable management.

## Dependencies

Main dependencies include:
- openai>=1.0.0
- faiss-cpu>=1.7.0
- sentence-transformers>=2.2.0
- instructor>=0.4.8
- pydantic==2.6.3
- pandas>=1.5.0
- numpy>=1.21.0

For a complete list, see `requirements.txt`.

## Usage Examples

1. Find happy songs:
```bash
python scripts/find_similar_songs.py "happy upbeat songs for a party"
```

2. Find relaxing music:
```bash
python scripts/find_similar_songs.py "calm relaxing songs for meditation"
```

3. Find genre-specific music:
```bash
python scripts/find_similar_songs.py "classic rock songs from the 70s"
```

4. Preprocess and store songs:
```bash
python scripts/preprocess_songs.py
```

## Development

The project uses several key components:

- **QueryAnalyzer**: Processes natural language queries into structured formats
- **SongAnalyzer**: Analyzes songs using Azure OpenAI
- **EmbeddingStore**: Manages FAISS index operations
- **QueryEnricher**: Enhances queries with musical context

## Testing

The project includes comprehensive test files for all components located in the `tests/` directory.

### Available Test Files

1. **`test_query_enricher.py`** - Tests the QueryEnricher agent
   - Tests query enrichment with various music requests in Spanish
   - Shows how natural language queries get enhanced with musical context
   - Includes diverse test cases: party music, sad music, energetic songs, jazz, etc.

2. **`test_query_analyzer.py`** - Tests the QueryAnalyzer agent  
   - Tests conversion of natural language to structured query format
   - Shows the complete pipeline from enriched query to structured data
   - Tests various music styles and contexts

3. **`test_song_analyzer.py`** - Tests the SongAnalyzer agent
   - Tests song analysis with well-known songs (Beatles, Queen, Bad Bunny, etc.)
   - Tests with complete song data including album information
   - Shows when web search is triggered for unknown songs
   - Demonstrates structured output with mood, genre, and message analysis

### Running Tests

#### Individual Tests
```bash
cd tests

# Test query enrichment
python test_query_enricher.py

# Test query analysis 
python test_query_analyzer.py

# Test song analysis
python test_song_analyzer.py
```

#### Inside Docker Container
```bash
make terminal
cd tests
python test_query_enricher.py
```

### Test Output

All tests output pretty-printed JSON for easy reading:
- **Query Enricher**: Shows original vs enriched queries
- **Query Analyzer**: Shows structured query format with all fields
- **Song Analyzer**: Shows complete song analysis including genre, mood, and metadata

The tests help verify that:
- Natural language processing works correctly
- Song analysis produces structured, useful data
- Error handling works for edge cases
- The AI agents respond appropriately to different inputs

## Error Handling

The system includes robust error handling for:
- Missing files
- API errors
- Invalid queries
- Batch processing failures

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Managing Docker Containers

There are several ways to stop and manage the container:

1. If you're inside the container terminal:
```bash
# Just type 'exit' or press Ctrl+D to exit the container
exit
```

2. Using make commands from your host terminal:
```bash
# Stop running containers
make stop

# Clean up everything (stop containers and remove images)
make clean
```

3. Using Docker commands directly:
```bash
# List running containers
docker ps

# Stop the container
docker stop playlist-generator

# Remove the container
docker rm playlist-generator

# Remove the image
docker rmi playlist-generator
```

Note: When using `make terminal`, the container will automatically be removed when you exit (thanks to the `--rm` flag).
