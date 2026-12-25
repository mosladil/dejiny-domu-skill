// Podklad bloku „Dnes před lety“ (components/Vyroci.astro).
import site from '../../data/site.json';
import { odkazyVTextu } from '../../lib/data.js';

export const GET = () => new Response(JSON.stringify((site.vyroci ?? []).map((v) => ({ ...v, text: odkazyVTextu(v.text) }))),
  { headers: { 'content-type': 'application/json; charset=utf-8' } });
