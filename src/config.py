import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Azure OpenAI Configuration
API_KEY = os.getenv('AZURE_API_KEY')
ENDPOINT = os.getenv('AZURE_ENDPOINT')
MODEL = os.getenv('AZURE_MODEL')
DEPLOYMENT = os.getenv('AZURE_DEPLOYMENT')

# Directory structure
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))  # Get root directory
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# File Paths
FAISS_INDEX_PATH = os.path.join(DATA_DIR, 'faiss_index.index')
METADATA_PATH = os.path.join(DATA_DIR, 'faiss_metadata.pkl')
SONGS_CSV_PATH = os.path.join(DATA_DIR, 'songs.csv')

# Model Settings
EMBEDDING_MODEL_NAME = os.getenv('EMBEDDING_MODEL_NAME', 'all-MiniLM-L6-v2')
MAX_SEARCH_RESULTS = int(os.getenv('MAX_SEARCH_RESULTS', '10'))
MAX_CONTEXT_SIZE = int(os.getenv('MAX_CONTEXT_SIZE', '10000')) 