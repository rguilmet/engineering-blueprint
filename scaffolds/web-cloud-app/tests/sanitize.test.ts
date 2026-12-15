import { describe, expect, it } from "vitest";
import { csvSafeCell, escapeHtml, safeExternalUrl, safeStorage } from "../src/utils/sanitize";

describe("sanitize utilities", () => {
  it("escapes HTML special characters", () => {
    expect(escapeHtml('<script>alert("x")</script>')).toBe(
      "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"
    );
  });

  it("blocks dangerous URL schemes and permits https", () => {
    expect(safeExternalUrl("javascript:alert(1)")).toBe("#");
    expect(safeExternalUrl("https://example.com/status")).toBe("https://example.com/status");
  });

  it("neutralizes spreadsheet formula prefixes in CSV cells", () => {
    expect(csvSafeCell("=SUM(A1:A2)")).toBe("\"'=SUM(A1:A2)\"");
    expect(csvSafeCell("+cmd|'/C calc'!A0")).toBe("\"'+cmd|'/C calc'!A0\"");
    expect(csvSafeCell("normal")).toBe("\"normal\"");
  });

  it("reads and writes via safeStorage without throwing", () => {
    safeStorage.setItem("demo_key", "ok");
    expect(safeStorage.getItem("demo_key")).toBe("ok");
  });
});
