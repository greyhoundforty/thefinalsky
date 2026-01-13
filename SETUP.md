# Setup and Testing Guide

## Prerequisites

- Python 3.9+
- Node.js 18+
- Last.fm API credentials (get from https://www.last.fm/api/account/create)
- AT Protocol account (Bluesky handle)

## Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file:
```bash
cp .env.example .env
```

5. Edit `.env` with your credentials:
```
ATPROTO_SERVICE_URL=https://bsky.social
LASTFM_API_KEY=your_lastfm_api_key
LASTFM_API_SECRET=your_lastfm_api_secret
LASTFM_REDIRECT_URI=http://localhost:8000/api/auth/lastfm/callback
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
DATABASE_URL=sqlite:///./finalsky.db
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

6. Run the backend server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000` (or the port shown in the terminal)

## Testing the Application

### 1. Test AT Protocol Login

1. Open the application in your browser
2. Click "Get Started"
3. Enter your AT Protocol handle (e.g., `yourhandle.bsky.social`)
4. Enter your app password (create one at https://bsky.social/settings/app-passwords)
5. Click "Login"

Expected: You should be logged in and see the dashboard (or Last.fm connection prompt)

### 2. Test Last.fm Connection

1. After logging in with AT Protocol, you'll be prompted to connect Last.fm
2. Click "Connect Last.fm"
3. You'll be redirected to Last.fm to authorize
4. After authorization, you'll be redirected back to the app

Expected: Last.fm should be connected and you should see your scrobbles

### 3. Test Scrobbles Display

1. Once Last.fm is connected, navigate to "My Music"
2. You should see your recent scrobbles displayed in cards
3. Try filtering by "Today", "Week", or "Month"
4. Click "Load More" to see more scrobbles

Expected: Your scrobbled tracks should be displayed with artist, track, album, and timestamp

### 4. Test User Discovery

1. Navigate to "Discover" tab
2. You should see other users who have connected their Last.fm accounts
3. Each user card shows their recent scrobbles

Expected: Other users with Last.fm connected should be visible

## API Endpoints

- `POST /api/auth/atproto/login` - Login with AT Protocol
- `GET /api/auth/lastfm/authorize` - Get Last.fm OAuth URL
- `GET /api/auth/lastfm/callback` - Last.fm OAuth callback
- `GET /api/profile` - Get current user profile
- `GET /api/scrobbles` - Get user's scrobbles
- `GET /api/users/discover` - Discover users with Last.fm
- `GET /api/users/{handle}/scrobbles` - Get another user's scrobbles

## Troubleshooting

### Backend Issues

- **Database errors**: Make sure the database file is writable
- **AT Protocol auth fails**: Verify your handle and app password are correct
- **Last.fm OAuth fails**: Check that your API credentials are correct and the redirect URI matches

### Frontend Issues

- **CORS errors**: Make sure the backend CORS_ORIGINS includes your frontend URL
- **API connection fails**: Verify the backend is running and the API URL is correct
- **Last.fm callback fails**: Check that the redirect URI in Last.fm settings matches your backend callback URL

## Notes

- The database is SQLite by default (for development)
- Scrobbles are cached for 5 minutes to reduce API calls
- User discovery currently shows all users with Last.fm connected (not just follows)
- For production, use PostgreSQL and set up proper environment variables
