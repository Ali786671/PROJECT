import logging
import time
from config import config

config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = config.LOGS_DIR / f"appium-execution-{int(time.time())}.log"


def get_logger(name="appium_e2e"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        fmt = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setFormatter(fmt)
        sh = logging.StreamHandler()
        sh.setFormatter(fmt)
        logger.addHandler(fh)
        logger.addHandler(sh)
    return logger
