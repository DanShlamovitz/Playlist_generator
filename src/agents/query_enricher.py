from openai import AsyncAzureOpenAI
import instructor
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging
import time
from datetime import datetime

# Load environment variables
load_dotenv()

from src.utils.schemas import EnrichedQueryResponse
from src.utils.logging_config import setup_logger

# Configure logging
logger = setup_logger('query_enricher', 'preprocessing.log')

class QueryEnricher:
    def __init__(self):
        """Initialize the query enricher with Azure OpenAI client."""
        self.azure_client = AsyncAzureOpenAI(
            api_key=os.getenv('API_KEY'),
            api_version="2024-12-01-preview",
            azure_endpoint=os.getenv('ENDPOINT'),
        )
        self.client = instructor.patch(self.azure_client)

    async def enrich_query(self, query: str) -> str:
        """
        Enrich a user's music query with additional musical context and details.
        
        Args:
            query (str): Original user query
            
        Returns:
            str: Enriched query with additional musical context
        """
        response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": """You are a music expert that enriches user queries with additional musical context.
                    Given a basic music query, enhance it by:
                    1. Identifying implied musical elements not explicitly stated
                    2. Adding relevant musical terminology and concepts
                    3. Expanding abbreviated or colloquial terms
                    4. Including related genres, sub-genres, or musical movements
                    5. Adding temporal or cultural context when relevant
                    
                    Keep the enriched query natural and conversational, while making it more musically precise."""
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            max_tokens=1000,
            temperature=0.2,
            response_model=EnrichedQueryResponse
        )
        
        # Log the original query and enriched result
        logger.info({
            "query_original": query,
            "resultado_preprocesamiento": response.enriched_text
        })
        
        return response.enriched_text 