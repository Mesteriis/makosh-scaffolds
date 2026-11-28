from celery import shared_task


@shared_task
def ping() -> str:
    """A task to see the worker answer; replace with the site's own."""
    return "pong"
