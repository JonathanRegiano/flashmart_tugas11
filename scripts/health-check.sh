#!/bin/bash
# Pemeriksaan sederhana kondisi Linux EC2 dan pencatatan ke log.
set -euo pipefail
LOG_FILE="${LOG_FILE:-$HOME/flashmart-system-check.log}"
{
  echo "===== $(date '+%Y-%m-%d %H:%M:%S') ====="
  echo "[HOST] $(hostname)"
  echo "[UPTIME]"
  uptime
  echo "[MEMORY]"
  free -h
  echo "[DISK]"
  df -h /
  echo "[CPU LOAD]"
  cat /proc/loadavg
  echo
} | tee -a "$LOG_FILE"
