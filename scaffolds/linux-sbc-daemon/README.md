# Linux SBC systemd Daemon Scaffold

**License:** `MIT` | **Style Guide:** [`../../style-guides/linux-sbc-systemd.md`](../../style-guides/linux-sbc-systemd.md)

Starter pattern for Raspberry Pi / Linux SBC edge gateways and hardware pacing daemons.

## Contents
* `daemon_template.py` -- Stdlib-only Python 3 daemon with `FICLOG L1` structured logging, secret redaction, atomic `.tmp -> os.replace()` state writes, `--dry-run`, and hardware-free `--self-test`
* `instrument-daemon.service` -- Hardened `systemd` unit reading `EnvironmentFile=-/etc/default/instrument-daemon`
* `instrument-daemon.env.example` -- Sanitized environment template using RFC 5737 `192.0.2.10`
* `deploy.sh` -- LF-enforced installation script supporting `--dry-run`

## Verification (Hardware-Free)
```powershell
python daemon_template.py --self-test
python daemon_template.py --dry-run
```
