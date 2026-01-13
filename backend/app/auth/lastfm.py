import pylast
from urllib.parse import urlencode
from ..config import settings
from typing import Optional, Tuple


class LastFMAuth:
    def __init__(self):
        self.api_key = settings.lastfm_api_key
        self.api_secret = settings.lastfm_api_secret
        self.redirect_uri = settings.lastfm_redirect_uri

    def get_authorization_url(self, state: str = None) -> str:
        """Generate Last.fm OAuth authorization URL"""
        params = {
            "api_key": self.api_key,
            "cb": self.redirect_uri,
        }
        if state:
            params["state"] = state
        return f"https://www.last.fm/api/auth?{urlencode(params)}"

    def get_session_key(self, token: str) -> Tuple[Optional[str], Optional[str]]:
        """Exchange authorization token for session key and username
        Returns: (session_key, username) tuple
        """
        try:
            # Create network without session key first
            network = pylast.LastFMNetwork(
                api_key=self.api_key,
                api_secret=self.api_secret,
            )
            
            # Try different methods to get session key from token
            # Method 1: Try get_web_auth_session_key (if it exists)
            if hasattr(network, 'get_web_auth_session_key'):
                session_key = network.get_web_auth_session_key(token)
                return (session_key, None)  # Username not available from this method
            
            # Method 2: Try session_key_from_token
            if hasattr(network, 'session_key_from_token'):
                session_key = network.session_key_from_token(token)
                return (session_key, None)  # Username not available from this method
            
            # Method 3: Make direct API call to Last.fm to get session key AND username
            import hashlib
            import urllib.parse
            
            # Last.fm API method to get session key
            api_sig = hashlib.md5(
                f"api_key{self.api_key}methodauth.getSessiontoken{token}{self.api_secret}".encode()
            ).hexdigest()
            
            params = {
                'method': 'auth.getSession',
                'api_key': self.api_key,
                'token': token,
                'api_sig': api_sig,
                'format': 'json'
            }
            
            import httpx
            response = httpx.post('https://ws.audioscrobbler.com/2.0/', data=params)
            data = response.json()
            
            if 'session' in data and 'key' in data['session']:
                session_key = data['session']['key']
                # The session response also includes the username!
                username = data['session'].get('name')
                print(f"Got session key and username from Last.fm API: {username}")
                return (session_key, username)
            elif 'error' in data:
                raise Exception(f"Last.fm API error: {data['error']} - {data.get('message', 'Unknown error')}")
            else:
                raise Exception(f"Unexpected response from Last.fm: {data}")
                
        except Exception as e:
            print(f"Error getting Last.fm session key: {e}")
            import traceback
            traceback.print_exc()
            return (None, None)

    def create_network(self, session_key: str) -> pylast.LastFMNetwork:
        """Create a LastFMNetwork instance with session key"""
        return pylast.LastFMNetwork(
            api_key=self.api_key,
            api_secret=self.api_secret,
            session_key=session_key,
        )

    def get_user(self, session_key: str, username: str) -> pylast.User:
        """Get a Last.fm user object"""
        network = self.create_network(session_key)
        return network.get_user(username)


lastfm_auth = LastFMAuth()
