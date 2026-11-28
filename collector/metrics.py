"""Collect one snapshot of the system health."""

import json
from datetime import UTC, datetime

import psutil


def read_temperature():
    """Return a temperature in Celsius, or None if there is no sensor."""
    sensors = psutil.sensors_temperatures()
    for readings in sensors.values():
        if readings:
            return readings[0].current
    return None


def collect_snapshot():
    """Return the current system metrics as a dictionary."""
    return {
        "collected_at": datetime.now(UTC).isoformat(),
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "temperature_c": read_temperature(),
        "process_count": len(psutil.pids()),
    }


if __name__ == "__main__":
    print(json.dumps(collect_snapshot(), indent=2))