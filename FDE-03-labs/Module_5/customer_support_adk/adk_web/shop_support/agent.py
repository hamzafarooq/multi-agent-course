"""The orchestrator as taught in Module 5, with the order 5 bug still in it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from web_apps import leaky_root as root_agent  # noqa: E402,F401
