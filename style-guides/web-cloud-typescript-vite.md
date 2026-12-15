# Style Guide: Web & Cloud Applications (TypeScript / Vite)

**License:** `CC-BY-4.0` | **Reference Heritage:** `space-weather-monitor` (proven JS ESM MVC + XSS/CSV/Verify standards)

---

## 1. Language Baseline: TypeScript Default vs. JS ESM Continuity
* **Greenfield Web & Edge Projects:** Default to **TypeScript (`strict: true`) + Vite + Vitest + ESLint**. Compile-time type checking (`tsc --noEmit`) catches API schema drift across `HEALTH`/`STATE_SNAPSHOT` payloads and shares exact `shared/types.ts` contracts between browser SPAs and edge proxies (e.g., Cloudflare Workers).
* **Mature JavaScript (ESM) Applications:** Existing production JS ESM apps (such as `space-weather-monitor`) are **NOT** required to rewrite to TypeScript. Retain JS ESM with optional JSDoc `@ts-check` annotations while sharing all architectural, security, and verification invariants below.

## 2. Symmetric MVC & Safe Persistence
Enforce strict separation of concerns across `src/`:
* **Models (`src/models/`):** Pure data normalization, physics/telemetry transforms, and upstream parsing. **Never** access `document`, `window`, DOM nodes, or `localStorage` inside models.
* **Views (`src/views/`):** Pure DOM/canvas rendering from state snapshots. **Never** call `fetch()` or mutate model state directly inside views.
* **Core / Controllers (`src/core/`, `src/ui/`):** Own bootstrap, timers, dependency injection, and persistence hydration.
* **Safe Storage (`safeStorage`):** Wrap all `localStorage` / `sessionStorage` access in `try/catch` guards with in-memory fallback so private browsing, iframe sandboxes, or strict CSP contexts never throw.
* **Config-Driven Vocabulary:** Centralize thresholds, KPI color maps, and URL allowlists in `src/config/`, avoiding scattered magic numbers.

## 3. Mandatory XSS & Export Safety
Untrusted upstream APIs (e.g., external space-weather feeds, device filenames, NTRIP metadata) MUST NEVER enter the DOM or CSV exports unescaped:
1. **`escapeHtml(text)`:** Escape `&`, `<`, `>`, `"`, `'` before interpolating any dynamic string into HTML templates (prefer `textContent` wherever plain text suffices).
2. **`safeExternalUrl(url)`:** Parse via `new URL(...)` and allow only `https:` or `http:` schemes (rejecting `javascript:`, `data:`, and `vbscript:`).
3. **`csvSafeCell(value)`:** Neutralize spreadsheet formula-injection prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`) by prepending a single quote (`'`) before CSV quoting.
4. **Zero Secret Injection in DOM/URLs:** Never embed API keys in query strings rendered into `<a>` `href` tags or browser-shipped bundles. Route authenticated third-party calls through a rate-limited edge proxy (see [IoT-to-Cloud Zero-Trust & FinOps](../security/iot-cloud-zero-trust-finops.md)).

## 4. Verification Gate (`npm run verify`)
Every Web/Cloud repo exposes a single deterministic verification script (`scripts/verify.mjs`) wired to `npm run verify`:
1. `npm run lint` (ESLint)
2. `npm run typecheck` (`tsc --noEmit` for TypeScript repos)
3. `npm test` (Vitest unit + offline fixture tests -- zero live internet dependency)
4. `npm run build` (`vite build`)
5. `python scripts/check_secrets.py` (pre-push secret/privacy scan)

Static-first SPAs should cache upstream responses cleanly, handle offline/degraded feeds gracefully, and avoid unbounded client polling loops.
