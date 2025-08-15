# Phase 1 Testing Guide - Card Database & Search Engine

## 🧪 **TESTING OVERVIEW**

This guide walks you through testing the complete Phase 1 implementation including:
- Scryfall API integration
- Advanced card search with filters  
- Card display components
- Bulk data import system
- Frontend-backend communication

## 🚀 **QUICK START**

### **Prerequisites**
- Python 3.9+ installed
- Node.js 18+ installed  
- All dependencies installed (requirements.txt, package.json)

### **Step 1: Start the Backend**
```bash
# Terminal 1 - Backend
cd backend
python main.py
```

**Expected Output:**
```
🚀 Starting MTG Master Suite Backend...
✅ Database initialized
🌐 Server running on http://localhost:8000
INFO:     Uvicorn running on http://localhost:8000 (Press CTRL+C to quit)
```

### **Step 2: Start the Frontend**
```bash
# Terminal 2 - Frontend  
cd frontend
npm run tauri
```

**Expected:** Tauri window opens showing "✅ Backend connected successfully!"

### **Step 3: Open Card Search**
1. Click the **"🔍 Open Card Search"** button
2. You should see the full search interface with filters panel

## 🔍 **DETAILED TESTING SCENARIOS**

### **Test 1: Basic Search Functionality**

1. **Search for "Lightning Bolt"**
   - Type in search bar
   - Should show autocomplete suggestions
   - Results should appear in grid view
   - Click on a card to see detailed view

2. **Search with Scryfall Syntax**
   - Try: `c:red cmc:1` (red cards with CMC 1)
   - Try: `t:creature pow>=4` (creatures with power 4+)
   - Try: `r:mythic` (mythic rarity cards)

### **Test 2: Filter Panel**

1. **Color Filters**
   - Select Blue (U) and Red (R) 
   - Should show multicolored cards
   - Try different color requirements (any/all/exactly)

2. **Mana Cost Filters**
   - Set Min CMC: 3, Max CMC: 5
   - Should filter results by converted mana cost

3. **Type Filters**
   - Check "Creature" and "Instant"
   - Results should only show these types

4. **Rarity Filters**
   - Select "Rare" and "Mythic"
   - Should filter by rarity

### **Test 3: View Modes & Navigation**

1. **Grid vs List View**
   - Toggle between grid and list views
   - Both should display cards appropriately

2. **Card Detail Modal**
   - Click any card
   - Should open detailed view with tabs
   - Test "Details", "Legalities", "Prices" tabs
   - Close modal with X or background click

3. **Infinite Scroll**
   - Scroll down to load more results
   - Should automatically load next page

### **Test 4: API Endpoints**

Run the test script to verify all endpoints:
```bash
# Terminal 3 - API Testing
python test_scryfall.py
```

**Expected Results:**
- ✅ All Scryfall API tests pass
- ✅ Bulk import info retrieved
- ✅ All API endpoints respond correctly

### **Test 5: Database Operations**

1. **Check Database Stats**
   - Visit: http://localhost:8000/api/cards/database/stats
   - Should show current database state

2. **Bulk Data Info**
   - Visit: http://localhost:8000/api/cards/database/bulk-data-info
   - Should list available Scryfall bulk downloads

3. **Start Bulk Import (Optional)**
   ```bash
   curl -X POST "http://localhost:8000/api/cards/database/bulk-import" \
        -H "Content-Type: application/json" \
        -d '{"bulk_type": "default_cards", "batch_size": 1000}'
   ```
   - Monitor progress: http://localhost:8000/api/cards/database/import-status

## 📊 **EXPECTED PERFORMANCE**

### **Search Performance**
- **Search Response**: < 500ms for Scryfall API calls
- **Autocomplete**: < 200ms response time
- **Filter Application**: Immediate UI updates
- **Image Loading**: Progressive loading with fallbacks

### **UI Responsiveness**
- **Grid View**: Smooth scrolling with 50+ cards
- **Filter Panel**: Instant filter application
- **Modal Opening**: < 100ms animation
- **View Switching**: Seamless grid/list toggle

## 🐛 **TROUBLESHOOTING**

### **Backend Issues**

**"Connection refused" errors:**
```bash
# Check if backend is running
curl http://localhost:8000/health

# If not running, restart:
cd backend
python main.py
```

**"Module not found" errors:**
```bash
# Install dependencies
cd backend  
pip install -r requirements.txt
```

### **Frontend Issues**

**"Network Error" in browser:**
- Check backend is running on port 8000
- Check CORS configuration in backend/main.py
- Verify API endpoints match frontend calls

**"Component not found" errors:**
```bash
# Install dependencies
cd frontend
npm install

# Clear cache and restart
rm -rf node_modules package-lock.json
npm install
npm run tauri
```

### **Search Issues**

**No search results:**
- Try simpler queries first ("Lightning")
- Check network connection
- Verify Scryfall API is accessible

**Autocomplete not working:**
- Check browser console for errors
- Verify API endpoint: /api/cards/scryfall/autocomplete

**Images not loading:**
- Normal behavior if no local database
- Images come from Scryfall CDN
- Check network connectivity

## 🎯 **SUCCESS CRITERIA**

### **✅ Must Pass:**
- [ ] Backend starts without errors
- [ ] Frontend connects to backend
- [ ] Search returns results from Scryfall
- [ ] Card images display correctly
- [ ] Filters modify search results
- [ ] Card detail modal works
- [ ] Grid and list views functional
- [ ] Autocomplete provides suggestions

### **✅ Should Pass:**
- [ ] All API endpoints respond correctly
- [ ] Error states display appropriately  
- [ ] Loading states show during requests
- [ ] Responsive design works on mobile
- [ ] Performance meets targets above

### **✅ Nice to Have:**
- [ ] Bulk import completes successfully
- [ ] Database stats show imported cards
- [ ] Advanced Scryfall syntax works
- [ ] Keyboard navigation in search

## 📝 **TEST RESULTS LOG**

Use this checklist to track your testing:

```
[ ] Backend startup: _______________
[ ] Frontend connection: ___________
[ ] Basic search: _________________
[ ] Autocomplete: _________________
[ ] Color filters: ________________
[ ] CMC filters: __________________
[ ] Type filters: _________________
[ ] Card detail modal: ____________
[ ] Grid view: ____________________
[ ] List view: ____________________
[ ] Image loading: ________________
[ ] Error handling: _______________
[ ] Mobile responsiveness: ________
[ ] API endpoints: ________________
```

## 🚀 **NEXT STEPS AFTER TESTING**

If all tests pass:
1. **Phase 1 Complete!** 🎉
2. Ready for Phase 2: Deck Builder
3. Consider performance optimization
4. Plan React Query integration

If issues found:
1. Document specific failures
2. Check console logs for errors
3. Verify API responses
4. Test individual components

---

**Happy Testing!** 🃏 This comprehensive search interface showcases the power of the MTG Master Suite foundation.
