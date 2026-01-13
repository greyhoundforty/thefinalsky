from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

from ..database import get_db
from ..models import User
from ..schemas import (
    ATProtoLoginRequest,
    ATProtoLoginResponse,
    LastFMAuthResponse,
    LastFMCallbackResponse,
    Scrobble,
    UserProfile,
    DiscoveredUser,
)
from ..auth.atproto import atproto_auth
from ..auth.lastfm import lastfm_auth
from ..api.deps import get_current_user, create_access_token
from ..services.scrobbles import ScrobblesService
from ..services.atproto import ATProtoService

router = APIRouter()


@router.post("/auth/atproto/login", response_model=ATProtoLoginResponse)
async def login_atproto(
    request: ATProtoLoginRequest,
    db: Session = Depends(get_db)
):
    """Authenticate with AT Protocol handle and password"""
    try:
        auth_result = atproto_auth.login(request.handle, request.password)
        user = atproto_auth.get_or_create_user(
            db,
            auth_result["handle"],
            auth_result["did"],
            auth_result["session_token"]
        )
        access_token = create_access_token(user.id)
        
        # Verify token was created correctly
        if not access_token or len(access_token) < 20:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create access token"
            )
        
        return ATProtoLoginResponse(
            access_token=access_token,
            handle=user.atproto_handle,
            did=user.atproto_did,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.get("/auth/lastfm/authorize", response_model=LastFMAuthResponse)
async def authorize_lastfm(
    current_user: User = Depends(get_current_user)
):
    """Get Last.fm OAuth authorization URL"""
    from jose import jwt
    from ..config import settings
    from datetime import datetime, timedelta
    from urllib.parse import urlencode
    
    # Create a temporary state token with user ID
    state_payload = {
        "user_id": current_user.id,
        "exp": datetime.utcnow() + timedelta(minutes=10)
    }
    state_token = jwt.encode(
        state_payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    
    # Append state to callback URL
    callback_url = f"{settings.lastfm_redirect_uri}?{urlencode({'state': state_token})}"
    
    # Temporarily override redirect_uri for this request
    original_redirect = lastfm_auth.redirect_uri
    lastfm_auth.redirect_uri = callback_url
    auth_url = lastfm_auth.get_authorization_url()
    lastfm_auth.redirect_uri = original_redirect
    
    return LastFMAuthResponse(auth_url=auth_url)


@router.get("/auth/lastfm/callback")
async def callback_lastfm(
    token: str = Query(...),
    state: str = Query(None),
    db: Session = Depends(get_db)
):
    """Handle Last.fm OAuth callback and redirect to frontend"""
    from fastapi.responses import RedirectResponse
    from jose import JWTError, jwt
    from ..config import settings
    
    print("=" * 50)
    print("LAST.FM CALLBACK CALLED")
    print(f"Token: {token[:20]}...")
    print(f"State: {state[:50] if state else 'None'}...")
    print("=" * 50)
    
    # Get user from state token
    user_id = None
    if state:
        try:
            payload = jwt.decode(
                state, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
            )
            user_id = payload.get("user_id")
        except JWTError:
            pass
    
    if not user_id:
        frontend_url = settings.cors_origins_list[0] if settings.cors_origins_list else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}?lastfm_error=invalid_state")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        frontend_url = settings.cors_origins_list[0] if settings.cors_origins_list else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}?lastfm_error=user_not_found")
    
    session_key, username_from_api = lastfm_auth.get_session_key(token)
    if not session_key:
        print("ERROR: Failed to get session key from Last.fm token")
        frontend_url = settings.cors_origins_list[0] if settings.cors_origins_list else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}?lastfm_error=failed_to_get_session_key")
    
    print(f"Got session key, length: {len(session_key)}")
    if username_from_api:
        print(f"Got username from API response: {username_from_api}")
    
    try:
        network = lastfm_auth.create_network(session_key)
        print("Created Last.fm network with session key")
        
        # Use username from API response if available, otherwise try to get from authenticated user
        username = username_from_api
        
        if not username:
            user_info = network.get_authenticated_user()
            print(f"Got authenticated user, type: {type(user_info)}")
            
            # Try different methods to get the username
            # Method 1: get_name()
            if hasattr(user_info, 'get_name'):
                try:
                    username = user_info.get_name()
                    print(f"Got username via get_name(): '{username}'")
                    if not username or username.strip() == '':
                        username = None
                except Exception as e:
                    print(f"get_name() failed: {e}")
            
            # Method 2: name attribute
            if not username and hasattr(user_info, 'name'):
                try:
                    username = user_info.name
                    print(f"Got username via .name: '{username}'")
                    if not username or username.strip() == '':
                        username = None
                except Exception as e:
                    print(f".name access failed: {e}")
        
        if not username:
            raise ValueError("Could not retrieve Last.fm username. The session key exchange should provide it, but it was missing.")
        
        print(f"Storing Last.fm username: {username} for user {user.id}")
        user.lastfm_username = username
        user.set_lastfm_session_key(session_key)
        db.commit()
        db.refresh(user)
        
        print(f"Successfully connected Last.fm for user {user.id} (handle: {user.atproto_handle}) with Last.fm username: {username}")
        
        frontend_url = settings.cors_origins_list[0] if settings.cors_origins_list else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}?lastfm_success=true")
    except Exception as e:
        import traceback
        print(f"ERROR in Last.fm callback: {e}")
        print(f"Error type: {type(e).__name__}")
        traceback.print_exc()
        frontend_url = settings.cors_origins_list[0] if settings.cors_origins_list else "http://localhost:3000"
        return RedirectResponse(url=f"{frontend_url}?lastfm_error={str(e)}")


@router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return UserProfile(
        handle=current_user.atproto_handle,
        did=current_user.atproto_did,
        lastfm_connected=current_user.lastfm_session_key is not None,
        lastfm_username=current_user.lastfm_username,
    )


@router.post("/auth/lastfm/disconnect")
async def disconnect_lastfm(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect Last.fm account"""
    current_user.lastfm_username = None
    current_user.set_lastfm_session_key(None)
    db.commit()
    return {"success": True, "message": "Last.fm account disconnected"}


@router.get("/scrobbles", response_model=list[Scrobble])
async def get_scrobbles(
    limit: int = Query(50, ge=1, le=200),
    page: int = Query(1, ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's scrobbled tracks"""
    if not current_user.lastfm_session_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Last.fm account not connected"
        )
    
    service = ScrobblesService(db)
    scrobbles = await service.get_user_scrobbles(
        current_user.id,
        limit=limit,
        page=page
    )
    return scrobbles


@router.get("/users/discover", response_model=list[DiscoveredUser])
async def discover_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Discover AT Proto users you follow who have Last.fm connected"""
    service = ATProtoService(db, atproto_auth)
    discovered = await service.discover_users_with_lastfm(current_user.id)
    return discovered


@router.get("/users/{handle}/scrobbles", response_model=list[Scrobble])
async def get_user_scrobbles(
    handle: str,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get another user's scrobbles (if they have Last.fm connected)"""
    user = db.query(User).filter(User.atproto_handle == handle).first()
    if not user or not user.lastfm_session_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or Last.fm not connected"
        )
    
    service = ScrobblesService(db)
    scrobbles = await service.get_user_scrobbles(
        user.id,
        limit=limit,
        page=1
    )
    return scrobbles
