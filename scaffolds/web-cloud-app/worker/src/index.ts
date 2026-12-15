import type { ProxyErrorResponse, TelemetryEnvelope } from "../../src/shared/types";

export interface Env {
  ALLOWED_ORIGINS: string;
  UPSTREAM_URL: string;
  CACHE_TTL_SECONDS: string;
  UPSTREAM_API_KEY?: string;
}

const ipWindow = new Map<string, { count: number; resetMs: number }>();
const RATE_LIMIT_MAX = 60;
const RATE_LIMIT_WINDOW_MS = 60_000;

function isOriginAllowed(origin: string | null, allowlistCsv: string): boolean {
  if (!origin) {
    return false;
  }
  const allowed = allowlistCsv.split(",").map((s) => s.trim()).filter(Boolean);
  return allowed.includes(origin);
}

function checkRateLimit(clientIp: string, nowMs: number): boolean {
  const entry = ipWindow.get(clientIp);
  if (!entry || nowMs >= entry.resetMs) {
    ipWindow.set(clientIp, { count: 1, resetMs: nowMs + RATE_LIMIT_WINDOW_MS });
    return true;
  }
  if (entry.count >= RATE_LIMIT_MAX) {
    return false;
  }
  entry.count = entry.count + 1;
  return true;
}

function jsonResponse(body: TelemetryEnvelope | ProxyErrorResponse, status: number, origin: string, ttlSeconds: number): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": origin,
      "Vary": "Origin",
      "Cache-Control": status === 200 ? `public, max-age=${ttlSeconds}, stale-while-revalidate=60` : "no-store"
    }
  });
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const origin = request.headers.get("Origin");
    if (!isOriginAllowed(origin, env.ALLOWED_ORIGINS)) {
      return jsonResponse({ error: "Origin not allowed", code: 403 }, 403, "null", 0);
    }

    if (request.method !== "GET") {
      return jsonResponse({ error: "Method not allowed", code: 405 }, 405, origin!, 0);
    }

    const clientIp = request.headers.get("CF-Connecting-IP") ?? "unknown";
    if (!checkRateLimit(clientIp, Date.now())) {
      return jsonResponse({ error: "Rate limit exceeded", code: 429 }, 429, origin!, 0);
    }

    const ttl = Math.max(60, Number.parseInt(env.CACHE_TTL_SECONDS || "300", 10) || 300);
    const headers: Record<string, string> = { "Accept": "application/json" };
    if (env.UPSTREAM_API_KEY) {
      headers["Authorization"] = `Bearer ${env.UPSTREAM_API_KEY}`;
    }

    const upstreamResp = await fetch(env.UPSTREAM_URL, {
      method: "GET",
      headers,
      signal: AbortSignal.timeout(5000)
    });

    if (!upstreamResp.ok) {
      return jsonResponse({ error: "Upstream unavailable", code: 502 }, 502, origin!, 0);
    }

    const data = (await upstreamResp.json()) as TelemetryEnvelope;
    return jsonResponse(data, 200, origin!, ttl);
  }
};
