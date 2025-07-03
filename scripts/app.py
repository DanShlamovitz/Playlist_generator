import streamlit as st
import asyncio
import sys
import os
from typing import List, Dict, Any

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

    # Create two columns for layout
    col1, col2 = st.columns([2, 1])

    with col1:
        # Title and description
        st.title("AI Playlist Generator")
        st.markdown("""
            <div class="app-description">
            Transform your musical ideas into the perfect playlist! Just describe what you're looking for,
            and our AI will find the perfect songs that match your vibe.
            </div>
        """, unsafe_allow_html=True)

        # Query input
        query = st.text_area(
            "What kind of music are you looking for?",
            placeholder="Example: I want upbeat rock songs from the 70s with electric guitars, perfect for a road trip",
            height=100
        )

    with col2:
        # Spotify section
        st.markdown("""
        <div class="spotify-section">
            <h4>🎧 Spotify Integration</h4>
            <p>Create a playlist directly in your Spotify account with just one click!</p>
        </div>
        """, unsafe_allow_html=True)
        
        create_playlist = st.toggle("Create Spotify playlist", value=False)
        
        if create_playlist:
            st.info("💡 The Spotify authorization page will open in a new window when you search.")

    # Center the search button using markdown
    st.markdown('<div class="center-container">', unsafe_allow_html=True)
    search_button = st.button("🔍 Generate Playlist", type="primary")
    st.markdown('</div>', unsafe_allow_html=True)

    if search_button:
        if not query:
            st.error("🎵 Please enter a description of the music you're looking for!")
            return

        with st.spinner("🎵 Creating your perfect playlist..."):
            try:
                # Call the async function through our helper
                results = run_async(find_similar_songs(
                    query=query,
                    create_playlist=create_playlist
                ))

                if results:
                    # Show results header
                    st.markdown("""
                        <div class="results-header">
                            <h3>✨ Your Perfect Playlist ✨</h3>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Display results in a grid
                    for i, song in enumerate(results, 1):
                        # Get song name from either string or dict
                        song_name = song if isinstance(song, str) else song.get("song_name", "")
                        display_song_card(i, song_name)
                    
                    if create_playlist:
                        st.balloons()
                        st.markdown("""
                            <div class="success-message">
                                <h2>🎉 Your Spotify Playlist is Ready!</h2>
                                <p>Your personalized playlist has been created in your Spotify account.</p>
                            </div>
                        """, unsafe_allow_html=True)
                else:
                    st.error("No songs found matching your description. Try being more general in your request.")

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.error("Please try again with a different description.")

if __name__ == "__main__":
    main() 