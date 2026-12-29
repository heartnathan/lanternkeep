"""Lanternkeep entry point.

* `python app.py` listens on 0.0.0.0 at $PORT (set by most platforms), else $SERVER_PORT (panels),
  else 8080. The port opens at once; the database is connected in the background, so a slow or
  unreachable database never keeps the server from listening (see /healthz).
* `uvicorn app:app` and platforms that look for a module-level ASGI `app` use the same instance.

Importing this module only reads the configuration and builds the app: it does not touch the
database, the network or the scheduler. Those start in the ASGI lifespan, or on the first request
when a platform does not run the lifespan (serverless; see README "Serverless platforms").
"""
from __future__ import annotations

import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.config import load_config, load_dotenv  # noqa: E402
from agent.web.app import create_app  # noqa: E402

load_dotenv(".env")  # the working directory's .env wins (as before), then the one next to this file
cfg = load_config(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
if not logging.getLogger().handlers:  # leave a host's own logging (uvicorn, a platform runtime) alone
    logging.basicConfig(
        level=getattr(logging, cfg.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
log = logging.getLogger("lanternkeep")
for _note in cfg.config_notes:
    log.warning("config: %s", _note)

app = create_app(cfg)  # module-level ASGI app: `uvicorn app:app`, serverless detectors


def main() -> None:
    import uvicorn

    log.info("starting on 0.0.0.0:%s (port from %s); health check: GET /healthz", cfg.port, cfg.port_source)
    uvicorn.run(
        app, host=cfg.host, port=cfg.port, workers=1, log_level=cfg.log_level,
        proxy_headers=cfg.trust_proxy, forwarded_allow_ips="*" if cfg.trust_proxy else None,
        timeout_graceful_shutdown=5,
    )


if __name__ == "__main__":
    main()
