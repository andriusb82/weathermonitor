from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "general": {
        "data_dir": "/var/lib/weathermonitor",
        "db_file": "weathermonitor.db",
    },
    "logging": {
        "log_file": "/var/log/weathermonitor/app.log",
        "level": "INFO",
        "max_bytes": 10_485_760,
        "backup_count": 5,
        "format": "json",
        "console": True,
        "module_levels": {
            "weathermonitor.sensors": "INFO",
            "weathermonitor.forwarder": "INFO",
            "weathermonitor.cabinet": "INFO",
            "weathermonitor.alarms": "INFO",
            "fieldcore": "WARNING",
        },
    },
    "alarms": {
        "enabled": True,
        "check_interval_seconds": 5,
        "default_timeout_seconds": 120,
        "watch_device_offline": True,
        "outbox_target": "wasco",
    },
    "sensors": {
        "enabled": True,
        "port": "/dev/ttyUSB0",
        "baudrate": 9600,
        "response_timeout": 2.0,
        "retries": 3,
        "poll_interval_seconds": 300,
        "devices": [],
    },
    "forwarder": {
        "enabled": True,
        "base_url": "",
        "api_key": "",
        "timeout_seconds": 10,
        "check_interval_seconds": 30,
        "max_retries": 10,
    },
    "cabinet": {
        "enabled": True,
        "check_interval_seconds": 60,
        "temperature_max": 50.0,
    },
}
