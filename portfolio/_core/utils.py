import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def turnstile_validation(request, turnstile_secret, url):
    """Fail closed when verification is missing, rejected or unavailable."""
    token = request.POST.get('cf-turnstile-response')
    if not token:
        return False
    try:
        response = requests.post(
            url,
            data={'secret': turnstile_secret, 'response': token},
            timeout=settings.TURNSTILE_TIMEOUT,
        )
        response.raise_for_status()
        result = response.json()
    except (requests.RequestException, ValueError):
        logger.warning('Contact spam verification is unavailable.')
        return False
    return isinstance(result, dict) and result.get('success') is True
