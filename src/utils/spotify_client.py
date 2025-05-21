import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from typing import List, Dict, Any
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

class SpotifyClient:
    def __init__(self):
        """Initialize Spotify client with proper authentication."""
        self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=os.getenv('SPOTIFY_CLIENT_ID'),
            client_secret=os.getenv('SPOTIFY_CLIENT_SECRET'),
            redirect_uri=os.getenv('SPOTIFY_REDIRECT_URI'),
            scope='playlist-modify-public playlist-modify-private user-library-read'
        ))
        self.user_id = self.sp.current_user()['id']

    def search_track(self, song_name: str, artist_name: str) -> str:
        """
        Search for a track on Spotify and return its URI.
        
        Args:
            song_name (str): Name of the song
            artist_name (str): Name of the artist
            
        Returns:
            str: Spotify URI for the track, or None if not found
        """
        query = f"track:{song_name} artist:{artist_name}"
        results = self.sp.search(q=query, type='track', limit=1)
        
        if results['tracks']['items']:
            return results['tracks']['items'][0]['uri']
        return None

    def create_playlist(self, name: str, description: str, track_uris: List[str]) -> Dict[str, Any]:
        """
        Create a new playlist and add tracks to it.
        
        Args:
            name (str): Name for the new playlist
            description (str): Description for the playlist
            track_uris (List[str]): List of Spotify track URIs to add
            
        Returns:
            Dict[str, Any]: Created playlist information
        """
        # Create empty playlist
        playlist = self.sp.user_playlist_create(
            user=self.user_id,
            name=name,
            public=True,
            description=description
        )
        
        # Add tracks to playlist if we have any
        if track_uris:
            self.sp.playlist_add_items(playlist['id'], track_uris)
            
        return playlist

    def generate_playlist_from_recommendations(self, songs: List[Dict[str, Any]], playlist_name: str = None) -> Dict[str, Any]:
        """
        Generate a Spotify playlist from a list of recommended songs.
        
        Args:
            songs (List[Dict[str, Any]]): List of song recommendations from our model
            playlist_name (str): Optional custom name for the playlist
            
        Returns:
            Dict[str, Any]: Created playlist information
        """
        # Generate playlist name if not provided
        if not playlist_name:
            playlist_name = f"AI Generated Playlist - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
        # Search for each song and get Spotify URIs
        track_uris = []
        for song in songs:
            uri = self.search_track(song.get('cancion', ''), song.get('artista', ''))
            if uri:
                track_uris.append(uri)
                
        # Create description based on the songs' characteristics
        description = "AI-generated playlist featuring "
        if songs and 'mood' in songs[0]:
            description += f"{songs[0]['mood']} songs "
        if songs and 'message' in songs[0]:
            description += f"about {songs[0]['message']}"
            
        # Create the playlist
        return self.create_playlist(
            name=playlist_name,
            description=description,
            track_uris=track_uris
        ) 