# AI Weekly - Backend API

FastAPI-based backend service for AI Weekly tool discovery and submission.

## Story 1.6: Manual Submission Form - Backend API ✅

This implementation provides a REST API endpoint for public tool submissions with validation, deduplication, and rate limiting.

## Features

- ✅ **REST API Endpoint**: `POST /api/tools/discover`
- ✅ **Input Validation**: Pydantic models with field-level validation
- ✅ **URL Validation**: HTTP accessibility check and social media URL rejection
- ✅ **Duplicate Detection**: Normalized URL matching against database
- ✅ **Rate Limiting**: 5 submissions/hour per IP (slowapi + Redis)
- ✅ **Error Handling**: Detailed error responses (400, 409, 429, 500)
- ✅ **OpenAPI Documentation**: Auto-generated docs at `/docs`
- ✅ **Database Integration**: Supabase PostgreSQL with Row Level Security
- ✅ **Slug Generation**: URL-friendly slugs with collision handling

## Quick Start

### Prerequisites

- Python 3.11+
- Supabase account with database configured (Story 1.1 complete)
- Redis instance (Upstash recommended)

### Installation

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Supabase and Redis credentials
```

### Configuration

Required environment variables in `.env`:

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key-here
REDIS_URL=redis://default:password@your-upstash-url:6379
```

### Running Locally

```bash
# Start the API server
python -m api.main

# Server will start at http://localhost:8000
# API docs available at http://localhost:8000/docs
```

### Testing

```bash
# Run unit tests
pytest tests/test_tool_submission.py -v

# Run integration test script
python scripts/test_submission.py
```

## API Endpoints

### POST /api/tools/discover

Submit a new AI tool for review.

**Request Body:**

```json
{
  "name": "AwesomeAI",
  "url": "https://awesomeai.com",
  "category": "code_generation",
  "description": "AI pair programming tool (optional)",
  "submitted_by_email": "user@example.com"
}
```

**Valid Categories:**
- `code_generation`
- `image_video`
- `data_analysis`
- `research`
- `productivity`
- `chatbots`
- `other`

**Success Response (201 Created):**

```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "slug": "awesomeai",
  "status": "pending",
  "message": "Tool submitted successfully. We'll test it within 2-3 days."
}
```

**Error Responses:**

- **400 Bad Request**: Invalid input (validation error, inaccessible URL)
- **409 Conflict**: Duplicate tool (URL already exists)
- **429 Too Many Requests**: Rate limit exceeded (max 5/hour)
- **500 Internal Server Error**: Database error

**Rate Limit:**
- 5 submissions per hour per IP address
- Rate limit info in response headers: `X-RateLimit-*`

### GET /health

Health check endpoint for monitoring.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "environment": "development"
}
```

## Architecture

```
backend/
├── api/
│   ├── main.py              # FastAPI app initialization
│   └── routes/
│       └── tools.py         # Tool submission endpoints
├── models/
│   └── tool.py              # Pydantic data models
├── utils/
│   ├── database.py          # Supabase client & queries
│   └── url_validator.py    # URL validation utilities
├── scripts/
│   └── test_submission.py  # Integration test script
├── tests/
│   └── test_tool_submission.py  # Unit tests
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Validation Rules

### Name
- Required
- 3-100 characters
- Must contain at least one alphanumeric character

### URL
- Required
- Valid HTTP/HTTPS format
- Must be accessible (HTTP 200-399 status)
- Cannot be:
  - Social media post URLs (Reddit, Twitter, Facebook)
  - Search engine result URLs
  - Localhost or example.com URLs

### Category
- Required
- Must be one of 7 predefined categories

### Description
- Optional
- Max 500 characters

### Email
- Required
- Valid email format

## Deduplication

URLs are normalized before duplicate checking:
- Converted to lowercase
- `www.` prefix removed
- Trailing slashes removed
- Fragment identifiers removed

Example:
- `HTTPS://WWW.Example.COM/Tool/` → `https://example.com/tool`

## Rate Limiting

Powered by `slowapi` with Redis backend (Upstash).

**Limits:**
- 5 submissions per hour per IP address

**Headers:**
```
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
X-RateLimit-Reset: 1709251200
```

## Database Schema

Tools are inserted with the following fields:

```python
{
  "slug": "tool-name",           # Auto-generated from name
  "name": "Tool Name",           # User input
  "url": "https://...",          # Normalized URL
  "description": "...",          # User input (optional)
  "category": "code_generation", # User input
  "source": "manual_submission", # Always this value
  "source_url": null,            # Not applicable for manual
  "status": "pending",           # Default status
  "priority": 3,                 # Lower than social discoveries
  "metadata": {
    "submitted_by": "user@example.com",
    "original_url": "https://...",  # Before normalization
    "submission_ip": "123.45.67.89"
  }
}
```

## OpenAPI Documentation

Interactive API documentation is auto-generated and available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Testing

### Unit Tests

```bash
# Run all tests with verbose output
pytest tests/test_tool_submission.py -v

# Run specific test
pytest tests/test_tool_submission.py::TestToolSubmissionAPI::test_successful_submission -v

# Run with coverage report
pytest tests/test_tool_submission.py --cov=api --cov=models --cov=utils
```

### Integration Test Script

```bash
# Run comprehensive integration tests
python scripts/test_submission.py
```

Tests covered:
1. ✅ Successful submission
2. ✅ Duplicate detection (409 Conflict)
3. ✅ Invalid category (422 Validation Error)
4. ✅ Invalid email (422 Validation Error)
5. ✅ Social media URL rejection (400 Bad Request)
6. ✅ Rate limiting (429 Too Many Requests)
7. ✅ API health check

## Deployment

### Railway (Recommended)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and link project
railway login
railway link

# Set environment variables
railway variables set SUPABASE_URL=https://...
railway variables set SUPABASE_SERVICE_KEY=...
railway variables set REDIS_URL=redis://...

# Deploy
railway up
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Monitoring

Recommended monitoring with Maxim AI or similar:

- API response times
- Error rates (4xx, 5xx)
- Rate limit hit rate
- Submissions per day
- Duplicate detection rate

## Story 1.6 Acceptance Criteria ✅

- [x] API endpoint created: `POST /api/tools/discover`
- [x] Request body schema with validation
- [x] Input validation (name, URL, category, email)
- [x] Duplicate check with 409 Conflict response
- [x] Insert tool with correct fields
- [x] Response (201 Created) with tool ID and slug
- [x] Error handling (400, 409, 500)
- [x] Rate limiting: 5 submissions/hour per IP
- [x] API documented in OpenAPI spec

## Time Spent

- API implementation: 2 hours
- Validation & deduplication: 1 hour
- Error handling & rate limiting: 1 hour
- **Total: 4 hours** (on target ✅)

## Next Steps

Story 1.6 is now complete. Ready for:
- Integration with frontend submission form
- Testing in production environment
- Sprint 1 demo (Story 1.11)

---

**Story 1.6 Status:** ✅ **COMPLETE**  
**Implemented by:** Amelia, BMAD Developer  
**Date:** 2026-02-28
