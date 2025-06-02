"""
La idea es generar un algoritmo de busqueda.
1. Nos llega la query del usuario.
2. La pasamos por el enricher
3. La pasamos por el analyzer y ranker
4. Algoritmo de busqueda

El algoritmo de busqueda hace lo siguiente:
Recorre campo a campo los outputs estructurados del query. Pero los recorre en orden de importancia. Primero va a recorrer el campo
que mayor peso tenga. Para ese primer campo, obtiene los k vectores más cercanos (digamos k=50). Es decir, las 100 canciones
que mejor matchean con el query EN ESE CAMPO.

Luego, se le asigna un score a cada canción. El score va a estar compuesto por la similitud coseno entre el vector de la query y el vector de
la canción multiplicado por el peso que tiene ese campo.

song_score = ( np.dot(query_vector, song_vector)/ (np.linalg.norm(q_vector) * np.linalg.norm(song_vector)) ) * score

Donde score es el puntaje que le asigna a ese campo el query ranker.

Una vez hecho esto, esas 100 canciones van a ser evaluadas y re-pesadas respecto de cada uno de los restantes campos. Se calcula el 
song_score respecto de cada campo y se los suma a todos. Esa suma es el score final de la canción. Devolvemos c canciones, donde c es el
número de canciones que pidió el usuario. Si no pidió ningún número en particular, se devuelven 50 canciones.
"""

import numpy as np

from src.models.embedding_model import EmbeddingModel
from config import EMBEDDING_MODEL_NAME

class SearchAlgorithm():
    def __init__(self):
        self.embedding_model = EmbeddingModel(EMBEDDING_MODEL_NAME)

    def search_base(self, query):
        fields = {
            "artist_name": str(query.get("artist_name", "null")),
            "artist_genre": str(query.get("artist_genre", "null")),
            "time_period": str(query.get("time_period", "null")),
            "mood": str(query.get("mood", "null")),
            "message": str(query.get("message", "null")),
            "language": str(query.get("language", "null")),
            "locale_or_culture": str(query.get("locale_or_culture", "null")),
            "circumstance": str(query.get("circumstance", "null")),
            "length": str(query.get("length", "null")),
            "avoid": str(query.get("avoid", "null")),
        }

        # Insert each field into its corresponding index
        for key, field_value in fields.items():
            embedding = self.embedding_model.get_embedding(field_value)
            embedding = embedding/np.linalg.norm(embedding)
            embedding = embedding.reshape(1, -1)

            self.indices[key].add(embedding)
            self.metadata[key].append(query)
