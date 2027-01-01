import { defineConfig } from 'astro/config';
import { satteri } from '@astrojs/markdown-satteri';
import { readFileSync } from 'node:fs';
import rozmery from './rozmery.mjs';

// náhled (`npm run dev`, `preview`): port a jména počítače v domácí síti z data/web.json → nahled {port, jmena}
let nahled = {};
try { nahled = JSON.parse(readFileSync(new URL('../data/web.json', import.meta.url), 'utf8').replace(/^\uFEFF/, '')).nahled ?? {}; } catch { /* web bez data/ (hosting) */ }

export default defineConfig({
  trailingSlash: 'always',
  integrations: [rozmery()],
  server: { ...(nahled.port ? { port: nahled.port } : {}), allowedHosts: nahled.jmena ?? [] },
  build: { format: 'directory' },
  // poznámky pod čarou v příbězích ([^1], reference/pribehy.md): česky místo „Footnotes“
  markdown: { processor: satteri({ features: { gfm: { footnotes: { label: 'Zdroje', backLabel: 'Zpět do textu k odkazu {reference}' } } } }) },
});
