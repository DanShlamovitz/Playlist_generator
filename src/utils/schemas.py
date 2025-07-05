from pydantic import BaseModel, Field
from typing import Optional, Literal, List



#hay que ver que onda el schema del modelo estructurado para ver si necesita elmsmo thinkikg o otro 
class QuerySpecificityResponse(BaseModel):
    """Model for checking if a query is specific enough."""
    is_specific: bool = Field(description="Whether the query provides enough specific information")
    missing_aspects: List[str] = Field(description="List of important aspects that are missing from the query")
    suggested_questions: List[str] = Field(description="2-3 suggested follow-up questions to get more specific information")
    explanation: str = Field(description="Brief explanation of why the query needs more information")

class EnrichedQueryResponse(BaseModel):
    """Model for the enriched query response."""
    enriched_text: str = Field(default="", description="The enriched query text with additional musical context")

class QueryStructureModel(BaseModel):
    artist_name: Optional[str] = Field(description="The names of all the artists or bands requested by the prompt")
    artist_name_importance: Optional[int] = Field(description="Importance score (1-10) for artist_name field. Mandatory if artist_name is filled.")
    artist_name_specificity: int = 10

    artist_genre: Optional[str] = Field(description="All of the music genres requested by the prompt")
    artist_genre_importance: Optional[int] = Field(description="Importance score (1-10) for artist_genre field. Mandatory if artist_genre is filled.")
    artist_genre_specificity: int = 9
    
    time_period: Optional[str] = Field(description="These are the time periods that the user wants to hear music from.")
    time_period_importance: Optional[int] = Field(description="Importance score (1-10) for time_period field. Mandatory if time_period is filled.")
    time_period_specificity: int = 8
    
    mood: Optional[str] = Field(description="The atmosphere/mood that the prompt is requesting. Look for any subjective words that point towards a certain vibe, feeling, atmosphere or mood.")
    mood_importance: Optional[int] = Field(description="Importance score (1-10) for mood field. Mandatory if mood is filled.")
    mood_specificity: int = 2
    
    message: Optional[str] = Field(description="The theme, message or meaning that the music transmits.")
    message_importance: Optional[int] = Field(description="Importance score (1-10) for message field. Mandatory if message is filled.")
    message_specificity: int = 5
    
    number_of_songs: Optional[int] = Field(description="The number of songs requested by the prompt.")
    number_of_songs_importance: Optional[int] = Field(description="Importance score (1-10) for number_of_songs field. Mandatory if number_of_songs is filled.")
    number_of_songs_specificity: int = 0
    
    language: Optional[str] = Field(description="This refers to the language in which the songs are written.")
    language_importance: Optional[int] = Field(description="Importance score (1-10) for language field. Mandatory if language is filled.")
    language_specificity: int = 6
    
    locale_or_culture: Optional[str] = Field(description="The place and/or culture of origin of the requested music.")
    locale_or_culture_importance: Optional[int] = Field(description="Importance score (1-10) for locale_or_culture field. Mandatory if locale_or_culture is filled.")
    locale_or_culture_specificity: int = 7
    
    instrumental: Optional[str] = Field(description="The instruments/vocals that are used in the music. What the most characteristic instruments and vocals are.")
    instrumental_importance: Optional[int] = Field(description="Importance score (1-10) for instrumental field. Mandatory if instrumental is filled.")
    instrumental_specificity: int = 0
    
    circumstance: Optional[str] = Field(description="Circumstance or scenario in which the music is to be listened to.")
    circumstance_importance: Optional[int] = Field(description="Importance score (1-10) for circumstance field. Mandatory if circumstance is filled.")
    circumstance_specificity: int = 6
    
    length: Optional[str] = Field(description="Any restrictions with respect to the length of the songs.")
    length_importance: Optional[int] = Field(description="Importance score (1-10) for length field. Mandatory if length is filled.")
    length_specificity: int = 4
    
    avoid: Optional[str] = Field(description="Any trait or characteristic that the user wants to exclude from the music. Things to avoid. Any particular artists, albums, songs, genres or instruments that the user wants to avoid.")
    avoid_importance: Optional[int] = Field(description="Importance score (1-10) for avoid field. Mandatory if avoid is filled.")
    avoid_specificity: int = 0

    number_of_requested_songs: int = Field(description="The number of songs requested by the prompt. if there is not any number in spesific fields, set this field to 1")
    playlist_name: Optional[str] = Field(description="The name of the playlist that the user wants to create from 2 to 7 words describning what the playlist is about.")
class SongStructureModel(BaseModel):
    thinking: str = Field(description="Think cearfully about the meaning of each field to complete and complete each one accordingly, if you do not trust you kwnoledge complete te needs_more_info field and more info will be provided.")
    song_name: str = Field(description="The name of the song")
    artist_name: Optional[str] = Field(description="The names of all the artists or bands officially credited with publishing the song.")
    artist_genre: Optional[str] = Field(description="All of the music genres to which the song belongs.")
    time_period: Optional[str] = Field(description="The exact year in which the song was published")
    mood: Optional[str] = Field(description="The atmosphere/mood of the song. What vibe, feeling, atmosphere or mood the song generates.")
    message: Optional[str] = Field(description="The theme, message or meaning that the song transmits.")
    number_of_songs: int = 1
    language: Optional[str] = Field(description="This refers to the language in which the song is written.")
    locale_or_culture: Optional[str] = Field(description="The place and/or culture of origin of the song.")
    instrumental: Optional[str] = Field(description="The instruments/vocals that are used in the song. What the most characteristic instruments and vocals of the song are.")
    circumstance: Optional[str] = Field(description="Circumstances or scenarios in which the song would most likely be listened to.")
    length: Optional[str] = Field(description="The length of the song, expressed as <minutes>:<seconds>.")
    avoid: str = ""
    needs_more_info: bool = Field(description="If you do not trust your knowledge it is very important to set this value as True else set it as False")

