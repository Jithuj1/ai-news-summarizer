import os
import sys
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_news.settings')

app = Celery('ai_news')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Windows compatibility: Use 'solo' pool on Windows
# The 'prefork' pool doesn't work on Windows due to lack of fork() support
if sys.platform.startswith('win'):
    app.conf.worker_pool = 'solo'

# Celery Beat Configuration
# Use django_celery_beat's DatabaseScheduler to store periodic tasks in database
app.conf.beat_scheduler = 'django_celery_beat.schedulers:DatabaseScheduler'

# Load task modules from all registered Django apps.
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

