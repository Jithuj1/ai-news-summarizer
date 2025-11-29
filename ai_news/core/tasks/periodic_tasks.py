import logging
from celery import shared_task
from django.utils import timezone
from django.conf import settings

# local imports
from core.services.live_news import get_live_news

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def fetch_daily_news_task(self):
    """
    Periodic task to fetch daily news at 8:00 AM IST.
    Calls get_live_news() and optionally stores/caches results.
    """
    try:
        # Get current time in IST timezone (Asia/Kolkata)
        # Django's timezone.now() returns timezone-aware datetime
        trigger_time = timezone.now()
        # Format in human readable format with IST timezone
        human_readable_time = trigger_time.strftime('%Y-%m-%d %H:%M:%S %Z (%A, %B %d, %Y)')
        
        logger.info(f"Daily news fetch task triggered at: {human_readable_time}")
        print(f"[DAILY NEWS TASK] Triggered at: {human_readable_time}")
        
        # Fetch live news
        logger.info("Starting daily news fetch...")
        news_data = get_live_news()
        
        # Log success
        news_count = len(news_data) if news_data else 0
        logger.info(f"Daily news fetch completed. Fetched {news_count} articles.")
        print(f"[DAILY NEWS TASK] Successfully fetched {news_count} news articles")
        
        # TODO: Optionally store/cache results here
        # For example:
        # - Store in database
        # - Cache in Redis
        # - Update cache keys
        
        return {
            'status': 'success',
            'articles_count': news_count,
            'triggered_at': human_readable_time
        }
        
    except Exception as e:
        error_msg = f"Error in daily news fetch task: {str(e)}"
        logger.error(error_msg, exc_info=True)
        print(f"[DAILY NEWS TASK] ERROR: {error_msg}")
        raise

