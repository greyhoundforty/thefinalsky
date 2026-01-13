from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class ATProtoLoginRequest(BaseModel):
    handle: str
    password: str  # App password


class ATProtoLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    handle: str
    did: str


class LastFMAuthResponse(BaseModel):
    auth_url: str


class LastFMCallbackResponse(BaseModel):
    success: bool
    message: str


class Scrobble(BaseModel):
    artist: str
    track: str
    album: Optional[str] = None
    timestamp: datetime
    url: Optional[str] = None
    image: Optional[str] = None  # Track/album art URL

    class Config:
        from_attributes = True


class UserProfile(BaseModel):
    handle: str
    did: str
    lastfm_connected: bool
    lastfm_username: Optional[str] = None


class DiscoveredUser(BaseModel):
    handle: str
    did: str
    lastfm_username: Optional[str] = None
    recent_scrobbles: list[Scrobble] = []


class Token(BaseModel):
    access_token: str
    token_type: str
