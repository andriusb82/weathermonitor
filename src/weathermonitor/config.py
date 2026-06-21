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
            "weathermonitor.retention": "INFO",
            "weathermonitor.archive": "INFO",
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
        "batch_size": 50,
        "batch_delay_seconds": 0.2,
        "backoff_base_seconds": 5.0,
        "backoff_max_seconds": 300.0,
    },
    "cabinet": {
        "enabled": True,
        "check_interval_seconds": 60,
        "temperature_max": 50.0,
    },
    "archive": {
        "enabled": True,
        "check_interval_seconds": 3_600,
        "policies": [
            {
                "source_table": "sensor_readings",
                "archive_table": "sensor_readings_archive",
                "timestamp_column": "timestamp",
                "move_after_days": 7,
            },
        ],
    },
    "retention": {
        "enabled": True,
        "check_interval_seconds": 86_400,
        "vacuum_on_run": True,
        "policies": [
            {"table": "sensor_readings", "timestamp_column": "timestamp", "max_age_days": 14},
            {"table": "sensor_readings_archive", "timestamp_column": "timestamp", "max_age_days": 730},
            {"table": "alarms", "timestamp_column": "created_at", "max_age_days": 190},
            {"table": "outbox_messages", "timestamp_column": "created_at", "max_age_days": 30},
            {"table": "operation_history", "timestamp_column": "timestamp", "max_age_days": 90},
        ],
    },
}
