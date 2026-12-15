# Android Companion Scaffold (`:fic-ble-sdk` + `:app`)

**License:** `MIT` (`:fic-ble-sdk`) | **Style Guide:** [`../../style-guides/mobile-kotlin-compose-ble.md`](../../style-guides/mobile-kotlin-compose-ble.md)

Multi-module Kotlin + Jetpack Compose starter isolating generic `FICP` BLE transport (`:fic-ble-sdk`) from instrument UI screens (`:app`).

## Contents
* `settings.gradle.kts` & `build.gradle.kts` -- Dual-module Gradle workspace structure
* `fic-ble-sdk/src/main/kotlin/com/rguilmet/fic/ble/FicStateContract.kt` -- Canonical `FICP` GATT UUIDs, `StateFlow` snapshot model, `stateRev` conflict/gap contract
* `app/src/main/kotlin/com/rguilmet/companion/MainCompanionScreen.kt` -- Unidirectional Compose screen observing `FicInstrumentSnapshot` with explicit `[LOCAL CONTROL]` status awareness
