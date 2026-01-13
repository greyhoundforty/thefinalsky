---
name: AT Proto Last.fm Bridge
overview: Build a FastAPI backend with React frontend that bridges Last.fm scrobbles with AT Protocol, allowing users to login with their AT Proto handle, view their music, and discover users they follow on Bluesky and other AT Proto sites.
todos:
  - id: setup-project
    content: "Initialize project structure: create backend/ and frontend/ directories, set up Python virtual environment, initialize React app with Vite"
    status: completed
  - id: backend-dependencies
    content: "Install and configure backend dependencies: FastAPI, atproto, pylast, SQLAlchemy, python-jose, python-dotenv"
    status: completed
    dependencies:
      - setup-project
  - id: database-models
    content: Create database models (User, ScrobbleCache) and database setup in backend/app/models.py and backend/app/database.py
    status: completed
    dependencies:
      - backend-dependencies
  - id: atproto-auth
    content: Implement AT Protocol authentication in backend/app/auth/atproto.py using atproto SDK
    status: completed
    dependencies:
      - database-models
  - id: lastfm-oauth
    content: Implement Last.fm OAuth flow in backend/app/auth/lastfm.py using pylast library
    status: completed
    dependencies:
      - database-models
  - id: api-endpoints
    content: "Create FastAPI routes in backend/app/api/routes.py: auth endpoints, scrobbles endpoint, user discovery endpoint"
    status: completed
    dependencies:
      - atproto-auth
      - lastfm-oauth
  - id: scrobbles-service
    content: Implement scrobble fetching service in backend/app/services/scrobbles.py with caching logic
    status: completed
    dependencies:
      - api-endpoints
  - id: frontend-setup
    content: Set up React frontend with Vite, install Framer Motion, configure API client in frontend/src/utils/api.js
    status: completed
    dependencies:
      - setup-project
  - id: design-system
    content: "Create soft/pastel design system: CSS variables for colors, typography setup, base styles in frontend/src/styles/"
    status: completed
    dependencies:
      - frontend-setup
  - id: landing-page
    content: "Build landing page component with soft/pastel aesthetic: hero section, features, animations, login CTA in frontend/src/components/LandingPage.jsx"
    status: completed
    dependencies:
      - design-system
  - id: login-components
    content: Create login components for AT Proto and Last.fm authentication flows in frontend/src/components/Login.jsx
    status: completed
    dependencies:
      - landing-page
  - id: dashboard
    content: Build user dashboard to display scrobbles with filtering and visual design in frontend/src/components/Dashboard.jsx
    status: completed
    dependencies:
      - login-components
  - id: user-discovery
    content: Implement user discovery component to find and display AT Proto users with Last.fm connections in frontend/src/components/UserDiscovery.jsx
    status: completed
    dependencies:
      - dashboard
  - id: integration-testing
    content: "Test end-to-end flows: AT Proto login, Last.fm OAuth, scrobble fetching, user discovery"
    status: completed
    dependencies:
      - scrobbles-service
      - user-discovery
---

# Finalsky/Lastsky Implementation Plan

## Architecture Overview

The application consists of:

- **Backend**: FastAPI server handling AT Protocol authentication, Last.fm OAuth, and API endpoints
- **Frontend**: React application with soft/pastel aesthetic landing page
- **Database**: SQLite (or PostgreSQL) for storing user sessions and Last.fm connections

## Technology Stack

- **Backend**: FastAPI, `atproto` SDK, `pylast`, SQLAlchemy, python-jose (JWT)
- **Frontend**: React, Framer Motion, CSS modules
- **Database**: SQLite (development) / PostgreSQL (production)

## Project Structure

```
finalsky/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app entry
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # DB setup
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── atproto.py       # AT Protocol auth
│   │   │   └── lastfm.py        # Last.fm OAuth
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py        # API endpoints
│   │   │   └── deps.py          # Dependencies
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── scrobbles.py     # Last.fm scrobble fetching
│   │       └── atproto.py       # AT Proto user discovery
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── components/
│   │   │   ├── LandingPage.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── UserDiscovery.jsx
│   │   ├── styles/
│   │   │   ├── variables.css    # Soft/pastel color scheme
│   │   │   ├── landing.css      # Landing page styles
│   │   │   └── typography.css   # Distinctive fonts
│   │   └── utils/
│   │       └── api.js           # API client
│   ├── package.json
│   └── vite.config.js
├── README.md
└── .gitignore
```

## Implementation Details

### Backend ([backend/app/main.py](backend/app/main.py))

**FastAPI Application Setup:**

- CORS middleware for React frontend
- JWT token management for sessions
- Environment-based configuration
- Database initialization

**Key Endpoints:**

- `POST /api/auth/atproto/login` - Authenticate with AT Proto handle
- `GET /api/auth/lastfm/authorize` - Initiate Last.fm OAuth
- `GET /api/auth/lastfm/callback` - Last.fm OAuth callback
- `GET /api/scrobbles` - Fetch user's scrobbled tracks
- `GET /api/users/discover` - Find AT Proto users you follow
- `GET /api/users/{handle}/scrobbles` - View another user's scrobbles

### AT Protocol Authentication ([backend/app/auth/atproto.py](backend/app/auth/atproto.py))

Using `atproto` Python SDK:

- Login with handle and app password
- Store session tokens securely
- Validate and refresh sessions
- Fetch user profile and follows

### Last.fm Integration ([backend/app/auth/lastfm.py](backend/app/auth/lastfm.py))

OAuth flow implementation:

- Generate authorization URL
- Handle callback with token exchange
- Store Last.fm session key
- Use `pylast` to fetch scrobbles

### Database Models ([backend/app/models.py](backend/app/models.py))

**User Model:**

- AT Proto handle (DID)
- Last.fm username
- Last.fm session key (encrypted)
- Created/updated timestamps

**Scrobble Cache:**

- User reference
- Track metadata
- Timestamp
- Cached for performance

### Frontend Landing Page ([frontend/src/components/LandingPage.jsx](frontend/src/components/LandingPage.jsx))

**Soft/Pastel Aesthetic Implementation:**

- **Typography**: Pair a distinctive display font (e.g., "Playfair Display" or "Cormorant Garamond") with a refined sans-serif body font (e.g., "Work Sans" or "Inter" - but styled uniquely)
- **Color Palette**: Soft pastels - lavender (#E8D5FF), peach (#FFE5D9), mint (#D4F1C5), sky blue (#D0E7FF), with deeper accents
- **Motion**: Staggered fade-in animations on page load using Framer Motion
- **Layout**: Asymmetric composition with generous negative space, overlapping elements
- **Backgrounds**: Gradient meshes, subtle noise textures, soft shadows

**Landing Page Sections:**

1. Hero section with animated title and login CTA
2. Feature highlights (scrobbles, discovery, social)
3. Visual preview/mockup area
4. Footer with links

### User Dashboard ([frontend/src/components/Dashboard.jsx](frontend/src/components/Dashboard.jsx))

- Display recent scrobbles in a visually appealing grid/list
- Filter by date range, artist, album
- Link to Last.fm for full details
- Show connection status (AT Proto + Last.fm)

### User Discovery ([frontend/src/components/UserDiscovery.jsx](frontend/src/components/UserDiscovery.jsx))

- Fetch users from AT Proto follows (Bluesky, etc.)
- Check if they have connected Last.fm accounts
- Display mutual music interests
- Follow/unfollow functionality

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant React as React Frontend
    participant FastAPI as FastAPI Backend
    participant ATProto as AT Protocol
    participant LastFM as Last.fm API
    participant DB as Database

    User->>React: Visit landing page
    React->>User: Display soft/pastel UI
    
    User->>React: Click "Login with AT Proto"
    React->>FastAPI: POST /api/auth/atproto/login
    FastAPI->>ATProto: Authenticate handle
    ATProto-->>FastAPI: Session token
    FastAPI->>DB: Store user session
    FastAPI-->>React: JWT token
    
    User->>React: Connect Last.fm
    React->>FastAPI: GET /api/auth/lastfm/authorize
    FastAPI-->>React: OAuth URL
    React->>LastFM: Redirect to OAuth
    LastFM-->>React: Callback with code
    React->>FastAPI: GET /api/auth/lastfm/callback?code=...
    FastAPI->>LastFM: Exchange code for token
    LastFM-->>FastAPI: Session key
    FastAPI->>DB: Store Last.fm connection
    FastAPI-->>React: Success
    
    User->>React: View scrobbles
    React->>FastAPI: GET /api/scrobbles
    FastAPI->>DB: Check cache
    FastAPI->>LastFM: Fetch scrobbles (if needed)
    LastFM-->>FastAPI: Scrobble data
    FastAPI->>DB: Cache scrobbles
    FastAPI-->>React: Scrobble list
    
    User->>React: Discover users
    React->>FastAPI: GET /api/users/discover
    FastAPI->>ATProto: Get follows
    ATProto-->>FastAPI: Follow list
    FastAPI->>DB: Check Last.fm connections
    FastAPI-->>React: Users with music data
```

## Environment Variables

**Backend (.env):**

- `ATPROTO_SERVICE_URL` - AT Protocol service URL (default: https://bsky.social)
- `LASTFM_API_KEY` - Last.fm API key
- `LASTFM_API_SECRET` - Last.fm API secret
- `JWT_SECRET_KEY` - Secret for JWT tokens
- `DATABASE_URL` - Database connection string
- `CORS_ORIGINS` - Allowed frontend origins

## Security Considerations

- JWT tokens for session management
- Encrypt Last.fm session keys in database
- Rate limiting on API endpoints
- CORS configuration for frontend
- Input validation with Pydantic schemas
- Secure password handling (app passwords for AT Proto)

## Development Workflow

1. Set up Python virtual environment and install dependencies
2. Configure environment variables
3. Initialize database with migrations
4. Start FastAPI development server
5. Set up React development environment
6. Implement landing page with soft/pastel design
7. Build authentication flows
8. Implement scrobble fetching and display
9. Add user discovery features
10. Testing and refinement