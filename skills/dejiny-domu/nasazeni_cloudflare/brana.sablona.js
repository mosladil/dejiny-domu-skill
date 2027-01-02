// Přihlašovací brána pro Cloudflare Workers. brana.js z této šablony vyrábí nasadit.sh – ručně neupravovat.
// Odpověď tu není, jen její otisk (SHA-256), který přihlašovací stránka uloží do cookie „rodokmen“.
const HASH = '{{HASH}}';

{{PRISTUP}}

function cookie(request, name) {
  const c = request.headers.get('cookie') || '';
  for (const part of c.split(';')) {
    const [k, ...v] = part.trim().split('=');
    if (k === name) return v.join('=');
  }
  return null;
}

async function loginPage(env, url, status) {
  const res = await env.ASSETS.fetch(new Request(new URL('/prihlaseni', url)));
  return new Response(await res.text(), {
    status,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/prihlaseni.html' || url.pathname === '/prihlaseni') return loginPage(env, url, 200);
    if (cookie(request, 'rodokmen') !== HASH && !(await googlePusti(request))) return loginPage(env, url, 401);
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    out.headers.set('Cache-Control', 'private, no-cache');
    return out;
  },
};
