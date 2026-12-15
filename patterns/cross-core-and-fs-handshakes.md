# Pattern: Lock-Free Cross-Core, Screenshot & Filesystem Handshakes

**License:** `CC-BY-4.0` | **Target Runtime:** ESP32-S3 Dual-Core FreeRTOS + `Field_Instrument_Core`

---

## 1. Problem & Constraints
On ESP32-S3 systems with QSPI/RGB displays, MicroSD cards, internal `FFat`, I2C sensors, and dual wireless stacks, naive mutex sharing causes hard deadlocks, I2C starvation, or display watchdog resets:
* Holding the LVGL mutex across an I2C read freezes UI rendering if a sensor stalls.
* Writing Flash (`FFat`) or MicroSD inside an LVGL callback, NimBLE callback, or `lv_snapshot_take()` inside `loop()` causes cache-disable stalls or framebuffer corruption.
* Running NimBLE and Wi-Fi HTTP simultaneously exhausts contiguous internal `DRAM0` (`< 65 KB` remaining).

## 2. Core Isolation & Lock Ordering Contract

```mermaid
flowchart TB
    subgraph C0["Core 0: FIC_CORE_ACQ"]
        RAD["Wi-Fi / NimBLE Stacks"]
        SENS["GNSS / LoRa / Sensor Acquisition"]
    end
    subgraph SNAP["Lock-Free / Bounded Staging"]
        DBL["Atomic / Mutex-Short Telemetry Snapshot"]
        RING["PSRAM Log & RX Rings"]
    end
    subgraph C1["Core 1: FIC_CORE_UI"]
        AUD["Prio 4: I2S Audio"]
        LVGL["Prio 3: LVGL Render & Touch"]
        FEED["Prio 2: UI Feed"]
        LOOP["Prio 1: loop() FS Owner (fs_mux)"]
    end
    SENS --> DBL
    RAD --> RING
    DBL --> FEED
    FEED --> LVGL
    LVGL -->|"Handshake Buffer Copy"| LOOP
    RING -->|"Chunked Drain"| LOOP
```

### Non-Negotiable Rules
1. **Strict Lock Hierarchy (Never Nest I2C Inside LVGL):**
   * Acquire `fic_i2c_lock_port()` solely around short bus transactions; release before updating UI state.
   * Never call `fic_i2c_*` while holding `fic_lvgl_lock()`.
2. **Single Filesystem Owner (`loop()` + `fs_mux`):**
   * All `FFat` (`settings.json` saves) and MicroSD file creation/rotation/deletion run on Core 1 Priority-1 `loop()` serialized under `fs_mux`.
   * Settings changes from UI or `MSG_CONFIG_UPDATE` set a dirty flag (`5 s` debounce) and persist via `fic_json_write_atomic()` (`write .tmp -> flush -> rename`).
3. **Lock-Free Screenshot Handshake (`fic_screenshot`):**
   * `loop()` sets a screenshot request flag and waits with timeout.
   * The LVGL render loop on Core 1 copies the active framebuffer into a pre-allocated **PSRAM** staging buffer inside its normal render context and signals completion.
   * `loop()` writes the `.bmp` chunks to `SD` or `FFat` under `fs_mux`. Never call `lv_snapshot_take()` directly from `loop()`.
4. **Radio Mutual Exclusion (BLE <-> Wi-Fi):**
   * `fic_web_portal_start()` checks `fic_ble_companion_is_active()`, cleanly notifies/disconnects any BLE peer, and runs `fic_ble_companion_stop()` to reclaim `~35-55 KB` internal `DRAM0` before `WiFi.mode()`.
   * `fic_web_portal_stop()` automatically restores BLE companion mode if configured enabled.

## 3. Verification Checklist
* `[MEM] Post-Setup Heap` reports `>= 150 KB` internal free and `>= 65-80 KB` largest contiguous block across BLE <-> Wi-Fi start/stop cycles.
* Triggering `SHOT` during active `10 Hz` sensor updates produces a valid `.bmp` with zero visual tearing or watchdog panics.
* Changing a setting via touchscreen or `CONFIG_UPDATE` persists cleanly after the `5 s` debounce without blocking LVGL frame pacing.
