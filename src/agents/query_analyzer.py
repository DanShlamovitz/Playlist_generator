from openai import AsyncAzureOpenAI
import instructor
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging
import time
import json
from datetime import datetime

# Load environment variables
load_dotenv()

from src.models.schema import StructureModel
from src.agents.query_enricher import QueryEnricher
from src.utils.logging_config import setup_logger

# Configure logging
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
        # First enrich the query with additional musical context
        enriched_query = await self.enricher.enrich_query(query)
        
        # Analyze the enriched query
        response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": """You are a music query analyzer that converts natural language queries into structured data.
                    Given a query about music preferences, extract relevant information about:
                    - Artist names or types
                    - Music genres
                    - Time periods or years
                    - Mood or emotional content
                    - Thematic messages or meanings
                    - Number of songs requested (if specified)
                    
                    Structure this information to match our standard song metadata format."""
                },
                {
                    "role": "user",
                    "content": f"Please analyze this music search query: {enriched_query}"
                }
            ],
            max_tokens=1000,
            temperature=0.3,
            response_model=StructureModel,
        )
        
        response_dict = response.model_dump()
        
        # Handle None values
        for key, value in response_dict.items():
            if value is None:
                response_dict[key] = ""
        
        # Log query analysis
        logger.info(f"""
                    Query original: {query}
                    Preprocesamiento:
                    {json.dumps(response_dict, indent=2, ensure_ascii=False)}
                    """)
                
        return response_dict 