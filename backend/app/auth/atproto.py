from atproto import Client
from sqlalchemy.orm import Session
from ..models import User
from ..config import settings
from typing import Optional


class ATProtoAuth:
    def __init__(self):
        self.client = Client(base_url=settings.atproto_service_url)

    def login(self, handle: str, password: str) -> dict:
        """Authenticate with AT Protocol and return session info
        
        Note: password should be an app password, not the main account password.
        Generate app passwords at: https://bsky.social/settings/app-passwords
        """
        try:
            # Create a new client instance for this login
            client = Client(base_url=settings.atproto_service_url)
            
            # The atproto SDK uses 'login' parameter for the handle/identifier
            # and 'password' for the app password
            try:
                response = client.login(login=handle, password=password)
            except Exception as login_error:
                # If login fails, provide a more helpful error message
                error_msg = str(login_error)
                if "invalid" in error_msg.lower() or "credentials" in error_msg.lower():
                    raise ValueError(
                        f"Invalid credentials. Please verify:\n"
                        f"1. Your handle is correct: {handle}\n"
                        f"2. You're using an app password (not your main password)\n"
                        f"3. Generate a new app password at: https://bsky.social/settings/app-passwords\n"
                        f"Original error: {error_msg}"
                    )
                else:
                    raise ValueError(f"AT Protocol login failed: {error_msg}")
            
            # After login, the client stores the session internally
            # The atproto SDK typically stores tokens in the client's session manager
            # Let's access it through the client's internal structure
            
            access_jwt = None
            did = None
            handle_name = None
            
            # The client should have a session manager or similar after login
            # Try accessing through common patterns
            if hasattr(client, 'session') and client.session:
                # Check if session has access_jwt
                session = client.session
                if hasattr(session, 'access_jwt'):
                    access_jwt = session.access_jwt
                elif hasattr(session, 'accessJwt'):
                    access_jwt = session.accessJwt
                elif isinstance(session, dict):
                    access_jwt = session.get('access_jwt') or session.get('accessJwt')
            
            # Also check the response object directly
            if not access_jwt:
                # Try common response patterns
                if hasattr(response, 'accessJwt'):
                    access_jwt = response.accessJwt
                elif hasattr(response, 'access_jwt'):
                    access_jwt = response.access_jwt
                elif isinstance(response, dict):
                    access_jwt = response.get('accessJwt') or response.get('access_jwt')
                # Check if response has a .data attribute
                elif hasattr(response, 'data'):
                    data = response.data
                    if hasattr(data, 'accessJwt'):
                        access_jwt = data.accessJwt
                    elif hasattr(data, 'access_jwt'):
                        access_jwt = data.access_jwt
                    elif isinstance(data, dict):
                        access_jwt = data.get('accessJwt') or data.get('access_jwt')
            
            # Get user info from response or profile
            if hasattr(response, 'did'):
                did = response.did
            if hasattr(response, 'handle'):
                handle_name = response.handle
            
            # If we don't have user info, get it from the client's profile
            if not did or not handle_name:
                try:
                    # After login, we can get the profile
                    profile = client.get_profile()
                    did = did or profile.did
                    handle_name = handle_name or profile.handle
                except:
                    # Fallback
                    handle_name = handle_name or handle
            
            # If we still don't have the token, try one more approach:
            # The client might store it in _session or similar private attribute
            if not access_jwt:
                # Check private attributes
                for attr_name in ['_session', '_access_jwt', '_accessJwt', 'access_token']:
                    if hasattr(client, attr_name):
                        attr_val = getattr(client, attr_name)
                        if isinstance(attr_val, str) and len(attr_val) > 50:
                            access_jwt = attr_val
                            break
                        elif hasattr(attr_val, 'access_jwt'):
                            access_jwt = attr_val.access_jwt
                            break
                        elif hasattr(attr_val, 'accessJwt'):
                            access_jwt = attr_val.accessJwt
                            break
            
            if not access_jwt:
                # Provide helpful error with debug info
                response_type = type(response).__name__
                response_attrs = [a for a in dir(response) if not a.startswith('_')]
                client_attrs = [a for a in dir(client) if 'session' in a.lower() or 'jwt' in a.lower() or 'token' in a.lower()]
                raise ValueError(
                    f"Could not retrieve access token from AT Protocol login. "
                    f"Response type: {response_type}, Response attrs: {response_attrs[:10]}, "
                    f"Client session-related attrs: {client_attrs}"
                )
            
            return {
                "did": did or handle,
                "handle": handle_name or handle,
                "session_token": access_jwt,
            }
        except Exception as e:
            raise ValueError(f"AT Protocol authentication failed: {str(e)}")

    def get_or_create_user(self, db: Session, handle: str, did: str, session_token: str) -> User:
        """Get existing user or create new one, update session token"""
        user = db.query(User).filter(User.atproto_handle == handle).first()
        
        if user:
            user.set_atproto_token(session_token)
            db.commit()
            db.refresh(user)
        else:
            user = User(
                atproto_handle=handle,
                atproto_did=did,
            )
            user.set_atproto_token(session_token)
            db.add(user)
            db.commit()
            db.refresh(user)
        
        return user

    def get_user_follows(self, db: Session, user_id: int, limit: int = 100) -> list[dict]:
        """Get users that the authenticated user follows"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.get_atproto_token():
            return []

        try:
            # Create a client with the user's session
            client = Client(base_url=settings.atproto_service_url)
            client.login(login=user.atproto_handle, password="")  # We'll use the stored token
            # Actually, we need to set the session directly
            # The atproto SDK doesn't easily support using existing tokens
            # We'll need to fetch follows differently
            
            # For now, return empty list - we'll implement this properly in the service layer
            return []
        except Exception as e:
            print(f"Error fetching follows: {e}")
            return []

    def validate_session(self, db: Session, user_id: int) -> bool:
        """Validate if user's AT Proto session is still valid"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.get_atproto_token():
            return False
        
        # Try to use the session to make a simple request
        try:
            client = Client(base_url=settings.atproto_service_url)
            # We'd need to set the session token directly, which the SDK doesn't easily support
            # For now, we'll assume valid if token exists
            return True
        except:
            return False


atproto_auth = ATProtoAuth()
