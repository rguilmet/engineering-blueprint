# Style Guide: Linux SBC & systemd Daemons

**License:** `CC-BY-4.0` | **Reference Pattern:** `RTKBase` Raspberry Pi LoRa Pacing Gateway (`e220_pacer.py` + `e220-pacer.service`)

---

## 1. Environment & Secret Isolation
* **Never** embed credentials, NTRIP mountpoint passwords, MQTT keys, private callsigns, monument coordinates, or LAN/Tailscale IPs inside `.service` units or Python scripts.
* Load runtime environment overrides via `EnvironmentFile=-/etc/default/<svc>` inside the `.service` unit.
* Track only `<svc>.env.example` in Git using placeholder values and RFC 5737 documentation IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`).
* Provision `/etc/default/<svc>` on target hardware with `chmod 0640` (or `0600`) owned by `root:<svc-group>`, strictly outside Git.

## 2. Line Endings & Deployment Hygiene
* Enforce `LF` (`\n`) line endings on all `.py`, `.sh`, `.service`, `.env.example`, and `.md` files via `.gitattributes` (`text eol=lf`). Windows `CRLF` inside `.sh` scripts or systemd units causes silent `ExecStart` / shell failures on Linux.
* Deployment scripts (`deploy.sh`) MUST support `--dry-run`, validate prerequisites before modifying `/etc/systemd/system/`, never overwrite an existing `/etc/default/<svc>`, and run `systemctl daemon-reload` cleanly.

## 3. systemd Unit Hardening Checklist
* **Process Lifecycle:** Use `Type=simple` (or `Type=notify` when `sd_notify` is implemented), `Restart=on-failure` (or `Restart=always` with `RestartSec=3` for continuous field gateways), and explicit `PYTHONUNBUFFERED=1` / `python3 -u`.
* **Least Privilege:** Prefer a dedicated non-login service account (`User=<svc>`, `Group=<svc>`) with supplementary device groups (`SupplementaryGroups=dialout gpio`) and udev rules. Only run as `User=root` when vendor hardware drivers strictly require privileged sysfs/GPIO access, and document the justification in a comment above `User=`.
* **Sandboxing:** Enable `NoNewPrivileges=true`, `ProtectSystem=strict`, `PrivateTmp=true`, and explicit `ReadWritePaths=` for runtime state directories (e.g., `/run/<svc>` via `RuntimeDirectory=<svc>`).
* **Logging:** Send `StandardOutput=journal` and `StandardError=journal` using structured single-line records (`FICLOG L1` or JSON lines) so `journalctl -u <svc>` parses cleanly without external logrotate wrappers.

## 4. Atomic Runtime State & Crash Safety
Never overwrite a live status JSON or state file in place (`open(path, "w")`), because power loss or concurrent readers will observe truncated JSON. Always write atomically:

1. Write to a sibling temporary file in the same directory (`<path>.tmp.<pid>`).
2. Flush and call `os.fsync(fd)`.
3. Close the file descriptor and swap atomically via `os.replace(tmp_path, target_path)`.

## 5. Hardware-Free `--self-test` & `--dry-run`
Developer laptops and CI runners lack `/dev/ttyAMA0`, `/dev/spidev*`, and Raspberry Pi BCM GPIO pins. Every Linux SBC daemon MUST implement:
* **`--self-test`:** Exercises configuration parsing, `FICLOG L1` record formatting/redaction, and atomic state file generation inside a temporary directory with mocked/no-op transport -- exiting `0` on `[PASS]`.
* **`--dry-run`:** Validates CLI flags, environment config, and resolved serial/TCP targets without opening hardware devices or mutating system state.
* **Signal Handling:** Catch `SIGTERM` and `SIGINT` to flush final state, release serial/GPIO handles cleanly, and exit `0`.
