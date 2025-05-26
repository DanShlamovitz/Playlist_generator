# Playlist Generator

Un generador de playlists que utiliza embeddings y procesamiento de lenguaje natural para encontrar canciones similares basadas en análisis de letras y características musicales.

## Estructura del Proyecto

```
src/
├── agents/
│   ├── song_analyzer.py     # Analiza canciones individuales
│   └── query_analyzer.py    # Procesa consultas de búsqueda
├── utils/
│   ├── embedding_store.py   # Manejo de embeddings y búsqueda
│   ├── logging_config.py    # Configuración de logs
│   └── schemas.py          # Esquemas de datos
├── data/                    # Almacenamiento de datos
│   ├── songs.csv           # Dataset de canciones
│   └── faiss/              # Índices FAISS
└── config.py               # Configuración global

```

## Requisitos

- Python 3.8+
- Azure OpenAI API key

## Configuración

1. Clonar el repositorio:
```bash
git clone <repository-url>
cd Playlist_generator
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Configurar variables de entorno:
Crear un archivo `.env` en la raíz del proyecto:
```
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=your-endpoint
```

## Uso

1. Preprocesar canciones:
```bash
python preprocess_songs.py
```
Este script:
- Lee las canciones del archivo CSV
- Procesa cada canción usando el SongAnalyzer
- Almacena los embeddings en el índice FAISS

2. Buscar canciones similares:
```bash
python find_similar_songs.py "descripción de la canción que buscas"
```

## Características

- Procesamiento serial de canciones
- Análisis de letras y características musicales
- Búsqueda semántica usando embeddings
- Almacenamiento eficiente con FAISS
- Integración con Azure OpenAI

## Notas

- El procesamiento de canciones se realiza de manera secuencial para evitar problemas de rate limiting
- Los embeddings se almacenan localmente usando FAISS para búsquedas eficientes
- Se requiere una API key válida de Azure OpenAI para el funcionamiento
