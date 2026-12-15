# Pattern: Transport-Agnostic Command Router, Virtual UI Sim & `REM` Consent

**License:** `CC-BY-4.0` | **Authoritative Spec:** [`Field_Instrument_Core/docs/fic_observability_remote_control.md`](https://github.com/rguilmet/field-instrument-core/blob/main/docs/fic_observability_remote_control.md)

---

## 1. Problem & Constraints
During bench bring-up and regression testing, engineers and AI agents need deterministic remote inspection and UI automation without duplicating command parsers across USB-CDC Serial, Wi-Fi HTTP, and BLE, and without silently exposing physical hardware to unauthorized network commands.

## 2. Architecture: Single Entrypoint (`fic_cmd_execute()`)

```mermaid
flowchart LR
    SER["USB-CDC Serial (Always On)"] -->|"src=SER"| ROUTER["fic_cmd_execute (cid + CMD audit)"]
    HTTP["Wi-Fi HTTP POST /api/cmd (Portal Armed)"] -->|"src=HTTP + X-FIC-Token"| ROUTER
    BLE["BLE FICP 0x40 (Reserved)"] -->|"src=BLE"| ROUTER
    ROUTER --> CORE["Core Commands (HEALTH, LIFE, LOGDUMP, SHOT)"]
    ROUTER --> EXT["Instrument Extensions (Flash Registry)"]
    ROUTER --> UISIM["fic_ui_sim (UI TILE / ACT / TAP / SWIPE)"]
```

### Core Guarantees
* **Unified Dispatch:** Every transport calls `fic_cmd_execute()`, which assigns a monotonic correlation ID `cid` and logs an `L1` `CMD` audit line (`cid`, `src`, `cmd`, `res=OK|ERR`).
* **Standard Core Surface:** `HELP`, `PING`, `VER`, `HEALTH` (JSON), `LIFE` (JSON), `STACK`, `I2C [SCAN|RECOVER]`, `LOGCFG`, `LOGDUMP [n]`, `UI LIST`, `UI TILE <idx>`, `UI ACT <name> [arg]`, `UI TAP <x> <y> [hold_ms]`, `UI SWIPE <x1> <y1> <x2> <y2> [ms]`, `SHOT`, `LS`, `REBOOT`.
* **Flash-Resident Extensions:** Instrument-specific commands register via `fic_cmd_register_ext()` without bloating `DRAM0`.

## 3. Virtual UI & Input Injection (`fic_ui_sim`)
* **Logical Actions (`UI ACT`):** Instruments register named actions (`fic_ui_sim_register_actions()`) bound to real domain handlers so automation tests real state transitions rather than brittle pixel coordinates alone.
* **Touch Injection (`UI TAP`, `UI SWIPE`):** Queues synthetic pointer events consumed cleanly by `fic_ui_sim_poll_touch()` inside the `fic_lvgl_port` LVGL touch read callback (never mutating LVGL widgets directly from Serial or HTTP threads).
* **Deterministic UI Walks:** Automated bench scripts (`fic_debug_cli.py ui-walk`) cycle through tiles, trigger actions, capture lock-free screenshots (`SHOT`), and check `HEALTH` / `dram_free` deltas.

## 4. Physical-Consent Security Gate & Magenta `REM` Indicator
Remote diagnostics and remote actuation follow strict privilege separation:
1. **Read-Only Telemetry (`GET /api/info`, `/api/health`, `/api/logs`):** Available whenever the operator explicitly starts the Web Portal (enforcing `X-FIC-Token` when `remote_cmd_token` is configured).
2. **Mutating Control (`POST /api/cmd`):**
   * Requires **both** the user-started Web Portal active **and** persisted `"remote_cmd_enabled": true` in `settings.json` (returns `HTTP 403` otherwise).
   * Enforces constant-time `X-FIC-Token` verification when non-empty (`HTTP 401` on mismatch).
3. **Mandatory On-Screen `REM` Indicator:** Whenever `fic_web_portal_is_remote_cmd_armed()` is `true`, the instrument MUST render:
   * A **magenta (`#E040FB`) `REM` pill** in the status bar (flashing briefly on incoming command RX).
   * A **`2 px` magenta (`#E040FB`) perimeter frame** on the LVGL top layer so no operator can overlook an armed remote-control session.

## 5. Verification Checklist
* `POST /api/cmd` returns `HTTP 403` when `remote_cmd_enabled` is `false`, and `HTTP 401` when `X-FIC-Token` is invalid.
* Arming remote control visibly renders the `#E040FB` `REM` pill and `2 px` border across active screens.
* `UI LIST`, `UI TILE`, `UI ACT`, and `SHOT` execute cleanly via `fic_debug_cli.py` with zero LVGL lock violations.
