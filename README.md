# AI News Summarizer

## Overview

- This is an AI-powered news aggregation and summarization application built with Django and Django REST Framework.

- It fetches news articles from NewsAPI.org and displays them in a modern, responsive web interface.

- It allows users to request AI-powered summaries of news articles using OpenRouter API.

- Frontend is built using vanilla JavaScript with a clean, modern UI design.

- Real-time summarization results are delivered via WebSockets using Django Channels.

- Background tasks are handled asynchronously using Celery with Redis as the message broker.

- Periodic tasks are scheduled using Celery Beat to fetch news daily at 8:00 AM IST.

- Redis is used for both Celery message broker and Django Channels backing store.

- Custom news summarization prompts are used to generate concise, informative summaries.

## Project Structure

- `news/ai_news/` - root directory
- `news/ai_news/ai_news/` - Django project configuration
- `news/ai_news/core/` - main application
  - `core/services/` - business logic services
    - `live_news.py` - news fetching service
    - `summarizer.py` - AI summarization service
  - `core/tasks/` - Celery background tasks
    - `summarize_news.py` - summarization task
    - `periodic_tasks.py` - scheduled daily news fetch task
  - `core/consumers/` - WebSocket consumers
    - `news_consumer.py` - real-time news updates consumer
  - `core/prompts/` - AI prompt templates
    - `news_summary_gen.py` - summarization prompt
  - `core/views/` - API views
    - `live_news.py` - news and summarization endpoints
  - `core/urls/` - URL routing
  - `core/management/commands/` - custom management commands
    - `setup_periodic_tasks.py` - setup Celery Beat schedules
- `news/ai_news/templates/` - HTML templates
  - `home.html` - main frontend interface

## Environment Variables

Create a `.env` file in the project root with the following variables:

- `ENVIRONMENT` - environment variable to set the environment (DEV for development)
- `SECRET_KEY` - Django secret key for the project
- `ALLOWED_HOSTS` - comma-separated list of allowed hosts (e.g., `localhost,127.0.0.1`)
- `OPENROUTER_API_KEY` - API key for OpenRouter (used for AI summarization)
- `NEWS_ORG_API_KEY` - API key for NewsAPI.org (used for fetching news)
- `REDIS_HOST` - Redis host (optional, default: `localhost`)
- `REDIS_PORT` - Redis port (optional, default: `6379`)
- `CELERY_BROKER_URL` - Celery broker URL (optional, default: `redis://localhost:6379/0`)
- `CELERY_RESULT_BACKEND` - Celery result backend (optional, default: `redis://localhost:6379/0`)

## Features

### News Aggregation
- Fetches latest news articles from NewsAPI.org
- Displays news with title, author, description, and published date
- Shows first 100 characters of description with "..." truncation
- Responsive grid layout for news cards

### AI Summarization
- On-demand article summarization using OpenRouter API
- Asynchronous processing with Celery background tasks
- Real-time results delivered via WebSocket
- Professional, concise summaries (150-250 words)

### Real-time Updates
- WebSocket connection for live summarization results
- Toast notifications for task status
- Modal popup to display completed summaries
- Automatic reconnection on connection loss

### Scheduled Tasks
- Daily news fetch at 8:00 AM IST using Celery Beat
- Configurable schedule via Django admin or management command
- Automatic task execution in background

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Redis

**Using Docker (Recommended):**
```bash
docker run -d -p 6379:6379 redis
```

**Or install locally:**
- Windows: Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)
- Linux/Mac: `sudo apt-get install redis-server` or `brew install redis`

**Verify Redis is running:**
```bash
redis-cli ping
# Should return: PONG
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
ENVIRONMENT=DEV
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
OPENROUTER_API_KEY=your-openrouter-api-key
NEWS_ORG_API_KEY=your-newsapi-key
REDIS_HOST=localhost
REDIS_PORT=6379
```

### 4. Run Migrations

```bash
python manage.py migrate
```

### 5. Setup Periodic Tasks

```bash
python manage.py setup_periodic_tasks
```

This creates the daily news fetch schedule (currently set to every minute for testing).

### 6. Start Services

You need to run 4 services concurrently:

**Terminal 1 - Redis (if not using Docker):**
```bash
redis-server
```

**Terminal 2 - Django Application:**
```bash
# Using daphne (recommended for Channels)
daphne -b 0.0.0.0 -p 8000 ai_news.asgi:application

# OR using runserver (development only)
python manage.py runserver
```

**Terminal 3 - Celery Worker:**
```bash
celery -A ai_news worker --loglevel=info
```

**Terminal 4 - Celery Beat Scheduler:**
```bash
celery -A ai_news beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

### 7. Access the Application

Open your browser and navigate to:
```
http://localhost:8000
```

## API Documentation

### 1. Get Live News

Fetches the latest news articles from NewsAPI.org.

**Endpoint:** `GET /api/v1/core/live-news/`

**Request:**
```bash
curl --location 'http://127.0.0.1:8000/api/v1/core/live-news/'
```

**Response:**
```json
{
    "success": true,
    "data": {
        "news": [
            {
                "title": "Kerala Government Announces New Healthcare Initiative",
                "description": "The Kerala state government has launched a comprehensive healthcare program aimed at improving rural medical services. Thiruvananthapuram: In a significant move to enhance healthcare accessibility...",
                "content": "Thiruvananthapuram: In a significant move to enhance healthcare accessibility, the Kerala government today announced a new initiative that will bring advanced medical facilities to rural areas...",
                "author": "John Doe",
                "published_at": "2025-11-29T08:00:00Z"
            },
            {
                "title": "Tech Startup Raises $10M in Series A Funding",
                "description": "A local technology startup has successfully raised $10 million in Series A funding to expand its operations...",
                "content": "A local technology startup has successfully raised $10 million in Series A funding...",
                "author": "Jane Smith",
                "published_at": "2025-11-29T07:30:00Z"
            }
        ]
    }
}
```

**Notes:**
- Returns up to 50 news articles
- Articles are sorted by popularity
- Fetches news from the last 30 days
- Currently configured to fetch news related to "Kerala" (can be modified in `core/services/live_news.py`)

### 2. Summarize News Article

Requests AI-powered summarization of a news article. The task runs asynchronously and results are delivered via WebSocket.

**Endpoint:** `POST /api/v1/core/summarize/`

**Request:**
```bash
curl --location 'http://127.0.0.1:8000/api/v1/core/summarize/' \
--header 'Content-Type: application/json' \
--data-raw '{
    "title": "Kerala Government Announces New Healthcare Initiative",
    "description": "The Kerala state government has launched a comprehensive healthcare program aimed at improving rural medical services.",
    "content": "Thiruvananthapuram: In a significant move to enhance healthcare accessibility, the Kerala government today announced a new initiative that will bring advanced medical facilities to rural areas. Chief Minister Pinarayi Vijayan unveiled the program during a press conference at the state secretariat. The initiative, which will cost approximately ₹500 crores, includes setting up 50 new primary health centers and upgrading existing facilities with modern equipment."
}'
```

**Response:**
```json
{
    "success": true,
    "message": "Summarization request received. Processing...",
    "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

**WebSocket Response (via `/ws/news/`):**
```json
{
    "type": "news_summary",
    "title": "Kerala Government Announces New Healthcare Initiative",
    "summary": "The Kerala state government has announced a comprehensive healthcare initiative to improve medical services in rural areas. Chief Minister Pinarayi Vijayan unveiled the program in Thiruvananthapuram, which involves an investment of approximately ₹500 crores. The initiative includes establishing 50 new primary health centers and upgrading existing facilities with modern equipment. Health Minister Veena George stated that the program will be implemented over two years and is expected to benefit over 2 million people in remote regions. The government has partnered with private healthcare providers to ensure quality services, as part of the state's goal to achieve universal healthcare coverage by 2025.",
    "status": "success"
}
```

**Error Response:**
```json
{
    "type": "news_summary",
    "title": "Kerala Government Announces New Healthcare Initiative",
    "summary": "",
    "status": "error",
    "error": "We are facing some issues while summarizing the article. Please try again later."
}
```

**Notes:**
- `title` and `description` are required fields
- `content` is optional but recommended for better summaries
- The API returns immediately with a `task_id`
- Actual summary is delivered via WebSocket connection
- Frontend should connect to `ws://localhost:8000/ws/news/` to receive results
- Summary length is typically 150-250 words

## WebSocket Connection

### Connection URL
```
ws://localhost:8000/ws/news/
```
For HTTPS:
```
wss://your-domain.com/ws/news/
```

### Message Format

**Client → Server:**
- No messages required. Client just needs to connect.

**Server → Client:**
```json
{
    "type": "news_summary",
    "title": "Article Title",
    "summary": "Generated summary text...",
    "status": "success" | "error",
    "error": "Error message (if status is error)"
}
```

### Connection Flow

1. Frontend establishes WebSocket connection on page load
2. User clicks "Summarize" button on a news article
3. Frontend sends POST request to `/api/v1/core/summarize/`
4. API returns 200 OK immediately with task_id
5. Celery task processes summarization in background
6. Task broadcasts result to `news_broadcast` WebSocket group
7. All connected clients receive the summary via WebSocket
8. Frontend displays summary in a modal popup

## Background Tasks

### Summarization Task
- **Task Name:** `core.tasks.summarize_news.summarize_news_task`
- **Trigger:** Manual via API endpoint
- **Function:** Summarizes individual news articles using OpenRouter API
- **Output:** Broadcasts result via WebSocket

### Daily News Fetch Task
- **Task Name:** `core.tasks.periodic_tasks.fetch_daily_news_task`
- **Trigger:** Scheduled daily at 8:00 AM IST (configurable)
- **Function:** Fetches latest news from NewsAPI.org
- **Output:** Logs results, can be extended to store/cache data

## Customization

### Change News Query
Edit `core/services/live_news.py`:
```python
response = news_client.get_everything(
    q='your-query-here',  # Change this
    from_param=one_month_before,
    to=today,
    language='en',
    sort_by='popularity',
    page=1,
    page_size=50
)
```

### Change Summarization Schedule
Edit `core/management/commands/setup_periodic_tasks.py`:
```python
schedule, created = CrontabSchedule.objects.get_or_create(
    minute='0',      # Change minute
    hour='8',        # Change hour (24-hour format)
    day_of_week='*',
    day_of_month='*',
    month_of_year='*',
    timezone='Asia/Kolkata'
)
```

### Change Summary Prompt
Edit `core/prompts/news_summary_gen.py` to modify the AI prompt template.

## Technology Stack

- **Backend Framework:** Django 5.2.8
- **API Framework:** Django REST Framework 3.16.1
- **Task Queue:** Celery 5.5.3
- **Task Scheduler:** django-celery-beat 2.8.1
- **WebSockets:** Django Channels 4.3.2
- **Message Broker:** Redis 7.1.0
- **AI Integration:** OpenRouter API
- **News Source:** NewsAPI.org
- **ASGI Server:** Daphne 4.2.1

## Development Notes

### Windows Compatibility
- Celery worker automatically uses `solo` pool on Windows (configured in `celery.py`)
- On Linux/Unix, uses `prefork` pool for better performance

### Testing Periodic Tasks
- Current setup runs every minute for testing
- Change schedule in `setup_periodic_tasks.py` for production (8:00 AM daily)
- Run `python manage.py setup_periodic_tasks` after changing schedule

### Timezone
- Application timezone: `Asia/Kolkata` (IST)
- All scheduled tasks use IST timezone
- Timestamps in API responses are in UTC (Django default)

## Troubleshooting

### Celery Worker Not Starting
- Ensure Redis is running: `redis-cli ping`
- Check `CELERY_BROKER_URL` in settings
- On Windows, ensure using `solo` pool (auto-configured)

### WebSocket Connection Failing
- Ensure Django is running via ASGI (daphne), not WSGI
- Check `CHANNEL_LAYERS` configuration in settings
- Verify Redis is accessible for Channels

### Summarization Not Working
- Verify `OPENROUTER_API_KEY` is set in environment
- Check Celery worker logs for errors
- Ensure WebSocket connection is established

### Periodic Tasks Not Running
- Ensure Celery Beat is running
- Run `python manage.py setup_periodic_tasks` to create schedule
- Check Django admin → Periodic Tasks to verify task is enabled

## License

This project is for educational and development purposes.

