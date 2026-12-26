# Changelog

All notable changes to `engineering-blueprint` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-26

### Added
- `style-guides/powershell-tooling.md`: PowerShell 5.1/7.x scripting standard applying to project tools, reusable utilities, and throwaway one-offs (mandatory `$ScriptName` + SemVer `$ScriptVersion`, Start/End timestamp/duration/host/PS banner, dual console + `.\results\` session log, 3-tier script placement, Reuse-Before-Write gate, 2-Use OR Functional-Evolution promotion rule, `-LiteralPath` safety, and AST parse gate).

### Changed
- `scripts/verify_blueprint.py v1.0.1`: Added `style-guides/powershell-tooling.md` to `REQUIRED_PATHS`.
- Updated `README.md` (`v1.1.0`) Repository Map.

## [1.0.0] - 2026-12-15

### Added
- Initial public release of the 5-tier Cyber-Physical, Cloud & Open-Source Engineering Playbook.
- Guiding principles (`principles/ai_collaborative_engineering.md`) covering Glass-Box observability, physical/binary boundary verification, single-source-of-truth datums, 3-layer AI rule hierarchy, and secret isolation.
- Six multi-domain style guides (`style-guides/`): Embedded C/C++17 (`ESP32-S3`/FreeRTOS/LVGL), Linux SBC `systemd` daemon, Python 3 tooling, Mobile Kotlin/Compose/BLE, Web/Cloud TypeScript/Vite (with JS ESM guidance), and Electrical/Mechanical co-design.
- Five reusable design pattern documents (`patterns/`): `FICLOG L1` + `fic_device_life`, dual-transport command router + `fic_ui_sim` + `REM` consent indicator, lock-free cross-core & FS handshakes, dual-layer `FIC_APP_TAG` + signed WAN OTA, and `FICP` binary BLE framing.
- IoT-to-Cloud Zero-Trust & FinOps Cybersecurity Architecture guide (`security/iot-cloud-zero-trust-finops.md`).
- Open-Source Licensing & Creator Recognition rubric and templates (`licensing/oss-licensing-and-attribution.md` and `licensing/templates/`).
- Four copy-ready starter scaffolds (`scaffolds/`): Embedded ESP32-S3 (`Field_Instrument_Core`), Linux SBC `systemd` daemon, Android Companion (`fic-ble-sdk`), and Web/Cloud TypeScript + Vite + Cloudflare Worker edge proxy.
- Automated verification suite (`scripts/verify_blueprint.py`) and synced `scripts/check_secrets.py v2.0.0` + `scripts/install_git_hooks.py v1.2.0`.
