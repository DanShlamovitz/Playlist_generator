from openai import AsyncAzureOpenAI
import instructor
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging
import time
import json
from datetime import datetime

load_dotenv()

from src.utils.schemas import EnrichedQueryResponse
from src.utils.logging_config import setup_logger
from src.prompts.prompts_query_enricher import QUERY_ENRICHER_PROMPT

logger = setup_logger('query_enricher', 'search_results.log')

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
                    "content": QUERY_ENRICHER_PROMPT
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
        
        logger.info(f"""
                    Query original: {query}
                    Query enriquecida:
                    {json.dumps(response.enriched_text, indent=2, ensure_ascii=False)}
                    """)
        
        return response.enriched_text 