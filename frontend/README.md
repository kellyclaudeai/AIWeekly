# AI Weekly - Frontend

## Test Log Viewer

The test log viewer is a standalone HTML page that displays detailed test execution logs for rated AI tools.

### Files

- `public/test-log.html` - Test log viewer page

### Usage

#### Option 1: Serve with Python (Development)

```bash
cd frontend/public
python3 -m http.server 8080
```

Then open: `http://localhost:8080/test-log.html?rating_id=YOUR_RATING_ID`

#### Option 2: Serve with FastAPI (Production)

Add a static files mount to the FastAPI application:

```python
from fastapi.staticfiles import StaticFiles

app.mount("/tools", StaticFiles(directory="frontend/public", html=True), name="tools")
```

Then access: `http://localhost:8000/tools/test-log.html?rating_id=YOUR_RATING_ID`

#### Option 3: Direct File Access (Testing Only)

Open `test-log.html` directly in a browser. Update the `API_BASE_URL` in the script section to point to your backend:

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

### Features

- **Mobile-responsive design** - Works on all screen sizes
- **Clean, modern UI** - Easy to read test logs
- **Step-by-step execution** - Shows each test action with timestamps
- **Observations & errors** - Clearly separated success/failure information
- **Screenshot gallery** - Clickable screenshots with lightbox view
- **Debug information** - Container ID, exit code, execution time
- **Public access** - No authentication required for published ratings

### API Integration

The page fetches test log data from:
```
GET /api/test-logs/{rating_id}
```

Expected response format matches the `TestLogResponse` model from the backend API.

### Customization

To customize styling, edit the CSS in the `<style>` section of `test-log.html`.

Color scheme uses CSS variables:
- `--green`: Success/positive indicators
- `--yellow`: Warning indicators  
- `--red`: Error/failure indicators
- `--gray-*`: Neutral UI elements
