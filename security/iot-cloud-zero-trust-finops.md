# IoT-to-Cloud Zero-Trust & FinOps Cybersecurity Architecture

**License:** `CC-BY-4.0` | **Scope:** Tiers 1-4 (ESP32-S3 Instruments, Linux SBC Gateways, Android Companions, and Public Web/Cloud Backends)

---

## 1. Threat Model Across the 5-Tier Platform
Open-source cyber-physical ecosystems publish firmware, schematics, and web code openly on GitHub. Security therefore MUST rely on cryptographic keys, scoped runtime tokens, network boundaries, and explicit physical consent -- **never** obscurity or embedded credentials.

| Threat Vector | Target | Impact | Primary Mitigation |
| :--- | :--- | :--- | :--- |
| **Firmware Extraction / Repo Leak** | MCU flash, `settings.json`, browser bundle, Git history | Stolen cloud API keys, private home coordinates, NTRIP credentials | Zero master keys on devices/clients; `check_secrets.py v2.0.0` pre-push gate |
| **Unauthorized Remote Actuation** | Wi-Fi HTTP `/api/cmd`, BLE `FICP`, SBC daemon | Unintended calibration wipe, reboot, or RF TX | Physical portal start + `"remote_cmd_enabled"` + `X-FIC-Token` + visible `REM` frame |
| **Malicious OTA / MITM** | LAN `/api/ota` or WAN firmware download | Bricked hardware or persistent backdoor | Dual-layer `FIC_APP_TAG` + Ed25519/ECDSA manifest + `esp_crt_bundle_attach` + rollback |
| **Denial-of-Wallet (DoW)** | Public OSS web apps & edge API proxies | Runaway cloud egress, function invocation, or third-party API bills | Static-first CDN caching, per-IP rate limits, strict CORS, hard billing caps |
| **Supply-Chain Compromise** | `npm`, Gradle, PyPI, or ESP32 core dependencies | Malicious build-time or runtime payload injection | Lockfile pinning, minimal stdlib Python CI, SBOM tracking |

---

## 2. Per-Device Identity & Scoped Gateway Tokens
1. **Never Ship Master Cloud Secrets:** Never compile cloud admin keys, GCP service-account JSON files, AWS long-term keys, Cloudflare API/Tunnel tokens, or third-party weather/GIS master keys into ESP32-S3 firmware, `settings.json`, Android APKs, or browser SPAs.
2. **Hardware Identity Anchor:** Bind device telemetry identity to the read-only `EFUSE_BLK1` MAC (`device_id` in `fic_device_life`), paired with an out-of-band provisioned **per-device scoped credential** (device-unique HMAC/bearer token or mTLS client certificate) stored solely in protected device NVS/flash or `/etc/default/<svc>` outside Git.
3. **Edge Gateway Token Exchange:** Devices and public web clients talk to a thin **edge gateway** (e.g., Cloudflare Worker, Cloud Run, API Gateway) that validates device identity/origin, injects the upstream secret from a server-side secret store, and enforces strict schema validation and payload size limits.
4. **Revocation Without Reflashing:** Storing per-device tokens in an edge KV/secret lookup allows instant single-device revocation if a field unit is lost or stolen without impacting the fleet.

---

## 3. Signed WAN OTA & Transport Security
* **LAN Operator OTA (`POST /api/ota`):** Protected by explicit operator Wi-Fi Portal start, optional `X-FIC-Token`, active-recording write-lock (`HTTP 423`), ESP32 image/app header magic, and incremental `FIC_APP_TAG` verification.
* **WAN / Cloud OTA:**
  * Always validate server TLS certificates using `esp_crt_bundle_attach` (never disable TLS verification in production/WAN code).
  * Verify a detached `Ed25519` or `ECDSA P-256` signature over the release manifest (`app_tag`, `version`, `min_ver`, `size`, `sha256`) against a **public key** pinned in firmware.
  * Enforce `min_ver` anti-rollback and `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` (`esp_ota_mark_app_valid_cancel_rollback()` only after post-boot `HEALTH` passes).

---

## 4. Separation of Read-Only Telemetry vs. Physical-Consent Control
Never expose telemetry and physical actuation behind the same unauthenticated trust level:

| Path | Example Endpoints | Required Gate |
| :--- | :--- | :--- |
| **Read-Only Diagnostics** | `GET /api/info`, `GET /api/health`, `GET /api/logs`, public dashboard feeds | Operator-started portal (+ `X-FIC-Token` when configured); read-only cloud queries cached at CDN |
| **Device-Side Configuration** | `MSG_CONFIG_UPDATE` (BLE `FICP`) | Physical `BLE ON/OFF` toggle (`AUTH_MODE_OPEN_GATED` or bonded/token mode) + `base_rev` validation |
| **Mutating Remote Control** | `POST /api/cmd`, `POST /api/ota`, `POST /api/files/delete` | Operator-started portal + `"remote_cmd_enabled": true` + `X-FIC-Token` + visible `#E040FB` `REM` frame + write-lock check |

---

## 5. Multi-Cloud Least-Privilege Gateway Matrix

| Capability | Cloudflare (Recommended OSS Edge) | GCP / Firebase | AWS | Azure |
| :--- | :--- | :--- | :--- | :--- |
| **Static SPA Hosting** | Cloudflare Pages | Cloud Storage + Cloud CDN / Firebase Hosting | S3 + CloudFront | Azure Static Web Apps |
| **Edge / Serverless Proxy** | Cloudflare Workers | Cloud Run / Cloud Functions (2nd gen) | API Gateway HTTP API + Lambda | Azure Functions / Container Apps |
| **Secret Store (Out of Git)** | Wrangler Secrets / `.dev.vars` (gitignored) | Secret Manager (IAM least-privilege SA) | Secrets Manager / SSM Parameter Store | Azure Key Vault (Managed Identity) |
| **Edge Rate Limit & WAF** | Workers Rate Limiting + WAF rules | Cloud Armor + API Gateway quotas | WAF + API Gateway throttling | Front Door WAF + APIM policies |
| **FinOps Hard Guardrail** | Workers Free/Paid usage caps + zero egress fee (R2) | Budget alerts + max-instances cap + Pub/Sub billing kill-switch | AWS Budgets + Lambda reserved concurrency cap | Cost Management budgets + App Service plan ceiling |

**Least-Privilege Rule:** Every cloud service identity gets **only** the narrowest permission required (e.g., read-only access to one specific secret version and write-only append to one telemetry bucket/table -- never project-wide `Owner`/`Editor`/`AdministratorAccess`).

---

## 6. Denial-of-Wallet (FinOps) Defense for Open-Source Deployments
When publishing open-source web dashboards (`space-weather-monitor`) or cloud telemetry receivers, an unthrottled endpoint or misconfigured proxy can trigger catastrophic cloud bills from bots or scrapers:

1. **Static-First Architecture:** Serve SPAs strictly as static bundles from edge CDNs (zero per-pageview origin compute). Fetch public CORS-friendly upstream feeds directly or cache shared responses at the CDN edge (`Cache-Control: public, max-age=300, stale-while-revalidate=60`).
2. **Edge Caching Before Compute:** Deduplicate identical upstream API requests at the edge cache so `10,000` concurrent viewers trigger `1` upstream fetch per TTL window instead of `10,000`.
3. **Strict CORS & Method Allowlists:** Edge proxies reject non-allowlisted `Origin` headers and unexpected HTTP methods (`GET`/`POST` allowlist only) before touching upstream APIs or databases.
4. **Per-IP Rate Limiting & Request Caps:** Enforce tight per-IP sliding-window limits, `AbortSignal.timeout()` upstream deadlines (`<= 5-10 s`), and strict `Content-Length` payload limits (`<= 16-64 KB` for telemetry JSON).
5. **Hard Spending Ceilings & Circuit Breakers:** Set cloud `max-instances` / concurrency limits, configure billing alerts at `25%`, `50%`, and `80%` of monthly budget, and wire automated circuit breakers to shed non-essential proxy routes before runaway spend occurs.

---

## 7. Supply-Chain, Lockfiles & Secret-Gate Defense-in-Depth
* **Lockfile Pinning:** Always commit `package-lock.json` (Web/Node), Gradle version catalogs (`libs.versions.toml`), and pinned ESP32 Arduino core / library versions.
* **Dependency & SBOM Hygiene:** Periodically run `npm audit`, CycloneDX/SPDX SBOM exports on release tags, and keep Python CI tooling stdlib-only to eliminate PyPI supply-chain surface in build hooks.
* **Automated Secret & Privacy Gate (`check_secrets.py v2.0.0`):**
  * Installed via `python scripts/install_git_hooks.py` as `.git/hooks/pre-push` in every repository.
  * Scans tracked files and outgoing commit diffs for PEM/PuTTY private keys, GitHub tokens, GCP/Firebase (`AIza` prefix, OAuth `GOCSPX-` prefix, service-account JSONs, `google-services.json`), Cloudflare (API/R2/Tunnel `eyJhIjoi` tokens, `.dev.vars`), AWS (`AKIA`/`ASIA` key prefixes, `*.tfstate`), Azure (Storage keys, SAS tokens), Linux SBC `/etc/default/*` & `.env*` secrets, RFC1918/Tailscale CGNAT IPs (preserving SoftAP `192.168.4.0/1`), private `.lan`/`.home`/`.internal`/`.ts.net` hostnames, and local `C:\Users\<user>\...` paths.
  * Custom project-specific tokens (station callsigns, SSIDs, street names) live strictly in untracked `.secrets.local` (documented via `sample.secrets.local`).
* **Binary / Screenshot Review:** Automated text scanners do not inspect pixels. Always inspect screenshots (`images/`) before committing to ensure Wi-Fi passwords, MAC addresses, or real coordinates are cropped or redacted.
