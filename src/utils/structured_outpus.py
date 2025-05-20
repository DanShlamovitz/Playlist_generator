from pydantic import BaseModel, Field


class StructureModel(BaseModel):
    thiking: str | None = Field(description = "Pensamiento del artista")
    artist_name: str | None = Field(description = "Nombre de el/los artista")
    artist_genre: str | None = Field(description = "Genero que suele tocar ese artista")
    year: str | None 
    mood: str | None
    message: str | None = Field(description = "Mensaje que transmiten las canciones a partir de la lestra y la historia de la banda")
    ammount_of_songs: int | None  = Field(description = "Cantidad de canciones de la playlist, si no especifica no poner nada")
