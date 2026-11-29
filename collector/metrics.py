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


def read_network_bytes():
    """Return bytes received and sent, ignoring the internal 'lo' interface."""
    received = 0
    sent = 0
    for name, counters in psutil.net_io_counters(pernic=True).items():
        if name != "lo":
            received += counters.bytes_recv
            sent += counters.bytes_sent
    return received, sent


def collect_snapshot():
    """Return the current system metrics as a dictionary."""
    received_before, sent_before = read_network_bytes()
    cpu_percent = psutil.cpu_percent(interval=1)
    received_after, sent_after = read_network_bytes()

    return {
        "collected_at": datetime.now(UTC).isoformat(),
        "cpu_percent": cpu_percent,
        "ram_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "temperature_c": read_temperature(),
        "process_count": len(psutil.pids()),
        "download_kb_s": round((received_after - received_before) / 1024, 1),
        "upload_kb_s": round((sent_after - sent_before) / 1024, 1),
    }


if __name__ == "__main__":
    print(json.dumps(collect_snapshot(), indent=2))