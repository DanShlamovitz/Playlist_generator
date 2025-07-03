import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class SpotifyPlaylistCreator:
    """Class to handle Spotify playlist creation."""
    
    def __init__(self):
        """Initialize Spotify client with proper authentication."""
        self.client_id = 'REMOVED'
        self.client_secret = 'REMOVED'
        self.redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI', 'http://127.0.0.1:9090')
        
        if not all([self.client_id, self.client_secret]):
            raise ValueError(
                "Spotify credentials are required. "
                "Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET environment variables."
            )
        
        # Initialize Spotify client with necessary permissions
        self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect_uri,
            scope="playlist-modify-public playlist-modify-private user-read-private"
        ))
        
        # Get current user info
        self.user_info = self.sp.current_user()
        self.user_id = self.user_info['id']
        print(f"🎵 Connected to Spotify as user: {self.user_id}")
    
    def search_track(self, song_name: str, artist_name: Optional[str] = None) -> Optional[str]:
        """
        Search for a track on Spotify and return its URI.
        
        Args:
            song_name (str): Name of the song to search
            artist_name (str, optional): Name of the artist to refine search
            
        Returns:
            Optional[str]: Spotify URI of the track if found, None otherwise
        """
        # Build search query
        query = song_name
        if artist_name:
            query = f"{song_name} artist:{artist_name}"
        
        try:
            # Search for the track
            results = self.sp.search(q=query, type='track', limit=1)
            
            # Check if we found any tracks
            if results['tracks']['items']:
                track = results['tracks']['items'][0]
                print(f"✅ Found track: {track['name']} by {track['artists'][0]['name']}")
                return track['uri']
            else:
                print(f"❌ No track found for: {query}")
                return None
                
        except Exception as e:
            print(f"❌ Error searching for track {query}: {str(e)}")
            return None
    
    def create_playlist(self, 
                       songs: List[Dict[str, str]], 
                       playlist_name: str = "AI Generated Playlist",
                       description: str = "",
                       public: bool = True) -> Optional[str]:
        """
        Create a new playlist with the given songs.
        
        Args:
            songs (List[Dict[str, str]]): List of dictionaries containing song info
                Each dict should have 'song_name' and optionally 'artist_name'
            playlist_name (str): Name for the new playlist
            description (str): Description for the playlist
            public (bool): Whether the playlist should be public
            
        Returns:
            Optional[str]: Playlist URL if successful, None otherwise
        """
        try:
            # Create new playlist
            playlist = self.sp.user_playlist_create(
                user=self.user_id,
                name=playlist_name,
                public=public,
                description=description or "Created by AI Playlist Generator"
            )
            
            print(f"\n🎵 Created playlist: {playlist_name}")
            
            # Search and collect track URIs
            track_uris = []
            for song in songs:
                if isinstance(song, str):
                    song_name = song
                    artist_name = None
                else:
                    song_name = song.get('song_name')
                    artist_name = song.get('artist_name')
                
                if not song_name:
                    continue
                    
                track_uri = self.search_track(song_name, artist_name)
                if track_uri:
                    track_uris.append(track_uri)
            
            # Add tracks to playlist if we found any
            if track_uris:
                self.sp.playlist_add_items(playlist['id'], track_uris)
                print(f"✅ Added {len(track_uris)} tracks to playlist")
                return playlist['external_urls']['spotify']
            else:
                print("❌ No tracks were found to add to the playlist")
                return None
                
        except Exception as e:
            print(f"❌ Error creating playlist: {str(e)}")
            return None

    def get_track_features(self, track_uri: str) -> Optional[Dict]:
        """
        Get audio features for a track.
        
        Args:
            track_uri (str): Spotify URI of the track
            
        Returns:
            Optional[Dict]: Dictionary of audio features if successful, None otherwise
        """
        try:
            return self.sp.audio_features([track_uri])[0]
        except Exception as e:
            print(f"❌ Error getting track features: {str(e)}")
            return None


if __name__ == "__main__":
    spotify_client = SpotifyPlaylistCreator()
    spotify_client.create_playlist(
        songs=[
            {"song_name": "Shape of You", "artist_name": "Ed Sheeran"},
            {"song_name": "Despacito", "artist_name": "Luis Fonsi"},
        ],
        playlist_name="Test",
        description="This is a test playlist",
        public=True
    )