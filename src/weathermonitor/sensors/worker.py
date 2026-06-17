from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timezone
from typing import Any

from fieldcore.bus.rs485_bus import RS485Bus
from fieldcore.core.events import Event
from fieldcore.core.module import BaseModule
from fieldcore.polling.bus_poller import BusPoller
from fieldcore.polling.polling_slot import PollingSlot
from fieldcore.transaction.result import TransactionResult
from fieldcore.transport.serial_transport import SerialTransport

from weathermonitor.sensors.protocol import WeatherSensorProtocol
from weathermonitor.sensors.reading import WeatherReading

logger = logging.getLogger(__name__)


class WeatherSensorWorker(BaseModule):
    name = "sensors"
    config_section = "sensors"
    runner = "thread"

    @classmethod
    def default_config(cls) -> dict[str, Any]:
        return {
            "enabled": True,
            "port": "/dev/ttyUSB0",
            "baudrate": 9600,
            "response_timeout": 2.0,
            "retries": 3,
            "poll_interval_seconds": 300,
            "devices": [],
        }

    def __init__(self, config: dict[str, Any], context: Any) -> None:
        super().__init__(config, context)
        self._poller: BusPoller | None = None
        self._stop_event = threading.Event()

    def start(self) -> None:
        self.running = True
        self._stop_event.clear()

        transport = SerialTransport(
            port=self.config["port"],
            baudrate=self.config["baudrate"],
            timeout=self.config["response_timeout"],
        )
        bus = RS485Bus(transport, WeatherSensorProtocol())

        self._poller = BusPoller(
            bus=bus,
            interval=1.0,
            on_result=self._on_result,
        )

        for device in self.config.get("devices", []):
            self._poller.add_slot(PollingSlot(
                device_id=device["id"],
                command="read_all",
                payload={"address": device["address"]},
                interval=float(self.config["poll_interval_seconds"]),
                timeout=self.config["response_timeout"],
                retries=self.config["retries"],
            ))

        self._poller.start()
        logger.info("Sensor worker started with %d devices", len(self.config.get("devices", [])))

        self._stop_event.wait()

    def stop(self) -> None:
        self.running = False
        if self._poller:
            self._poller.stop()
        self._stop_event.set()

    def health(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "running": self.running,
            "devices": len(self.config.get("devices", [])),
        }

    def _on_result(self, slot: PollingSlot, result: TransactionResult) -> None:
        if not result.ok:
            logger.warning("Poll failed for %s: %s", slot.device_id, result.error)
            self.context.state.update_device_state(slot.device_id, {"online": False})
            return

        now = datetime.now(timezone.utc)
        response: dict = result.response or {}

        reading = WeatherReading(
            device_id=slot.device_id,
            address=slot.payload["address"],
            timestamp=now,
            temperature=response.get("temperature"),
            humidity=response.get("humidity"),
            wind_speed=response.get("wind_speed"),
            wind_dir=response.get("wind_dir"),
            pressure=response.get("pressure"),
            raw=response,
        )

        self._save_reading(reading)
        self._enqueue_reading(reading)

        self.context.state.update_device_state(slot.device_id, {
            "online": True,
            "last_reading_at": now.isoformat(),
        })

        self.context.event_bus.publish(Event(
            name="sensor.reading.received",
            payload={"device_id": slot.device_id, "timestamp": now.isoformat()},
        ))

        logger.debug("Reading stored for %s", slot.device_id)

    def _save_reading(self, reading: WeatherReading) -> None:
        self.context.storage.execute(
            """
            INSERT INTO sensor_readings
                (device_id, address, timestamp, temperature, humidity,
                 wind_speed, wind_dir, pressure, raw_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reading.device_id,
                reading.address,
                reading.timestamp.isoformat(),
                reading.temperature,
                reading.humidity,
                reading.wind_speed,
                reading.wind_dir,
                reading.pressure,
                json.dumps(reading.raw),
            ),
        )

    def _enqueue_reading(self, reading: WeatherReading) -> None:
        self.context.outbox.enqueue(
            owner_module=self.name,
            message_type="sensor.reading",
            target="wasco",
            payload={
                "device_id": reading.device_id,
                "address": reading.address,
                "timestamp": reading.timestamp.isoformat(),
                "temperature": reading.temperature,
                "humidity": reading.humidity,
                "wind_speed": reading.wind_speed,
                "wind_dir": reading.wind_dir,
                "pressure": reading.pressure,
            },
            deduplication_key=f"{reading.device_id}:{reading.timestamp.isoformat()}",
        )
