from __future__ import annotations

import logging
import threading
from typing import Any

from fieldcore.core.module import BaseModule
from fieldcore.services.reliability.outbox_forwarder import OutboxForwarder

from weathermonitor.forwarder.wasco_client import WascoClient

logger = logging.getLogger(__name__)


class ForwarderWorker(BaseModule):
    name = "forwarder"
    config_section = "forwarder"
    runner = "thread"

    @classmethod
    def default_config(cls) -> dict[str, Any]:
        return {
            "enabled": True,
            "base_url": "",
            "api_key": "",
            "timeout_seconds": 10,
            "check_interval_seconds": 30,
            "batch_size": 50,
            "batch_delay_seconds": 0.2,
            "backoff_base_seconds": 5.0,
            "backoff_max_seconds": 300.0,
        }

    def __init__(self, config: dict[str, Any], context: Any) -> None:
        super().__init__(config, context)
        self._stop_event = threading.Event()
        self._client: WascoClient | None = None
        self._forwarder: OutboxForwarder | None = None

    def start(self) -> None:
        self.running = True
        self._stop_event.clear()

        self._client = WascoClient(
            base_url=self.config["base_url"],
            api_key=self.config["api_key"],
            timeout=float(self.config["timeout_seconds"]),
        )

        self._forwarder = OutboxForwarder(
            outbox=self.context.outbox,
            send_fn=self._client.send_reading,
            batch_size=self.config["batch_size"],
            batch_delay_seconds=self.config["batch_delay_seconds"],
            backoff_base_seconds=self.config["backoff_base_seconds"],
            backoff_max_seconds=self.config["backoff_max_seconds"],
        )

        logger.info("Forwarder started, target: %s", self.config["base_url"])

        while self.running:
            sent = self._forwarder.flush()
            if sent:
                logger.debug("Forwarded %d messages", sent)
            self._stop_event.wait(timeout=self.config["check_interval_seconds"])

    def stop(self) -> None:
        self.running = False
        self._stop_event.set()
