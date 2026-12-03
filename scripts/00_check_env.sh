#!/usr/bin/env bash
# CarePulse - Step 0: environment check and first health snapshot
set -u

section() { printf '\n=== %s ===\n' "$1"; }

section "SYSTEM"
grep PRETTY_NAME /etc/os-release

section "CPU (cores, then load average)"
nproc
cat /proc/loadavg

section "MEMORY"
free -h

section "DISK"
df -h /

section "TEMPERATURE"
cat /sys/class/thermal/thermal_zone*/temp 2>/dev/null || echo "N/A (no sensor exposed)"

section "NETWORK"
cat /proc/net/dev

section "TOP PROCESSES"
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -n 6

section "TOOLS"
python3 --version
git --version
docker compose version
docker info --format 'Docker engine {{.ServerVersion}}'

section "INIT SYSTEM"
ps -p 1 -o comm=
