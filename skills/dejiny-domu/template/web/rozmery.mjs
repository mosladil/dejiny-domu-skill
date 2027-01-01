// Po sestavení doplní obrázkům šířku a výšku (stránka při načítání neposkakuje) a v textu příběhů odložené načtení.
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const pamet = new Map();
function rozmer(f) {
  if (pamet.has(f)) return pamet.get(f);
  let r = null;
  if (existsSync(f)) { const b = readFileSync(f);
    if (b[0] === 0xff && b[1] === 0xd8) for (let i = 2; i < b.length - 9 && b[i] === 0xff;) {
      const m = b[i + 1];
      if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) { r = [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; break; }
      i += 2 + b.readUInt16BE(i + 2);
    } }
  pamet.set(f, r); return r;
}
export default () => ({ name: 'rozmery-obrazku', hooks: { 'astro:build:done': ({ dir }) => {
  const koren = fileURLToPath(dir);
  for (const f of readdirSync(koren, { recursive: true }).filter((x) => x.endsWith('.html'))) {
    const s = readFileSync(koren + f, 'utf8'); let n = 0;
    const t = s.replace(/<img\b[^>]*>/g, (tag) => {
      const src = /\ssrc="(\/(?:img|zdroje|model)\/[^"?]+\.jpe?g)"/.exec(tag)?.[1]; if (!src) return tag;
      n += 1; let p = '';
      const r = !/\swidth=/.test(tag) && rozmer(koren + src.slice(1)); if (r) p += ` width="${r[0]}" height="${r[1]}"`;
      if (n > 1 && f.startsWith('pribehy') && !/\sloading=/.test(tag)) p += ' loading="lazy"';
      return tag.replace('<img', `<img${p}`);
    });
    if (t !== s) writeFileSync(koren + f, t);
  }
} } });
