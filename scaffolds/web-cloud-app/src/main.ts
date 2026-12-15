import type { TelemetryEnvelope } from "./shared/types";
import { escapeHtml, safeExternalUrl, safeStorage } from "./utils/sanitize";

function renderDashboard(envelope: TelemetryEnvelope): void {
  const root = document.getElementById("app");
  if (!root) {
    return;
  }

  const savedFilter = safeStorage.getItem("filter") ?? "all";
  const rows = envelope.items
    .map(
      (item) =>
        `<li><strong>${escapeHtml(item.app)}</strong> (${escapeHtml(item.deviceId)}): DRAM free ${item.dramFreeBytes} B</li>`
    )
    .join("");

  const docsUrl = safeExternalUrl("https://github.com/rguilmet/engineering-blueprint");
  root.innerHTML = `
    <h1>Telemetry Snapshot</h1>
    <p>Source: ${escapeHtml(envelope.source)} | Filter: ${escapeHtml(savedFilter)}</p>
    <ul>${rows}</ul>
    <a href="${escapeHtml(docsUrl)}" rel="noopener noreferrer">Playbook Docs</a>
  `;
}

const sampleEnvelope: TelemetryEnvelope = {
  source: "offline-sample",
  cachedAtUtc: "2026-12-15T00:00:00Z",
  ttlSeconds: 300,
  items: [
    {
      deviceId: "001122AABBCC",
      app: "INST",
      fwVersion: "0.1.0",
      tsUtc: "2026-12-15T00:00:00Z",
      dramFreeBytes: 184320,
      dramLargestBytes: 110592,
      i2c0Errors: 0,
      sdOk: true
    }
  ]
};

renderDashboard(sampleEnvelope);
