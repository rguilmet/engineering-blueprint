# Open-Source Licensing, Creator Recognition & Vendor Reference Rubric

**License:** `CC-BY-4.0` | **Canonical Attribution:** Roland Guilmet (`rguilmet`)

---

## 1. Multi-Layer OSI Licensing Rubric
This ecosystem uses **clean OSI-approved licenses** matched to each repository's role in the stack:

| Asset Layer | Recommended License | Why This Tier Fits | Examples |
| :--- | :--- | :--- | :--- |
| **Shared Cores, SDKs, Scaffolds & Generic Tools** | **`MIT`** *(or `Apache-2.0 + NOTICE` for larger SDKs needing an explicit patent grant)* | Maximum reuse with zero integration friction; clean compatibility with both permissive and `GPLv3` downstream projects | `engineering-blueprint` (`scaffolds/`, `scripts/`), `Field_Instrument_Core`, `fic-ble-sdk`, `Differential_Pressure_Meter`, `space-weather-monitor` |
| **Flagship Turnkey Field Instruments** | **`GPLv3`** | Protects the full instrument firmware from closed-source proprietary forks while keeping personal, academic, and working-professional use 100% frictionless | `RTK_Rover`, `Magnetic_Field_Scanner`, companion `app` |
| **3D Mechanical CAD (`STEP`/`STL`/`DXF`) & Authored Docs** | **`CC-BY-4.0`** *(or `CERN-OHL-S v2` / `CC-BY-SA-4.0` when hardware reciprocity is desired)* | Ensures clear creator attribution on authored guides, schematics, and 3D enclosures without blocking makers or machine shops | `engineering-blueprint` docs (`CC-BY-4.0`), `<Instrument>/docs/mechanical/` |
| **Third-Party Vendor Reference Archives** | **`MIT` (index/notes only) + Vendor Copyright Notice** | Preserves vendor datasheets and application notes for link-rot protection without claiming ownership of third-party PDFs | `Field_Instrument_Reference` |

### Why Non-Commercial (`NC`) Licenses Are Intentionally Avoided
Non-commercial licenses (such as `CC-BY-NC-SA-4.0` or `PolyForm Noncommercial`) are **not** OSI-approved open source:
* They forbid working professionals (e.g., an independent land surveyor or funded university researcher) from building and using an instrument on a paid project, shrinking community testing and contributions.
* They conflict with `GPLv3` / copyleft dependencies that prohibit additional commercial restrictions.
* In open hardware ecosystems, real commercial differentiation comes from assembled/calibrated units, enclosure manufacturing, regulatory compliance, field support, and consulting -- not from forbidding commercial use of source files.

---

## 2. Ecosystem Portfolio Alignment Matrix

| Repository | Code License | Docs / CAD License | `CITATION.cff` | Special Notes |
| :--- | :--- | :--- | :---: | :--- |
| `engineering-blueprint` | `MIT` (`scaffolds/`, `scripts/`) | `CC-BY-4.0` (playbook docs) | Yes | Dual-license model documented in `LICENSE` |
| `Field_Instrument_Core` | `MIT` | `CC-BY-4.0` (`docs/`) | Yes (3D) | Permissive shared core consumed by all instruments |
| `RTK_Rover` (+ `RTKBase` scripts) | `GPLv3` | `CC-BY-4.0` (`docs/` & CAD) | Yes (3D) | Turnkey flagship instrument; zero vendor PDFs |
| `Magnetic_Field_Scanner` | `GPLv3` | `CC-BY-4.0` (`docs/` & CAD) | Yes (3D) | Turnkey flagship instrument |
| `Differential_Pressure_Meter` | `MIT` | `CC-BY-4.0` (`docs/` & CAD) | Yes (3D) | Lightweight reference instrument |
| `RTK-Rover-Mobile` (`:fic-ble-sdk` + `:app`) | `MIT` (`:fic-ble-sdk`) / `GPLv3` or `MIT` (`:app`) | `CC-BY-4.0` (`docs/`) | Yes (3D) | Separate SDK vs. app notice when split |
| `space-weather-monitor` | `MIT` | `CC-BY-4.0` (`doc/`) | Yes (3D) | Web observatory SPA |
| `Field_Instrument_Reference` | `MIT` (index/notes only) | Third-Party Vendor Notice | Yes (3D) | Manufacturer PDFs excluded from MIT grant |

---

## 3. Creator Recognition & `CITATION.cff` Standard
Every public repository includes a root [`CITATION.cff`](templates/CITATION.cff.template) (`cff-version: 1.2.0`) so GitHub displays the *"Cite this repository"* widget and academics/engineers receive consistent BibTeX/APA attribution:
* Canonical author entry: `family-names: "Guilmet"`, `given-names: "Roland"`, `alias: "rguilmet"`.
* Sync `version` and `date-released` inside `CITATION.cff` on every release alongside `CHANGELOG.md` and `README.md`.
* Track external OSS dependencies cleanly in `THIRD_PARTY_NOTICES.md` whenever bundling third-party source snippets (e.g., fonts, CRC routines, vendor header excerpts).

---

## 4. Third-Party Vendor Reference Cache Standard (`Field_Instrument_Reference`)
To eliminate multi-megabyte PDF duplication across instrument repositories while honoring manufacturer rights:
1. **Single Archive Repository:** Store third-party datasheets (`datasheets/`), board schematics, and technical papers (`articles/`) strictly inside `Field_Instrument_Reference`. Never commit vendor PDFs into `Field_Instrument_Core` or instrument firmware repos.
2. **Exclude NDA / Confidential Files:** Any datasheet covered by a vendor Non-Disclosure Agreement (NDA) MUST stay strictly in a private repository or local offline storage -- never in public Git history.
3. **Explicit Copyright Carve-Out:** Include [`THIRD_PARTY_VENDOR_NOTICE.md`](templates/THIRD_PARTY_VENDOR_NOTICE.md) in `README.md` / `LICENSE`, clarifying that `MIT` applies **only** to the maintainer's index and authored notes, while archived PDFs remain the copyright of their respective manufacturers/authors for non-commercial open-source hardware interoperability and link-rot preservation (with prompt takedown via GitHub issue).
4. **Authored `2-4 KB` Register Digests:** Pair archived PDFs with concise Markdown digests (`Field_Instrument_Core/docs/`, e.g., `e220-reference.md`) summarizing verified register addresses, timing constraints, and silicon errata for fast human and AI lookup.
