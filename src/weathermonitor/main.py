from __future__ import annotations

import signal
import sys
import threading
import logging

from fieldcore.alarms import AlarmManagerModule
from fieldcore.services.archive import ArchiveWorker
from fieldcore.services.retention import RetentionWorker

from weathermonitor.bootstrap import bootstrap
from weathermonitor.cabinet.worker import CabinetWorker
from weathermonitor.forwarder.worker import ForwarderWorker
from weathermonitor.sensors.worker import WeatherSensorWorker

logger = logging.getLogger(__name__)


def main() -> None:
    context = bootstrap()
    cfg = context.config

    modules = []
    threads = []

    if cfg.get_section("alarms").get("enabled"):
        alarm_manager = AlarmManagerModule(cfg.get_section("alarms"), context)
        context.alarm_manager = alarm_manager
        modules.append(alarm_manager)

    if cfg.get_section("sensors").get("enabled"):
        modules.append(WeatherSensorWorker(cfg.get_section("sensors"), context))

    if cfg.get_section("forwarder").get("enabled"):
        modules.append(ForwarderWorker(cfg.get_section("forwarder"), context))

    if cfg.get_section("cabinet").get("enabled"):
        modules.append(CabinetWorker(cfg.get_section("cabinet"), context))

    if cfg.get_section("archive").get("enabled"):
        modules.append(ArchiveWorker(cfg.get_section("archive"), context))

    if cfg.get_section("retention").get("enabled"):
        modules.append(RetentionWorker(cfg.get_section("retention"), context))

    stop_event = threading.Event()

    def _shutdown(sig, frame):
        logger.info("Shutdown signal received, stopping modules...")
        for module in modules:
            try:
                module.stop()
            except Exception as exc:
                logger.warning("Error stopping %s: %s", module.name, exc)
        stop_event.set()

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    for module in modules:
        module.register_event_handlers()
        t = threading.Thread(target=module.start, name=module.name, daemon=True)
        threads.append(t)
        t.start()
        logger.info("Module started: %s", module.name)

    logger.info("weathermonitor running (%d modules)", len(modules))
    stop_event.wait()

    for t in threads:
        t.join(timeout=10.0)

    context.storage.close()
    logger.info("weathermonitor stopped")
    sys.exit(0)


if __name__ == "__main__":
    main()
