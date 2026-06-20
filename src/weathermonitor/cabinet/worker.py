from __future__ import annotations

import logging
import threading
from typing import Any

from fieldcore.core.module import BaseModule

logger = logging.getLogger(__name__)


class CabinetWorker(BaseModule):
    """
    Monitors the physical enclosure (door open, internal temperature, power).

    TODO: implement actual sensor reads once the cabinet hardware interface
    is specified. _read_cabinet_state() currently returns None, so threshold
    checks below never fire — the alarm wiring is in place and ready.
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
        state = self._read_cabinet_state()

        if state is None:
            logger.debug("Cabinet read not available yet (stub)")
            return

        self._check_temperature(state)
        self._check_door(state)
        self._check_power(state)

    def _read_cabinet_state(self) -> dict[str, Any] | None:
        # TODO: query real hardware (RS485/GPIO) for door/power/temperature.
        return None

    def _check_temperature(self, state: dict[str, Any]) -> None:
        temperature = state.get("temperature")
        if temperature is None:
            return

        alarm_id = "cabinet:overtemperature"

        if temperature > self.config["temperature_max"]:
            self.context.alarm_manager.raise_alarm(alarm_id, {
                "temperature": temperature,
                "threshold": self.config["temperature_max"],
            })
        else:
            self.context.alarm_manager.clear_alarm(alarm_id, {"temperature": temperature})

    def _check_door(self, state: dict[str, Any]) -> None:
        door_open = state.get("door_open")
        if door_open is None:
            return

        alarm_id = "cabinet:door_open"

        if door_open:
            self.context.alarm_manager.raise_alarm(alarm_id, {})
        else:
            self.context.alarm_manager.clear_alarm(alarm_id, {})

    def _check_power(self, state: dict[str, Any]) -> None:
        power_ok = state.get("power_ok")
        if power_ok is None:
            return

        alarm_id = "cabinet:power_loss"

        if not power_ok:
            self.context.alarm_manager.raise_alarm(alarm_id, {})
        else:
            self.context.alarm_manager.clear_alarm(alarm_id, {})
