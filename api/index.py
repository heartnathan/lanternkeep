"""Serverless entry point for platforms that look for api/*.py functions (Vercel-style).

It serves the same ASGI app as `python app.py`; see README "Serverless platforms" for what does
not work without a long-running process (scheduled tasks, very long streams)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402

__all__ = ["app"]
