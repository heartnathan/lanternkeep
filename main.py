"""Entry point for platforms that import a top-level FastAPI app instead of running a command
(for example Enzonic Deploy, or anything started with `uvicorn main:app`).

It serves the same app as `python app.py`. The platform runs the ASGI server itself, so PORT /
SERVER_PORT are not used here. Importing this file does not connect to the database: that starts
in the ASGI lifespan, or on the first request when the platform does not run the lifespan
(see README "Serverless platforms").
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI  # noqa: E402

from app import app as lanternkeep  # noqa: E402  (reads the config and builds the app; no I/O)

# A top-level `app = FastAPI(...)`, which some platforms look for. The lifespan is passed on so the
# database connects at startup where the platform runs it; where it does not, the first request
# starts it (once per process / event loop).
app = FastAPI(lifespan=lanternkeep.router.lifespan_context, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/", lanternkeep)
