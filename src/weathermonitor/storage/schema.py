from fieldcore.storage import SqliteStorage


def create_app_tables(storage: SqliteStorage) -> None:
    storage.execute("""
    CREATE TABLE IF NOT EXISTS sensor_readings (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id   TEXT    NOT NULL,
        address     INTEGER NOT NULL,
        timestamp   TEXT    NOT NULL,
        temperature REAL,
        humidity    REAL,
        wind_speed  REAL,
        wind_dir    REAL,
        pressure    REAL,
        raw_json    TEXT    NOT NULL
    )
    """)

    storage.execute("""
    CREATE INDEX IF NOT EXISTS idx_readings_device_time
    ON sensor_readings (device_id, timestamp)
    """)
