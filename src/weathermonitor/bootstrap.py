from __future__ import annotations

import logging
from pathlib import Path

from fieldcore.alarms import create_alarm_tables
from fieldcore.config import ConfigManager
from fieldcore.core.events import CommandBus, LocalEventBus
from fieldcore.core.state import StateRegistry
from fieldcore.logging_utils import setup_logging_from_config
from fieldcore.services.reliability.outbox_service import OutboxService
from fieldcore.services.reliability.reliability_schema import create_reliability_tables
from fieldcore.storage import SqliteStorage

from weathermonitor.config import DEFAULT_CONFIG
from weathermonitor.context import AppContext
from weathermonitor.storage.schema import create_app_tables

logger = logging.getLogger(__name__)


def bootstrap(config_path: str = "config.json") -> AppContext:
    config = ConfigManager(
        config_path=config_path,
        default_config=DEFAULT_CONFIG,
        auto_create=True,
    )

    setup_logging_from_config(config.get_section("logging"))
    logger.info("Starting weathermonitor", extra={"config": config_path})

    general = config.get_section("general")
    data_dir = Path(general["data_dir"])
    data_dir.mkdir(parents=True, exist_ok=True)

    storage = SqliteStorage(data_dir / general["db_file"])
    storage.connect()

    create_reliability_tables(storage)
    create_alarm_tables(storage)
    create_app_tables(storage)
    logger.info("Database ready", extra={"path": str(data_dir / general["db_file"])})

    return AppContext(
        config=config,
        event_bus=LocalEventBus(),
        command_bus=CommandBus(),
        state=StateRegistry(),
        storage=storage,
        outbox=OutboxService(storage),
    )
