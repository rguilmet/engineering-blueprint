# Style Guide: Electrical & Parametric Mechanical Co-Design

**License:** `CC-BY-4.0` | **Reference Standards:** `Field_Instrument_Reference` + `cad-enclosure-pipeline`

---

## 1. Electrical Engineering Checklist (`docs/schematics/`)
Maintain a structured hardware specification alongside schematics before cutting PCBs or enclosures:
* **Pin Assignment Matrix:** Document every MCU GPIO, strapping-pin constraint (`GPIO0`, `GPIO3`, `GPIO45`, `GPIO46` on ESP32-S3), QSPI/Octal PSRAM reserved pins, and active-high/low polarities.
* **Power & Thermal Budget:**
  * Tabulate idle, active display/radios, and peak transmit current (e.g., LoRa `1 W` TX bursts, GNSS dual-band acquisition, speaker codec peaks).
  * Verify PMIC (`AXP2101` or buck/LDO) charge/discharge limits, battery protection cutoff, brownout margins, and thermal dissipation inside sealed enclosures.
* **Parallel I2C Pull-Up & Capacitance Budget:**
  * Calculate effective parallel pull-up resistance across the main board + all connected STEMMA/Qwiic breakouts (`R_total = 1 / sum(1/R_i)`), ensuring sink current stays within driver specs (`<= 3 mA` standard I2C) and bus capacitance remains `< 400 pF` for `400 kHz` Fast Mode.
  * Never duplicate conflicting I2C addresses without a mux or dynamic address strap.
* **RF & EMI Hygiene:** Preserve GNSS patch/helical ground planes, keep high-current switching/display lines away from magnetometer (`RM3100`/`MMC5983MA`) and LoRa antenna keep-out zones, and include ESD diodes on exposed USB-C, UART, and antenna connectors.

## 2. Parametric Mechanical CAD Parity (`docs/mechanical/cad/`)
Every field enclosure is authored from **one parametric source of truth** across two complementary geometry engines:

| Engine | Role | Primary Exports |
| :--- | :--- | :--- |
| **`CadQuery` (OCCT B-Rep)** | Exact solid geometry truth for CNC, injection molding, and Solid Edge 2020 | `STEP AP214` (`.step`), exact volume/boolean interference checks |
| **`OpenSCAD` (Manifold CSG)** | Fast parametric mesh previews, visual inspection, and 2D profile projection | `STL` (3D print), AutoCAD LT `R2010 DXF` (`.dxf`), preview PNG renders |

**Mandatory CAD Verification Gates:**
1. **Parity Check:** Keep PCB mounting bosses, USB-C/SD/antenna cutouts, screen viewport offsets, and fastener dimensions synchronized between `CadQuery` and `OpenSCAD` parameter tables.
2. **Zero-Interference Audit:** Run boolean intersection checks between the enclosure shell/bosses and all internal hardware volume models (display, battery, PCBs, connectors). Pass criterion: **`0.0000 mm^3`** overlap.
3. **Clearance & Printability:** Explicitly specify heat-set insert / M2.5-M3 boss diameters, wall thickness (`>= 2.0-2.5 mm` field enclosures), draft/chamfer allowances, and cable bend radii.
4. **Visual Sign-Off & Hygiene:** Generate deterministic multi-angle preview PNGs on CAD edits, verify visually, and keep raw CAD `.log`/`.cfg`/`.par`/`.asm` scratch files out of Git via `.gitignore`.

## 3. Third-Party Vendor Reference Cache Discipline
* Store third-party vendor datasheets, carrier schematics, and application notes **exclusively** in `Field_Instrument_Reference` (`datasheets/` and `articles/`), never duplicated inside instrument repositories.
* Keep NDA/confidential vendor documents strictly isolated in private repositories.
* For every critical silicon peripheral or RF module (e.g., Ebyte `E220`, Unicore `UM982`), author a concise `2-4 KB` Markdown register & silicon-errata digest in `Field_Instrument_Core/docs/` capturing verified register maps, timing quirks, and hardware workarounds.
