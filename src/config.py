import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Directory structure
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))  # Get root directory
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# File Paths
FAISS_INDEX_PATH = os.path.join(DATA_DIR, 'faiss_index.index')
METADATA_PATH = os.path.join(DATA_DIR, 'faiss_metadata.pkl')
SONGS_CSV_PATH = os.path.join(DATA_DIR, 'songs.csv')

# Model Settings
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
MAX_SEARCH_RESULTS =10
MAX_CONTEXT_SIZE=10000