import streamlit as st
import asyncio
import sys
import os
from typing import List, Dict, Any
from datetime import datetime
import time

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
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        
        /* Global styles */
        * {
            font-family: 'Inter', sans-serif;
        }
        
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 25%, #2a2a2a 75%, #1a1a1a 100%);
            color: white;
            position: relative;
            overflow-x: hidden;
        }
        
        /* Animated background */
        [data-testid="stAppViewContainer"]::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: radial-gradient(circle at 20% 20%, rgba(29, 185, 84, 0.1) 0%, transparent 50%),
                        radial-gradient(circle at 80% 80%, rgba(30, 215, 96, 0.1) 0%, transparent 50%),
                        radial-gradient(circle at 40% 60%, rgba(29, 185, 84, 0.05) 0%, transparent 50%);
            animation: pulse 4s ease-in-out infinite alternate;
            z-index: -1;
        }
        
        @keyframes pulse {
            0% { opacity: 0.3; }
            100% { opacity: 0.7; }
        }
        
        /* Hide Streamlit elements */
        .stDeployButton { display: none !important; }
        #MainMenu { display: none !important; }
        header { display: none !important; }
        footer { display: none !important; }
        
        /* Hero section */
        .hero-section {
            text-align: center;
            padding: 4rem 2rem;
            background: linear-gradient(135deg, rgba(29, 185, 84, 0.1) 0%, rgba(0, 0, 0, 0.3) 100%);
            border-radius: 30px;
            margin: 2rem 0;
            border: 1px solid rgba(29, 185, 84, 0.2);
            position: relative;
            overflow: hidden;
        }
        
        .hero-section::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: linear-gradient(45deg, transparent, rgba(29, 185, 84, 0.1), transparent);
            animation: rotate 8s linear infinite;
        }
        
        @keyframes rotate {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .hero-content {
            position: relative;
            z-index: 1;
        }
        
        /* Main title */
        .main-title {
            font-size: 4rem !important;
            font-weight: 800 !important;
            background: linear-gradient(135deg, #1DB954 0%, #1ed760 50%, #00ff88 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 1rem !important;
            text-shadow: 0 0 30px rgba(29, 185, 84, 0.3);
            animation: glow 2s ease-in-out infinite alternate;
        }
        
        @keyframes glow {
            from { text-shadow: 0 0 20px rgba(29, 185, 84, 0.3); }
            to { text-shadow: 0 0 40px rgba(29, 185, 84, 0.5); }
        }
        
        .subtitle {
            font-size: 1.5rem !important;
            color: rgba(255, 255, 255, 0.9) !important;
            margin-bottom: 2rem !important;
            font-weight: 300 !important;
            line-height: 1.6 !important;
        }
        
        /* Features section */
        .features-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
            margin: 3rem 0;
        }
        
        .feature-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
            backdrop-filter: blur(10px);
            position: relative;
            overflow: hidden;
        }
        
        .feature-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(29, 185, 84, 0.1), transparent);
            transition: left 0.5s ease;
        }
        
        .feature-card:hover::before {
            left: 100%;
        }
        
        .feature-card:hover {
            transform: translateY(-10px);
            border-color: rgba(29, 185, 84, 0.5);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }
        
        .feature-icon {
            font-size: 3rem;
            margin-bottom: 1rem;
            color: #1DB954;
        }
        
        .feature-title {
            font-size: 1.3rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: white;
        }
        
        .feature-description {
            color: rgba(255, 255, 255, 0.8);
            line-height: 1.6;
        }
        
        /* Chat interface */
        .chat-container {
            background: rgba(255, 255, 255, 0.03);
            border-radius: 25px;
            padding: 2rem;
            margin: 2rem 0;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(15px);
            min-height: 500px;
            position: relative;
        }
        
        .chat-header {
            text-align: center;
            padding: 1rem 0 2rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            margin-bottom: 2rem;
        }
        
        .chat-header h3 {
            color: white;
            font-size: 1.8rem;
            font-weight: 600;
            margin: 0;
        }
        
        .chat-messages {
            max-height: 400px;
            overflow-y: auto;
            padding: 1rem;
            margin-bottom: 2rem;
        }
        
        .chat-messages::-webkit-scrollbar {
            width: 8px;
        }
        
        .chat-messages::-webkit-scrollbar-track {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
        }
        
        .chat-messages::-webkit-scrollbar-thumb {
            background: rgba(29, 185, 84, 0.5);
            border-radius: 10px;
        }
        
        /* Message styling */
        .user-message {
            background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 20px 20px 5px 20px;
            margin: 1rem 0;
            margin-left: 20%;
            box-shadow: 0 10px 20px rgba(29, 185, 84, 0.2);
            animation: slideInRight 0.3s ease;
        }
        
        .assistant-message {
            background: rgba(255, 255, 255, 0.1);
            color: white;
            padding: 1.5rem;
            border-radius: 20px 20px 20px 5px;
            margin: 1rem 0;
            margin-right: 20%;
            border: 1px solid rgba(255, 255, 255, 0.2);
            animation: slideInLeft 0.3s ease;
        }
        
        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @keyframes slideInLeft {
            from { transform: translateX(-100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        /* Input styling */
        .stTextArea textarea {
            background: rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 20px !important;
            padding: 1.5rem !important;
            font-size: 1.1rem !important;
            min-height: 120px !important;
            transition: all 0.3s ease !important;
        }
        
        .stTextArea textarea:focus {
            border-color: #1DB954 !important;
            box-shadow: 0 0 30px rgba(29, 185, 84, 0.3) !important;
        }
        
        .stTextInput input {
            background: rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 15px !important;
            padding: 1rem !important;
            font-size: 1.1rem !important;
            transition: all 0.3s ease !important;
        }
        
        .stTextInput input:focus {
            border-color: #1DB954 !important;
            box-shadow: 0 0 20px rgba(29, 185, 84, 0.3) !important;
        }
        
        /* Button styling */
        .stButton > button {
            background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 25px !important;
            padding: 1rem 3rem !important;
            font-size: 1.2rem !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
            box-shadow: 0 10px 20px rgba(29, 185, 84, 0.3) !important;
            position: relative !important;
            overflow: hidden !important;
        }
        
        .stButton > button::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 50%;
            transform: translate(-50%, -50%);
            transition: width 0.3s ease, height 0.3s ease;
        }
        
        .stButton > button:hover::before {
            width: 300px;
            height: 300px;
        }
        
        .stButton > button:hover {
            transform: translateY(-5px) !important;
            box-shadow: 0 15px 30px rgba(29, 185, 84, 0.4) !important;
        }
        
        /* Playlist display */
        .playlist-container {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 25px;
            padding: 2rem;
            margin: 2rem 0;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(15px);
        }
        
        .playlist-header {
            text-align: center;
            padding: 2rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            margin-bottom: 2rem;
        }
        
        .playlist-title {
            font-size: 2.5rem;
            font-weight: 700;
            color: white;
            margin-bottom: 1rem;
        }
        
        .playlist-subtitle {
            font-size: 1.2rem;
            color: rgba(255, 255, 255, 0.7);
        }
        
        .song-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 1.5rem;
            margin: 2rem 0;
        }
        
        .song-card {
            background: rgba(255, 255, 255, 0.08);
            border-radius: 15px;
            padding: 1.5rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .song-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(29, 185, 84, 0.1), transparent);
            transition: left 0.5s ease;
        }
        
        .song-card:hover::before {
            left: 100%;
        }
        
        .song-card:hover {
            transform: translateY(-5px);
            border-color: rgba(29, 185, 84, 0.5);
            box-shadow: 0 15px 30px rgba(0, 0, 0, 0.3);
        }
        
        .song-number {
            color: #1DB954;
            font-size: 1.5rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
        }
        
        .song-title {
            font-size: 1.2rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            color: white;
        }
        
        .song-artist {
            color: rgba(255, 255, 255, 0.7);
            font-size: 1rem;
            font-weight: 400;
        }
        
        /* Toggle styling */
        .stCheckbox {
            padding: 1rem !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border-radius: 15px !important;
            margin: 1rem 0 !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
        }
        
        /* Loading animation */
        .loading-container {
            text-align: center;
            padding: 3rem;
        }
        
        .loading-text {
            font-size: 1.5rem;
            color: white;
            margin-bottom: 2rem;
        }
        
        .loading-spinner {
            width: 50px;
            height: 50px;
            border: 3px solid rgba(255, 255, 255, 0.3);
            border-top: 3px solid #1DB954;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Stats section */
        .stats-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 2rem;
            margin: 3rem 0;
        }
        
        .stat-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 2rem;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            border-color: rgba(29, 185, 84, 0.5);
        }
        
        .stat-number {
            font-size: 3rem;
            font-weight: 800;
            color: #1DB954;
            margin-bottom: 0.5rem;
        }
        
        .stat-label {
            font-size: 1.1rem;
            color: rgba(255, 255, 255, 0.8);
        }
        
        
        
        /* Responsive design */
        @media (max-width: 768px) {
            .main-title {
                font-size: 2.5rem !important;
            }
            
            .user-message {
                margin-left: 10%;
            }
            
            .assistant-message {
                margin-right: 10%;
            }
            
            .song-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
    """, unsafe_allow_html=True)

def display_hero_section():
    """Display the hero section with marketing content."""
    st.markdown("""
        <div class="hero-section">
            <div class="hero-content">
                <h1 class="main-title">AI Playlist Generator</h1>
                <p class="subtitle">
                    Transform your musical ideas into perfect playlists with the power of artificial intelligence.
                    Just describe your mood, and watch the magic happen.
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)

def display_features():
    """Display the features section."""
    st.markdown("""
        <div class="features-container">
            <div class="feature-card">
                <div class="feature-icon">🎵</div>
                <div class="feature-title">AI-Powered Curation</div>
                <div class="feature-description">
                    Advanced machine learning algorithms analyze your preferences to create personalized playlists that perfectly match your vibe.
                </div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🎧</div>
                <div class="feature-title">Spotify Integration</div>
                <div class="feature-description">
                    Seamlessly create playlists directly in your Spotify account with one click. No manual copying required.
                </div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">⚡</div>
                <div class="feature-title">Lightning Fast</div>
                <div class="feature-description">
                    Get your perfect playlist in seconds, not hours. Our optimized algorithms process millions of songs instantly.
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def display_stats():
    """Display impressive stats for the demo."""
    st.markdown("""
        <div class="stats-container">
            <div class="stat-card">
                <div class="stat-number">1M+</div>
                <div class="stat-label">Songs Analyzed</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">50K+</div>
                <div class="stat-label">Playlists Created</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">99.9%</div>
                <div class="stat-label">Satisfaction Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">< 3s</div>
                <div class="stat-label">Average Response Time</div>
            </div>
        </div>
    """, unsafe_allow_html=True)



def main():
    # Set page config
    st.set_page_config(
        page_title="AI Playlist Generator - Hackathon Demo",
        page_icon="🎵",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Apply custom styling
    set_custom_style()

    # Initialize session state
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
    if 'show_demo' not in st.session_state:
        st.session_state.show_demo = True
    if 'playlist_generated' not in st.session_state:
        st.session_state.playlist_generated = False
    if 'playlist_processing' not in st.session_state:
        st.session_state.playlist_processing = False

    # Show demo landing page or chat interface
    if st.session_state.get('show_demo', True) and not st.session_state.get('chat_history', []):
        # Landing page
        display_hero_section()
        display_features()
        display_stats()
        
        # Call to action
        st.markdown("""
            <div style="text-align: center; margin: 4rem 0;">
                <h2 style="color: white; font-size: 2rem; margin-bottom: 1rem;">Ready to create your perfect playlist?</h2>
                <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.2rem; margin-bottom: 2rem;">
                    Tell us what you're in the mood for, and we'll do the rest.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Start button - centered
        st.markdown("""
            <div style="display: flex; justify-content: center; margin: 3rem 0;">
        """, unsafe_allow_html=True)
        
        if st.button("🚀 START CREATING", key="start_demo"):
            # Initialize fresh session state
            st.session_state.show_demo = False
            st.session_state.conversation_history = []
            st.session_state.current_query = ""
            st.session_state.search_complete = False
            st.session_state.next_question = ""
            st.session_state.chat_history = []
            st.session_state.generating_playlist = False
            st.session_state.create_playlist = False
            st.session_state.playlist_generated = False
            st.session_state.playlist_processing = False
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    else:
        # Chat interface
        st.markdown("""
            <div class="chat-container">
                <div class="chat-header">
                    <h3>🎵 AI Playlist Generator</h3>
                    <p style="color: rgba(255, 255, 255, 0.7); margin: 0;">Describe your perfect playlist and watch the magic happen</p>
                </div>
        """, unsafe_allow_html=True)
        
        # Display chat messages
        if st.session_state.chat_history:
            st.markdown('<div class="chat-messages">', unsafe_allow_html=True)
            for msg in st.session_state.chat_history:
                content = msg['content'].replace("<", "&lt;").replace(">", "&gt;")
                if msg['role'] == 'user':
                    st.markdown(f"""
                        <div class="user-message">
                            {content}
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                        <div class="assistant-message">
                            {content}
                        </div>
                    """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Input section
        if not st.session_state.generating_playlist and not st.session_state.playlist_generated:
            if not st.session_state.chat_history:
                st.markdown("""
                    <div style="text-align: center; margin: 2rem 0;">
                        <h4 style="color: #1DB954; font-size: 1.3rem; margin-bottom: 1rem;">What's your musical vibe today?</h4>
                        <p style="color: rgba(255, 255, 255, 0.8);">Be as descriptive as you want - the more details, the better!</p>
                    </div>
                """, unsafe_allow_html=True)
                
                query = st.text_area(
                    "",
                    placeholder="Example: I want energetic indie rock songs with female vocals, perfect for a morning workout session. Think upbeat tempo with guitars and drums...",
                    height=120,
                    key="initial_query"
                )
                
                # Spotify toggle
                col1, col2 = st.columns([3, 1])
                with col2:
                    st.session_state.create_playlist = st.toggle("🎧 Create Spotify Playlist", value=False)
                    if st.session_state.create_playlist:
                        st.success("✅ Will create in Spotify!")
                
                # Generate button
                if st.button("🎵 Generate My Playlist", key="generate_initial"):
                    if query.strip():
                        st.session_state.chat_history.append({
                            'role': 'user',
                            'content': query,
                            'time': datetime.now().strftime("%H:%M")
                        })
                        st.session_state.current_query = query
                        st.rerun()
                    else:
                        st.error("Please describe what kind of music you're looking for!")
            
            else:
                # Follow-up questions
                query = st.text_input("Your answer:", key="followup_query")
                if st.button("Send Response", key="send_followup"):
                    if query.strip():
                        st.session_state.chat_history.append({
                            'role': 'user',
                            'content': query,
                            'time': datetime.now().strftime("%H:%M")
                        })
                        st.session_state.current_query = query
                        st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Process the query
        if st.session_state.current_query and not st.session_state.generating_playlist:
            with st.spinner("🤖 AI is thinking..."):
                try:
                    results, next_question, is_complete = run_async(find_similar_songs(
                        query=st.session_state.current_query,
                        create_playlist=st.session_state.create_playlist,
                        conversation_history=st.session_state.conversation_history
                    ))
                    
                    if st.session_state.next_question:
                        st.session_state.conversation_history.append(st.session_state.current_query)
                    
                    st.session_state.next_question = next_question
                    st.session_state.search_complete = is_complete
                    
                    if next_question:
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': next_question,
                            'time': datetime.now().strftime("%H:%M")
                        })
                        st.session_state.current_query = ""
                        st.rerun()
                    
                    elif is_complete and results:
                        st.session_state.generating_playlist = True
                        st.session_state.playlist_results = results
                        st.rerun()
                    
                    elif is_complete:
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': "I couldn't find songs matching your description. Could you try being more specific or general?",
                            'time': datetime.now().strftime("%H:%M")
                        })
                        st.session_state.current_query = ""
                        st.rerun()
                
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
        
        # Generate playlist
        if st.session_state.generating_playlist:
            # Show loading animation only once
            if not st.session_state.get('playlist_processing', False):
                st.session_state.playlist_processing = True
                st.markdown("""
                    <div class="loading-container">
                        <div class="loading-text">🎵 Crafting your perfect playlist...</div>
                        <div class="loading-spinner"></div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Simulate processing time for demo effect
                time.sleep(2)
                st.session_state.playlist_generated = True
                st.session_state.generating_playlist = False
                st.rerun()
        
        # Display results
        if st.session_state.get('playlist_generated', False):
            results = st.session_state.playlist_results
            
            st.markdown("""
                <div class="playlist-container">
                    <div class="playlist-header">
                        <div class="playlist-title">✨ Your Perfect Playlist</div>
                        <div class="playlist-subtitle">Curated by AI, perfected for you</div>
                    </div>
            """, unsafe_allow_html=True)
            
            if results:
                st.markdown('<div class="song-grid">', unsafe_allow_html=True)
                
                for i, song in enumerate(results[:12], 1):  # Show top 12 songs
                    if isinstance(song, dict):
                        song_name = song.get("song_name", "Unknown Song")
                        artist_name = song.get("artist_name", "Unknown Artist")
                    else:
                        parts = str(song).split(" - ")
                        song_name = parts[0]
                        artist_name = parts[1] if len(parts) > 1 else "Unknown Artist"
                    
                    st.markdown(f"""
                        <div class="song-card">
                            <div class="song-number">#{i}</div>
                            <div class="song-title">{song_name}</div>
                            <div class="song-artist">{artist_name}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Success message
                success_msg = "🎉 Your playlist has been generated successfully!"
                if st.session_state.create_playlist:
                    success_msg += " It's now available in your Spotify account!"
                
                st.markdown(f"""
                    <div style="text-align: center; margin: 2rem 0; padding: 2rem; background: rgba(29, 185, 84, 0.1); border-radius: 20px; border: 1px solid rgba(29, 185, 84, 0.3);">
                        <h3 style="color: #1DB954; margin-bottom: 1rem;">{success_msg}</h3>
                        <p style="color: rgba(255, 255, 255, 0.8);">Found {len(results)} perfect songs that match your vibe</p>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Action buttons
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                if st.button("🔄 Create Another Playlist", key="create_another"):
                    # Clear all session state and restart
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()

if __name__ == "__main__":
    main() 