# MTG Master Suite - Quick Start Guide

## 🚀 When You Return to Your Dev PC

### Step 1: Initialize Database (1 minute)
```bash
cd backend
python scripts/init_database.py
```
This creates all new tables (mtg_sets, saved_searches) and verifies setup.

### Step 2: Start Backend (30 seconds)
```bash
cd backend
python main.py
```
Backend runs on http://localhost:8000

### Step 3: Start Frontend (30 seconds)
```bash
cd frontend
npm run tauri dev
```
Frontend opens automatically in native window

### Step 4: Verify Everything Works
1. Visit http://localhost:8000/docs
2. Test new endpoints:
   - `/api/sets/` - Set management
   - `/api/saved-searches/` - Saved searches
3. Frontend should show "✅ Backend connected"

---

## 📊 What's New Since Last Session

### Phase 0 Completed ✅
- Fixed Card model (30+ fields added)
- Fixed User/Deck relationship
- Added user API endpoints
- Created database init script
- Added test framework
- Added error boundaries

### Phase 1 Completed ✅
- MTG Set management (/api/sets/)
- Saved searches feature (/api/saved-searches/)
- Format legality utilities
- Enhanced API documentation

---

## 🔧 Optional: Add React Query (Recommended)

For better frontend performance:
```bash
cd frontend
npm install @tanstack/react-query
```

Then update `frontend/src/main.tsx`:
```tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      cacheTime: 10 * 60 * 1000, // 10 minutes
    },
  },
});

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <ColorModeScript initialColorMode={theme.config.initialColorMode} />
    <ChakraProvider theme={theme}>
      <ErrorBoundary>
        <QueryClientProvider client={queryClient}>
          <App />
        </QueryClientProvider>
      </ErrorBoundary>
    </ChakraProvider>
  </React.StrictMode>,
);
```

---

## 🧪 Testing (When Ready)

Run backend tests:
```bash
cd backend
pytest -v
```

Tests cover:
- Health endpoints
- User API (CRUD)
- Card API (search, filter)

---

## 📖 Documentation Files

- `SETUP_GUIDE.md` - Comprehensive setup instructions
- `PHASE_0_COMPLETION_SUMMARY.md` - Phase 0 completion details
- `PHASE_1_COMPLETION_SUMMARY.md` - Phase 1 completion details
- `ROADMAP_PHASE_0_FOUNDATION.md` - Phase 0 requirements
- `ROADMAP_PHASE_1_DATABASE.md` - Phase 1 requirements
- `ROADMAP_PHASE_2_DECKBUILDER.md` - What's next

---

## 🎯 Current Status

**Phase 0:** ✅ COMPLETE  
**Phase 1:** ✅ COMPLETE  
**Phase 2:** 🎯 READY TO START

---

## 🔥 Quick Commands Reference

### Backend
```bash
# Start server
python backend/main.py

# Run tests
cd backend && pytest -v

# Initialize database
python backend/scripts/init_database.py

# Check API docs
# Visit http://localhost:8000/docs
```

### Frontend
```bash
# Development mode
cd frontend && npm run tauri dev

# Web-only mode
cd frontend && npm run dev

# Build for production
cd frontend && npm run tauri build
```

---

## 🆘 Troubleshooting

### Backend won't start
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python main.py
```

### Frontend can't connect
1. Ensure backend is running on port 8000
2. Check CORS settings in `backend/main.py`
3. Clear browser cache

### Database errors
```bash
# Delete and recreate
rm backend/data/mtg_master.db
python backend/scripts/init_database.py
```

---

## 🌟 New Features to Try

### 1. Set Browsing
```bash
# Get all sets
curl http://localhost:8000/api/sets/

# Get specific set
curl http://localhost:8000/api/sets/DOM

# Get set statistics
curl http://localhost:8000/api/sets/stats/summary
```

### 2. Saved Searches
```bash
# Create saved search
curl -X POST http://localhost:8000/api/saved-searches/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Red Creatures", "query": "c:red t:creature"}'

# Get saved searches
curl http://localhost:8000/api/saved-searches/
```

### 3. Card Search
```bash
# Search cards
curl http://localhost:8000/api/cards/scryfall/search?query=lightning

# Get database stats
curl http://localhost:8000/api/cards/database/stats
```

---

## 📈 Performance Tips

1. **Database Population** (Optional)
   ```bash
   curl -X POST http://localhost:8000/api/cards/database/bulk-import \
     -H "Content-Type: application/json" \
     -d '{"bulk_type": "default_cards", "batch_size": 1000}'
   ```
   Note: Downloads ~100MB, takes 5-15 minutes

2. **Use Saved Searches** for frequently used queries

3. **Install React Query** for frontend caching

---

## 🎮 Next Phase: Deck Builder

Phase 2 will add:
- Drag-and-drop deck building
- Mana curve visualization
- Deck statistics
- Format validation
- Import/Export (MTGO, Arena)

Ready when you are!

---

**Everything is ready to go! Just run the 3 commands above and you're coding.** 🚀

