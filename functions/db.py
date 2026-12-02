import json
import os
import ssl

import pg8000.native

SCHEMA = """
CREATE TABLE IF NOT EXISTS measurements (
    id BIGSERIAL PRIMARY KEY,
    sensor_id TEXT NOT NULL,
    sensor_type TEXT NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    unit TEXT NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lon DOUBLE PRECISION NOT NULL,
    measured_at TIMESTAMPTZ NOT NULL,
    anomaly BOOLEAN NOT NULL DEFAULT FALSE,
    extra JSONB,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT measurements_sensor_time UNIQUE (sensor_id, measured_at)
)
"""

connection = None


def get_connection():
    global connection
    if connection is None:
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        connection = pg8000.native.Connection(
            host=os.environ["DB_HOST"],
            database=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            ssl_context=ssl_context,
            timeout=5,
        )
        connection.run(SCHEMA)
    return connection


def run(sql, **params):
    global connection
    try:
        return get_connection().run(sql, **params)
    except Exception:
        connection = None
        raise


def previous_value(sensor_id, measured_at):
    rows = run(
        "SELECT value FROM measurements "
        "WHERE sensor_id = :sensor_id AND measured_at < CAST(:measured_at AS TIMESTAMPTZ) "
        "ORDER BY measured_at DESC LIMIT 1",
        sensor_id=sensor_id,
        measured_at=measured_at,
    )
    return rows[0][0] if rows else None


def insert_measurement(message, anomaly, extra):
    run(
        "INSERT INTO measurements (sensor_id, sensor_type, value, unit, lat, lon, measured_at, anomaly, extra) "
        "VALUES (:sensor_id, :sensor_type, :value, :unit, :lat, :lon, "
        "CAST(:measured_at AS TIMESTAMPTZ), :anomaly, CAST(:extra AS JSONB)) "
        "ON CONFLICT (sensor_id, measured_at) DO NOTHING",
        sensor_id=message["sensor_id"],
        sensor_type=message["sensor_type"],
        value=float(message["value"]),
        unit=message["unit"],
        lat=float(message["location"]["lat"]),
        lon=float(message["location"]["lon"]),
        measured_at=message["measured_at"],
        anomaly=anomaly,
        extra=json.dumps(extra),
    )


def history(sensor_id, time_from, time_to, limit):
    rows = run(
        "SELECT sensor_id, sensor_type, value, unit, lat, lon, measured_at, anomaly, extra "
        "FROM measurements "
        "WHERE sensor_id = :sensor_id "
        "AND measured_at BETWEEN CAST(:time_from AS TIMESTAMPTZ) AND CAST(:time_to AS TIMESTAMPTZ) "
        "ORDER BY measured_at DESC LIMIT :limit",
        sensor_id=sensor_id,
        time_from=time_from,
        time_to=time_to,
        limit=limit,
    )
    columns = ["sensor_id", "sensor_type", "value", "unit", "lat", "lon", "measured_at", "anomaly", "extra"]
    return [dict(zip(columns, row)) for row in rows]
