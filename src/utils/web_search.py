import asyncio
import functools
import httpx
from bs4 import BeautifulSoup
from googlesearch import search
from src.config import MAX_SEARCH_RESULTS, MAX_CONTEXT_SIZE

async def web_search_context(query: str, max_articles: int = MAX_SEARCH_RESULTS, max_size: int = MAX_CONTEXT_SIZE) -> str:
    """
    Perform an asynchronous web search and extract context from the search results.
    
    Args:
        query (str): The search query
        max_articles (int): Maximum number of articles to search
        max_size (int): Maximum size of context to extract from each article
        
    Returns:
        str: Concatenated context from all articles
    """
    loop = asyncio.get_running_loop()
    urls = await loop.run_in_executor(None, functools.partial(search, query, num_results=max_articles))

    context_parts = []
    async with httpx.AsyncClient() as client:
        for url in urls:
            try:
                page = await client.get(url, timeout=10)
                page.raise_for_status()
                soup = BeautifulSoup(page.text, "html.parser")
                text = soup.get_text(separator=" ", strip=True)
                context_parts.append(text[:max_size])
            except Exception:
                continue

    return "\n\n".join(context_parts)

def get_song_query(song_data: dict) -> str:
    """
    Generate a search query for a song.
    
    Args:
        song_data (dict): Dictionary containing song information
        
    Returns:
        str: Formatted search query
    """
    return f"Informacion de {song_data['cancion']} de {song_data['artista']} del album {song_data['album']} {song_data['año']}" 