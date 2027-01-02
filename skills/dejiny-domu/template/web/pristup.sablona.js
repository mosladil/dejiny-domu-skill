// <pristup> Přihlášení účtem Google přes Cloudflare Access (web.json → prihlaseni.google). Do brány ho vkládá export.
// Samostatný kus bez knihoven pro Cloudflare Workers i Netlify Edge: googlePusti(request) → true jen s platným tokenem.
// Přítomnost hlavičky nestačí, tu si může poslat kdokoli. Při jakékoli chybě false = brána nepustí (chce heslo, je-li nějaké).
const GOOGLE = {{GOOGLE}};
const GOOGLE_TYM = `https://${GOOGLE.tym}.cloudflareaccess.com`;
const KLICE_MS = 3600e3, ZNOVU_MS = 10e3;   // jak dlouho klíče platí v paměti; nejdřív za jak dlouho se ptát znovu
const klice = { podle: new Map(), nacteno: 0, pokus: 0 };

const zBase64 = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (z) => z.charCodeAt(0));
const zJson = (s) => JSON.parse(new TextDecoder().decode(zBase64(s)));

async function klicGoogle(kid) {
  const ted = Date.now();
  const cerstve = ted - klice.nacteno < KLICE_MS;
  if (cerstve && klice.podle.has(kid)) return klice.podle.get(kid);
  // neznámý klíč = výměna klíčů, nebo podvrh: ptát se smí jen občas
  if (ted - klice.pokus < ZNOVU_MS) return null;
  try {
    const res = await fetch(`${GOOGLE_TYM}/cdn-cgi/access/certs`, { signal: AbortSignal.timeout(3000) });
    if (!res.ok) return null;
    const podle = new Map();
    for (const k of (await res.json()).keys) {
      if (k.kty !== 'RSA' || !k.kid) continue;
      podle.set(k.kid, await crypto.subtle.importKey('jwk', { kty: 'RSA', n: k.n, e: k.e },
        { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']));
    }
    klice.podle = podle;
    klice.nacteno = Date.now();
    return podle.get(kid) || null;
  } finally {
    klice.pokus = Date.now();   // až po odpovědi, ať souběžné požadavky jedné stránky nespadnou na heslo
  }
}

async function googlePusti(request) {
  try {
    const casti = (request.headers.get('Cf-Access-Jwt-Assertion') || '').split('.');
    if (casti.length !== 3) return false;
    const hlava = zJson(casti[0]), telo = zJson(casti[1]), ted = Date.now() / 1000;
    if (hlava.alg !== 'RS256' || typeof hlava.kid !== 'string') return false;
    if (telo.iss !== GOOGLE_TYM || ![].concat(telo.aud).includes(GOOGLE.aud)) return false;
    if (typeof telo.exp !== 'number' || telo.exp <= ted) return false;
    if (telo.nbf !== undefined && !(telo.nbf <= ted + 30)) return false;   // 30 s na rozdíl hodin
    const klic = await klicGoogle(hlava.kid);
    return !!klic && await crypto.subtle.verify('RSASSA-PKCS1-v1_5', klic, zBase64(casti[2]),
      new TextEncoder().encode(`${casti[0]}.${casti[1]}`));
  } catch {
    return false;
  }
}
// </pristup>
