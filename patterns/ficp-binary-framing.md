# Pattern: `FICP` Binary BLE Framing & Control Handoff

**License:** `CC-BY-4.0` | **Authoritative Spec:** [`Field_Instrument_Core/docs/fic_companion_protocol.md`](https://github.com/rguilmet/field-instrument-core/blob/main/docs/fic_companion_protocol.md)

---

## 1. Problem & Constraints
Handheld field instruments pair an onboard QSPI touchscreen with an optional Android companion (`RTK-Rover-Mobile` / `fic-ble-sdk`). Ad-hoc ASCII BLE UART wrappers suffer from packet tearing, lack sequence correlation, choke when high-rate streams (`RTCM3 0xD3`) share a pipe with settings RPCs, and leave the instrument dimmed or locked if the phone drops out of range.

## 2. Dual-Pipe GATT Architecture (`MTU 517`)

| Characteristic | Direction | Format | Purpose |
| :--- | :--- | :--- | :--- |
| **`CTRL_RX`** | Mobile -> Device | `0xAA 0x55` FICP frame | Commands, `CONFIG_UPDATE`, heartbeats, file chunks |
| **`CTRL_TX`** | Device -> Mobile | `0xAA 0x55` FICP frame (`<= 509 B` preferred) | `ACK`/`NACK`, `STATE_SNAPSHOT`, `STATE_EVENT`, `5-20 Hz` binary telemetry (`0x81`) |
| **`STREAM_RX`** | Mobile -> Device | Raw unframed chunks | High-rate binary pass-through (e.g., NTRIP `RTCM3 0xD3`) |
| **`STREAM_TX`** | Device -> Mobile | Raw unframed chunks | Reserved high-rate instrument waveform/spectrum bursts |

* **Channel Isolation:** Separating `STREAM_RX` from `CTRL_RX` ensures cellular socket jitter or truncated `RTCM3` frames never corrupt `CONFIG_UPDATE` framing.
* **PSRAM Allocation:** Allocate RX reassembly (`>= 2048 B`), TX staging (`>= 2048 B`), and `STREAM_RX` rings (`>= 4096 B`) in Octal PSRAM (`MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT`).

## 3. `11-Byte` Wire Framing Envelope

```text
[ 0xAA, 0x55 | ver (1B) | msg_id (1B) | flags (1B) | seq (2B LE) | len (2B LE, <=1024) | payload (N B) | crc16 (2B LE) ]
```

* **`crc16`:** `CRC-16/CCITT-FALSE` (`poly = 0x1021`, `init = 0xFFFF`, no final XOR) computed across `ver` through end of `payload`.
* **Bounded State Machine:** Reject `ver != 0x01` or `payload_len > 1024` immediately and rescan for `[0xAA, 0x55]`.
* **Hybrid Payload Policy:** Compact JSON (`FLAG_IS_JSON = 1`) for `STATE_SNAPSHOT`, `CONFIG_UPDATE`, `STATE_EVENT`, and `CONTROL_MODE_SET` (reusing exact `settings.json` keys); packed Little-Endian binary (`FLAG_IS_JSON = 0`) for `1 Hz` heartbeats, file chunks, and `5-20 Hz` telemetry (`0x81`).

## 4. Device-Authoritative Sync & Watchdog Fail-Safe

```mermaid
sequenceDiagram
    participant Phone as "Android Companion (fic-ble-sdk)"
    participant Device as "ESP32-S3 Instrument (FICP)"

    Phone->>Device: "GATT Connect + MTU 517 + MSG_SYS_HELLO"
    Device-->>Phone: "MSG_SYS_CAPS (device_type, state_rev, features)"
    Phone->>Device: "MSG_STATE_SNAPSHOT_REQ"
    Device-->>Phone: "MSG_STATE_SNAPSHOT_RSP (state_rev=N, settings, runtime)"
    Phone->>Device: "MSG_CONTROL_MODE_SET (slave_dimmed, watchdog_ms=5000)"
    Device-->>Phone: "MSG_SYS_ACK (state_rev=N+1)"
    Note over Device: "Operator taps LOCAL CONTROL or 5s heartbeat times out"
    Device-->>Phone: "MSG_CONTROL_MODE_EVENT (standalone, origin=local_reclaim)"
```

### Safety Invariants
1. **100% Standalone Guarantee:** Instruments MUST boot and execute all primary measurement/logging workflows with zero companion present.
2. **Monotonic `state_rev`:** Any `MSG_CONFIG_UPDATE` checks `base_rev` (returning `NACK 4 ERR_REV_CONFLICT` if stale), applies validated values, triggers `5 s` debounced Core 1 persistence, and increments `state_rev`. Any local touchscreen edit immediately emits `MSG_STATE_EVENT` with the new `state_rev`.
3. **Instant Local Reclaim + `5 s` Watchdog:** Tapping `[LOCAL CONTROL]` on the instrument screen OR missing `MSG_SYS_HEARTBEAT` for `watchdog_ms` (`5000 ms` default) immediately exits `slave_dimmed`, restores backlight & local audio, preserves active SD recordings, and emits `MSG_CONTROL_MODE_EVENT`.

## 5. Verification Checklist
* Corrupted CRC or oversized `payload_len > 1024` resets parser cleanly with zero crash or memory leak.
* Switching a setting on the touchscreen updates the companion's `StateFlow` immediately via `MSG_STATE_EVENT`.
* Disconnecting BLE or killing the mobile app while in `slave_dimmed` restores full instrument backlight and standalone control within `<= 5 s`.
