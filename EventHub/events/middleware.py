import logging
import time

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    """Log the method, path, status code, and duration of every request."""

    def __init__(self, get_response):
        """Store the next middleware or view in the chain."""
        self.get_response = get_response

    def __call__(self, request):
        """Time the request and log its details after processing."""
        start_time = time.time()
        response = self.get_response(request)
        duration = time.time() - start_time

        logger.info(
            "%s %s %s %.2fs",
            request.method,
            request.path,
            response.status_code,
            duration,
        )

        return response