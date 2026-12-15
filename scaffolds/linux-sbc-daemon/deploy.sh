#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
if [ "${1:-}" = "--dry-run" ]; then
    DRY_RUN=1
fi

run_cmd() {
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[DRY-RUN] $*"
    else
        "$@"
    fi
}

echo "=== deploy.sh (instrument-daemon) ==="
python3 daemon_template.py --self-test

run_cmd sudo install -m 0755 daemon_template.py /usr/local/bin/daemon_template.py
run_cmd sudo install -m 0644 instrument-daemon.service /etc/systemd/system/instrument-daemon.service

if [ ! -f /etc/default/instrument-daemon ]; then
    echo "[WARN] /etc/default/instrument-daemon missing; copy instrument-daemon.env.example manually and set real values."
fi

run_cmd sudo systemctl daemon-reload
run_cmd sudo systemctl enable instrument-daemon.service
run_cmd sudo systemctl restart instrument-daemon.service
echo "[OK] Deployment step complete."
