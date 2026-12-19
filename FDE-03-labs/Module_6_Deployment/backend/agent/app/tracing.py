"""Optional tracing with Phoenix: on only when PHOENIX_COLLECTOR_ENDPOINT is set.

Locally: `docker compose --profile tracing up` starts Phoenix, and compose points this at it.
In the cloud: Phoenix Cloud's endpoint, with PHOENIX_API_KEY as a Fly secret (phoenix.otel reads it itself).
"""

import logging

from app import settings

log = logging.getLogger("agent")


def start_tracing() -> bool:
    if not settings.PHOENIX_COLLECTOR_ENDPOINT:
        return False
    try:
        import os

        from phoenix.otel import register

        # Health checks run every few seconds: one trace each would bury the customers' traces.
        os.environ.setdefault("OTEL_PYTHON_FASTAPI_EXCLUDED_URLS", "health")

        # batch=True sends spans from a background thread. Without it each span is sent as it ends, on the
        # request's own thread: if Phoenix is slow or down, every customer waits (we saw /health time out).
        register(project_name="support-desk", endpoint=settings.PHOENIX_COLLECTOR_ENDPOINT,
                 auto_instrument=True, batch=True, verbose=False)
        log.info("tracing to Phoenix at %s", settings.PHOENIX_COLLECTOR_ENDPOINT)
        return True
    except Exception as e:  # tracing must never stop the support desk
        log.warning("Phoenix tracing is off: %s", e)
        return False
