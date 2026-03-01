# Reddit API Setup Guide - Story 1.2

This guide walks you through obtaining Reddit API credentials for AI Weekly's tool discovery system.

## Prerequisites

- A Reddit account (free)
- 5 minutes

## Step-by-Step Instructions

### 1. Navigate to Reddit Apps Page

Go to: **https://www.reddit.com/prefs/apps**

(Make sure you're logged in to your Reddit account)

### 2. Create a New Application

1. Scroll to the bottom of the page
2. Click **"create another app..."** button
3. Fill in the form:

| Field | Value |
|-------|-------|
| **name** | `AI Weekly Tool Discovery` |
| **App type** | Select **"script"** (radio button) |
| **description** | `Automated tool discovery for AI Weekly newsletter` |
| **about url** | (leave blank) |
| **redirect uri** | `http://localhost:8000` _(required but unused)_ |

4. Click **"create app"**

### 3. Copy Your Credentials

After creating the app, you'll see a box with your app details:

```
┌─────────────────────────────────────┐
│ AI Weekly Tool Discovery            │  ← App name
│ personal use script                  │
│                                      │
│ A1b2C3d4E5f6G7h8                    │  ← This is your CLIENT_ID
│                                      │
│ secret    i9J0k1L2m3N4o5P6q7R8s9T0  │  ← This is your CLIENT_SECRET
│                                      │
│ edit   delete   revoke token         │
└─────────────────────────────────────┘
```

**CLIENT_ID**: The alphanumeric string directly under your app name (example: `A1b2C3d4E5f6G7h8`)

**CLIENT_SECRET**: The string after the word "secret" (example: `i9J0k1L2m3N4o5P6q7R8s9T0`)

### 4. Set Environment Variables

#### Option A: Local Development

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your credentials:
   ```bash
   REDDIT_CLIENT_ID=A1b2C3d4E5f6G7h8
   REDDIT_CLIENT_SECRET=i9J0k1L2m3N4o5P6q7R8s9T0
   REDDIT_USER_AGENT=AIWeekly/1.0
   ```

3. **IMPORTANT**: Never commit `.env` to Git. It's already in `.gitignore`.

#### Option B: Railway Production Deployment

1. Go to your Railway project dashboard
2. Navigate to **Variables** tab
3. Add these environment variables:
   - `REDDIT_CLIENT_ID` = `A1b2C3d4E5f6G7h8`
   - `REDDIT_CLIENT_SECRET` = `i9J0k1L2m3N4o5P6q7R8s9T0`
   - `REDDIT_USER_AGENT` = `AIWeekly/1.0`
4. Railway will automatically restart your service with the new variables

### 5. Verify Setup

Run the connection test script:

```bash
cd backend
pip install -r requirements.txt
python scripts/test_reddit_connection.py
```

**Expected output:**
```
======================================================================
Reddit Connection Test - Story 1.2
======================================================================

📋 Step 1: Loading credentials from environment...
  ✅ REDDIT_CLIENT_ID: A1b2C3...G7h8
  ✅ REDDIT_CLIENT_SECRET: i9J0k1...s9T0
  ✅ REDDIT_USER_AGENT: AIWeekly/1.0

🔌 Step 2: Connecting to Reddit API...
  ✅ Connected successfully

📥 Step 3: Fetching 10 posts from r/MachineLearning...
  📄 [D] Simple Questions Thread... (score: 42)
  📄 [R] New paper on transformer architectures... (score: 128)
  ...
  ✅ Fetched 10 posts successfully

📊 Step 4: Sample post data:
  Title: [D] Simple Questions Thread
  URL: https://reddit.com/r/MachineLearning/comments/...
  Score: 42
  Author: AutoModerator
  Created: 2026-02-28T10:30:00
  Permalink: https://reddit.com/r/MachineLearning/comments/.../simple_questions_thread

⏱️  Step 5: Testing rate limit handling...
  Current request count: 11
  Rate limit: 60 requests/minute
  ✅ Rate limiter configured correctly

======================================================================
✅ All tests passed successfully!
======================================================================

Total posts fetched: 10
PRAW is configured and ready for production use.
```

## Troubleshooting

### Error: "Invalid credentials" or "403 Forbidden"

**Cause**: Incorrect CLIENT_ID or CLIENT_SECRET

**Solution**:
1. Double-check you copied the credentials correctly (no extra spaces)
2. Make sure you selected "script" app type (not "web app")
3. Verify the credentials in `.env` match exactly what's shown on Reddit
4. Try regenerating the secret (click "edit" → "revoke token" → "create new secret")

### Error: "PRAW not installed"

**Cause**: Python dependencies not installed

**Solution**:
```bash
pip install -r requirements.txt
```

### Error: "Rate limit exceeded" or "429 Too Many Requests"

**Cause**: Exceeded Reddit API rate limit (60 requests/minute)

**Solution**:
- The script has built-in rate limiting with exponential backoff
- Wait 60 seconds and try again
- For development, reduce the number of posts fetched (change `limit=10` to `limit=5`)

### Error: "Subreddit not found" or "403"

**Cause**: Private or banned subreddit

**Solution**:
- Test with public subreddits: r/MachineLearning, r/artificial, r/LocalLLaMA
- Make sure subreddit name is spelled correctly (case-insensitive)

## Reddit API Rate Limits

**Free Tier Limits** (as of 2024):
- **60 requests per minute** (per OAuth client)
- **100 requests per minute** (per IP address)

**How we handle it**:
- Built-in rate limiter tracks request count
- Automatic waiting when approaching limit
- Exponential backoff on rate limit errors (1s → 2s → 4s → 8s)
- Logged warnings when rate limit is hit

**Production recommendations**:
- Schedule scraping every 6 hours (plenty of time between runs)
- Fetch 100-200 posts per run (well under limit)
- Monitor logs for rate limit warnings

## Security Best Practices

1. **Never hardcode credentials** in Python files
2. **Never commit `.env`** to Git (already in `.gitignore`)
3. **Use environment variables** for all credentials
4. **Rotate secrets** if exposed (click "revoke token" in Reddit apps page)
5. **Railway secrets** are encrypted at rest and in transit

## API Documentation

**PRAW Documentation**: https://praw.readthedocs.io/en/stable/

**Reddit API Rules**: https://www.redditinc.com/policies/data-api-terms

**Key points**:
- User agent must be descriptive and unique
- Rate limits are per-client, not per-user
- Read-only access doesn't require user authentication (OAuth2)
- Commercial use is allowed with proper attribution

## Next Steps

Once the test script passes:

1. ✅ Add credentials to Railway environment variables
2. ✅ Proceed to **Story 1.4** - Reddit Parser (extract tools from posts)
3. Monitor Reddit API usage in first 24 hours of production

## Support

If you encounter issues:

1. Check Reddit API status: https://www.redditstatus.com/
2. Review PRAW docs: https://praw.readthedocs.io/
3. Check Railway logs for error messages
4. Verify environment variables are set correctly

---

**Story 1.2 Status**: ✅ Setup complete  
**Next Story**: 1.4 - Reddit Parser (Tool Extraction Logic)
