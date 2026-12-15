import { execSync } from "node:child_process";
import { existsSync } from "node:fs";

const steps = [
  "npm run lint",
  "npm run typecheck",
  "npm test",
  "npm run build"
];

if (existsSync("scripts/check_secrets.py")) {
  steps.push("python scripts/check_secrets.py");
}

for (const cmd of steps) {
  console.log(`[verify] Running: ${cmd}`);
  execSync(cmd, { stdio: "inherit" });
}

console.log("[PASS] Web/Cloud verification gate complete.");
