from django.core.management.base import BaseCommand
from core.services.summarizer import summarize_news_article


class Command(BaseCommand):
    help = "Summarize a news article"

    def handle(self, *args, **kwargs):

        """
        This command is used to test the summarization function created in the summarizer.py file.
        """

        title = "Display services, rates, ambulance info at reception: Kerala High Court issues directions to hospitals"
        description = "Kerala high court guidelines, Kerala clinical establishments act: The court passed the directions while dismissing the appeals against its single judge’s order upholding the provisions of the Kerala Clinical Establishments (Registration and Regulation) Act, 2…"
        content = "Kerala High Court on medical care: The Kerala High Court recently issued a slew of directions, including displaying services offered and rates, to state hospitals for the effective implementation of … [+5726 chars]"

        try:
            summary = summarize_news_article(title, description, content)
        except Exception as e:
            print(f"Unexpected error: {e}")
            return

        print(summary)
