from openai import AsyncAzureOpenAI
import instructor
import json
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging
import time
from datetime import datetime

# Load environment variables
load_dotenv()

from src.config import API_KEY, ENDPOINT, DEPLOYMENT
from src.utils.schemas import StructureModel
from src.utils.web_search import web_search_context, get_song_query
from src.utils.logging_config import setup_logger

# Configure logging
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
                    "content": """Sos un experto musical que analiza canciones y extrae información estructurada.
                    Si la información proporcionada es suficiente, completa los campos requeridos y usa thinking='complete'.
                    Si hay campos importantes que no puedes completar con confianza, usa thinking='needs_more_info'."""
                },
                {
                    "role": "user",
                    "content": f"Analiza esta canción y extrae la información estructurada: {json.dumps(song_data, ensure_ascii=False)}"
                }
            ],
            max_tokens=1000,
            temperature=0.6,
            response_model=StructureModel,
        )
        
        needs_web_search = initial_response.thinking == "needs_more_info"
        
        if needs_web_search:
            query = get_song_query(song_data)
            context = await web_search_context(query)
            
            # Generate structured response using AI with web context
            response = await self.client.chat.completions.create(
                model=os.getenv('AZURE_DEPLOYMENT'),
                messages=[
                    {
                        "role": "system",
                        "content": "Sos un experto musical que analiza canciones y extrae información estructurada usando el contexto proporcionado. Asegúrate de usar thinking='complete' ya que tienes toda la información necesaria.",
                    },
                    {
                        "role": "system",
                        "content": f"Contexto adicional sobre la canción: {context}",
                    },
                    {
                        "role": "user",
                        "content": f"Analiza esta canción con el contexto adicional y extrae la información estructurada: {json.dumps(song_data, ensure_ascii=False)}"
                    }
                ],
                max_tokens=1000,
                temperature=0.6,
                response_model=StructureModel,
            )
            response_dict = response.model_dump()
        else:
            response_dict = initial_response.model_dump()
        
        # Handle None values
        for key, value in response_dict.items():
            if value is None:
                response_dict[key] = ""
        
        # Log preprocessing information with line breaks
        if needs_web_search: status = "Necesito más información"
        else:  status = "Tengo suficiente información"
            
        logger.info(f"""
                        Canción: {song_name}
                        Estado: {status}
                        Preprocesamiento:
                        {json.dumps(response_dict, indent=2, ensure_ascii=False)}
                    """)
                
        return response_dict 