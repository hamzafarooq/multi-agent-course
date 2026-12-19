"""Every setting the agent service reads, from environment variables, in one place.

Locally they come from backend/.env, shared with the gateway (copy backend/.env.example). In the container,
start.sh passes them on. On Fly, from fly.toml's [env] and `fly secrets set`.
"""

import os

from dotenv import load_dotenv

_HERE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_HERE, "..", "..", ".env"))  # backend/.env; real environment variables win


def _int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


MODEL = os.environ.get("MODEL", "openai/gpt-5.6-luna")
SUPPORT_VARIANT = os.environ.get("SUPPORT_VARIANT", "fixed")
INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "")

# The one login for the class: this customer, with this password. The password is a secret (fly secrets set).
DEMO_USER_EMAIL = os.environ.get("DEMO_USER_EMAIL", "alice.jones@example.com")
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "")

# Runs are mostly waiting on OpenAI, so one small machine can hold many at once. More than that wait in line.
MAX_CONCURRENT_RUNS = _int("MAX_CONCURRENT_RUNS", 16)
MAX_QUEUED_RUNS = _int("MAX_QUEUED_RUNS", 64)
RUN_TIMEOUT_S = _int("RUN_TIMEOUT_S", 90)
MAX_MESSAGE_CHARS = _int("MAX_MESSAGE_CHARS", 500)

# The two security agents run inside this process, on ports only this machine can reach.
A2A_HOST = "127.0.0.1"
JUDGE_PORT = _int("JUDGE_PORT", 10002)
MASKER_PORT = _int("MASKER_PORT", 10003)
JUDGE_CARD_URL = os.environ.get("JUDGE_CARD_URL", f"http://{A2A_HOST}:{JUDGE_PORT}/.well-known/agent-card.json")
MASKER_CARD_URL = os.environ.get("MASKER_CARD_URL", f"http://{A2A_HOST}:{MASKER_PORT}/.well-known/agent-card.json")
# Set to "0" when the security agents run somewhere else (JUDGE_CARD_URL and MASKER_CARD_URL point there).
START_A2A = os.environ.get("START_A2A", "1") == "1"

PHOENIX_COLLECTOR_ENDPOINT = os.environ.get("PHOENIX_COLLECTOR_ENDPOINT", "")
