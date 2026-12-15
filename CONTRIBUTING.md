# Contributing to engineering-blueprint

Thank you for contributing to `engineering-blueprint`.

## Engineering & Documentation Standards
1. **Pure 7-Bit ASCII:** All authored `.md`, `.txt`, `.cff`, source, config, and script files MUST contain pure 7-bit ASCII characters (`--`, `->`, `<=`, `>=`, `+/-`, `deg`).
2. **Line Endings:** Enforce `LF` (`\n`) line endings across scripts, systemd units, configs, and Markdown files (per `.gitattributes`).
3. **Formal Terminology:** Use `CONFIG_UPDATE`, `STATE_SNAPSHOT`, `STATE_EVENT`, and `CONTROL_MODE_SET` in protocol prose (avoid `PATCH`).
4. **Zero Secrets or PII:** Never include real API keys, tokens, credentials, local user paths (`C:\Users\<real_user>\...`), RFC1918/Tailscale IPs (except SoftAP `192.168.4.0/1`), or private hostnames. Use RFC 5737 documentation IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`) and placeholder values in examples.
5. **Python Script Banner:** Any new or updated Python script MUST define `__filename__ = os.path.basename(__file__)` and independent SemVer `__version__`, printing `=== {__filename__} {__version__} ===` on startup.
6. **Semantic Versioning:** Increment primary SemVer in `CITATION.cff`, `CHANGELOG.md`, and `README.md` on every release.

## Pre-Push Verification Gate
Install the local pre-push hook once after cloning:

```powershell
python scripts/install_git_hooks.py
```

Run both checks before committing or pushing:

```powershell
python scripts/verify_blueprint.py
python scripts/check_secrets.py
```

Both commands must exit `0` with `[PASS]` and `[PASS] 100% CLEAN`.

## Licensing of Contributions
By submitting a pull request, you agree that code/scaffold contributions are licensed under the **MIT License** and documentation contributions are licensed under **CC-BY-4.0** (see [`LICENSE`](LICENSE)).
