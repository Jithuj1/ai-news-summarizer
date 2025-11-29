import logging
from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

# local imports
from core.services.summarizer import summarize_news_article

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def summarize_news_task(self, title: str, description: str, content: str = None):
    """
    Celery task to summarize news article and broadcast result via WebSocket.
    
    Args:
        title: News article title
        description: News article description
        content: Optional full content of the article
        
    Returns:
        None (result is sent via WebSocket)
    """
    try:
        logger.info(f"Starting summarization task for article: {title[:50]}...")
        
        # Call the summarization service
        summary_text = summarize_news_article(
            title=title,
            description=description,
            content=content
        )
        
        # Prepare message to send via WebSocket
        message = {
            'type': 'news_summary',
            'title': title,
            'summary': summary_text,
            'status': 'success'
        }
        
        # Get channel layer and broadcast to news_broadcast group
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'news_broadcast',
            {
                'type': 'send_news_update',
                'message': message
            }
        )
        
        logger.info(f"Summarization completed and broadcasted for article: {title[:50]}...")
        
    except Exception as e:
        logger.error(f"Error in summarization task: {str(e)}", exc_info=True)
        
        # Send error message via WebSocket
        error_message = {
            'type': 'news_summary',
            'title': title,
            'summary': '',
            'status': 'error',
            'error': 'We are facing some issues while summarizing the article. Please try again later.'
        }
        
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'news_broadcast',
            {
                'type': 'send_news_update',
                'message': error_message
            }
        )

