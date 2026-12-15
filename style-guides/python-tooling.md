# Style Guide: Python 3 CLI & CI Tooling

**License:** `CC-BY-4.0` | **Scope:** Cross-repo CI gates, hardware provisioning tools, bench analyzers, and deployment helpers

---

## 1. Mandatory File Header & Startup Banner
Every standalone Python script MUST declare `__filename__` and an independent Semantic Version `__version__` at module scope, printing a uniform banner at startup:

```python
import os

__filename__ = os.path.basename(__file__)
__version__ = "v1.0.0"


def main() -> int:
    print(f"=== {__filename__} {__version__} ===")
    return 0
```

Increment `__version__` independently on every behavioral change to that tool.

## 2. Stdlib-First Dependency Policy
* CI tools (`check_secrets.py`, `install_git_hooks.py`, `verify_blueprint.py`), Git hooks, and field triage utilities MUST use the **Python 3 standard library only** (`os`, `sys`, `re`, `json`, `argparse`, `subprocess`, `pathlib`, `tempfile`, `py_compile`) so they execute reliably across fresh developer machines, Raspberry Pis, and CI runners without `venv` or `pip` friction.
* Restrict third-party packages (`pyserial`, `numpy`, `cadquery`, `scipy`) strictly to domain scripts that genuinely require them, and guard optional imports with clear installation error messages.

## 3. CLI Safety & Cross-Platform Determinism
* **Arguments:** Use `argparse` with sensible defaults, explicit `--help` descriptions, and deterministic exit codes (`0` success, non-zero failure).
* **Mutating Operations:** Any tool that flashes firmware, writes radio registers, deletes files, or modifies system configs MUST provide `--dry-run` (preferring safe defaults unless `--apply` or explicit target flags are given).
* **Hardware-Free Verification:** Provide `--self-test` on hardware-coupled scripts to verify parsers, encoders, and formatters offline.
* **Timeouts & Encoding:**
  * Always pass explicit `timeout=...` on `subprocess.run()` and serial/socket I/O.
  * Always specify `encoding="utf-8"` and `newline="\n"` when writing files on Windows so scripts do not emit `CP1252` or `CRLF` artifacts.
  * Set `errors="replace"` when decoding raw UART/subprocess byte streams that may contain ESP32 ROM boot noise.

## 4. Code, Data & Secret Hygiene
* **Pure 7-Bit ASCII:** Keep console output, log lines, and documentation pure 7-bit ASCII (`[PASS]`, `[FAIL]`, `[WARN]`, `->`, `<=`, `>=`).
* **Zero Hardcoded Local Paths or Private IPs:** Resolve repository paths relative to `Path(__file__).resolve()` or `git rev-parse --show-toplevel`, never via `C:\Users\<user>\...`. Use RFC 5737 documentation IPs (`192.0.2.x`) and `Your_SSID` placeholders in sample configs and unit-test fixtures.
* **Compile Gate:** Every Python file must pass `python -m py_compile <file>` with zero syntax errors or invalid escape sequence warnings.
