from dataclasses import dataclass

from fieldcore.alarms import AlarmManagerModule
from fieldcore.config import ConfigManager
from fieldcore.core.events import CommandBus, LocalEventBus
from fieldcore.core.state import StateRegistry
from fieldcore.services.reliability.outbox_service import OutboxService
from fieldcore.storage import SqliteStorage


@dataclass
class AppContext:
    config: ConfigManager
    event_bus: LocalEventBus
    command_bus: CommandBus
    state: StateRegistry
    storage: SqliteStorage
    outbox: OutboxService
    alarm_manager: AlarmManagerModule | None = None
