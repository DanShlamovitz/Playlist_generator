# Playlist Generator

A sophisticated playlist generator that uses Azure OpenAI and natural language processing to find similar songs based on user queries. The system features a **Multi-Field Embedding Store** that analyzes songs across multiple dimensions (mood, genre, artist, message, etc.) for highly accurate and contextual music recommendations.

## 🎯 Key Features

- **Multi-Field Semantic Search**: Songs are analyzed and indexed across 10 different fields for nuanced similarity matching
- **Natural Language Processing**: Convert conversational queries into structured search parameters
- **Azure OpenAI Integration**: Advanced song analysis using GPT models
- **FAISS Vector Database**: High-performance similarity search with cosine similarity
- **Real Song Database**: Load and process songs from CSV datasets
- **Query Enrichment**: Enhance user queries with musical context and terminology
- **Modern Web Interface**: Beautiful Streamlit interface with Spotify-inspired design
- **Direct Spotify Integration**: Create playlists in your Spotify account with one click
- **Docker Support**: Containerized deployment for easy setup

## 💫 Web Interface Features

Our modern Streamlit interface offers:

- **Elegant Dark Theme**: Spotify-inspired dark mode with gradient backgrounds
- **Glassmorphism Effects**: Modern glass-like cards with subtle blur effects
- **Responsive Design**: Adapts beautifully to different screen sizes
- **Interactive Elements**: 
  - Natural language query input
  - One-click Spotify playlist creation
  - Real-time song card display
- **Visual Feedback**:
  - Loading animations
  - Success celebrations
  - Hover effects
  - Beautiful typography
- **Simplified UX**: Clean, intuitive interface focused on the essentials

## 🏗️ Project Structure

```
.
├── src/
│   ├── agents/                    # AI agents for analysis
│   │   ├── query_analyzer.py      # Structure natural language queries
│   │   ├── query_enricher.py      # Enhance queries with context
│   │   └── song_analyzer.py       # Analyze song characteristics
│   ├── models/                    # Data models and embedding
│   │   └── embedding_model.py     # Sentence transformer models
│   ├── utils/                     # Core utilities
│   │   ├── multi_embedding_store.py  # Multi-field FAISS store
│   │   ├── spotify.py            # Spotify playlist creation
│   │   └── embedding_store.py     # Legacy single-field store
│   ├── search_algorithm/          # Search logic
│   ├── prompts/                   # AI prompts and templates
│   └── config.py                  # Configuration settings
├── scripts/
│   ├── preprocess_songs.py       # Load songs into database
│   ├── find_similar_songs.py     # Search for similar songs
│   └── app.py                    # Streamlit web interface
├── tests/                         # Comprehensive test suite
│   ├── test_multi_embedding_store.py  # Multi-field store tests
│   ├── test_query_enricher.py    # Query enrichment tests
│   ├── test_query_analyzer.py    # Query analysis tests
│   └── test_song_analyzer.py     # Song analysis tests
├── data/
│   ├── processed/                 # Processed song embeddings
│   ├── vector_stores/            # FAISS indices and metadata
│   └── raw/                      # Raw song datasets (CSV)
├── Dockerfile                    # Docker configuration
├── Makefile                     # Build and run commands
├── requirements.txt             # Python dependencies
└── README.md                   # This documentation
```

## 🚀 Quick Start

### Using Docker (Recommended)

1. **Access container terminal:**
```bash
make terminal
```

2. **Process your song database:**
```bash
python scripts/preprocess_songs.py
```

3. **Launch the Web Interface:**
```bash
streamlit run scripts/app.py
```

The web interface will open automatically in your browser, where you can:
- Enter natural language queries to describe your desired playlist
- Create playlists directly in your Spotify account
- Experience our beautiful, Spotify-inspired dark theme
- View results in an elegant card-based layout

### Direct Python Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set environment variables:**
```bash
export AZURE_OPENAI_API_KEY="your_api_key"
export AZURE_OPENAI_ENDPOINT="your_endpoint"
# ... (see Environment Variables section)
```

3. **Run the system:**
```bash
# First, process the song database
python scripts/preprocess_songs.py

# Then launch the web interface
streamlit run scripts/app.py
```

## 🎵 Available Scripts

### 1. Data Preprocessing (`preprocess_songs.py`)
Process and embed songs into the vector database:
```bash
# Process all songs
python scripts/preprocess_songs.py

# Process limited number of songs (for testing)
python scripts/preprocess_songs.py --max-songs 10
```

### 2. Song Search (`find_similar_songs.py`)
Search for songs via command line:
```bash
# Basic search
python scripts/find_similar_songs.py "your query here"

# Specify number of results
python scripts/find_similar_songs.py "your query here" -n 10

# Create Spotify playlist
python scripts/find_similar_songs.py "your query here" -p
```

### 3. Web Interface (`app.py`)
Launch the Streamlit web interface:
```bash
streamlit run scripts/app.py
```
Features:
- Modern Spotify-inspired dark theme
- Elegant glassmorphism design
- Natural language query input
- Direct Spotify playlist creation
- Beautiful song card display
- Interactive animations and effects
- Responsive layout for all devices

## 🧠 Multi-Field Embedding System

The core innovation is the **MultiEmbeddingStore** which analyzes songs across multiple semantic dimensions:

### Analyzed Fields:
- **`artist_name`**: Artist identity and style
- **`artist_genre`**: Musical genre classification  
- **`time_period`**: Era and decade characteristics
- **`mood`**: Emotional tone and feeling
- **`message`**: Lyrical themes and meaning
- **`language`**: Language and cultural context
- **`locale_or_culture`**: Geographic/cultural origin
- **`circumstance`**: Usage context (party, workout, etc.)
- **`length`**: Song duration preferences
- **`avoid`**: Elements to exclude from results

### How It Works:
1. **Song Analysis**: Each song is processed by `SongAnalyzer` to extract characteristics
2. **Multi-Field Embedding**: Each field gets its own embedding vector using sentence transformers
3. **FAISS Indexing**: Separate FAISS indices for each field enable field-specific similarity search
4. **Weighted Search**: Query importance weights determine field influence on final results
5. **Score Aggregation**: Final ranking combines similarity scores across all relevant fields

## 🛠️ Available Commands

### Docker Commands:
```bash
make build          # Build Docker image
make terminal       # Access container shell
make run query="..."  # Run with specific query
make clean          # Remove containers/images
make help           # Show all commands
```

### Testing Commands:
```bash
# Test multi-field embedding store with real songs
python tests/test_multi_embedding_store.py

# Test individual components
python tests/test_query_enricher.py
python tests/test_query_analyzer.py  
python tests/test_song_analyzer.py
```

## 🔧 Environment Variables

Required environment variables:

```bash
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT=your_deployment_name
AZURE_OPENAI_MODEL=gpt-4  # or your preferred model
```

## 📊 Usage Examples

### Basic Search Queries:
```bash
# Find energetic party music
python scripts/find_similar_songs.py "upbeat songs for a party"

# Find emotional ballads  
python scripts/find_similar_songs.py "sad romantic songs"

# Find genre-specific music
python scripts/find_similar_songs.py "classic rock from the 80s"

# Find contextual music
python scripts/find_similar_songs.py "relaxing music for studying"
```

### Advanced Multi-Language Support:
```bash
# Spanish queries
python scripts/find_similar_songs.py "música alegre para una fiesta"

# Mixed language/culture
python scripts/find_similar_songs.py "Latin pop songs with good vibes"
```

## 🧪 Testing & Validation

The project includes comprehensive tests that demonstrate real-world functionality:

### **`test_multi_embedding_store.py`** - Complete System Test
- **Real Song Loading**: Loads songs from CSV using `SongAnalyzer`
- **Multi-Query Testing**: Tests 5 different search scenarios
- **Results Validation**: Shows actual song names and artists found
- **Performance Metrics**: Displays similarity scores and rankings

**Sample Output:**
```
--- BÚSQUEDA 1: 'I'd love to hear some eighties pop!' ---
🔍 CANCIONES ENCONTRADAS:
🎵 1. 'Billie Jean'
   Artista: Michael Jackson
   Puntuación: 0.8542

🎵 2. 'Take On Me'  
   Artista: A-ha
   Puntuación: 0.7834
```

### Other Test Files:
- **`test_query_enricher.py`**: Query enhancement validation
- **`test_query_analyzer.py`**: Structured query conversion
- **`test_song_analyzer.py`**: Song characteristic extraction

### Running Tests:
```bash
# Run comprehensive system test
python tests/test_multi_embedding_store.py

# Test individual components
python tests/test_query_enricher.py
python tests/test_query_analyzer.py
python tests/test_song_analyzer.py
```

## 💾 Data Storage Architecture

### FAISS Files (per field):
```
data/vector_stores/
├── mood.index              # FAISS optimized vectors
├── mood.pkl                # Song reference metadata
├── artist_genre.index      # Genre-specific vectors  
├── artist_genre.pkl        # Genre metadata
├── ... (for each field)
└── songs.pkl              # Complete song database
```

### Storage Optimization:
- **Efficient Indexing**: Separate FAISS indices per field
- **Metadata Linking**: Numerical references to avoid data duplication
- **Persistent Storage**: Automatic save/load functionality
- **Scalable Design**: Supports thousands of songs efficiently

## 🎨 Key Components

### **MultiEmbeddingStore** (Core Engine)
- Multi-field FAISS indexing
- Automatic persistence and loading
- Weighted similarity search
- Song ranking and retrieval

### **AI Agents**
- **QueryAnalyzer**: Natural language → structured queries  
- **QueryEnricher**: Add musical context and terminology
- **SongAnalyzer**: Extract song characteristics using GPT

### **Models**
- **EmbeddingModel**: Sentence transformer integration
- Configurable model selection
- Optimized vector operations

## 🚀 Advanced Features

### Multi-Field Query Processing:
```python
# Each query gets importance weights for different fields:
{
  "mood": "happy energetic",
  "mood_importance": 0.8,
  "artist_genre": "pop",  
  "artist_genre_importance": 0.6,
  "time_period": "1980s",
  "time_period_importance": 0.4
}
```

### Smart Ranking Algorithm:
1. **Field-Specific Search**: Find top matches per field
2. **Score Weighting**: Apply importance multipliers  
3. **Aggregation**: Combine scores across all fields
4. **Final Ranking**: Sort by total weighted similarity

## 🔧 Development

### Adding New Fields:
1. Update `self.keys` in `MultiEmbeddingStore`
2. Modify song analysis prompts
3. Add importance weight handling
4. Rebuild indices with new field

### Extending Song Analysis:
1. Update `SongAnalyzer` prompts in `src/prompts/`
2. Modify data models if needed
3. Test with `test_song_analyzer.py`

## 🐛 Error Handling

Robust error handling for:
- **Missing song data**: Graceful degradation
- **API failures**: Retry logic and fallbacks  
- **FAISS index corruption**: Automatic rebuilding
- **Invalid queries**: User-friendly error messages
- **Large batch processing**: Progress tracking and recovery

## 📈 Performance

- **Sub-second search**: Optimized FAISS indices
- **Scalable storage**: Efficient multi-field architecture
- **Memory efficient**: Reference-based metadata storage
- **Batch processing**: Parallel song analysis capabilities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create a Pull Request

### Development Guidelines:
- Add tests for new functionality
- Update documentation for API changes
- Follow existing code structure and patterns
- Test with real song datasets

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔄 Recent Updates

- ✅ **Multi-Field Embedding Store**: Complete rewrite for better accuracy
- ✅ **Real Song Testing**: Integration with actual song databases
- ✅ **Improved Search Algorithm**: Weighted multi-field similarity
- ✅ **Enhanced Error Handling**: Robust data validation and recovery
- ✅ **Comprehensive Testing**: Real-world validation scenarios
