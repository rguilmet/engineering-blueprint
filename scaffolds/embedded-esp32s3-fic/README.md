# Embedded ESP32-S3 Instrument Scaffold (`Field_Instrument_Core`)

**License:** `MIT` | **Style Guide:** [`../../style-guides/embedded-esp32s3-cpp17.md`](../../style-guides/embedded-esp32s3-cpp17.md)

A minimal, production-aligned starter skeleton for ESP32-S3 field instruments built on `Field_Instrument_Core` and Waveshare ESP32-S3 touch displays (`qio_opi` Octal PSRAM, 16 MB Flash).

## Contents
* `app_instrument.ino` -- Dual-core FreeRTOS / `FICLOG L1` / `fic_device_life` / scoped PSRAM LVGL skeleton
* `lv_conf.h` -- LVGL v9 configuration (`LV_USE_FLOAT 0`, `LV_MEM_CUSTOM 1`)
* `partitions.csv` -- 16 MB dual-OTA (`app0` / `app1`) + `ffat` partition table
* `examples/settings.sample.json` -- Sanitized default settings (`remote_cmd_enabled: false`, `Your_SSID`)
* `CITATION.cff`, `CHANGELOG.md`, `CONTRIBUTING.md`, `.gitignore`, `.gitattributes`

## Quickstart
1. Copy this directory into your Arduino sketchbook `<InstrumentName>/`.
2. Rename `app_instrument.ino` to `<InstrumentName>.ino` and select your board header (`<boards/waveshare_s3_35b.h>`, etc.).
3. Set `APP_ID`, `FW_SEMVER`, and `FIC_DEFINE_OTA_TAG(...)` to unique instrument identifiers.
4. Compile with `arduino-cli` (`--warnings default`) and verify `0` warnings and static `DRAM0 <= 25%` (`< 80 KB`).
5. Inspect `[MEM] Post-Setup Heap` in serial output (`>= 150 KB` internal free, `>= 65-80 KB` largest contiguous block).
