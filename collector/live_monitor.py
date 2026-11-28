"""Live terminal monitor for CPU and memory usage."""

from datetime import datetime

import psutil


def bar(percent):
    """Turn a 0-100 value into a 20-block bar."""
    filled = int(percent / 5)
    return "█" * filled + "░" * (20 - filled)


print("Press Ctrl+C to stop.")

try:
    while True:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent
        now = datetime.now().strftime("%H:%M:%S")
        print(f"{now}  CPU {bar(cpu)} {cpu:5.1f}%  RAM {bar(ram)} {ram:5.1f}%")
except KeyboardInterrupt:
    print("\nMonitor stopped.")