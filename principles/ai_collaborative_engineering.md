# Guiding Principles: AI-Collaborative Cyber-Physical Engineering

**License:** `CC-BY-4.0` | **Author:** Roland Guilmet (`rguilmet`)

This playbook treats AI coding agents and human engineers as a single disciplined team operating across firmware, Linux gateways, mobile companions, cloud edge proxies, and physical hardware. Every rule below exists to prevent silent failures across physical, RF, memory, and security boundaries.

---

## 1. Glass-Box Observability
Never deploy a black-box instrument or daemon. Every tier MUST expose deterministic, machine-readable diagnostics without attaching a debugger:
* **Embedded MCU:** `HEALTH` and `LIFE` JSON commands, `FICLOG L1` structured logs, and `fic_ui_sim` virtual UI/input injection (`UI LIST`, `UI TILE`, `UI ACT`, `UI TAP`, `UI SWIPE`, `SHOT`).
* **Linux SBC Daemons:** Structured `journald` / `FICLOG L1` logs, atomic state snapshots, and hardware-free `--self-test` + `--dry-run` modes.
* **Mobile & Web:** Unidirectional `StateFlow` / MVC state stores, offline fixture simulations, and a single-command `verify` gate.

## 2. Verify at Physical and Binary Boundaries
Simulators and unit tests catch logic bugs, not hardware reality. Verify critical invariants at the physical boundary:
* Check ESP32-S3 static `DRAM0` (`<= 25%`) and post-setup heap/largest contiguous block (`>= 150 KB` / `>= 65-80 KB`) in real serial logs.
* Validate UART/I2C/LoRa timing with logic analyzers, wiretaps, and soak tests rather than assuming datasheet defaults (e.g., E220 AUX pin settling or I2C bus lockups needing 18-clock SCL recovery).
* Run `0.0000 mm^3` boolean hardware interference checks and visual PNG renders on every mechanical CAD revision.

## 3. Single-Source-of-Truth (SSOT) Datums
* **Shared Core Library:** Common ESP32-S3 BSP, I2C recovery, LVGL port, web portal, BLE `FICP`, and `FICLOG` live once in `Field_Instrument_Core` -- never duplicated across instrument repos.
* **Live Protocol & API Docs:** Wire byte tables and C/C++ API signatures live in `Field_Instrument_Core/docs/`; this playbook documents portable architectural invariants and cross-references them.
* **Vendor Reference Isolation:** Third-party datasheets and app notes live once in `Field_Instrument_Reference`, paired with authored `2-4 KB` Markdown register/errata digests in the core repo.
* **CAD Datums:** Fastener coordinates, PCB mounting holes, and cutout dimensions derive from shared parametric constants across `CadQuery` and `OpenSCAD`.

## 4. Strict Code, Data & Secret Isolation
* Never commit credentials, PII, private radio callsigns, home coordinates, private LAN/Tailscale IPs, or local user paths (`C:\Users\<user>\...`).
* Keep real station configs in private sibling repos, `.secrets.local`, `.env`, `.dev.vars`, or `/etc/default/<svc>` outside Git.
* Public repositories carry only sanitized `*.example` files and RFC 5737 documentation IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`), enforced by `scripts/check_secrets.py v2.0.0` via `.git/hooks/pre-push`.

## 5. 3-Layer AI Customization & Context Discipline

| Layer | Location | Token Budget Behavior | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Global Personal Plugin** | `<USER_HOME>/.gemini/config/plugins/` | Slim `rules/AGENTS.md` (`~2-3 KB`) always on; `skills/` loaded on demand | Universal engineering, SemVer, release, CAD, and triage workflows |
| **2. Domain / Repo Rules** | `<Repo>/AGENTS.md` or `GEMINI.md` | Active only inside matching repository trees | Stack invariants (e.g., ESP32-S3 `DRAM0` rules) or instrument math (e.g., 64-bit geodesy) |
| **3. Ephemeral Repo Context** | `<Repo>/.agents/` (`.gitignore`'d) | Loaded manually at session start/handoff | Live `session_handoff.md`, `hyper-context-anchor.md`, `metrics/` |

**Execution Hygiene:**
* **Bounded Context:** Search symbols first, read targeted line ranges, and never load multi-MB logs, datasheets, or raw `.step`/`.stl`/`.dxf` meshes into context.
* **Zero Truncation:** Never emit `// ...` placeholders in code edits; preserve existing comments and safety checks.
* **2-Strike Escalation:** After two failed attempts on the same build, test, or architectural constraint, halt iterative patching, re-evaluate root cause, or escalate via `enter_plan_mode`.
