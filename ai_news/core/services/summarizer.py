import json
import logging
import requests
from typing import Dict, Optional
from django.conf import settings

# local imports
from core.prompts.news_summary_gen import get_summarization_prompt

# get logger
logger = logging.getLogger(__name__)


def summarize_news_article(title: str, description: str, content: Optional[str] = None) -> Dict[str, str]:
    """
    Summarize a news article using OpenRouter API.
    
    Args:
        title: The news article title
        description: The news article description/content
        content: Optional full content of the article (if available)
        
    Returns:
        Dictionary containing the summary with key "summary"
        
    Raises:
        ValueError: If API key is missing or article data is invalid
        requests.RequestException: If API request fails
        json.JSONDecodeError: If API response is not valid JSON
    """
    # Validate inputs
    if not title or not description:
        raise ValueError("Title and description are required for summarization")
    
    # Check if API key is configured
    api_key = getattr(settings, 'OPENROUTER_API_KEY')

    try:
        # Get the formatted prompt
        prompt = get_summarization_prompt(title=title, description=description, content=content)
        
        # Prepare API request
        api_url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-Title": "AI News Summarization"  # for tracking the request
        }
        
        # Use a reliable model for summarization
        payload = {
            "model": "openai/gpt-4o-mini",  # using a reliable model for summarization
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,  # lower temperature for more consistent, factual summaries
            "max_tokens": 500  # sufficient for 150-250 word summaries
        }
        
        # Make API request
        logger.info(f"Requesting summary for article: {title[:50]}...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        
        # Check for HTTP errors
        if not response.ok:
            # log the error
            logger.error(f"OpenRouter API request failed with status {response.status_code}: {response.text}")
            raise ValueError(f"We are facing some issues while summarizing the article. Please try again later.")
        
        # Parse response
        response_data = response.json()
        
        # Extract summary from response
        if 'choices' not in response_data or not response_data['choices']:
            # log the error
            logger.error("Invalid response format from OpenRouter API: no choices found")
            raise ValueError("We are facing some issues while summarizing the article. Please try again later.")

        # Extract summary from response
        content = response_data['choices'][0].get('message', {}).get('content', '')
        
        if not content:
            # log the error
            logger.error("Empty summary received from OpenRouter API")
            raise ValueError("We are facing some issues while summarizing the article. Please try again later.")
        
        try:
            summary = json.loads(content)
        except json.JSONDecodeError:
            # log the error
            logger.error("Invalid JSON received from OpenRouter API")
            raise ValueError("We are facing some issues while summarizing the article. Please try again later.")

        return summary.get('summary', '')
                    
    except requests.Timeout:
        # log the error
        logger.error("OpenRouter API request timed out")
        raise ValueError("We are facing some issues while summarizing the article. Please try again later.")
        
    except requests.ConnectionError as e:
        # log the error
        logger.error(f"Failed to connect to OpenRouter API: {str(e)}")
        raise ValueError("We are facing some issues while summarizing the article. Please try again later.")
        
    except requests.RequestException as e:
        # log the error
        logger.error(f"OpenRouter API request failed: {str(e)}")
        raise ValueError("We are facing some issues while summarizing the article. Please try again later.")
        
    except Exception as e:
        # log the error
        logger.error(f"Unexpected error during summarization: {str(e)}", exc_info=True)
        raise ValueError("We are facing some issues while summarizing the article. Please try again later.")

