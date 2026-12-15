# Pattern: `FICLOG L1` Observability & Three-Layer Device Life

**License:** `CC-BY-4.0` | **Authoritative Spec:** [`Field_Instrument_Core/docs/fic_observability_remote_control.md`](https://github.com/rguilmet/field-instrument-core/blob/main/docs/fic_observability_remote_control.md)

---

## 1. Problem & Constraints
Field instruments running on ESP32-S3 (`<= 1.4 KB` static `DRAM0` budget for logging) and Linux SBC edge gateways face three chronic failure modes:
* Raw `printf()` spam floods UART/SD cards and hides boot faults or rare I2C lockups.
* Early-boot crashes happen before I2C, RTC, SD, or `settings.json` are initialized.
* Local timezone offsets change across travel and DST transitions, corrupting offline log correlation.

## 2. Three-Class Data Model

| Class | Record Types | Retention & Storage | Purpose |
| :--- | :--- | :--- | :--- |
| **Structured Logs** | `HDR`, `LIFE`, `FLT`, `EVT`, `CMD`, `DBG`, `RAW` | `32 KB` PSRAM ring (`LOGDUMP`) + rotating MicroSD `session_*.txt` (`2 MB x 20`) + permanent `/logs/lifecycle.txt` | Deterministic incident triage & audit trail |
| **Aggregated KPIs** | `AGG` | Periodic `FicStatAgg_t` window summaries (`min`, `max`, `mean`, `stddev`, `count`) | Long-duration health/drift trends (`dram`, `i2c0_err`) |
| **Transient Streams** | N/A | Never dumped raw at `>= 10 Hz` into system logs | High-rate UI feeds, measurement CSVs, NMEA/IMU telemetry |

## 3. Canonical UTC & Two-Stage Boot Reconstruction
1. **Strict UTC Everywhere Internally:** Hardware RTC (`PCF85063`), POSIX clock, NTP/GNSS sync, logs, and measurement CSVs operate strictly in UTC. Local wall-clock display applies `minutesOffsetToUTC`.
2. **Stage 1 (`fic_log_ctrl_early_init()`):** Invoked at line 1 of `setup()`. Buffers `L1` records in PSRAM using `ts_utc = BOOT+SSSSS.mmms` and `utcOff = UNK`.
3. **Stage 2 (`fic_log_ctrl_note_clock_sync()` + `fic_log_ctrl_activate_sd()`):** Once RTC/NTP/GNSS syncs and SD mounts, emits an `HDR` `BOOT_SYNC` anchor carrying both `ts_utc` and `up_ms` and drains buffered early-boot records. Playback tools reconstruct exact UTC timestamps retroactively.

## 4. `FICLOG L1` Wire & Storage Record Format
Pure 7-bit ASCII, single newline-terminated, **10 pipe-delimited fields** (`split("|", 9)`):

```text
L1|<seq>|<ts_utc>|<utcOff>|<app>|<fw>|<rec_type>|<lvl>|<cat>|<payload>
```

* **`payload`:** `;`-delimited `k=v` pairs (stray `|` -> `/`, `;` -> `,`, CR/LF -> space, non-ASCII -> `?`).
* **Automatic Redaction:** Keys containing `pass`, `pwd`, `token`, `secret`, or `key` (excluding `hotkey`/`key_id`) automatically redact values to `***`.
* **Zero-Stack PSRAM Scratch (`vwrite_raw`):** All `printf` wrappers forward `va_list` directly to `fic_log_ctrl_vwrite_raw(fmt, args)` using a single `log_mux`-guarded PSRAM scratch buffer (`0 B` caller stack allocation), preventing stack canary panics on compact ESP-IDF event tasks.
* **Backpressure & Protection:** Never run continuous session logging on internal `FFat`. Pause SD logging if free space drops `< 64 MB`. Shed `DBG`/`RAW` first when the PSRAM SD ring exceeds `75%`, preserving `LIFE`, `FLT`, `EVT`, `AGG`, and `CMD`. Auto-expire elevated `DBG`/`TRACE` leases after `300 s`.

## 5. Three-Layer Birth & Life Record (`fic_device_life`)

```mermaid
flowchart LR
    EFUSE["EFUSE Read-Only MAC (device_id)"] --> NVS["NVS Wear-Leveled Ledger (fic_life ~96 B)"]
    RTC["RTC_NOINIT_ATTR Breadcrumb (~64 B RAM)"] -->|"Rolled on Clean Boot / Save / Reboot"| NVS
    NVS -->|"Emits LIFE Events"| SD["Permanent SD /logs/lifecycle.txt"]
```

* **Layer 1 -- Factory Identity:** Uppercase 12-hex `device_id` from read-only `EFUSE_BLK1` MAC.
* **Layer 2 -- Wear-Leveled NVS (`fic_life`):** Tracks `boot_count`, `abnormal_reset_count`, `total_uptime_min`, `fw_update_count`, `last_fw_ver`, `cal_count`, and `i2c_present_mask`.
* **Layer 3 -- RGB-Safe `RTC_NOINIT_ATTR` Breadcrumb:** Tracks `session_uptime_s`, `last_tile`, `min_dram_free`, and `last_phase` strictly in RAM while RGB/QSPI displays run (`fic_device_life_set_defer_nvs(true)` avoids NVS SPI Flash stalls), rolling into NVS cleanly at boot before display init.

## 6. Verification Checklist
* `BOOT_SYNC`, `LIFE`, and `HEALTH` lines parse cleanly as 10-field `L1|` records.
* Passing a test key `remote_cmd_token=secret123` logs `remote_cmd_token=***`.
* Continuous logging writes only to MicroSD (`SD_MMC`/`SD`), never `FFat`.
* Simulated brownout/reboot increments `abnormal_reset_count` and preserves `last_phase` + `last_tile`.
