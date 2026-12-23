// The JavaScript model must give the same answers as the Python one (tests/vectors.json).
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const text = readFileSync(join(here, "..", "docs", "data.js"), "utf8");
const DATA = JSON.parse(text.slice(text.indexOf("=") + 1).trim().replace(/;$/, ""));
const model = require(join(here, "..", "docs", "model.js"))(DATA);
const v = JSON.parse(readFileSync(join(here, "vectors.json"), "utf8"));

let checked = 0;
const close = (a, b, what) => {
  if (Math.abs(a - b) > 1e-5 * Math.max(1, Math.abs(b))) throw new Error(`${what}: ${a} != ${b}`);
  checked++;
};
for (const c of v.estimates) {
  const r = model.estimate(c.input);
  for (const [k, want] of Object.entries(c.year)) close(r.year[k], want, JSON.stringify(c.input) + " year " + k);
  for (const [k, want] of Object.entries(c.august)) close(r.months[7][k], want, JSON.stringify(c.input) + " august " + k);
  close(r.capacity_tons, c.capacity_tons, "capacity");
}
for (const b of v.bills) close(model.dewaElectricity(b.kwh), b.aed, "bill " + b.kwh);
console.log(`ok: ${v.estimates.length} estimates, ${checked} values equal to the Python model`);
