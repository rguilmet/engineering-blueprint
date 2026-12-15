# Style Guide: Embedded C/C++17 (ESP32-S3 / FreeRTOS / LVGL v9)

**License:** `CC-BY-4.0` | **Target Platform:** Arduino-ESP32 `3.3.x` (`ESP32-S3`, `qio_opi` Octal PSRAM) + `Field_Instrument_Core`

---

## 1. Shared Core Ownership
* Consume `<Field_Instrument_Core.h>` and `<boards/waveshare_s3_*.h>` for shared BSP, PMIC, RTC, I2C recovery, LVGL port, storage, Web Portal, BLE `FICP`, and `FICLOG`.
* Never copy shared core `.c`/`.cpp`/`.h` drivers into instrument repositories.
* Keep instrument `.ino`/`.cpp` files focused on domain sensors, calibration math, and domain UI tiles.

## 2. Internal `DRAM0` Conservation (`<= 25%` / `< 80 KB`)
Arduino-ESP32 `3.3.x` prebuilds with `CONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL = 4096`, `CONFIG_SPIRAM_MALLOC_RESERVE_INTERNAL = 0`, and `EXT_RAM_BSS_ATTR` disabled. Any standard `malloc()` or `new` `<= 4096 B` allocates from scarce internal `DRAM0`.

Wi-Fi (`esp_wifi_init()`) and NimBLE require `>= 65-80 KB` contiguous internal DMA SRAM; exhaustion fails silently under `DebugLevel=none`.

**Mandatory Rules:**
1. Keep static `.bss` + `.data` `<= 25%` (`< 80 KB`) of `DRAM0`.
2. Allocate every non-DMA buffer, ring, table, or cache `>= 1 KB` explicitly in Octal PSRAM via `heap_caps_malloc(bytes, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT)`.
3. Wrap bulk LVGL widget/screen construction in `setup()` with:
   ```cpp
   heap_caps_malloc_extmem_enable(64);
   build_ui();
   heap_caps_malloc_extmem_enable(4096); // Restore immediately for DMA drivers
   ```
4. Verify `[MEM] Post-Setup Heap` internal free (`>= 150 KB`) and largest contiguous block (`>= 65-80 KB`) in boot logs.
5. Enforce BLE <-> Wi-Fi mutual exclusion (`fic_web_portal_start()` tears down NimBLE before `WiFi.mode()`).

## 3. FreeRTOS Dual-Core & Mutex Contract

| Core | Macro | Priority | Owner / Workload |
| :---: | :--- | :---: | :--- |
| **0** | `FIC_CORE_ACQ` | `2` (`FIC_PRIO_UI_FEED`) | Wireless stacks (Wi-Fi/NimBLE) and high-rate sensor/GNSS/radio acquisition |
| **1** | `FIC_CORE_UI` | `4` (`FIC_PRIO_AUDIO`) | Real-time I2S audio (`ES8311` / `ES7210`) |
| **1** | `FIC_CORE_UI` | `3` (`FIC_PRIO_LVGL`) | LVGL `lv_timer_handler()` and display flush |
| **1** | `FIC_CORE_UI` | `2` (`FIC_PRIO_UI_FEED`) | UI state feed / staging snapshot updates |
| **1** | `FIC_CORE_UI` | `1` (`FIC_PRIO_BACKGROUND`) | Arduino `loop()`: Flash/`FFat`, SD writes under `fs_mux`, `5 s` debounced settings save, HTTP polling |

* **Zero Flash/SD on UI or Radio Tasks:** Never call `save_settings()`, `FFat`, or uncached SD writes inside LVGL callbacks, NimBLE callbacks, or Core 0 acquisition tasks.
* **Lock Discipline:** Never touch LVGL widgets outside `lv_timer_handler()` without `fic_lvgl_lock()`. Never perform I2C transactions while holding `fic_lvgl_lock()`.
* **Zero-Stack Logging:** Route all `printf` wrappers through `fic_log_ctrl_vwrite_raw(fmt, args)` (never allocate `256-512 B` `char[]` buffers on compact ESP-IDF event stacks).

## 4. I2C, LVGL & Numerical Invariants
* **I2C Bus Safety:** Never mix Arduino `Wire` on `I2C_NUM_0`. Always acquire the bus handle via `fic_i2c_*_ptr_port()` strictly inside `fic_i2c_lock_port()`, and run the 18-clock open-drain `SCL` bus-clear sequence before `i2c_new_master_bus()`.
* **`LV_USE_FLOAT = 0`:** Never pass `%f` to `lv_label_set_text_fmt()`. Format floats with `snprintf()` into a small stack buffer and call `lv_label_set_text()`.
* **Geodesy & Sensor Precision:** Keep WGS84 latitude, longitude, and coordinate transforms in 64-bit IEEE-754 `double` (`float` truncates sub-meter precision).
* **Lock-Free Screenshots:** Trigger screenshots from `loop()` via the `fic_lvgl_port` handshake and write chunked BMPs via `fic_screenshot` under `fs_mux`; never call `lv_snapshot_take()` from `loop()`.

## 5. Code Hygiene, Warnings & CI Funnel
* **Pure 7-Bit ASCII:** No UTF-8 arrows, em-dashes, or degree symbols in UI strings, serial logs, or source comments (`deg`, `+/-`, `->`, `<=`, `>=`).
* **Zero Compiler Warnings:** Compile with `--warnings default` and verify `0` warnings. Under C++20/strict flags, avoid `x++` or `x += 1` on `volatile` variables (`-Wvolatile`); use `x = x + 1`.
* **Modularity:** Target `<= 800` lines per `.cpp`/`.h` module; split distinct responsibilities cleanly.
* **2-Stage CI Funnel:** Run fast host unit tests and `xtensa-esp32s3-elf-g++ -fsyntax-only` checks (`run_tests.py`) plus single-target `ci_compile_all.ps1 -Target <Target>` during active development; reserve `-Target All -Force` for shared-core edits and release sign-off.
