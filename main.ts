// news-image-20261203 — "Sum up 3 December's world news in one image".
//
// The poster is drawn at build time by gen_poster.py in this repository and
// checked in here as entry.png. This program only moves that finished image
// into the output directory the harness provides, so it needs no network,
// no fonts and no extra packages at run time.
//
// Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
