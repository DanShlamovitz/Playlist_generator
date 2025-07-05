import streamlit as st
import asyncio
import sys
import os
from typing import List, Dict, Any
from datetime import datetime

# Add parent directory to Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from find_similar_songs import find_similar_songs

def run_async(coro):
    """Helper function to run async functions in Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

def set_custom_style():
    """Set custom CSS styles for the app."""
    st.markdown("""
        <style>
        /* Global styles */
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #1e1e1e 0%, #2a2a2a 100%);
            color: white;
        }
        
        .stTextArea textarea {
            background: rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 15px !important;
            padding: 15px !important;
            font-size: 1.1rem !important;
        }
        
        .stTextArea textarea:focus {
            border-color: #1DB954 !important;
            box-shadow: 0 0 15px rgba(29, 185, 84, 0.3) !important;
        }
        
        /* Main title */
        h1 {
            background: linear-gradient(120deg, #1DB954, #1ed760);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 3.5rem !important;
            font-weight: 800 !important;
            margin-bottom: 2rem !important;
            text-align: center;
        }
        
        /* Description text */
        .app-description {
            font-size: 1.2rem;
            color: rgba(255, 255, 255, 0.8);
            text-align: center;
            margin-bottom: 2rem;
            line-height: 1.6;
        }
        
        /* Song card */
        .song-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 1.5rem;
            margin: 1rem 0;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
            backdrop-filter: blur(10px);
            display: flex;
            align-items: center;
        }
        
        .song-card:hover {
            transform: translateY(-5px);
            background: rgba(255, 255, 255, 0.08);
            border-color: rgba(29, 185, 84, 0.5);
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
        }
        
        /* Song number */
        .song-number {
            font-size: 2rem;
            font-weight: bold;
            color: #1DB954;
            margin-right: 1.5rem;
            min-width: 3rem;
            text-align: center;
        }
        
        /* Song title */
        .song-title {
            font-size: 1.3rem;
            font-weight: 500;
            color: white;
        }
        
        /* Spotify section */
        .spotify-section {
            background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
            padding: 2rem;
            border-radius: 20px;
            text-align: center;
            margin: 2rem 0;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
        }
        
        .spotify-section h4 {
            font-size: 1.5rem;
            margin-bottom: 1rem;
            color: white;
        }
        
        .spotify-section p {
            color: rgba(255, 255, 255, 0.9);
            font-size: 1.1rem;
        }
        
        /* Custom button */
        .stButton > button {
            background: linear-gradient(90deg, #1DB954, #1ed760) !important;
            color: white !important;
            border: none !important;
            border-radius: 30px !important;
            padding: 0.8rem 2rem !important;
            font-size: 1.2rem !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
            margin: 2rem auto !important;
            display: block !important;
            width: auto !important;
            min-width: 300px !important;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 20px rgba(29, 185, 84, 0.3) !important;
        }
        
        /* Success message */
        .success-message {
            text-align: center;
            padding: 3rem;
            background: rgba(29, 185, 84, 0.1);
            border-radius: 20px;
            margin: 2rem 0;
        }
        
        .success-message h2 {
            color: #1DB954;
            font-size: 2rem;
            margin-bottom: 1rem;
        }
        
        .success-message p {
            color: rgba(255, 255, 255, 0.8);
            font-size: 1.2rem;
        }
        
        /* Toggle button */
        .stCheckbox {
            padding: 1rem !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border-radius: 10px !important;
            margin: 1rem 0 !important;
        }
        
        /* Info message */
        .stAlert {
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 10px !important;
        }
        
        /* Results header */
        .results-header {
            text-align: center;
            margin: 3rem 0;
            padding: 2rem;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .results-header h3 {
            color: white;
            font-size: 2rem;
            font-weight: 600;
            margin: 0;
        }

        /* Center container */
        .center-container {
            display: flex;
            justify-content: center;
            margin: 2rem 0;
        }

        /* Question card */
        .question-card {
            background: rgba(255, 255, 255, 0.08);
            border-radius: 15px;
            padding: 1.5rem;
            margin: 1rem 0;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .question-card input {
            background: rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 10px !important;
            padding: 10px !important;
            width: 100% !important;
            margin-top: 0.5rem !important;
        }

        /* Chat container */
        .chat-container {
            margin: 1rem 0;
            padding: 1rem;
            border-radius: 15px;
            background: rgba(255, 255, 255, 0.05);
        }

        /* User message */
        .user-message {
            background: rgba(29, 185, 84, 0.1);
            padding: 1rem;
            border-radius: 15px;
            margin: 0.5rem 0;
            margin-left: 20%;
            margin-right: 5%;
            border: 1px solid rgba(29, 185, 84, 0.2);
        }

        /* Assistant message */
        .assistant-message {
            background: rgba(255, 255, 255, 0.1);
            padding: 1rem;
            border-radius: 15px;
            margin: 0.5rem 0;
            margin-right: 20%;
            margin-left: 5%;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        /* Input container at bottom */
        .input-container {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            padding: 1rem;
            background: linear-gradient(180deg, rgba(30, 30, 30, 0) 0%, #1e1e1e 20%);
            z-index: 1000;
        }

        /* Chat content container */
        .chat-content {
            margin-bottom: 100px; /* Space for input container */
            overflow-y: auto;
        }

        /* Message timestamp */
        .message-time {
            display: block;
            font-size: 0.8rem;
            color: rgba(255, 255, 255, 0.5);
            margin-top: 0.5rem;
            text-align: right;
        }

        /* Song grid */
        .song-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 1rem;
            padding: 1rem;
        }

        .song-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 10px;
            padding: 1rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
        }

        .song-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            border-color: rgba(29, 185, 84, 0.5);
        }

        .song-number {
            color: #1DB954;
            font-size: 1.2rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }

        .song-title {
            font-size: 1.1rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
            color: white;
        }

        .song-artist {
            color: rgba(255, 255, 255, 0.7);
            font-size: 0.9rem;
        }
        </style>
    """, unsafe_allow_html=True)

def display_song_card(index: int, song_name: str):
    """Display a simplified song card."""
    st.markdown(f"""
        <div class="song-card">
            <div class="song-number">{index}</div>
            <div class="song-title">{song_name}</div>
        </div>
    """, unsafe_allow_html=True)

def main():
    # Set page config
    st.set_page_config(
        page_title="AI Playlist Generator",
        page_icon="🎵",
        layout="wide"
    )
    
    # Apply custom styling
    set_custom_style()

    # Initialize session state for interactive enrichment
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'current_query' not in st.session_state:
        st.session_state.current_query = ""
    if 'search_complete' not in st.session_state:
        st.session_state.search_complete = False
    if 'next_question' not in st.session_state:
        st.session_state.next_question = ""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'generating_playlist' not in st.session_state:
        st.session_state.generating_playlist = False
    if 'create_playlist' not in st.session_state:
        st.session_state.create_playlist = False

    def reset_session_state():
        """Reset all session state variables to their initial values"""
        st.session_state.conversation_history = []
        st.session_state.current_query = ""
        st.session_state.search_complete = False
        st.session_state.next_question = ""
        st.session_state.chat_history = []
        st.session_state.generating_playlist = False
        st.session_state.create_playlist = False
        # Clear any other session state variables that might have been added
        for key in list(st.session_state.keys()):
            if key.startswith('chat_input'):
                del st.session_state[key]

    # Title and description
    st.title("AI Playlist Generator")
    st.markdown("""
        <div class="app-description">
        Transform your musical ideas into the perfect playlist! Just describe what you're looking for,
        and our AI will find the perfect songs that match your vibe.
        </div>
    """, unsafe_allow_html=True)

    # Chat content container
    st.markdown('<div class="chat-content">', unsafe_allow_html=True)
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for msg in st.session_state.chat_history:
            content = msg['content'].replace("<", "&lt;").replace(">", "&gt;")
            if msg['role'] == 'user':
                st.markdown(f"""
                    <div class="user-message">
                        {content}
                        <span class="message-time">{msg['time']}</span>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="assistant-message">
                        {content}
                        <span class="message-time">{msg['time']}</span>
                    </div>
                """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Input container at bottom
    st.markdown('<div class="input-container">', unsafe_allow_html=True)
    
    # Create two columns for input and Spotify toggle
    col1, col2 = st.columns([3, 1])
    
    # Initialize search_button before the conditional
    search_button = False
    
    with col1:
        if not st.session_state.generating_playlist:
            if not st.session_state.chat_history:
                query = st.text_area(
                    "What kind of music are you looking for?",
                    placeholder="Example: I want upbeat rock songs from the 70s with electric guitars, perfect for a road trip",
                    height=100
                )
            else:
                query = st.text_input("Your response:", key="chat_input")
    
    with col2:
        if not st.session_state.chat_history:
            st.session_state.create_playlist = st.toggle("Create Spotify playlist", value=False)
            if st.session_state.create_playlist:
                st.info("💡 Spotify will open in a new window")
    
    # Continue button
    if not st.session_state.generating_playlist:
        search_button = st.button("Send 🎵", type="primary")
    
    st.markdown('</div>', unsafe_allow_html=True)

    if search_button and query:
        # Add user message to chat history
        st.session_state.chat_history.append({
            'role': 'user',
            'content': query,
            'time': datetime.now().strftime("%H:%M")
        })

        with st.spinner("🎵 Thinking..."):
            try:
                # Call the async function through our helper
                results, next_question, is_complete = run_async(find_similar_songs(
                    query=query,
                    create_playlist=st.session_state.create_playlist,
                    conversation_history=st.session_state.conversation_history
                ))

                # Update session state
                if st.session_state.next_question:
                    st.session_state.conversation_history.append(query)
                st.session_state.current_query = query
                st.session_state.next_question = next_question
                st.session_state.search_complete = is_complete

                # If we have a next question, add it to chat and rerun
                if next_question:
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': next_question,
                        'time': datetime.now().strftime("%H:%M")
                    })
                    st.rerun()

                # If search is complete and we have results
                elif results:
                    # Show transition message
                    if len(st.session_state.conversation_history) >= 2:
                        transition_msg = "¡Gracias por las respuestas! Con esta información puedo crear una playlist perfecta para ti. Dame un momento... 🎵"
                    else:
                        transition_msg = "¡Perfecto! Ya tengo suficiente información para crear tu playlist. Dame un momento... 🎵"
                    
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': transition_msg,
                        'time': datetime.now().strftime("%H:%M")
                    })
                    
                    st.session_state.generating_playlist = True
                    st.rerun()

                elif is_complete:
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': "Lo siento, no pude encontrar canciones que coincidan con tu descripción. ¿Podrías intentar ser más general en tu solicitud?",
                        'time': datetime.now().strftime("%H:%M")
                    })
                    st.rerun()

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.error("Please try again with a different description.")
    
    # If we're generating the playlist, show the results
    if st.session_state.generating_playlist and st.session_state.search_complete:
        with st.spinner("🎵 Generando tu playlist..."):
            # Get the results again
            results, _, _ = run_async(find_similar_songs(
                query=st.session_state.current_query,
                create_playlist=st.session_state.create_playlist,
                conversation_history=st.session_state.conversation_history
            ))
            
            if results:
                # Show results in chat format
                result_message = "✨ ¡Tu playlist está lista! ✨\n\nCanciones seleccionadas:\n"
                for i, song in enumerate(results[:10], 1):
                    song_name = song if isinstance(song, str) else song.get("song_name", "")
                    result_message += f"\n{i}. {song_name}"
                
                if len(results) > 10:
                    result_message += f"\n\n...y {len(results) - 10} canciones más!"
                
                if st.session_state.create_playlist:
                    result_message += "\n\n🎧 Tu playlist de Spotify ha sido creada!"
                
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': result_message,
                    'time': datetime.now().strftime("%H:%M")
                })

                # Display songs in a grid
                st.markdown("""
                    <style>
                    .song-grid {
                        display: grid;
                        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
                        gap: 1rem;
                        padding: 1rem;
                    }
                    .song-card {
                        background: rgba(255, 255, 255, 0.05);
                        border-radius: 10px;
                        padding: 1rem;
                        border: 1px solid rgba(255, 255, 255, 0.1);
                        transition: all 0.3s ease;
                    }
                    .song-card:hover {
                        transform: translateY(-2px);
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
                        border-color: rgba(29, 185, 84, 0.5);
                    }
                    .song-number {
                        color: #1DB954;
                        font-size: 1.2rem;
                        font-weight: bold;
                        margin-bottom: 0.5rem;
                    }
                    .song-title {
                        font-size: 1.1rem;
                        font-weight: 500;
                        margin-bottom: 0.5rem;
                        color: white;
                    }
                    .song-artist {
                        color: rgba(255, 255, 255, 0.7);
                        font-size: 0.9rem;
                    }
                    </style>
                """, unsafe_allow_html=True)

                st.markdown("<div class='song-grid'>", unsafe_allow_html=True)
                
                for i, song in enumerate(results, 1):
                    # Get song details
                    if isinstance(song, dict):
                        song_name = song.get("song_name", "")
                        artist_name = song.get("artist_name", "Unknown Artist")
                    else:
                        # If song is a string, try to split it into song and artist
                        parts = str(song).split(" - ")
                        song_name = parts[0]
                        artist_name = parts[1] if len(parts) > 1 else "Unknown Artist"
                    
                    st.markdown(f"""
                        <div class='song-card'>
                            <div class='song-number'>#{i}</div>
                            <div class='song-title'>{song_name}</div>
                            <div class='song-artist'>{artist_name}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Add "Start New Search" option with complete reset
                if st.button("Crear otra playlist"):
                    reset_session_state()
                    st.rerun()

if __name__ == "__main__":
    main() 