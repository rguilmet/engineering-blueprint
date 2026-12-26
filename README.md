# engineering-blueprint

**Version:** `v1.1.0` | **Code License:** `MIT` | **Docs License:** `CC-BY-4.0` | **Author:** Roland Guilmet (`rguilmet`)

A portable, AI-collaborative **5-Tier Cyber-Physical, Cloud, and Open-Source Engineering Playbook**. It codifies the production architecture, safety invariants, observability contracts, security/FinOps guardrails, licensing templates, and clean starter scaffolds distilled across the Field Instrument Ecosystem.

---

## 5-Tier Cyber-Physical Architecture

| Tier | Domain | Primary Stack | Core Invariants |
| :---: | :--- | :--- | :--- |
| **1** | **Embedded Real-Time MCU** | `ESP32-S3` / FreeRTOS / LVGL v9 / C++17 | `DRAM0 <= 25%` (`< 80 KB`), scoped Octal PSRAM, Core 0/1 separation, `LV_USE_FLOAT = 0`, `0` warnings |
| **2** | **Linux SBC & Edge Gateways** | Python 3 / `systemd` | `EnvironmentFile` isolation, `LF` scripts, atomic `.tmp -> os.replace()`, offline `--self-test` |
| **3** | **Mobile Companion** | Android / Kotlin / Jetpack Compose / BLE | Shared `fic-ble-sdk`, Foreground Service, `MTU 517`, `StateFlow` synced to device `state_rev` |
| **4** | **Web, Desktop & Cloud** | TypeScript (or JS ESM) / Vite / Vitest / Edge Workers | Symmetric MVC, XSS/CSV safety, zero-trust edge token boundary, Denial-of-Wallet FinOps caps |
| **5** | **Electrical & Mechanical Co-Design** | KiCad / `CadQuery` / `OpenSCAD` Manifold | Pin/power/I2C budgets, `0.0000 mm^3` CAD interference gate, STEP AP214 & DXF R2010, vendor digests |

---

## Repository Map

### Guiding Principles
* [AI-Collaborative Cyber-Physical Engineering](principles/ai_collaborative_engineering.md) -- Glass-Box observability, physical/binary boundary verification, SSOT datums, 3-layer AI rules, and secret isolation.

### Multi-Domain Style Guides (`style-guides/`)
* [Embedded C/C++17 (ESP32-S3 / FreeRTOS / LVGL)](style-guides/embedded-esp32s3-cpp17.md)
* [Linux SBC & systemd Daemons](style-guides/linux-sbc-systemd.md)
* [Python 3 CLI & CI Tooling](style-guides/python-tooling.md)
* [PowerShell 5.1/7.x CLI & Utility Tooling](style-guides/powershell-tooling.md)
* [Mobile Companion (Kotlin / Compose / BLE)](style-guides/mobile-kotlin-compose-ble.md)
* [Web & Cloud Applications (TypeScript / Vite)](style-guides/web-cloud-typescript-vite.md)
* [Electrical & Parametric Mechanical Co-Design](style-guides/electrical-mechanical-codesign.md)

### Reusable Design Pattern Toolbox (`patterns/`)
* [FICLOG L1 & Three-Layer Device Life](patterns/ficlog-l1-and-device-life.md)
* [Transport-Agnostic Command Router, Virtual UI Sim & REM Consent](patterns/remote-control-and-ui-sim.md)
* [Lock-Free Cross-Core, Screenshot & Filesystem Handshakes](patterns/cross-core-and-fs-handshakes.md)
* [Dual-Layer LAN OTA & Signed WAN OTA](patterns/ota-dual-layer-and-signed-wan.md)
* [FICP Binary BLE Framing & Control Handoff](patterns/ficp-binary-framing.md)

### Cybersecurity, FinOps & Open-Source Licensing
* [IoT-to-Cloud Zero-Trust & FinOps Architecture](security/iot-cloud-zero-trust-finops.md)
* [Open-Source Licensing, Creator Recognition & Vendor Reference Rubric](licensing/oss-licensing-and-attribution.md)
* Templates (`licensing/templates/`):
  * [CITATION.cff.template](licensing/templates/CITATION.cff.template)
  * [THIRD_PARTY_VENDOR_NOTICE.md](licensing/templates/THIRD_PARTY_VENDOR_NOTICE.md)
  * [NOTICE.apache2.template](licensing/templates/NOTICE.apache2.template)
  * [LICENSE-HEADER-DUAL-CAD.md](licensing/templates/LICENSE-HEADER-DUAL-CAD.md)

### Starter Scaffolds (`scaffolds/`)
* [Scaffolds Index & Bootstrap Checklist](scaffolds/README.md)
* [`scaffolds/embedded-esp32s3-fic/`](scaffolds/embedded-esp32s3-fic/README.md) -- ESP32-S3 `Field_Instrument_Core` starter sketch, `lv_conf.h`, `partitions.csv`, and `settings.sample.json`
* [`scaffolds/linux-sbc-daemon/`](scaffolds/linux-sbc-daemon/README.md) -- Python `systemd` service, `.env.example`, atomic state writer, `deploy.sh`, and `--self-test`
* [`scaffolds/android-companion/`](scaffolds/android-companion/README.md) -- Multi-module `:fic-ble-sdk` contract + `:app` Jetpack Compose observer
* [`scaffolds/web-cloud-app/`](scaffolds/web-cloud-app/README.md) -- Strict TypeScript + Vite + Vitest + ESLint SPA + Cloudflare Worker edge proxy

---

## Verification Quickstart

```powershell
python scripts/install_git_hooks.py
python scripts/verify_blueprint.py
python scripts/check_secrets.py
```

---

## Ecosystem Cross-References

* [`Field_Instrument_Core`](https://github.com/rguilmet/field-instrument-core) -- Authoritative C/C++ firmware core, wire protocol specs (`fic_companion_protocol.md`, `fic_observability_remote_control.md`), and unit-tested canonical `check_secrets.py v2.0.0`.
* [`RTK_Rover`](https://github.com/rguilmet/RTK-Rover) -- Dual-antenna RTK GNSS survey rover & `RTKBase` Linux LoRa pacing gateway.
* [`Magnetic_Field_Scanner`](https://github.com/rguilmet/Magnetic-Field-Scanner) -- Spatial magnetic gradiometer instrument.
* [`Differential_Pressure_Meter`](https://github.com/rguilmet/differential-pressure-meter) -- Differential pressure & spectral light meter.
* [`space-weather-monitor`](https://github.com/rguilmet/space-weather-monitor) -- Offline-capable modular Web observatory SPA.
* `RTK-Rover-Mobile` & `Field_Instrument_Reference` -- Android companion (`fic-ble-sdk`) and third-party vendor datasheet cache.

---

## Licensing & Citation

* **Code (`scaffolds/`, `scripts/`):** Licensed under the [MIT License](LICENSE).
* **Documentation (`principles/`, `style-guides/`, `patterns/`, `security/`, `licensing/`):** Licensed under [CC-BY-4.0](LICENSE-CC-BY-4.0.txt).
* **Citation:** See [`CITATION.cff`](CITATION.cff) or use GitHub's *"Cite this repository"* button.
