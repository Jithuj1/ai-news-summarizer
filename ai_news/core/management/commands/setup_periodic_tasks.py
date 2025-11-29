from django.core.management.base import BaseCommand
from django_celery_beat.models import CrontabSchedule, PeriodicTask


class Command(BaseCommand):
    help = 'Setup periodic tasks for Celery Beat'

    def handle(self, *args, **options):
        self.stdout.write('Setting up periodic tasks...')

        # Create or get CrontabSchedule for testing: Every minute
        # For production, change to: minute='0', hour='8' for daily 8:00 AM IST
        schedule, created = CrontabSchedule.objects.get_or_create(
            minute='*',  # Every minute (for testing)
            hour='*',    # Every hour For testing
            # hour='8',    #  hour For production
            day_of_week='*',
            day_of_month='*',
            month_of_year='*',
            timezone='Asia/Kolkata'  # IST timezone
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created CrontabSchedule: Every minute (TESTING MODE)')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'CrontabSchedule already exists: Every minute (TESTING MODE)')
            )

        # Create or get PeriodicTask for daily news fetch
        task, created = PeriodicTask.objects.get_or_create(
            name='Daily News Fetch Task',
            defaults={
                'task': 'core.tasks.periodic_tasks.fetch_daily_news_task',
                'crontab': schedule,
                'enabled': True,
                'description': 'Fetches news every minute (TESTING MODE) - Change to daily 8:00 AM IST for production'
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Created PeriodicTask: {task.name}'
                )
            )
        else:
            # Update existing task to ensure it's enabled and linked to correct schedule
            task.crontab = schedule
            task.enabled = True
            task.task = 'core.tasks.periodic_tasks.fetch_daily_news_task'
            task.description = 'Fetches news every minute (TESTING MODE) - Change to daily 8:00 AM IST for production'
            task.save()
            self.stdout.write(
                self.style.WARNING(
                    f'Updated existing PeriodicTask: {task.name}'
                )
            )

        self.stdout.write(
            self.style.SUCCESS('Periodic tasks setup completed successfully!')
        )
        self.stdout.write(
            self.style.WARNING('⚠️  TESTING MODE: Task will run every minute')
        )
        self.stdout.write(
            self.style.WARNING('⚠️  For production, update schedule to: minute=0, hour=8 for daily 8:00 AM IST')
        )

