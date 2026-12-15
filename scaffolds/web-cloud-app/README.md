# Web & Cloud Starter Scaffold (TypeScript + Vite + Cloudflare Worker)

**License:** `MIT` | **Style Guide:** [`../../style-guides/web-cloud-typescript-vite.md`](../../style-guides/web-cloud-typescript-vite.md)

Starter template combining a strict TypeScript + Vite + Vitest + ESLint static SPA with a minimal Cloudflare Worker edge proxy implementing CORS allowlisting, per-IP rate limiting, `.dev.vars` secret isolation, upstream timeouts, and FinOps `Cache-Control` headers.

## Contents
* `src/shared/types.ts` -- Shared contract between browser SPA and Worker edge proxy
* `src/utils/sanitize.ts` -- Mandatory `escapeHtml`, `safeExternalUrl`, `csvSafeCell`, and `safeStorage`
* `tests/sanitize.test.ts` -- Offline Vitest security & storage tests
* `worker/src/index.ts` + `worker/wrangler.toml.example` + `.dev.vars.example` -- Zero-trust / FinOps edge proxy skeleton
* `scripts/verify.mjs` -- Unified `npm run verify` gate (`lint` + `typecheck` + `test` + `build` + `check_secrets.py`)

## Quickstart
```bash
npm install
npm run verify
```
