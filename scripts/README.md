# AI Weekly - Scripts Directory

This directory contains standalone scripts for tool discovery and data processing.

## Twitter Scraper (Story 1.3)

### Overview
Scrapes Twitter for AI tool announcements using the Apify Twitter Scraper Actor.

### Prerequisites

1. **Install dependencies:**
   ```bash
   pip install -r scripts/requirements.txt
   ```

2. **Get Apify API token:**
   - Sign up at https://apify.com
   - Go to Account → Integrations → API tokens
   - Copy your API token
   - Subscribe to Twitter Scraper Actor: https://apify.com/apify/twitter-scraper

3. **Set environment variable:**
   ```bash
   export APIFY_TOKEN='your_token_here'
   ```
   
   Or add to `.env` file:
   ```
   APIFY_TOKEN=your_token_here
   ```

### Usage

#### Test Connection
First, verify your Apify setup is working:
```bash
python scripts/test_apify_connection.py
```

This will:
- ✅ Check if APIFY_TOKEN is set
- ✅ Test Apify API connection
- ✅ Verify Twitter Scraper Actor availability
- ✅ Perform a minimal test scrape (5 tweets)

#### Basic Usage
Scrape tweets with default settings (100 tweets from last 24 hours):
```bash
python scripts/scrape_twitter.py
```

#### Test Mode
Quick test with only 20 tweets:
```bash
python scripts/scrape_twitter.py --test
```

#### Custom Parameters
```bash
# Scrape 500 tweets from last 3 days
python scripts/scrape_twitter.py --max-tweets 500 --days 3

# Search custom hashtags
python scripts/scrape_twitter.py --hashtags "#GenerativeAI" "#LLM" "#ChatGPT"

# Save results to file
python scripts/scrape_twitter.py --output results.json
```

### Configuration

#### Default Hashtags
- `#AITools`
- `#MachineLearning`
- `#OpenAI`

#### Key Influencer Accounts
- `@sama` (Sam Altman)
- `@karpathy` (Andrej Karpathy)
- `@DrJimFan` (Jim Fan)

To customize, edit `TwitterScraperConfig` in `scripts/scrape_twitter.py`.

### Rate Limits

**Apify limits:**
- 100,000 tweets/month ($49/mo plan)
- ~3,333 tweets/day

The script tracks usage automatically in `.apify_usage.json` and warns when approaching limits.

### Output Format

Each tweet is extracted as:
```json
{
  "tweet_text": "Just launched an amazing new AI tool...",
  "author": "username",
  "author_name": "Display Name",
  "tweet_url": "https://twitter.com/username/status/123456789",
  "mentioned_urls": ["https://example.com/tool"],
  "timestamp": "2026-03-02T10:30:00Z",
  "likes": 150,
  "retweets": 45,
  "replies": 12,
  "engagement_total": 207,
  "is_retweet": false,
  "is_reply": false,
  "hashtags": ["AITools", "MachineLearning"]
}
```

### Error Handling

The scraper includes:
- ✅ **Automatic retries:** Up to 3 retries with exponential backoff (5s, 10s, 20s)
- ✅ **Rate limit tracking:** Prevents exceeding monthly quota
- ✅ **Comprehensive logging:** All operations logged to console
- ✅ **Graceful failures:** Returns empty list if all retries fail

### Troubleshooting

#### "APIFY_TOKEN not set"
```bash
export APIFY_TOKEN='your_token_here'
```

#### "Failed to connect to Apify API"
- Check your API token is valid
- Verify internet connection
- Check Apify status: https://status.apify.com

#### "Failed to access Twitter Scraper Actor"
- Make sure you're subscribed to the Actor
- Check your Apify plan includes Actor usage
- Verify Actor ID: `apify/twitter-scraper`

#### "Rate limit approaching"
- Script will continue but log warnings
- Monitor usage: check `.apify_usage.json`
- Consider reducing `--max-tweets` parameter

### Cost Tracking

**Apify subscription:** $49/month
- Includes 100K tweets/month
- Sufficient for ~10 scrapes/day @ 300 tweets each
- Resets monthly

### Integration with Tool Discovery Pipeline

This script is used by Story 1.10 (Discovery Scheduler) as part of the automated tool discovery pipeline:

1. **Scheduled runs:** Every 2 hours
2. **Extract tools:** Story 1.5 (Twitter Parser) processes tweets
3. **Deduplication:** Story 1.7 checks for duplicates
4. **Database storage:** Tools inserted into `tools` table

### Next Steps

After completing Story 1.3:
- ✅ Story 1.5: Implement Twitter parser to extract tool information from tweets
- ✅ Story 1.7: Integrate deduplication logic
- ✅ Story 1.10: Add to orchestration scheduler

---

## Future Scripts

### Reddit Scraper (Story 1.2)
*Coming soon: PRAW-based Reddit scraping*

### Manual Tool Submission (Story 1.6)
*Coming soon: Backend API endpoint*

---

**Last Updated:** 2026-02-28  
**Story:** 1.3 - Twitter Scraper - Apify Integration  
**Status:** ✅ Complete
