from django.urls import path
from core.views.live_news import LiveNewsListView, SummarizeNewsView

urlpatterns = [
    path('live-news/', LiveNewsListView.as_view(), name='live-news'),
    path('summarize/', SummarizeNewsView.as_view(), name='summarize'),
]