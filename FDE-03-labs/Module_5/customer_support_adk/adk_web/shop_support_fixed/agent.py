"""The same orchestrator with section 7's fix: another customer's order never reaches the model."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from web_apps import fixed_root as root_agent  # noqa: E402,F401
