"""The Django project: settings, URLs and the WSGI and ASGI entry points."""
{{#celery}}

# The Celery app loads with Django, so @shared_task binds to it.
from .celery import app as celery_app

__all__ = ("celery_app",)
{{/celery}}
