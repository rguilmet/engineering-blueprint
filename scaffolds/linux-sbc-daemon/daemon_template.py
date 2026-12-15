#!/usr/bin/env python3
"""
daemon_template.py - Starter Linux SBC systemd daemon with FICLOG L1 logging,
atomic runtime state persistence, --dry-run, and hardware-free --self-test.
"""

import argparse
import datetime
import json
import os
import signal
import sys
import tempfile
import time

__filename__ = os.path.basename(__file__)
__version__ = "v1.0.0"

REDACTED_KEY_WORDS = ("pass", "pwd", "token", "secret", "key")
ALLOWED_KEY_WORDS = ("hotkey", "key_id")
_RUNNING = True


def _handle_signal(signum, _frame):
    global _RUNNING
    _RUNNING = False


def utc_iso_now():
    """Return canonical UTC timestamp formatted like FICLOG L1."""
    now = datetime.datetime.now(datetime.timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"


def sanitize_value(value):
    """Enforce pure 7-bit ASCII and safe delimiter escaping for FICLOG L1 payloads."""
    text = str(value).replace("\r", " ").replace("\n", " ").replace("|", "/").replace(";", ",")
    return "".join(ch if 32 <= ord(ch) <= 126 else "?" for ch in text)


def format_ficlog_l1(seq, app, fw, rec_type, lvl, cat, fields, utc_off=0):
    """Format a 10-field FICLOG L1 line with automatic credential redaction."""
    pairs = []
    for k, v in fields.items():
        kl = str(k).lower()
        is_sensitive = any(w in kl for w in REDACTED_KEY_WORDS) and not any(a in kl for a in ALLOWED_KEY_WORDS)
        val = "***" if is_sensitive else sanitize_value(v)
        pairs.append(f"{sanitize_value(k)}={val}")
    payload = ";".join(pairs)
    return f"L1|{seq}|{utc_iso_now()}|{utc_off}|{app}|{fw}|{rec_type}|{lvl}|{cat}|{payload}"


def write_json_atomic(target_path, data):
    """Write JSON atomically via sibling temp file, fsync, and os.replace()."""
    parent = os.path.dirname(os.path.abspath(target_path))
    os.makedirs(parent, exist_ok=True)
    tmp_path = os.path.join(parent, f".{os.path.basename(target_path)}.tmp.{os.getpid()}")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, target_path)


def run_self_test():
    """Hardware-free verification of FICLOG L1 redaction and atomic state persistence."""
    line = format_ficlog_l1(
        seq=1,
        app="SBC",
        fw=__version__,
        rec_type="CMD",
        lvl="INFO",
        cat="SYS",
        fields={"cmd": "CONFIG", "api_token": "DUMMY_TOKEN", "key_id": "k1", "raw": "a|b;c"},
    )
    parts = line.split("|", 9)
    assert len(parts) == 10, f"Expected 10 L1 fields, got {len(parts)}"
    assert parts[0] == "L1", "Missing L1 prefix"
    assert "api_token=***" in parts[9], "Sensitive key was not redacted"
    assert "key_id=k1" in parts[9], "Allowlisted key_id should not be redacted"
    assert "raw=a/b,c" in parts[9], "Delimiters were not sanitized"

    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = os.path.join(tmpdir, "state.json")
        sample = {"status": "ok", "seq": 1, "ts_utc": utc_iso_now()}
        write_json_atomic(state_file, sample)
        with open(state_file, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        assert loaded["status"] == "ok" and loaded["seq"] == 1
        leftovers = [n for n in os.listdir(tmpdir) if ".tmp." in n]
        assert not leftovers, f"Stale temp files remained: {leftovers}"

    print("[PASS] daemon_template.py --self-test passed (FICLOG L1 + atomic state)")
    return 0


def main():
    print(f"=== {__filename__} {__version__} ===")
    parser = argparse.ArgumentParser(description="Linux SBC systemd instrument daemon template")
    parser.add_argument("--dry-run", action="store_true", help="Validate config without opening hardware")
    parser.add_argument("--self-test", action="store_true", help="Run hardware-free self-test and exit")
    parser.add_argument(
        "--state-path",
        default=os.environ.get("DAEMON_STATE_PATH", "/run/instrument-daemon/state.json"),
        help="Atomic runtime state JSON path",
    )
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    upstream = os.environ.get("UPSTREAM_HOST", "192.0.2.10")
    port = os.environ.get("SERIAL_PORT", "/dev/ttyAMA0")
    print(format_ficlog_l1(1, "SBC", __version__, "HDR", "INFO", "SYS", {"phase": "START", "host": upstream, "port": port}))

    if args.dry_run:
        print("[OK] Dry-run configuration validated; exiting without opening hardware.")
        return 0

    seq = 2
    while _RUNNING:
        write_json_atomic(args.state_path, {"ts_utc": utc_iso_now(), "seq": seq, "upstream": upstream})
        seq = seq + 1
        time.sleep(5.0)

    print(format_ficlog_l1(seq, "SBC", __version__, "EVT", "INFO", "SYS", {"phase": "STOP"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
