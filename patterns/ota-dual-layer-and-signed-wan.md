# Pattern: Dual-Layer LAN OTA & Signed WAN OTA

**License:** `CC-BY-4.0` | **Reference:** `Field_Instrument_Core` (`POST /api/ota` + `fic_ota_push.py`)

---

## 1. Problem & Constraints
Over-the-air updates on cyber-physical field hardware carry two major risks:
* **Cross-Instrument Brick Risk:** Flashing an `RTK_Rover` `.bin` onto a `Magnetic_Field_Scanner` or `Differential_Pressure_Meter` on a multi-device bench.
* **WAN Supply-Chain / MITM Risk:** When moving beyond operator-initiated local Wi-Fi AP/LAN OTA to internet-connected updates, unauthenticated HTTP or unsigned images risk remote code execution or boot loops.

## 2. Layer 1: Local LAN Streaming OTA (`POST /api/ota`)
Used on operator-started `fic_web_portal` sessions (`http://<mdns>.local/api/ota`):

1. **HTTP Access & Lock Gates:**
   * `HTTP 403`: OTA tag macro (`FIC_DEFINE_OTA_TAG`) not configured by the firmware.
   * `HTTP 401`: `remote_cmd_token` is configured and `X-FIC-Token` header is missing or mismatched.
   * `HTTP 423`: Instrument is write-locked (active field recording, survey averaging, or calibration in progress).
2. **Dual-Layer Binary Validation (Streaming, Zero Full-Image RAM Buffer):**
   * **Header Check:** First chunk MUST match ESP32 image magic (`0xE9`) and `esp_app_desc_t` magic (`0xABCD5432`).
   * **Incremental `FIC_APP_TAG` Scanner:** `FicOtaTagScanner_t` scans the incoming byte stream incrementally for the firmware's embedded `FIC_DEFINE_OTA_TAG(...)` signature (`app_tag` + target board), aborting `Update.abort()` immediately on mismatch before committing the partition.
3. **Storage Flush & Clean Reboot:**
   * `fic_web_portal_is_ota_active()` pauses background SD log flushes while writing flash.
   * On stream completion, firmware flushes pending `LIFE` / NVS records and schedules a `500 ms` deferred `ESP.restart()` so the HTTP `200 OK` JSON response reaches the client cleanly.

## 3. Layer 2: Signed WAN / Cloud OTA Extension
Any firmware pulling updates over public internet / WAN MUST add four cryptographic & rollback layers on top of the local dual-OTA partition scheme (`ota_0` / `ota_1`):

```mermaid
flowchart LR
    REL["CI Release Build"] -->|"Sign Hash + Metadata"| MAN["Signed Manifest (Ed25519 / ECDSA P-256)"]
    DEV["ESP32-S3 Device"] -->|"TLS via esp_crt_bundle_attach"| CDN["Static CDN / R2 / Cloud Storage"]
    CDN -->|"1. Verify Signature with Pinned Public Key"| DEV
    DEV -->|"2. Check min_ver + app_tag + sha256"| FLASH["Write Inactive OTA Partition"]
    FLASH -->|"3. Reboot + Health Self-Test"| VALID["esp_ota_mark_app_valid_cancel_rollback()"]
```

1. **TLS Server Verification:** Always attach `esp_crt_bundle_attach` (ESP-IDF Mozilla CA bundle) or pinned root CAs. **Never** call `client.setInsecure()` in WAN OTA code.
2. **Signed Manifest (`Ed25519` or `ECDSA P-256`):** Firmware holds only the **public verification key** in flash and verifies a detached signature over canonical manifest JSON (`app_tag`, `version`, `min_ver`, `size`, `sha256`, `bin_url`).
3. **Anti-Rollback (`min_ver`):** Reject manifests whose monotonic security version is lower than the device's persisted `min_ver` (or ESP-IDF anti-rollback eFuse counter when enabled).
4. **Automatic Boot Rollback:** Enable `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`. Newly flashed firmware boots in `ESP_OTA_IMG_PENDING_VERIFY` state and calls `esp_ota_mark_app_valid_cancel_rollback()` **only** after passing post-boot DRAM0, I2C, and core init health checks; otherwise the bootloader automatically reverts to the previous working slot on watchdog/reset.

## 4. Verification Checklist
* Uploading a mismatched instrument `.bin` via `fic_ota_push.py` rejects cleanly without overwriting the active slot.
* Active recording state returns `HTTP 423` on `POST /api/ota`.
* Successful OTA increments `fw_update_count` in `fic_device_life`, logs `LIFE ev=FW_UPG`, and boots with `abn_n` unchanged (`0` unexpected resets).
