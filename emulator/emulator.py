import logging
import os
import random
import threading
import time
from datetime import datetime, timezone

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("emulator")

INGEST_URL = os.environ["INGEST_URL"]
API_KEY = os.environ["API_KEY"]
DURATION_SEC = int(os.getenv("DURATION_SEC", "300"))

SENSORS = [
    {
        "sensor_id": "temp-1",
        "sensor_type": "temperature",
        "unit": "C",
        "interval_ms": int(os.getenv("TEMP_INTERVAL_MS", "100")),
        "lat": 49.8397,
        "lon": 24.0297,
        "start": 22.0,
        "step": 0.3,
    },
    {
        "sensor_id": "hum-1",
        "sensor_type": "humidity",
        "unit": "%",
        "interval_ms": int(os.getenv("HUM_INTERVAL_MS", "100")),
        "lat": 49.8419,
        "lon": 24.0315,
        "start": 50.0,
        "step": 1.0,
    },
    {
        "sensor_id": "light-1",
        "sensor_type": "light",
        "unit": "lx",
        "interval_ms": int(os.getenv("LIGHT_INTERVAL_MS", "100")),
        "lat": 49.8350,
        "lon": 24.0140,
        "start": 300.0,
        "step": 20.0,
    },
]

stats = {"sent": 0, "errors": 0}
lock = threading.Lock()


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def next_value(sensor, value):
    value += random.uniform(-sensor["step"], sensor["step"])
    if sensor["sensor_type"] == "humidity":
        value = min(max(value, 0), 100)
    if sensor["sensor_type"] == "light":
        value = max(value, 0)
    return round(value, 2)


def run_sensor(sensor, stop):
    session = requests.Session()
    interval = min(max(sensor["interval_ms"], 20), 100) / 1000
    value = sensor["start"]
    while not stop.is_set():
        value = next_value(sensor, value)
        sent_value = value
        if sensor["sensor_type"] == "light" and random.random() < 0.01:
            sent_value = round(value + 800, 2)
        message = {
            "sensor_id": sensor["sensor_id"],
            "sensor_type": sensor["sensor_type"],
            "value": sent_value,
            "unit": sensor["unit"],
            "location": {"lat": sensor["lat"], "lon": sensor["lon"]},
            "measured_at": now_iso(),
        }
        try:
            response = session.post(INGEST_URL, json=message, headers={"x-api-key": API_KEY}, timeout=5)
            ok = response.status_code == 202
            if not ok:
                log.warning("%s: %s %s", sensor["sensor_id"], response.status_code, response.text)
        except requests.RequestException as error:
            ok = False
            log.warning("%s: %s", sensor["sensor_id"], error)
        with lock:
            if ok:
                stats["sent"] += 1
            else:
                stats["errors"] += 1
        time.sleep(interval)


def main():
    stop = threading.Event()
    threads = [threading.Thread(target=run_sensor, args=(s, stop)) for s in SENSORS]
    for thread in threads:
        thread.start()
    log.info("started %d sensors, url=%s, duration=%ds", len(SENSORS), INGEST_URL, DURATION_SEC)
    started = time.time()
    try:
        while time.time() - started < DURATION_SEC:
            time.sleep(5)
            log.info("sent=%d errors=%d", stats["sent"], stats["errors"])
    except KeyboardInterrupt:
        pass
    stop.set()
    for thread in threads:
        thread.join()
    log.info("finished: sent=%d errors=%d", stats["sent"], stats["errors"])


if __name__ == "__main__":
    main()
