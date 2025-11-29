from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
import logging

# local imports
from core.services.live_news import get_live_news
from core.tasks.summarize_news import summarize_news_task

# get logger
logger = logging.getLogger(__name__)

class LiveNewsListView(APIView):
    permission_classes = (AllowAny,)
    def get(self, request):

        try:
            live_news = get_live_news()
        except ValueError as e:
            logger.error(f"Error getting live news: {e}")
            return Response({"success": False, "message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Error getting live news: {e}")
            return Response({"success": False, "message": "We are facing some technical issues. Please try again later."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({"success": True, "data": {"news": live_news}})


class SummarizeNewsView(APIView):
    permission_classes = (AllowAny,)
    
    def post(self, request):
        """
        Accept summarization request and trigger Celery task.
        Returns 200 immediately with task status.
        Result will be sent via WebSocket.
        """
        title = request.data.get('title', '')
        description = request.data.get('description', '')
        content = request.data.get('content', '')
        
        # Validate required fields
        if not title or not description:
            return Response(
                {"success": False, "message": "Title and description are required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Trigger Celery task asynchronously
            task = summarize_news_task.delay(
                title=title,
                description=description,
                content=content or None
            )
            
            logger.info(f"Summarization task created: {task.id} for article: {title[:50]}...")
            
            # Return success immediately
            return Response(
                {
                    "success": True,
                    "message": "Summarization request received. Processing...",
                    "task_id": task.id
                },
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Error creating summarization task: {str(e)}", exc_info=True)
            return Response(
                {
                    "success": False,
                    "message": "Failed to create summarization task. Please try again later."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )