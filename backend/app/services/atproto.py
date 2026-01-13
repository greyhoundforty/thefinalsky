from sqlalchemy.orm import Session
from typing import List
from ..models import User
from ..auth.atproto import ATProtoAuth
from ..schemas import DiscoveredUser
from ..services.scrobbles import ScrobblesService
from atproto import Client
from ..config import settings


class ATProtoService:
    def __init__(self, db: Session, atproto_auth: ATProtoAuth):
        self.db = db
        self.atproto_auth = atproto_auth

    async def discover_users_with_lastfm(self, user_id: int) -> List[DiscoveredUser]:
        """Discover AT Proto users that the current user follows who have Last.fm connected"""
        current_user = self.db.query(User).filter(User.id == user_id).first()
        if not current_user or not current_user.get_atproto_token():
            return []

        try:
            # For now, we return users from our database who have Last.fm connected
            # In a future implementation, we'd fetch the user's follows from AT Protocol
            # and filter to only those with Last.fm connected
            
            # Get all users with Last.fm connected (excluding current user)
            users_with_lastfm = (
                self.db.query(User)
                .filter(
                    User.id != user_id,
                    User.lastfm_session_key.isnot(None)
                )
                .all()
            )

            discovered = []
            scrobbles_service = ScrobblesService(self.db)
            
            for user in users_with_lastfm:
                # Get recent scrobbles
                recent_scrobbles = await scrobbles_service.get_user_scrobbles(
                    user.id,
                    limit=5,
                    page=1
                )
                
                discovered.append(
                    DiscoveredUser(
                        handle=user.atproto_handle,
                        did=user.atproto_did,
                        lastfm_username=user.lastfm_username,
                        recent_scrobbles=recent_scrobbles,
                    )
                )

            return discovered

        except Exception as e:
            print(f"Error discovering users: {e}")
            return []
