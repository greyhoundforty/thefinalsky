# Finalsky / Lastsky

An AT Protocol application that bridges Last.fm with the AT Protocol ecosystem, allowing users to login with their AT Proto handle and view their scrobbled music, while discovering users they follow on Bluesky and other AT Proto sites.

## Features

- **AT Protocol Authentication**: Login with your AT Proto handle
- **Last.fm Integration**: Connect your Last.fm account via OAuth
- **Scrobble Display**: View your scrobbled music in a beautiful interface
- **User Discovery**: Find users you follow on Bluesky and see their music

## Tech Stack

- **Backend**: FastAPI, atproto SDK, pylast, SQLAlchemy
- **Frontend**: React, Vite, Framer Motion
- **Database**: SQLite (development) / PostgreSQL (production)

## Setup

### Backend

1. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run the server:
```bash
uvicorn app.main:app --reload
```

### Frontend

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Run the development server:
```bash
npm run dev
```

## Environment Variables

See `backend/.env.example` for required environment variables.

## License

MIT
