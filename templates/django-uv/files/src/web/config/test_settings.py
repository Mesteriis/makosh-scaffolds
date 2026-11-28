"""Settings for tests and type checks: debug on, so a key of the run, and a database in memory."""

import os

os.environ.setdefault("DJANGO_DEBUG", "1")

{{#strictLint}}
# pylint: disable=wildcard-import,unused-wildcard-import,wrong-import-position
{{/strictLint}}
from .settings import *

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
