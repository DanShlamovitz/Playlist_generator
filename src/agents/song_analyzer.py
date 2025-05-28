from openai import AsyncAzureOpenAI
import instructor
import json
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging
import time
from datetime import datetime

load_dotenv()

from src.utils.schemas import SongStructureModel
from src.utils.web_search import web_search_context, get_song_query
from src.utils.logging_config import setup_logger, log_preprocessing
from src.prompts.prompts_song_analyzer import SONG_ANALYZER_PROMPT_BEFORE_THINKING, SONG_ANALYZER_PROMPT_NEEDS_MORE_INFO

logger = setup_logger('song_analyzer', 'preprocessing.log')

class SongAnalyzer:
    def __init__(self):
        """Initialize the song analyzer with Azure OpenAI client."""
        self.azure_client = AsyncAzureOpenAI(
            api_key=os.getenv('API_KEY'),
            api_version="2024-12-01-preview",
            azure_endpoint=os.getenv('ENDPOINT'),
        )
        self.client = instructor.patch(self.azure_client)

    async def analyze_song(self, song_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a song, first trying with available data, then using web search if needed.
        
        Args:
            song_data (Dict[str, Any]): Dictionary containing song information
            
        Returns:
            Dict[str, Any]: Structured data about the song
        """
        song_name = song_data.get('cancion', 'unknown')
        
        # First try to analyze with just the song data
        initial_response = await self.client.chat.completions.create(
            model=os.getenv('AZURE_DEPLOYMENT'),
            messages=[
                {
                    "role": "system",
                    "content": SONG_ANALYZER_PROMPT_BEFORE_THINKING
                },
                {
                    "role": "user",
                    "content": f"Analize the following song and extract all relevant information in a structured format:\n\n {json.dumps(song_data, ensure_ascii=False)}"
                }
            ],
            max_tokens=1000,
            temperature=0.6,
            response_model=SongStructureModel,
        )
        
        needs_web_search = initial_response.thinking == "needs_more_info"
        
        # Check if we need more information
        if needs_web_search:
            # Generate search query and get context
            query = get_song_query(song_data)
            context = await web_search_context(query)
            
            # Generate structured response using AI with web context
            response = await self.client.chat.completions.create(
                model=os.getenv('AZURE_DEPLOYMENT'),
                messages=[
                    {
                        "role": "system",
                        "content": SONG_ANALYZER_PROMPT_NEEDS_MORE_INFO,
                    },
                    {
                        "role": "system",
                        "content": f"Additional information and context about the song:\n\n {context}",
                    },
                    {
                        "role": "user",
                        "content": f"Analize the following song using the additional context provided. Extract all relevant information in a structured format: {json.dumps(song_data, ensure_ascii=False)}"
                    }
                ],
                max_tokens=1000,
                temperature=0.6,
                response_model=SongStructureModel,
            )
            response_dict = response.model_dump()
        else:
            response_dict = initial_response.model_dump()
        
        for key, value in response_dict.items():
            if value is None:
                response_dict[key] = ""
        
        log_preprocessing(logger, song_name, needs_web_search, response_dict)
                
        return response_dict 