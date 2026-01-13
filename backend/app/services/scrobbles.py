from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from ..models import User, ScrobbleCache
from ..auth.lastfm import lastfm_auth
from ..schemas import Scrobble
import pylast


class ScrobblesService:
    def __init__(self, db: Session):
        self.db = db

    async def get_user_scrobbles(
        self,
        user_id: int,
        limit: int = 50,
        page: int = 1
    ) -> List[Scrobble]:
        """Get user's scrobbles, using cache when possible"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user or not user.lastfm_session_key:
            return []

        session_key = user.get_lastfm_session_key()
        if not session_key:
            print(f"No session key found for user {user_id}")
            return []
        
        print(f"Retrieved session key for user {user_id}, length: {len(session_key)}")

        # Check cache freshness (cache for 5 minutes)
        cache_cutoff = datetime.utcnow() - timedelta(minutes=5)
        cached_scrobbles = (
            self.db.query(ScrobbleCache)
            .filter(
                ScrobbleCache.user_id == user_id,
                ScrobbleCache.cached_at >= cache_cutoff
            )
            .order_by(ScrobbleCache.timestamp.desc())
            .limit(limit)
            .offset((page - 1) * limit)
            .all()
        )

        # If we have fresh cache, return it
        if cached_scrobbles and len(cached_scrobbles) >= limit:
            return [
                Scrobble(
                    artist=s.artist,
                    track=s.track,
                    album=s.album,
                    timestamp=s.timestamp,
                    url=s.lastfm_track_url,
                    image=None,  # Images not cached, will be fetched fresh
                )
                for s in cached_scrobbles
            ]

        # Fetch from Last.fm
        try:
            # Verify session key is valid by getting authenticated user first
            network = lastfm_auth.create_network(session_key)
            
            # Get the authenticated user to verify session key is valid
            # and to get the correct username
            lastfm_username = user.lastfm_username  # Use stored username as default
            try:
                authenticated_user = network.get_authenticated_user()
                # Try different methods to get the username
                if hasattr(authenticated_user, 'get_name'):
                    username_from_auth = authenticated_user.get_name()
                elif hasattr(authenticated_user, 'name'):
                    username_from_auth = authenticated_user.name
                elif hasattr(authenticated_user, '__str__'):
                    username_from_auth = str(authenticated_user)
                else:
                    username_from_auth = None
                
                if username_from_auth:
                    lastfm_username = username_from_auth
                    print(f"Successfully authenticated as: {lastfm_username}")
                else:
                    print(f"Could not get username from authenticated user, using stored: {lastfm_username}")
            except Exception as auth_error:
                print(f"Error getting authenticated user (using stored username): {auth_error}")
                # Continue with stored username
                print(f"Using stored username: {lastfm_username}")
            
            if not lastfm_username:
                print("No Last.fm username available")
                if cached_scrobbles:
                    return [
                        Scrobble(
                            artist=s.artist,
                            track=s.track,
                            album=s.album,
                            timestamp=s.timestamp,
                            url=s.lastfm_track_url,
                        )
                        for s in cached_scrobbles
                    ]
                return []
            
            # Try using authenticated user directly first
            authenticated_user = network.get_authenticated_user()
            print(f"Using authenticated user for {lastfm_username}")
            
            # pylast's get_recent_tracks doesn't accept 'page' parameter
            # It only accepts 'limit'. For pagination, we need to fetch more and slice
            fetch_limit = min(limit * page if page > 1 else limit, 200)  # Last.fm API limit is usually 200
            
            print(f"Fetching {fetch_limit} recent tracks for {lastfm_username}")
            
            recent_tracks = None
            
            # Try using pylast's method first
            try:
                recent_tracks = authenticated_user.get_recent_tracks(limit=fetch_limit)
                print(f"Successfully got tracks via pylast with limit {fetch_limit}")
            except Exception as pylast_error:
                print(f"pylast method failed: {pylast_error}")
                print(f"Error type: {type(pylast_error).__name__}")
                
                # Fall back to direct API call
                print("Falling back to direct Last.fm API call...")
                try:
                    import httpx
                    import hashlib
                    from ..config import settings
                    
                    # Make direct API call to user.getRecentTracks
                    api_sig_string = f"api_key{settings.lastfm_api_key}limit{fetch_limit}methoduser.getRecentTrackspage{page}user{lastfm_username}{settings.lastfm_api_secret}"
                    api_sig = hashlib.md5(api_sig_string.encode()).hexdigest()
                    
                    params = {
                        'method': 'user.getRecentTracks',
                        'api_key': settings.lastfm_api_key,
                        'user': lastfm_username,
                        'limit': fetch_limit,
                        'page': page,
                        'api_sig': api_sig,
                        'format': 'json'
                    }
                    
                    response = httpx.get('https://ws.audioscrobbler.com/2.0/', params=params)
                    data = response.json()
                    
                    if 'recenttracks' in data and 'track' in data['recenttracks']:
                        # Convert API response to pylast-like format
                        tracks_data = data['recenttracks']['track']
                        if not isinstance(tracks_data, list):
                            tracks_data = [tracks_data]
                        
                        # Create a simple wrapper to match pylast's track structure
                        class SimpleTrack:
                            def __init__(self, track_data):
                                self.track_data = track_data
                                self.track = SimpleTrackObj(track_data)
                                # Parse timestamp - Last.fm returns Unix timestamp in 'uts' field
                                date_data = track_data.get('date', {})
                                if isinstance(date_data, dict):
                                    # Last.fm API provides 'uts' (Unix timestamp) and '#text' (formatted date)
                                    uts = date_data.get('uts')
                                    if uts:
                                        try:
                                            self.timestamp = int(uts)
                                        except (ValueError, TypeError):
                                            self.timestamp = 0
                                    else:
                                        self.timestamp = 0
                                else:
                                    # Fallback if date is not a dict
                                    try:
                                        self.timestamp = int(date_data) if date_data else 0
                                    except:
                                        self.timestamp = 0
                        
                        class SimpleTrackObj:
                            def __init__(self, track_data):
                                self.artist = SimpleArtist(track_data.get('artist', {}))
                                self.title = track_data.get('name', 'Unknown')
                                album_data = track_data.get('album', {})
                                self.album = SimpleAlbum(album_data) if album_data else None
                                self.url = track_data.get('url', '')
                                # Get image from track data (Last.fm API includes image array)
                                self.image = None
                                images = track_data.get('image', [])
                                if images:
                                    # Get the largest image (usually last in array)
                                    for img in reversed(images):
                                        if isinstance(img, dict) and img.get('#text'):
                                            self.image = img['#text']
                                            break
                            
                            def get_url(self):
                                return self.url
                            
                            def get_cover_image(self):
                                return self.image
                        
                        class SimpleArtist:
                            def __init__(self, artist_data):
                                if isinstance(artist_data, dict):
                                    self.name = artist_data.get('#text', artist_data.get('name', 'Unknown'))
                                else:
                                    self.name = str(artist_data)
                        
                        class SimpleAlbum:
                            def __init__(self, album_data):
                                if isinstance(album_data, dict):
                                    self.name = album_data.get('#text', album_data.get('name', ''))
                                else:
                                    self.name = str(album_data) if album_data else ''
                        
                        recent_tracks = [SimpleTrack(t) for t in tracks_data]
                        print(f"Successfully got {len(recent_tracks)} tracks via direct API call")
                    elif 'error' in data:
                        raise Exception(f"Last.fm API error: {data['error']} - {data.get('message', 'Unknown error')}")
                    else:
                        raise Exception(f"Unexpected response from Last.fm: {data}")
                        
                except Exception as api_error:
                    print(f"Direct API call also failed: {api_error}")
                    raise Exception(f"Failed to fetch scrobbles from Last.fm. Please try reconnecting your Last.fm account. Error: {api_error}")
            
            if not recent_tracks:
                raise Exception("No tracks returned from Last.fm")
            
            # Convert to list if it's a generator
            if not isinstance(recent_tracks, list):
                recent_tracks = list(recent_tracks)
            
            print(f"Retrieved {len(recent_tracks)} tracks from Last.fm")
            
            # If we need a specific page, slice the results
            if page > 1:
                start_idx = (page - 1) * limit
                end_idx = start_idx + limit
                recent_tracks = recent_tracks[start_idx:end_idx]

            scrobbles = []
            
            # Sort by timestamp (newest first) before processing
            # This ensures proper chronological order
            try:
                recent_tracks = sorted(
                    recent_tracks,
                    key=lambda t: getattr(t, 'timestamp', 0) if hasattr(t, 'timestamp') else 0,
                    reverse=True
                )
            except:
                pass  # If sorting fails, continue with original order
            # Clear old cache for this user
            self.db.query(ScrobbleCache).filter(
                ScrobbleCache.user_id == user_id
            ).delete()

            for track in recent_tracks:
                try:
                    # The track object structure in pylast might be different
                    # Try to access track data safely
                    if hasattr(track, 'track'):
                        track_obj = track.track
                    else:
                        # If track is the track object directly
                        track_obj = track
                    
                    # Get artist name
                    if hasattr(track_obj, 'artist'):
                        if hasattr(track_obj.artist, 'name'):
                            artist_name = track_obj.artist.name
                        else:
                            artist_name = str(track_obj.artist)
                    else:
                        artist_name = "Unknown Artist"
                    
                    # Get track title
                    if hasattr(track_obj, 'title'):
                        track_title = track_obj.title
                    elif hasattr(track_obj, 'name'):
                        track_title = track_obj.name
                    else:
                        track_title = "Unknown Track"
                    
                    # Get album name
                    album_name = None
                    if hasattr(track_obj, 'album') and track_obj.album:
                        if hasattr(track_obj.album, 'name'):
                            album_name = track_obj.album.name
                        else:
                            album_name = str(track_obj.album)
                    
                    # Get track image/art URL
                    track_image = None
                    if hasattr(track_obj, 'get_cover_image'):
                        try:
                            track_image = track_obj.get_cover_image()
                        except:
                            pass
                    if not track_image and hasattr(track_obj, 'image'):
                        track_image = track_obj.image
                    # Also try getting from album if track doesn't have image
                    if not track_image and hasattr(track_obj, 'album') and track_obj.album:
                        if hasattr(track_obj.album, 'get_cover_image'):
                            try:
                                track_image = track_obj.album.get_cover_image()
                            except:
                                pass
                    
                    # Handle timestamp - it might be None or in different formats
                    if hasattr(track, 'timestamp') and track.timestamp:
                        try:
                            # Handle both Unix timestamp (int) and datetime
                            if isinstance(track.timestamp, (int, float)):
                                timestamp = datetime.fromtimestamp(int(track.timestamp))
                            elif isinstance(track.timestamp, datetime):
                                timestamp = track.timestamp
                            else:
                                timestamp = datetime.fromtimestamp(int(track.timestamp))
                        except (ValueError, TypeError):
                            # If timestamp is invalid, use current time
                            timestamp = datetime.utcnow()
                    else:
                        timestamp = datetime.utcnow()
                    
                    # Get URL
                    track_url = None
                    if hasattr(track_obj, 'get_url'):
                        try:
                            track_url = track_obj.get_url()
                        except:
                            pass
                    
                    scrobble = Scrobble(
                        artist=artist_name,
                        track=track_title,
                        album=album_name,
                        timestamp=timestamp,
                        url=track_url,
                        image=track_image,  # Add image URL if available
                    )
                    scrobbles.append(scrobble)

                    # Cache the scrobble
                    cache_entry = ScrobbleCache(
                        user_id=user_id,
                        artist=artist_name,
                        track=track_title,
                        album=album_name,
                        timestamp=timestamp,
                        lastfm_track_url=track_url,
                    )
                    self.db.add(cache_entry)
                except Exception as track_error:
                    # Log error for individual track but continue processing others
                    print(f"Error processing track: {track_error}")
                    import traceback
                    traceback.print_exc()
                    continue

            self.db.commit()
            
            # Sort scrobbles by timestamp (newest first) before returning
            scrobbles.sort(key=lambda s: s.timestamp, reverse=True)
            
            return scrobbles

        except Exception as e:
            import traceback
            error_msg = str(e) if e else "Unknown error"
            error_type = type(e).__name__
            print(f"Error fetching scrobbles from Last.fm: {error_msg}")
            print(f"Error type: {error_type}")
            
            # Try to get more details from pylast errors
            if hasattr(e, 'network'):
                print(f"Network: {e.network}")
            if hasattr(e, 'status'):
                print(f"Status: {e.status}")
            if hasattr(e, 'details'):
                print(f"Details: {e.details}")
            
            traceback.print_exc()
            # Return cached data if available, even if stale
            if cached_scrobbles:
                return [
                    Scrobble(
                        artist=s.artist,
                        track=s.track,
                        album=s.album,
                        timestamp=s.timestamp,
                        url=s.lastfm_track_url,
                        image=None,  # Images not cached
                    )
                    for s in cached_scrobbles
                ]
            return []
