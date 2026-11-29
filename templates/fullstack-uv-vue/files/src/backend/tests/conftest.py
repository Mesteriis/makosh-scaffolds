"""make check runs the jobs on taskiq's in-memory broker, in the test's own process, without Redis (docs/adr/0007); the
broker allows it under pytest only. make check-integration's tests make their own broker on Redis in a container."""

import os

os.environ["JOBS_BROKER"] = "memory"
