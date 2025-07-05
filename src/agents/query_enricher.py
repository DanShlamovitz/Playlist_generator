from openai import AsyncAzureOpenAI
import instructor
from typing import Dict, Any, Tuple
import os
from dotenv import load_dotenv
import time
import json
from datetime import datetime

load_dotenv()

from src.utils.schemas import EnrichedQueryResponse, QuerySpecificityResponse
from src.prompts.prompts_query_enricher import QUERY_ENRICHER_PROMPT, QUERY_SPECIFICITY_PROMPT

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

    async def check_query_specificity(self, query: str, conversation_history: list[str] = None) -> QuerySpecificityResponse:
        """
        Check if a query is specific enough or needs more information.
        Takes into account the conversation history for context.
        """
        # Combine conversation history with current query for context
        full_context = query
        if conversation_history:
            full_context = " ".join(conversation_history) + " " + query

        # If we've already asked 1 question (conversation_history has 1 item),
        # this would be the second question, so we should proceed
        if conversation_history and len(conversation_history) >= 1:
            return QuerySpecificityResponse(
                is_specific=True,
                missing_aspects=[],
                suggested_questions=[],
                explanation="Proceeding with available information to avoid too many questions."
            )

        response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": QUERY_SPECIFICITY_PROMPT
                },
                {
                    "role": "user",
                    "content": full_context
                }
            ],
            max_tokens=1000,
            temperature=0.2,
            response_model=QuerySpecificityResponse
        )
        return response

    async def interactive_enrichment(self, initial_query: str, conversation_history: list[str] = None) -> Tuple[str, str]:
        """
        Interactively enrich a query by asking for more specific information.
        Returns the current query and the next question to ask (if any).
        Limited to maximum 2 questions.
        """
        # Use conversation history if provided, otherwise start fresh
        history = conversation_history if conversation_history else []
        current_query = initial_query
        
        # If we've already asked 1 question, don't ask more
        if len(history) >= 1:
            return current_query, ""
        
        # Check query specificity with context
        specificity = await self.check_query_specificity(current_query, history)
        
        # If query is not specific enough and we have a question, return it
        if not specificity.is_specific and specificity.suggested_questions:
            return current_query, specificity.suggested_questions[0]
            
        # If query is specific enough or we've reached the limit, return no question
        return current_query, ""

    async def enrich_query(self, query: str, conversation_history: list[str] = None) -> str:
        """
        Enrich a user's music query with additional musical context and details.
        Takes into account the conversation history for context.
        
        Args:
            query (str): Original user query
            conversation_history (list[str]): Previous conversation messages
            
        Returns:
            str: Enriched query with additional musical context
        """
        # Combine conversation history with current query for context
        full_context = query
        if conversation_history:
            full_context = " ".join(conversation_history) + " " + query

        response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": self.prompt
                },
                {
                    "role": "user",
                    "content": full_context
                }
            ],
            max_tokens=1000,
            temperature=0.2,
            response_model=EnrichedQueryResponse
        )
        
        return response.enriched_text 