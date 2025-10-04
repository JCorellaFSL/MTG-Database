# MTG Master Suite - Setup Guide

## Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- Git

## Backend Setup

### 1. Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend` directory with the following content:

```env
# Application Settings
APP_NAME="MTG Master Suite"
APP_VERSION="0.1.0"

# Server Configuration
HOST=127.0.0.1
PORT=8000
DEBUG=True

# Database Configuration
DATABASE_URL=sqlite:///./data/mtg_master.db
DATABASE_ECHO=False

# API Keys (OPTIONAL for Phase 0-1)
# Only needed for AI features in Phase 4-5
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Scryfall API (no key required)
SCRYFALL_API_BASE=https://api.scryfall.com
```

**Important Notes:**
- API keys are **optional** for basic card search functionality
- AI features (Phase 4-5) will require either OpenAI or Anthropic API key
- Scryfall API does not require authentication

### 5. Initialize Database
```bash
python scripts/init_database.py
```

This will:
- Create database tables
- Create a default user
- Verify configuration
- Display database statistics

### 6. Start Backend Server
```bash
python main.py
```

Or with uvicorn directly:
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:
- **API Base:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Frontend Setup

### 1. Navigate to Frontend Directory
```bash
cd frontend
```

### 2. Install Dependencies
```bash
npm install
```

### 3. Start Development Server
```bash
# For Tauri development (recommended)
npm run tauri dev

# Or for web-only development
npm run dev
```

The application will open automatically in:
- **Tauri App:** Native desktop window
- **Web Browser:** http://localhost:5173 (if using npm run dev)

## Verification

### Backend Health Check
Visit http://localhost:8000/health

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "ai_service": "not_configured",
  "version": "0.1.0"
}
```

### Frontend Connection Test
1. Open the Tauri app or web browser
2. Look for "Backend Connection Status"
3. Should show "✅ Backend connected successfully!"

**Note:** First run will install Chakra UI dependencies:
```bash
cd frontend
npm install
```

### API Endpoints Test
```bash
# Test root endpoint
curl http://localhost:8000/

# Test health endpoint
curl http://localhost:8000/health

# Test users endpoint
curl http://localhost:8000/api/users/

# Search cards via Scryfall
curl "http://localhost:8000/api/cards/scryfall/search?query=lightning"
```

## Development Workflow

### Full Stack Development
1. **Terminal 1 - Backend:**
   ```bash
   cd backend
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python main.py
   ```

2. **Terminal 2 - Frontend:**
   ```bash
   cd frontend
   npm run tauri dev
   ```

### Hot Reload
- **Backend:** Uvicorn auto-reloads on file changes (if using --reload flag)
- **Frontend:** Vite provides instant hot module replacement (HMR)

## Troubleshooting

### Backend Issues

**Problem:** `ModuleNotFoundError: No module named 'fastapi'`
- **Solution:** Ensure virtual environment is activated and dependencies installed

**Problem:** Database errors
- **Solution:** Delete `backend/data/mtg_master.db` and re-run `python scripts/init_database.py`

**Problem:** Port 8000 already in use
- **Solution:** Change PORT in .env file or stop other service using port 8000

### Frontend Issues

**Problem:** `ECONNREFUSED` when connecting to backend
- **Solution:** Ensure backend is running on http://localhost:8000

**Problem:** Tauri build errors
- **Solution:** Ensure Rust is installed (Tauri CLI will prompt installation)

**Problem:** `npm install` fails
- **Solution:** Clear npm cache: `npm cache clean --force` and retry

**Problem:** Chakra UI styling issues
- **Solution:** Verify ChakraProvider is wrapping App component in `main.tsx`
- Check that `theme.ts` is being imported correctly

### Cross-Origin Issues

If you see CORS errors:
1. Verify backend CORS configuration in `backend/main.py`
2. Ensure frontend is accessing `http://localhost:8000` (not https)
3. Check that both frontend and backend are running

## Optional: Populating the Card Database

The application works with live Scryfall API searches. To populate your local database:

### Via API Endpoint (Background Task)
```bash
curl -X POST "http://localhost:8000/api/cards/database/bulk-import" \
  -H "Content-Type: application/json" \
  -d '{"bulk_type": "default_cards", "batch_size": 1000}'
```

Monitor progress:
```bash
curl http://localhost:8000/api/cards/database/import-status
```

**Note:** Bulk import downloads ~100MB+ of card data and takes 5-15 minutes.

## Next Steps

Once setup is complete:

1. **Explore API Documentation:** http://localhost:8000/docs
2. **Test Card Search:** Use the frontend search interface
3. **Create a Deck:** Use the deck builder interface
4. **Review Phase 1 Tasks:** See `ROADMAP_PHASE_1_DATABASE.md`

## Getting Help

- **Backend Issues:** Check `backend/main.py` logs
- **Frontend Issues:** Check browser console (F12)
- **API Issues:** Use http://localhost:8000/docs for interactive testing
- **Database Issues:** Re-run initialization script

## Project Structure

```
MTG/
├── backend/              # Python FastAPI backend
│   ├── app/             # Application code
│   ├── data/            # SQLite database (auto-created)
│   ├── scripts/         # Utility scripts
│   ├── main.py          # Server entry point
│   └── requirements.txt # Python dependencies
├── frontend/            # Tauri + React frontend
│   ├── src/            # React application
│   ├── src-tauri/      # Tauri configuration
│   └── package.json    # Node dependencies
└── SETUP_GUIDE.md      # This file
```

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | "MTG Master Suite" | Application name |
| `HOST` | 127.0.0.1 | Server host |
| `PORT` | 8000 | Server port |
| `DEBUG` | False | Debug mode |
| `DATABASE_URL` | sqlite:///./data/mtg_master.db | Database connection |
| `OPENAI_API_KEY` | None | OpenAI API key (optional) |
| `ANTHROPIC_API_KEY` | None | Anthropic API key (optional) |
| `SECRET_KEY` | dev-secret-key-change-in-production | JWT secret (change in production) |

---

**Ready to build amazing MTG applications!** 🎮✨

