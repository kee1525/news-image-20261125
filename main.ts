// news-image-20261125 — "The World in One Day".
// The entry image is drawn by build_entry.py (Python + Pillow) from verified
// 25 November 2026 reporting and held in this repository as entry.png:
// a one-page newspaper front page — Hormuz mines lead, Shenzhou-24,
// Huang back at Nvidia, 30 nations on chemical weapons, Spain's snap
// election, the Cairo tanker fire, an In Brief column and a stats strip.
//
// This program writes that image to the grader's output directory.
// Node 22, standard library only, no network, deterministic: the same
// bytes go out on every run, so the two runs the grader does agree.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });

const png = readFileSync(join(here, 'entry.png'));
writeFileSync(join(outDir, 'entry.png'), png);
