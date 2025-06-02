import asyncio
import functools
import httpx
from bs4 import BeautifulSoup
from googlesearch import search
from src.config import MAX_SEARCH_RESULTS, MAX_CONTEXT_SIZE
from typing import List, Tuple
import time


async def fetch_url_content(client: httpx.AsyncClient, url: str, max_size: int, semaphore: asyncio.Semaphore) -> Tuple[str, bool]:
    """
    Fetch content from a single URL with optimizations.
    
    Args:
        client: HTTP client with connection pooling
        url: URL to fetch
        max_size: Maximum content size to extract
        semaphore: Concurrency limiter
        
    Returns:
        Tuple of (content, success_flag)
    """
    async with semaphore:  # Limit concurrent requests
        try:
            # Optimized headers for faster responses
            headers = {
                'User-Agent': 'Mozilla/5.0 (compatible; PlaylistBot/1.0)',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Cache-Control': 'max-age=300'
            }
            
            response = await client.get(
                url, 
                headers=headers,
                follow_redirects=True
            )
            response.raise_for_status()
            
            # Fast text extraction with size limit
            soup = BeautifulSoup(response.text[:max_size * 4], "html.parser")  # Limit parsing size
            
            # Remove unnecessary elements quickly
            for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
                element.decompose()
            
            # Focus on main content areas
            main_content = (
                soup.find('main') or 
                soup.find('article') or 
                soup.find('div', class_=['content', 'main', 'article']) or
                soup.find('body')
            )
            
            if main_content:
                text = main_content.get_text(separator=" ", strip=True)
            else:
                text = soup.get_text(separator=" ", strip=True)
            
            # Clean and truncate text
            text = " ".join(text.split())[:max_size]
            
            return text if text else "", True
            
        except Exception as e:
            return "", False


async def web_search_context(query: str, max_articles: int = MAX_SEARCH_RESULTS, max_size: int = MAX_CONTEXT_SIZE) -> str:
    """
    Perform a fast asynchronous web search and extract context from the search results.
    
    Optimizations:
    - Concurrent URL fetching with connection pooling
    - Reduced timeouts for faster failures
    - Early termination when enough content is found
    - Limited concurrency to avoid overwhelming servers
    - Optimized text extraction
    
    Args:
        query (str): The search query
        max_articles (int): Maximum number of articles to search
        max_size (int): Maximum size of context to extract from each article
        
    Returns:
        str: Concatenated context from all articles
    """
    start_time = time.time()
    
    try:
        # Get URLs with timeout
        loop = asyncio.get_running_loop()
        urls = await asyncio.wait_for(
            loop.run_in_executor(None, functools.partial(search, query, num=max_articles)),
            timeout=10.0  # Reduced timeout for Google search
        )
        urls = list(urls)[:max_articles]  # Ensure we don't exceed limit
        
        if not urls:
            return ""

        # Limit concurrent requests to avoid overwhelming servers
        max_concurrent = min(5, len(urls))
        semaphore = asyncio.Semaphore(max_concurrent)
        
        # Optimized HTTP client with connection pooling
        timeout = httpx.Timeout(
            connect=3.0,  # Fast connection timeout
            read=5.0,     # Fast read timeout
            write=2.0,
            pool=10.0
        )
        
        limits = httpx.Limits(
            max_keepalive_connections=10,
            max_connections=20,
            keepalive_expiry=30.0
        )

        async with httpx.AsyncClient(
            timeout=timeout,
            limits=limits
        ) as client:
            
            # Process URLs concurrently
            tasks = [
                fetch_url_content(client, url, max_size, semaphore) 
                for url in urls
            ]
            
            # Use asyncio.as_completed for early results
            context_parts = []
            total_context_size = 0
            max_total_context = max_size * max_articles
            
            completed_tasks = asyncio.as_completed(tasks)
            
            for task in completed_tasks:
                try:
                    content, success = await task
                    
                    if success and content:
                        context_parts.append(content)
                        total_context_size += len(content)
                        
                        # Early termination if we have enough content
                        if total_context_size >= max_total_context or len(context_parts) >= max_articles:
                            # Cancel remaining tasks
                            for remaining_task in tasks:
                                if not remaining_task.done():
                                    remaining_task.cancel()
                            break
                            
                except Exception:
                    continue
        
        elapsed_time = time.time() - start_time
        print(f"🔍 Web search completed in {elapsed_time:.2f}s - Found {len(context_parts)} sources")
        
        return "\n\n".join(context_parts) if context_parts else ""
        
    except asyncio.TimeoutError:
        print("⚠️  Web search timed out - using cached results")
        return ""
    except Exception as e:
        print(f"⚠️  Web search failed: {str(e)[:100]}...")
        return ""


def get_song_query(song_data: dict) -> str:
    """
    Generate an optimized search query for a song.
    
    Args:
        song_data (dict): Dictionary containing song information
        
    Returns:
        str: Formatted search query optimized for speed and relevance
    """
    # More specific queries tend to return better results faster
    artist = song_data.get('artista', '')
    song = song_data.get('cancion', '')
    album = song_data.get('album', '')
    year = song_data.get('año', '')
    
    # Build query with most important information first
    query_parts = []
    
    if song:
        query_parts.append(f'"{song}"')  # Exact match for song title
    if artist:
        query_parts.append(f'"{artist}"')  # Exact match for artist
    if album:
        query_parts.append(f'album "{album}"')
    if year:
        query_parts.append(f'{year}')
    
    # Add specific terms to get music-related results
    query_parts.append('song music lyrics')
    
    return ' '.join(query_parts)


# Cache for repeated queries (simple in-memory cache)
_search_cache = {}
_cache_max_size = 100
_cache_expiry = 3600  # 1 hour


async def cached_web_search_context(query: str, max_articles: int = MAX_SEARCH_RESULTS, max_size: int = MAX_CONTEXT_SIZE) -> str:
    """
    Web search with caching for repeated queries.
    
    Args:
        query: Search query
        max_articles: Maximum articles to fetch
        max_size: Maximum content size per article
        
    Returns:
        str: Cached or fresh search results
    """
    # Check cache first
    cache_key = f"{query}:{max_articles}:{max_size}"
    current_time = time.time()
    
    if cache_key in _search_cache:
        cached_result, cache_time = _search_cache[cache_key]
        if current_time - cache_time < _cache_expiry:
            print(f"🎯 Using cached search results for: {query[:50]}...")
            return cached_result
    
    # Perform fresh search
    result = await web_search_context(query, max_articles, max_size)
    
    # Cache the result (with simple LRU eviction)
    if len(_search_cache) >= _cache_max_size:
        # Remove oldest entry
        oldest_key = min(_search_cache.keys(), key=lambda k: _search_cache[k][1])
        del _search_cache[oldest_key]
    
    _search_cache[cache_key] = (result, current_time)
    
    return result
