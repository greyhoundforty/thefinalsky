from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from cryptography.fernet import Fernet
from .config import settings
import base64
import hashlib


# Generate a key from JWT secret for encryption
def get_encryption_key():
    key = hashlib.sha256(settings.jwt_secret_key.encode()).digest()
    return base64.urlsafe_b64encode(key)


cipher_suite = Fernet(get_encryption_key())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    atproto_handle = Column(String, unique=True, index=True, nullable=False)
    atproto_did = Column(String, unique=True, index=True, nullable=False)
    atproto_session_token = Column(Text, nullable=True)  # Encrypted
    lastfm_username = Column(String, nullable=True)
    lastfm_session_key = Column(Text, nullable=True)  # Encrypted
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    scrobbles = relationship("ScrobbleCache", back_populates="user", cascade="all, delete-orphan")

    def set_atproto_token(self, token: str):
        """Encrypt and store AT Proto session token"""
        if token:
            self.atproto_session_token = cipher_suite.encrypt(token.encode()).decode()
        else:
            self.atproto_session_token = None

    def get_atproto_token(self) -> str | None:
        """Decrypt and return AT Proto session token"""
        if self.atproto_session_token:
            return cipher_suite.decrypt(self.atproto_session_token.encode()).decode()
        return None

    def set_lastfm_session_key(self, session_key: str):
        """Encrypt and store Last.fm session key"""
        if session_key:
            self.lastfm_session_key = cipher_suite.encrypt(session_key.encode()).decode()
        else:
            self.lastfm_session_key = None

    def get_lastfm_session_key(self) -> str | None:
        """Decrypt and return Last.fm session key"""
        if self.lastfm_session_key:
            return cipher_suite.decrypt(self.lastfm_session_key.encode()).decode()
        return None


class ScrobbleCache(Base):
    __tablename__ = "scrobble_cache"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    artist = Column(String, nullable=False)
    track = Column(String, nullable=False)
    album = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    lastfm_track_url = Column(String, nullable=True)
    cached_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="scrobbles")
