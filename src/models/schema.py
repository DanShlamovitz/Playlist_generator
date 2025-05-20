from pydantic import BaseModel, Field
from typing import Optional, Literal



#hay que ver que onda el schema del modelo estructurado para ver si necesita elmsmo thinkikg o otro 
class EnrichedQueryResponse(BaseModel):
    """Model for the enriched query response."""
    enriched_text: str = Field(default="", description="The enriched query text with additional musical context")

class StructureModel(BaseModel):
    thinking: Literal["complete", "needs_more_info"] = Field(
        description="Indicates if the analysis is complete or needs more information from web search"
    )
    artist_name: Optional[str] = Field(description="Nombre de el/los artista")
    artist_genre: Optional[str] = Field(description="Genero que suele tocar ese artista")
    year: Optional[str] = None
    mood: Optional[str] = Field(description="Estado de animo o sentimiento que transmite la cancion")
    message: Optional[str] = Field(description="Mensaje que transmiten las canciones a partir de la lestra y la historia de la banda")
    ammount_of_songs: Optional[int] = Field(description="Cantidad de canciones de la playlist, si no especifica no poner nada") 