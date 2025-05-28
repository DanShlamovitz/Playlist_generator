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

from src.utils.schemas import QueryStructureModel
from src.agents.query_enricher import QueryEnricher
from src.utils.logging_config import setup_logger
from src.prompts.prompts_query_analyzer import ZERO_SHOT_QUERY_PARSER

logger = setup_logger('query_analyzer', 'preprocessing.log')

class QueryAnalyzer:
    def __init__(self):
        """Initialize the query analyzer with Azure OpenAI client."""
        self.azure_client = AsyncAzureOpenAI(
            api_key=os.getenv('API_KEY'),
            api_version="2024-12-01-preview",
            azure_endpoint=os.getenv('ENDPOINT'),
        )
        self.client = instructor.patch(self.azure_client)
        self.enricher = QueryEnricher()

    async def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze a search query and convert it to structured format.
        First enriches the query with additional musical context.
        
        Args:
            query (str): Natural language query from user
            
        Returns:
            Dict[str, Any]: Structured query matching the song schema
        """
        enriched_query = await self.enricher.enrich_query(query)
        logger.info(f"Query after enrichment: {enriched_query}")
        response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": f"{ZERO_SHOT_QUERY_PARSER}",
                },
                {
                    "role": "user",
                    "content": f"Please analyze this music search query: {enriched_query}"
                }
            ],
            max_tokens=1000,
            temperature=0.3,
            response_model=QueryStructureModel,
        )
        
        response_dict = response.model_dump()
        
        for key, value in response_dict.items():
            if value is None:
                response_dict[key] = ""
        
        logger.info(f"""
                    Query original: {query}
                    Preprocesamiento:
                    {json.dumps(response_dict, indent=2, ensure_ascii=False)}
                    """)
                
        return response_dict 