import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))  # Get root directory
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

FAISS_INDEX_PATH = os.path.join(DATA_DIR, 'faiss_index.index')
METADATA_PATH = os.path.join(DATA_DIR, 'faiss_metadata.pkl')
SONGS_CSV_PATH = os.path.join(DATA_DIR, 'test_scraped_songs.csv')
FAISS_MULTI_VECTOR_PATH = os.path.join(DATA_DIR, "vector_stores")

EMBEDDING_MODEL_NAME = "intfloat/e5-large-v2"
MAX_SEARCH_RESULTS =10
MAX_CONTEXT_SIZE=10000