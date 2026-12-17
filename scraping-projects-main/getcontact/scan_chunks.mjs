// Pindai chunk Next.js Number Lookup: cari konteks di sekitar kata kunci.
import { readFileSync, readdirSync } from 'node:fs';

const dir = new URL('./data/raw/lookup_chunks/', import.meta.url).pathname;
const keywords = process.argv.slice(2);
const files = readdirSync(dir).filter((f) => f.endsWith('.js'));

for (const kw of keywords) {
  const re = new RegExp(kw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i');
  console.log(`\n########## "${kw}" ##########`);
  let hits = 0;
  for (const f of files) {
    const src = readFileSync(dir + f, 'utf-8');
    let m, idx = 0;
    const g = new RegExp(re.source, 'gi');
    while ((m = g.exec(src)) && hits < 6) {
      const s = Math.max(0, m.index - 180), e = Math.min(src.length, m.index + 260);
      console.log(`--- ${f} @${m.index}: ...${src.slice(s, e).replace(/\s+/g, ' ')}...`);
      hits++;
    }
  }
  if (!hits) console.log('(tidak ditemukan)');
}
