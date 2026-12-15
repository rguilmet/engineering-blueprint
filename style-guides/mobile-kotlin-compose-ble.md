# Style Guide: Mobile Companion (Kotlin / Jetpack Compose / BLE)

**License:** `CC-BY-4.0` | **Reference Implementation:** `RTK-Rover-Mobile` (`:fic-ble-sdk` + `:app`)

---

## 1. Multi-Module Architecture (`:fic-ble-sdk` vs. `:app`)
Never couple BLE GATT framing, CRC validation, or state-revision synchronization inside Jetpack Compose screens or instrument-specific ViewModels. Split every Android companion into two clean Gradle modules:
* **`:fic-ble-sdk` (Reusable Protocol Library):** Pure FICP `0xAA 0x55` + `CRC-16/CCITT-FALSE` frame codec, `MTU 517` negotiation, Foreground Service BLE transport, `< 1.5 s` auto-reconnect, `1 Hz` heartbeat sender, `FicStateStore`, `FicFileTransferClient`, and `FicStreamChannel`.
* **`:app` (Instrument Experience):** Instrument-specific Compose UI screens, offline GIS/parcel overlays, NTRIP/cloud casters, voice TTS, and `0x80..0xFF` extension encoders.

## 2. BLE Lifecycle & `FICP` Transport Contract
* **Foreground Service:** Run active BLE connections inside an Android Foreground Service (`connectedDevice`) so screen-off field surveys and cellular NTRIP streams are not throttled by Doze mode.
* **Startup Sequence:** Connect GATT -> request `MTU 517` (`<= 509 B` payload) -> send `MSG_SYS_HELLO` -> await `MSG_SYS_CAPS` -> request `MSG_STATE_SNAPSHOT_REQ` -> sync clock via `MSG_SYS_RTC_SET`.
* **Channel Isolation:** Route high-rate raw binary streams (e.g., `RTCM3 0xD3`) over `STREAM_RX`/`STREAM_TX` (`Write No Response`), keeping `CTRL_RX`/`CTRL_TX` isolated for framed RPCs and `MSG_CONFIG_UPDATE`.
* **BLE <-> Wi-Fi Mutual Exclusion Awareness:** When the instrument starts its Wi-Fi Web Portal, NimBLE tears down cleanly. Detect intentional `radio_switch` / disconnect events without aggressively looping reconnect storms against a disabled radio.

## 3. Device-Authoritative Unidirectional State
* **Single Source of Truth:** The physical instrument owns persisted settings, calibration, and recording locks. Expose immutable state in the SDK via `StateFlow<FicInstrumentSnapshot>`.
* **Optimistic Revision Guard (`state_rev`):** Include `base_rev` on `MSG_CONFIG_UPDATE`. On `ERR_REV_CONFLICT` (`NACK 4`) or any skipped integer in `state_rev`, automatically issue `MSG_STATE_SNAPSHOT_REQ` to re-synchronize.
* **Immediate Local Reclaim Respect:** When `MSG_CONTROL_MODE_EVENT` reports `"origin": "local_reclaim"` or `"watchdog_timeout"`, immediately transition the mobile UI out of `slave_dimmed` and NEVER automatically re-assert remote control without explicit operator action.

## 4. Field UX & Security Hygiene
* **100% Additive Companion:** Assume BLE can drop behind trees, hills, or pocket interference at any moment; never leave the instrument stranded in a unusable state.
* **Daylight-Readable UI:** Support high-contrast sunlight themes, large touch targets (`>= 48 dp`), and offline-cached maps/waypoints for zero-signal field sites.
* **Secret Isolation:** Exclude `google-services.json`, API keys, NTRIP credentials, and `local.properties` from Git via `.gitignore` and `check_secrets.py v2.0.0`. Store user caster passwords strictly in Android EncryptedSharedPreferences / Keystore.
