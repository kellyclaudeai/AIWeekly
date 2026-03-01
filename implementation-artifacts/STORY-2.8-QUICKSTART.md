# Story 2.8 Quick Start Guide

## 🚀 Get the Admin Dashboard Running (5 Minutes)

### Step 1: Set Up Environment Variables

**Backend:** Create `backend/.env`
```bash
cd backend
cat > .env << 'EOF'
SUPABASE_URL=your_supabase_url_here
SUPABASE_SERVICE_KEY=your_service_key_here
SUPABASE_ANON_KEY=your_anon_key_here
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
ENVIRONMENT=development
EOF
```

**Frontend:** Already created at `frontend/admin-dashboard/.env.local`
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

---

### Step 2: Start Backend API

```bash
cd backend
source venv/bin/activate
uvicorn api.main:app --reload
```

✅ API should be running at: `http://localhost:8000`  
✅ API docs available at: `http://localhost:8000/docs`

---

### Step 3: Install Frontend Dependencies (if not done)

```bash
cd frontend/admin-dashboard
npm install
```

---

### Step 4: Start Frontend Dashboard

```bash
cd frontend/admin-dashboard
npm run dev
```

✅ Dashboard should be running at: `http://localhost:3001`

---

### Step 5: Create Mock Data

```bash
cd backend
source venv/bin/activate
python scripts/create_mock_data.py
```

This creates:
- 10 mock ratings (4 green, 4 yellow, 2 red)
- 5 mock reviews (1,000+ words each)

---

### Step 6: Access Dashboard

Open in browser: **http://localhost:3001/admin/review**

You should see:
- **Ratings tab** with 10 pending ratings
- **Reviews tab** with 5 pending reviews

---

## ✅ Verify It Works

### Test Ratings Tab

1. Click **Ratings** tab
2. You should see 10 ratings with visual badges
3. Try filtering by rating (green/yellow/red)
4. Select a rating and click **Approve**
5. Try **Edit** to modify one-sentence take
6. Try **Reject** to reject a rating

### Test Reviews Tab

1. Click **Reviews** tab
2. You should see 5 reviews with word counts
3. Try filtering by category
4. Select a review and click **Approve**
5. Try **Edit** to modify content
6. Try **Reject** to reject a review

### Test Bulk Actions

1. Check 2-3 ratings/reviews
2. Click **Approve All Selected**
3. Confirm in dialog
4. Selected items should be approved

---

## 🐛 Troubleshooting

### "Failed to fetch ratings"

**Cause:** Backend not running or wrong API URL

**Fix:**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check .env.local has correct API URL
cat frontend/admin-dashboard/.env.local
```

---

### "No pending ratings found"

**Cause:** Mock data not created or all ratings already published

**Fix:**
```bash
# Re-run mock data script
cd backend
source venv/bin/activate
python scripts/create_mock_data.py
```

---

### "ModuleNotFoundError: No module named 'supabase'"

**Cause:** Virtual environment not activated or dependencies not installed

**Fix:**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

---

### Backend API returns 500 error

**Cause:** Supabase credentials not set or invalid

**Fix:**
1. Check `backend/.env` has all required variables
2. Verify Supabase URL and keys are correct
3. Check backend logs for specific error

---

## 📝 Next Steps

After verifying the dashboard works:

1. **Story 2.9:** Implement rich text editor (TipTap)
2. **Story 2.10:** Add authentication (Supabase Auth)
3. **Deploy:** Follow deployment checklist in completion report

---

## 📚 Documentation

- **Full Completion Report:** `STORY-2.8-COMPLETION.md`
- **Summary:** `STORY-2.8-SUMMARY.md`
- **Dashboard README:** `frontend/admin-dashboard/README.md`

---

**Have questions?** See the full completion report for detailed troubleshooting and API documentation.
