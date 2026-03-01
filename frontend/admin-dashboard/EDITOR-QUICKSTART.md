# Review Editor - Quick Start Guide

## Story 2.9: Editorial Workflow (Rich Text Editor)

This guide shows you how to use the AI Weekly review editor to edit deep review content.

---

## Setup (First Time)

### 1. Create Mock Reviews for Testing

```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend
python scripts/create_mock_reviews.py
```

This creates 3 mock reviews with all 13 sections populated:
- **CodeWhisperer AI** (code-generation) - 🟢 Green
- **ImageGen Pro** (text-to-image) - 🟢 Green  
- **DataWiz** (data-analysis) - 🟡 Yellow

### 2. Start Backend API

```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend
python -m api.main
```

API runs at: http://localhost:8000

### 3. Start Frontend

```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/frontend/admin-dashboard
npm run dev
```

Frontend runs at: http://localhost:3001

### 4. Open Admin Dashboard

Visit: http://localhost:3001/admin/review

---

## Using the Editor

### Opening a Review for Editing

1. Go to **Reviews** tab in admin dashboard
2. Find an unpublished review (should see 3 mock reviews)
3. Click **Edit** button

### Editor Interface

#### Header
- **Tool Name** and **Category** displayed at top
- **Word Count** shows total words across all 13 sections
- **Last Saved** timestamp appears after auto-save
- **Action Buttons:**
  - **Preview** - Toggle between edit and preview modes
  - **Save Draft** - Manually save without publishing
  - **Publish** - Save and publish (makes review public)
  - **X** - Close editor (prompts to discard changes)

#### 13 Sections

Each section has:
- **Label** (e.g., "Quick Take", "What It Does")
- **Character Count** with color coding:
  - Green: Normal (<80% of limit)
  - Orange: Warning (80-100% of limit)
  - Red: Over limit (100%+)
- **Word Count** for that section
- **Textarea** with placeholder text
- **Soft Limit Warning** (appears at 80%)
- **Hard Limit** (maxLength prevents typing beyond limit)

---

## Workflows

### Edit and Save Draft

1. Open editor
2. Edit any section (e.g., add to "Quick Take")
3. Click **Save Draft**
4. See "Draft saved successfully!" alert
5. Review stays unpublished (is_published=false)

### Edit and Publish

1. Open editor
2. Make your edits
3. Click **Publish**
4. Confirm: "Publish this review? It will be visible to users."
5. See "Review published successfully!" alert
6. Redirected to admin dashboard

### Preview Mode

1. Click **Preview** button
2. See how review will look to end users
3. All 13 sections rendered with markdown formatting
4. Click **Edit** to return to editing mode

### Auto-Save

- Editor auto-saves every **30 seconds**
- Silent save (no alert popup)
- Status shows: "Saved 10:23:45 AM"
- Prevents data loss if browser crashes

### Cancel Changes

1. Click **X** button in top-right
2. Confirm: "Discard unsaved changes?"
3. Returns to admin dashboard
4. Changes not saved (unless auto-saved)

---

## Character Limits per Section

| Section | Soft Limit (80%) | Hard Limit (100%) |
|---------|------------------|-------------------|
| Quick Take | 240 chars | 300 chars |
| What It Does | 1,200 chars | 1,500 chars |
| Installation Timeline | 1,600 chars | 2,000 chars |
| Use Cases | 1,600 chars | 2,000 chars |
| Benchmarks | 1,200 chars | 1,500 chars |
| Strengths | 640 chars | 800 chars |
| Weaknesses | 640 chars | 800 chars |
| Gotchas | 800 chars | 1,000 chars |
| Competitor Comparison | 1,600 chars | 2,000 chars |
| Pricing Analysis | 1,200 chars | 1,500 chars |
| Who Should Use | 640 chars | 800 chars |
| Who Should Skip | 640 chars | 800 chars |
| Verdict | 320 chars | 400 chars |

**Total Target:** 1,200-1,800 words across all sections

---

## Keyboard Shortcuts

- **Ctrl+S** (Windows) / **Cmd+S** (Mac) - Save draft (⚠️ not implemented yet)
- **Esc** - Close editor (⚠️ not implemented yet)

---

## Troubleshooting

### Editor Won't Load
**Problem:** Spinner shows "Loading review..." forever  
**Solution:** Check backend API is running at http://localhost:8000  
**Test:** Visit http://localhost:8000/health (should return `{"status":"healthy"}`)

### Save Draft Fails
**Problem:** "Failed to save draft" alert  
**Solution:** Check browser console for errors  
**Common Cause:** Backend not connected to Supabase

### Auto-Save Not Working
**Problem:** No "Saved" timestamp appears after 30 seconds  
**Solution:** Toggle preview mode or click Save Draft manually  
**Note:** Auto-save is silent (no popup)

### Character Count Stuck
**Problem:** Character count doesn't update while typing  
**Solution:** Refresh page (browser issue)

---

## API Endpoints Used

### Get Review Detail
```
GET /api/admin/reviews/{review_id}
```
Returns full review with 13 sections as JSONB.

### Save Draft
```
POST /api/admin/reviews/{review_id}/draft
Body: { id, content: { quick_take, what_it_does, ... } }
```
Saves changes without publishing.

### Publish Review
```
POST /api/admin/reviews/{review_id}/publish
Body: { id, content: { ... } }
```
Saves and sets is_published=true.

---

## Testing Checklist

Before publishing a review, verify:

- [ ] All 13 sections have content
- [ ] Word count is 1,200-1,800 words
- [ ] No sections exceed hard character limits
- [ ] Preview mode renders correctly
- [ ] Tool name and category are correct
- [ ] Verdict includes rating (🟢🟡🔴)

---

## Future Enhancements (Not Yet Implemented)

- **Version History** - Revert to previous versions
- **Rich Text Editor** - WYSIWYG instead of textareas
- **Image Upload** - Embed screenshots
- **AI Suggestions** - GPT-4 improvements
- **Collaborative Editing** - Real-time multi-user

---

## Need Help?

See: `/implementation-artifacts/STORY-2.9-COMPLETION.md` for full technical details.
