"""Console logging configuration, applied once at application startup (NFR-007).

Never log secrets, password hashes, JWT values, or full article content (SEC-008).
"""

import logging


def configure_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
