# AI Weekly Admin Dashboard

Admin dashboard for reviewing AI-generated ratings and deep reviews before publication.

## Features

### Ratings Tab
- View all pending ratings (unpublished)
- Filter by rating (🟢 Green / 🟡 Yellow / 🔴 Red)
- Filter by category
- Filter by minimum confidence score
- Approve individual ratings
- Bulk approve multiple ratings
- Edit rating content inline
- Reject ratings with reason
- View test logs
- Pagination (25 items per page)

### Reviews Tab
- View all pending reviews (unpublished)
- Filter by category
- Filter by minimum word count
- Approve individual reviews
- Bulk approve multiple reviews
- Edit review content (markdown)
- Reject reviews with reason
- Display word count and reading time
- Pagination (25 items per page)

## Tech Stack

- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Icons:** Lucide React
- **Backend API:** FastAPI (Python)
- **Database:** Supabase (PostgreSQL)

## Setup

### Prerequisites

- Node.js 18+ 
- Backend API running at `http://localhost:8000`
- Database with sample data

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
cp .env.example .env.local
```

Edit `.env.local` and set:
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

3. Run development server:
```bash
npm run dev
```

The dashboard will be available at `http://localhost:3001`

## Testing with Mock Data

### 1. Start Backend API

```bash
cd ../../backend
source venv/bin/activate  # or: . venv/bin/activate
uvicorn api.main:app --reload
```

### 2. Create Mock Data

```bash
cd backend
python scripts/create_mock_data.py
```

This creates:
- 10 mock ratings (mix of green/yellow/red)
- 5 mock reviews (1,000+ words each)

### 3. Access Dashboard

Open `http://localhost:3001/admin/review` in your browser.

## Usage Guide

### Approving Ratings

1. Navigate to **Ratings** tab
2. Review the rating, one-sentence take, and confidence score
3. Click **View Test Log** to see detailed test execution
4. Click **Approve** to publish (sets `is_published=true`, `published_at=NOW()`)
5. Or use checkboxes + **Approve All Selected** for bulk approval

### Editing Ratings

1. Click **Edit** on a rating
2. Modify the rating (green/yellow/red) or one-sentence take
3. Click **Save** to update
4. Click **Cancel** to discard changes

### Rejecting Ratings

1. Click **Reject** on a rating
2. Enter rejection reason (minimum 10 characters)
3. Select tool status: "Needs Retest" or "Rejected"
4. Click **Reject** to confirm

### Approving Reviews

1. Navigate to **Reviews** tab
2. Review the title, preview, word count, and reading time
3. Click **Approve** to publish
4. Or use checkboxes + **Approve All Selected** for bulk approval

### Editing Reviews

1. Click **Edit** on a review
2. Modify the markdown content in the textarea
3. Click **Save** to update
4. Click **Cancel** to discard changes

### Rejecting Reviews

1. Click **Reject** on a review
2. Enter rejection reason
3. Click **Reject** to confirm

## API Endpoints

The dashboard consumes these backend API endpoints:

### Ratings
- `GET /api/admin/ratings` - Get paginated ratings
- `POST /api/admin/ratings/approve` - Approve rating
- `POST /api/admin/ratings/approve-bulk` - Bulk approve
- `POST /api/admin/ratings/reject` - Reject rating
- `PUT /api/admin/ratings/edit` - Edit rating

### Reviews
- `GET /api/admin/reviews` - Get paginated reviews
- `POST /api/admin/reviews/approve` - Approve review
- `POST /api/admin/reviews/approve-bulk` - Bulk approve
- `POST /api/admin/reviews/reject` - Reject review
- `PUT /api/admin/reviews/edit` - Edit review

## Authentication (Future)

Currently, the dashboard has no authentication (development only). In production:

1. Add Supabase Auth integration
2. Check for admin role in middleware
3. Protect all `/admin/*` routes
4. Add API key validation for backend requests

See Story 2.10 for authentication implementation.

## Mobile Responsive

The dashboard is fully responsive:
- Desktop: Full layout with all features
- Tablet: Adjusted grid layouts
- Mobile: Stacked layouts, collapsible filters

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development

### Project Structure

```
admin-dashboard/
├── app/
│   ├── admin/
│   │   └── review/
│   │       └── page.tsx      # Main dashboard page
│   ├── layout.tsx            # Root layout
│   ├── page.tsx              # Redirect to /admin/review
│   └── globals.css           # Global styles
├── components/
│   ├── RatingsTab.tsx        # Ratings tab component
│   └── ReviewsTab.tsx        # Reviews tab component
├── lib/
│   └── api.ts                # API client functions
├── public/                   # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.js
```

### Code Style

- TypeScript strict mode enabled
- Functional components with hooks
- Client components use `'use client'` directive
- API calls in separate `lib/api.ts` module
- Tailwind for all styling (no CSS modules)

## Troubleshooting

### Backend Connection Error

**Problem:** "Failed to fetch ratings"

**Solution:** 
1. Ensure backend is running at `http://localhost:8000`
2. Check `.env.local` has correct `NEXT_PUBLIC_API_URL`
3. Check browser console for CORS errors

### No Mock Data

**Problem:** "No pending ratings found"

**Solution:**
1. Run `python backend/scripts/create_mock_data.py`
2. Check database has tools (ratings need tool_id foreign key)
3. Verify `is_published=false` in database

### Edit Not Saving

**Problem:** Edit button doesn't save changes

**Solution:**
1. Check browser console for API errors
2. Ensure backend API routes are registered in `main.py`
3. Verify database permissions (RLS policies)

## License

Internal tool for AI Weekly project.

## Story

**Story 2.8:** Admin Review Dashboard  
**Sprint:** Sprint 2 (Epic 2 - Automated Testing)  
**Completion Date:** 2026-02-28
