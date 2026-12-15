# Starter Scaffolds Index

**License:** `MIT` (see [`../LICENSE`](../LICENSE)) | **Author:** Roland Guilmet (`rguilmet`)

Copy the appropriate starter scaffold when bootstrapping a new repository, then complete the checklist below.

| Scaffold | Target Tier | Key Standards Enforced |
| :--- | :--- | :--- |
| [`embedded-esp32s3-fic/`](embedded-esp32s3-fic/README.md) | Tier 1 (ESP32-S3 / FreeRTOS / LVGL v9) | `<Field_Instrument_Core.h>`, `DRAM0 <= 25%`, scoped PSRAM, `LV_USE_FLOAT 0`, `FIC_DEFINE_OTA_TAG` |
| [`linux-sbc-daemon/`](linux-sbc-daemon/README.md) | Tier 2 (Linux SBC / Raspberry Pi `systemd`) | `EnvironmentFile`, `LF` deploy script, atomic `.tmp -> os.replace()`, `FICLOG L1`, `--self-test` |
| [`android-companion/`](android-companion/README.md) | Tier 3 (Android Kotlin / Compose / BLE) | `:fic-ble-sdk` vs. `:app` split, `MTU 517`, `StateFlow` + `state_rev` sync |
| [`web-cloud-app/`](web-cloud-app/README.md) | Tier 4 (TypeScript / Vite / Edge Worker) | `strict: true`, `escapeHtml`/`safeExternalUrl`/`csvSafeCell`, Cloudflare Worker CORS/rate-limit/FinOps proxy |

## New Repository Bootstrap Checklist
1. Copy the desired scaffold directory into your new repository root.
2. Copy `scripts/check_secrets.py`, `scripts/install_git_hooks.py`, and `sample.secrets.local` from `Field_Instrument_Core/extras/project_template/` (or this repo's `scripts/`).
3. Copy `.secrets.local` from `sample.secrets.local` (untracked) and add any private station tokens, SSIDs, or callsigns.
4. Select the matching `LICENSE` (`MIT` vs. `GPLv3`) and update `CITATION.cff` using [`licensing/templates/CITATION.cff.template`](../licensing/templates/CITATION.cff.template).
5. Run `python scripts/install_git_hooks.py` and `python scripts/check_secrets.py` (`[PASS] 100% CLEAN`) before your first commit/push.
