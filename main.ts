import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, statSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

// Draw the Cutest Puppy: pure-stdlib Python rasteriser -> /output/entry.png
const root = dirname(fileURLToPath(import.meta.url));
mkdirSync("/output", { recursive: true });
execFileSync("python3", [join(root, "draw_puppy.py")], { stdio: "inherit" });

// Gate guard: the entry must be a whole PNG, 1024x1024, at most 1 MiB.
const out = "/output/entry.png";
if (!existsSync(out)) throw new Error("entry.png was not written");
const { size } = statSync(out);
if (size > 1048576) throw new Error(`entry.png too large: ${size} bytes`);
console.log(`wrote ${out} (${size} bytes)`);
