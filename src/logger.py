import logging
from pathlib import Path

logger = logging.getLogger("infra")


def setup_logging():
    logs = Path(__file__).resolve().parents[1] / "logs"
    logs.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(logs / "provisioning.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
