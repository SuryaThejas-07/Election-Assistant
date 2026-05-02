# Election System

An election education platform that helps users understand voting eligibility, registration, documents, and election-day guidance in a clean, multilingual web experience. The project combines a FastAPI backend with a Next.js frontend and includes Gemini-powered assistance for election-related questions.

## What It Does

This project is built to make voter information easier to access and understand. It provides:

- A public website with clear pages for `About`, `FAQ`, `How Voting Works`, `Resources`, and the main home experience.
- A multilingual UI for Indian users with support for English, Hindi, Tamil, Telugu, and Kannada.
- An AI assistant that answers election-related questions using Google Gemini.
- A backend health endpoint that reports service availability, including Gemini and Firestore.
- A responsive, card-based design intended to work well on desktop and mobile.

## Key Features

- Eligibility guidance based on user context.
- Step-by-step voter education content.
- Official resource links for registration and election help.
- Language switching for better accessibility.
- Gemini integration with graceful fallback behavior when the API key is unavailable.
- Shared footer and consistent public-page layout across the site.
- Backend tests and frontend tests for the main flows.

## Tech Stack

### Frontend

- Next.js 16
- React 19
- TypeScript
- CSS Modules
- Jest

### Backend

- FastAPI
- Pydantic / pydantic-settings
- Python 3.10+
- Ruff / Black / pytest
- Google Gemini client integration

### Infrastructure

- Docker
- Nginx
- Supervisord

## Repository Layout

```text
Election_System/
├── backend/        FastAPI app, services, tests, and data files
├── frontend/       Next.js app, shared UI, and frontend tests
├── nginx/          Reverse proxy configuration
├── logs/           Local runtime logs
├── Dockerfile      Container build configuration
└── supervisord.conf Process manager configuration
```

## Getting Started

### 1. Clone and open the project

```bash
git clone <your-repo-url>
cd Election_System
```

### 2. Configure the backend environment

Create `backend/.env` from the example file and fill in your own values.

Required values include:

```env
GOOGLE_CLOUD_PROJECT=your-project-id
GEMINI_API_KEY=your-gemini-api-key
FIRESTORE_DATABASE=(default)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
```

### 3. Install backend dependencies

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd ../frontend
npm install
```

## Running Locally

### Backend

```bash
cd backend
source .venv/Scripts/activate
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/api/health`

### Frontend

```bash
cd frontend
npm run dev
```

The web app will be available at:

- `http://localhost:3000`

## Environment Variables

### Backend

| Variable | Purpose |
| --- | --- |
| `GOOGLE_CLOUD_PROJECT` | Google Cloud project ID |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account credentials if needed |
| `GEMINI_API_KEY` | Gemini API key used by the assistant |
| `FIRESTORE_DATABASE` | Firestore database name |
| `APP_ENV` | Environment mode |
| `APP_VERSION` | Version shown in health checks |
| `LOG_LEVEL` | Logging verbosity |
| `RATE_LIMIT_PER_MINUTE` | API rate limit |
| `CACHE_TTL_SECONDS` | Cache duration |
| `CACHE_MAX_SIZE` | In-memory cache size |
| `ALLOWED_ORIGINS` | CORS origins |

### Frontend

| Variable | Purpose |
| --- | --- |
| `NEXT_PUBLIC_API_URL` | Base API path used by the frontend |

## API Overview

### Health Check

`GET /api/health`

Returns service status for the application and dependencies. The frontend footer uses this endpoint to show whether Gemini is available.

### Election Assistant

The backend exposes election-related assistant endpoints that power the guided assistant experience in the frontend.

## Testing

### Backend

```bash
cd backend
source .venv/Scripts/activate
pytest
```

### Frontend

```bash
cd frontend
npm test
```

### Frontend Production Build

```bash
cd frontend
npm run build
```

## Deployment Notes

- The project includes a `Dockerfile` for containerized deployment.
- `nginx/nginx.conf` and `supervisord.conf` are present for production-style hosting.
- Keep `.env` files local and never commit secrets.
- The Gemini assistant will fall back gracefully if the API key is missing, but the UI health indicator will show it as unavailable.

## Contributing

When changing the UI or backend logic, keep the public pages visually consistent and preserve the accessibility and multilingual behavior already in place. Run the relevant tests or a production build before pushing changes.

## License

No explicit license file is included in the repository at the moment. Add one before public distribution if needed.
