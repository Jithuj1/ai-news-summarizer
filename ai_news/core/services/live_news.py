from datetime import datetime, timedelta
from newsapi import NewsApiClient
from django.conf import settings


def get_live_news():
    # get live news from newsapi

    today = datetime.now()
    one_month_before = today - timedelta(days=30)

    try:
        # Initialize NewsApiClient with the API key
        news_client = NewsApiClient(api_key=settings.NEWS_ORG_API_KEY)

        # get everything news from newsapi
        response = news_client.get_everything(
            q='kerala',
            from_param=one_month_before,
            to=today,
            language='en',
            sort_by='popularity',
            page=1,
            page_size=50
        )

    except Exception as e:
        raise ValueError({"message": "We are facing some technical issues. Please try again later."})

    if not response.get('status') == 'ok':
        raise ValueError({"message": "We are facing some technical issues. Please try again later."})

    live_news = []
    for article in response.get('articles', []):
        content = article['content']
        description = article['description']

        live_news.append({
            "title": article['title'],
            "content": content,
            "description": description,
            "author": article['author'],
            "published_at": article['publishedAt']
        })

    return live_news