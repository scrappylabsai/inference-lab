#!/usr/bin/env bash
# Switch this Spark's Linux desktop off or on. Nothing is uninstalled. Run it over SSH, on each Spark.
#   ./spark-desktop.sh          show the state
#   ./spark-desktop.sh off      stop it now, and keep it off after a reboot
#   ./spark-desktop.sh on       start it now; the next reboot is off again
#   ./spark-desktop.sh restore  back to how it came: desktop on, also after a reboot
set -euo pipefail
free_gb(){ awk '/MemAvailable/{printf "%.1f",$2/1048576}' /proc/meminfo; }
before=$(free_gb)
case "${1:-status}" in
  off)     [ "$(loginctl show-user "$(id -un)" -p Linger --value 2>/dev/null)" = yes ] || {
             echo "STOP: lingering is off for $(id -un). Your 'systemctl --user' services may end with the desktop session."
             echo "Run this first:  sudo loginctl enable-linger $(id -un)"; exit 1; }
           sudo systemctl set-default multi-user.target; sudo systemctl stop gdm; sleep 5 ;;
  on)      sudo systemctl start gdm; sleep 5 ;;
  restore) sudo systemctl set-default graphical.target; sudo systemctl start gdm; sleep 5 ;;
  status)  ;;
  *)       sed -n '2,6p' "$0"; exit 2 ;;
esac
echo "$(hostname): desktop $(systemctl is-active gdm || true), boots to $(systemctl get-default), $(free_gb) GB free (was $before)"
