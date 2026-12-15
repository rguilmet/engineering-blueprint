# Contributing

## Standards
* Pure 7-bit ASCII across source, logs, and documentation (`deg`, `+/-`, `->`, `<=`, `>=`).
* Zero compiler warnings (`--warnings default`), static `DRAM0 <= 25%` (`< 80 KB`).
* Allocate buffers `>= 1 KB` in Octal PSRAM; wrap bulk LVGL creation with `heap_caps_malloc_extmem_enable(64)` -> `4096`.
* Run `python scripts/check_secrets.py` (`[PASS] 100% CLEAN`) before every push.
