import asyncio
import functools
import httpx
from bs4 import BeautifulSoup
from googlesearch import search
from src.config import MAX_SEARCH_RESULTS, MAX_CONTEXT_SIZE
import logging

logger = logging.getLogger(__name__)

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
    try:
        loop = asyncio.get_running_loop()
        urls = await loop.run_in_executor(None, functools.partial(search, query, num=max_articles))
        urls = list(urls)  # Convert generator to list to avoid exhaustion
        
        if not urls:
            logger.warning(f"No search results found for query: {query}")
            return ""

        context_parts = []
        async with httpx.AsyncClient(timeout=20.0) as client:
            for url in urls:
                try:
                    logger.debug(f"Fetching content from: {url}")
                    response = await client.get(url)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    # Get text and clean it up
                    text = soup.get_text(separator=" ", strip=True)
                    text = " ".join(text.split())  # Normalize whitespace
                    
                    if text:
                        context_parts.append(text[:max_size])
                    
                except Exception as e:
                    logger.error(f"Error processing URL {url}: {str(e)}")
                    continue

        return "\n\n".join(context_parts) if context_parts else ""
        
    except Exception as e:
        logger.error(f"Error in web search: {str(e)}")
        return ""

def get_song_query(song_data: dict) -> str:
    """
    Generate a search query for a song.
    
    Args:
        song_data (dict): Dictionary containing song information
        
    Returns:
        str: Formatted search query
    """
    try:
        return f"Informacion de {song_data['cancion']} de {song_data['artista']} del album {song_data['album']} {song_data['año']}"
    except KeyError as e:
        logger.error(f"Missing required field in song_data: {str(e)}")
        return "" 