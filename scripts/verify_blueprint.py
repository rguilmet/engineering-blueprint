#!/usr/bin/env python3
"""
verify_blueprint.py - Gate R3 automated verification suite for engineering-blueprint.
"""

import os
import py_compile
import subprocess
import sys

__filename__ = os.path.basename(__file__)
__version__ = "v1.0.1"

REQUIRED_PATHS = [
    ".gitignore",
    ".gitattributes",
    "LICENSE",
    "LICENSE-CC-BY-4.0.txt",
    "CITATION.cff",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "README.md",
    "sample.secrets.local",
    "scripts/check_secrets.py",
    "scripts/install_git_hooks.py",
    "principles/ai_collaborative_engineering.md",
    "style-guides/embedded-esp32s3-cpp17.md",
    "style-guides/linux-sbc-systemd.md",
    "style-guides/python-tooling.md",
    "style-guides/powershell-tooling.md",
    "style-guides/mobile-kotlin-compose-ble.md",
    "style-guides/web-cloud-typescript-vite.md",
    "style-guides/electrical-mechanical-codesign.md",
    "patterns/ficlog-l1-and-device-life.md",
    "patterns/remote-control-and-ui-sim.md",
    "patterns/cross-core-and-fs-handshakes.md",
    "patterns/ota-dual-layer-and-signed-wan.md",
    "patterns/ficp-binary-framing.md",
    "security/iot-cloud-zero-trust-finops.md",
    "licensing/oss-licensing-and-attribution.md",
    "licensing/templates/CITATION.cff.template",
    "licensing/templates/THIRD_PARTY_VENDOR_NOTICE.md",
    "licensing/templates/NOTICE.apache2.template",
    "licensing/templates/LICENSE-HEADER-DUAL-CAD.md",
    "scaffolds/README.md",
    "scaffolds/embedded-esp32s3-fic/app_instrument.ino",
    "scaffolds/embedded-esp32s3-fic/lv_conf.h",
    "scaffolds/embedded-esp32s3-fic/partitions.csv",
    "scaffolds/embedded-esp32s3-fic/examples/settings.sample.json",
    "scaffolds/linux-sbc-daemon/daemon_template.py",
    "scaffolds/linux-sbc-daemon/instrument-daemon.service",
    "scaffolds/linux-sbc-daemon/instrument-daemon.env.example",
    "scaffolds/linux-sbc-daemon/deploy.sh",
    "scaffolds/android-companion/settings.gradle.kts",
    "scaffolds/android-companion/build.gradle.kts",
    "scaffolds/android-companion/fic-ble-sdk/src/main/kotlin/com/rguilmet/fic/ble/FicStateContract.kt",
    "scaffolds/android-companion/app/src/main/kotlin/com/rguilmet/companion/MainCompanionScreen.kt",
    "scaffolds/web-cloud-app/package.json",
    "scaffolds/web-cloud-app/tsconfig.json",
    "scaffolds/web-cloud-app/src/utils/sanitize.ts",
    "scaffolds/web-cloud-app/tests/sanitize.test.ts",
    "scaffolds/web-cloud-app/worker/src/index.ts",
    "scaffolds/web-cloud-app/worker/wrangler.toml.example",
]

LF_REQUIRED_EXTS = {".sh", ".service"}


def check_required_files(repo_root):
    missing = [p for p in REQUIRED_PATHS if not os.path.isfile(os.path.join(repo_root, p))]
    if missing:
        for m in missing:
            print(f"[FAIL] Missing required file: {m}")
        return False
    print(f"[PASS] All {len(REQUIRED_PATHS)} required blueprint files present.")
    return True


def check_ascii_and_lf(repo_root):
    scanned = 0
    errors = []
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules"}]
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, repo_root)
            scanned += 1
            with open(full, "rb") as f:
                raw = f.read()
            for idx, b in enumerate(raw):
                if b > 127:
                    errors.append(f"{rel}: non-ASCII byte 0x{b:02x} at offset {idx}")
                    break
            _, ext = os.path.splitext(name)
            if ext.lower() in LF_REQUIRED_EXTS and b"\r\n" in raw:
                errors.append(f"{rel}: CRLF line ending detected (LF required)")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        return False
    print(f"[PASS] Pure 7-bit ASCII and LF line-ending check passed across {scanned} files.")
    return True


def check_citation_cff(repo_root):
    cff_path = os.path.join(repo_root, "CITATION.cff")
    with open(cff_path, "r", encoding="utf-8") as f:
        text = f.read()
    required_keys = ["cff-version: 1.2.0", "title:", "authors:", "license:", "version:", "repository-code:"]
    missing = [k for k in required_keys if k not in text]
    if missing:
        print(f"[FAIL] CITATION.cff missing keys: {missing}")
        return False
    print("[PASS] CITATION.cff schema keys verified.")
    return True


def check_py_compile(repo_root):
    py_files = []
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules"}]
        for name in files:
            if name.endswith(".py"):
                py_files.append(os.path.join(root, name))
    for path in py_files:
        py_compile.compile(path, doraise=True)
    print(f"[PASS] py_compile succeeded on {len(py_files)} Python files.")
    return True


def check_daemon_self_test(repo_root):
    daemon_path = os.path.join(repo_root, "scaffolds", "linux-sbc-daemon", "daemon_template.py")
    proc = subprocess.run(
        [sys.executable, daemon_path, "--self-test"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=15,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(f"[FAIL] daemon_template.py --self-test exited {proc.returncode}: {proc.stderr}")
        return False
    return True


def check_secrets_gate(repo_root):
    script = os.path.join(repo_root, "scripts", "check_secrets.py")
    proc = subprocess.run(
        [sys.executable, script],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0 or "[PASS] 100% CLEAN" not in proc.stdout:
        print(f"[FAIL] check_secrets.py exited {proc.returncode}: {proc.stderr}")
        return False
    return True


def main():
    print(f"=== {__filename__} {__version__} ===")
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ok = True
    ok = check_required_files(repo_root) and ok
    ok = check_ascii_and_lf(repo_root) and ok
    ok = check_citation_cff(repo_root) and ok
    ok = check_py_compile(repo_root) and ok
    ok = check_daemon_self_test(repo_root) and ok
    ok = check_secrets_gate(repo_root) and ok
    if not ok:
        print("[FAIL] Blueprint verification failed.")
        return 1
    print("[PASS] Gate R3 blueprint verification complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
