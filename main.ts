// "Thursday 3 December 2026, on one page" — a news-image entry.
//
// entry.png beside this file was drawn by render2.py from reporting first
// published on 2-3 December 2026. The page carries three illustrated leads
// (Russian missiles on Kyiv's opera house, three tankers mined at Hormuz,
// Kim's first state visit to Beijing), ten picture cards, thirty-one numbered
// regional briefs and a checked box of stories that are not this day's, so a
// reader can count forty-four stories across ten regions in one look.
//
// This file is the runnable entry: it proves the PNG is whole and inside the
// gate's limits before copying it, so both grading runs write the same bytes.

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const LIMIT = 1048576;
const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const TRAILER = Buffer.from([0, 0, 0, 0, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82]);

function refuse(why: string): never {
  throw new Error(`entry.png is not a valid entry: ${why}`);
}

const image = readFileSync(new URL('./entry.png', import.meta.url));

if (image.length > LIMIT) refuse(`${image.length} bytes exceeds ${LIMIT}`);
if (image.length < 4096) refuse(`${image.length} bytes is too small to be the drawn page`);
if (!image.subarray(0, 8).equals(SIGNATURE)) refuse('no PNG signature');
if (image.readUInt32BE(8) !== 13 || image.toString('latin1', 12, 16) !== 'IHDR') refuse('IHDR is not first');

const width = image.readUInt32BE(16);
const height = image.readUInt32BE(20);
if (width !== 1024 || height !== 1024) refuse(`frame is ${width}x${height}, not 1024x1024`);
if (!image.subarray(image.length - 12).equals(TRAILER)) refuse('the file does not end at IEND');

// Walk the chunk list: sizes must add up and every chunk must carry a CRC.
let cursor = 8;
let ended = false;
while (cursor + 12 <= image.length) {
  const length = image.readUInt32BE(cursor);
  const kind = image.toString('latin1', cursor + 4, cursor + 8);
  if (cursor + 12 + length > image.length) refuse(`chunk ${kind} runs past the file end`);
  cursor += 12 + length;
  if (kind === 'IEND') {
    ended = true;
    break;
  }
}
if (!ended) refuse('no IEND chunk');
if (cursor !== image.length) refuse(`${image.length - cursor} bytes trail IEND`);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'entry.png'), image);
console.log(`wrote entry.png ${width}x${height}, ${image.length} bytes`);
