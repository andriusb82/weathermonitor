from __future__ import annotations

import logging
import threading
from typing import Any

from fieldcore.core.module import BaseModule
from fieldcore.services.reliability.constants import OutboxStatus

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
            "max_retries": 10,
        }

    def __init__(self, config: dict[str, Any], context: Any) -> None:
        super().__init__(config, context)
        self._stop_event = threading.Event()
        self._client: WascoClient | None = None

    def start(self) -> None:
        self.running = True
        self._stop_event.clear()

        self._client = WascoClient(
            base_url=self.config["base_url"],
            api_key=self.config["api_key"],
            timeout=float(self.config["timeout_seconds"]),
        )

        logger.info("Forwarder started, target: %s", self.config["base_url"])

        while self.running:
            self._flush_outbox()
            self._stop_event.wait(timeout=self.config["check_interval_seconds"])

    def stop(self) -> None:
        self.running = False
        self._stop_event.set()

    def _flush_outbox(self) -> None:
        messages = self.context.outbox.get_pending_messages()

        if not messages:
            return

        logger.debug("Flushing %d pending messages", len(messages))

        for message in messages:
            if message["retry_count"] >= self.config["max_retries"]:
                logger.warning(
                    "Message %d exceeded max retries, skipping", message["id"]
                )
                continue

            self._send_message(message)

    def _send_message(self, message: dict) -> None:
        try:
            self._client.send_reading(message["payload"])
            self.context.outbox.mark_sent(message["id"])
            logger.debug("Message %d sent", message["id"])

        except Exception as exc:
            self.context.outbox.mark_failed(message["id"], str(exc))
            logger.warning("Message %d failed: %s", message["id"], exc)
