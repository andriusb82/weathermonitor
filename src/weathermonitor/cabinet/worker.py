from __future__ import annotations

import logging
import threading
from typing import Any

from fieldcore.core.module import BaseModule

logger = logging.getLogger(__name__)


class CabinetWorker(BaseModule):
    """
    Monitors the physical enclosure (door open, internal temperature, power).

    TODO: implement sensor reads once hardware interface is specified.
    """

    name = "cabinet"
    config_section = "cabinet"
    runner = "thread"

    @classmethod
    def default_config(cls) -> dict[str, Any]:
        return {
            "enabled": True,
            "check_interval_seconds": 60,
            "temperature_max": 50.0,
        }

    def __init__(self, config: dict[str, Any], context: Any) -> None:
        super().__init__(config, context)
        self._stop_event = threading.Event()

    def start(self) -> None:
        self.running = True
        self._stop_event.clear()

        logger.info("Cabinet monitor started")

        while self.running:
            self._check()
            self._stop_event.wait(timeout=self.config["check_interval_seconds"])

    def stop(self) -> None:
        self.running = False
        self._stop_event.set()

    def _check(self) -> None:
        # TODO: read door sensor, internal temperature, power status
        logger.debug("Cabinet check OK (stub)")
