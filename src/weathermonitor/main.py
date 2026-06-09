import signal
import threading
import logging

from fieldcore.config import ConfigManager
from fieldcore.logging_utils import setup_logging

logger = logging.getLogger(__name__)


def main():
    config = ConfigManager("config.yaml")
    setup_logging(config)

    stop_event = threading.Event()

    def _shutdown(sig, frame):
        logger.info("Shutdown requested")
        stop_event.set()

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    logger.info("weathermonitor started")
    stop_event.wait()
    logger.info("weathermonitor stopped")


if __name__ == "__main__":
    main()
