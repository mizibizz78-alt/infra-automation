import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

log = logging.getLogger("infra")
ROOT = Path(__file__).resolve().parents[1]


def configure(path: Path, debug: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    for handler in log.handlers[:]:
        log.removeHandler(handler)
        handler.close()
    log.propagate = False
    log.setLevel(logging.DEBUG if debug else logging.INFO)
    for handler in (
        logging.StreamHandler(),
        RotatingFileHandler(path, maxBytes=1_000_000, backupCount=3, encoding="utf8"),
    ):
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s - %(levelname)s - %(message)s", "%Y-%m-%d %H:%M:%S"
            )
        )
        log.addHandler(handler)
