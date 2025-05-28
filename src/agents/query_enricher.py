from openai import AsyncAzureOpenAI
import instructor
from typing import Dict, Any
import os
from dotenv import load_dotenv
import time
import json
from datetime import datetime

load_dotenv()

from src.utils.schemas import EnrichedQueryResponse
from src.prompts.prompts_query_enricher import QUERY_ENRICHER_PROMPT

class QueryEnricher:
    def __init__(self, prompt = QUERY_ENRICHER_PROMPT):
        """Initialize the query enricher with Azure OpenAI client."""
        self.azure_client = AsyncAzureOpenAI(
            api_key=os.getenv('API_KEY'),
            api_version="2024-12-01-preview",
            azure_endpoint=os.getenv('ENDPOINT'),
        )
        self.client = instructor.patch(self.azure_client)
        self.prompt = prompt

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
                    "content": self.prompt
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
        
        return response.enriched_text 