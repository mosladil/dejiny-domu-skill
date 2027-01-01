// Značka webu v hlavičce, v přepínači webů a na kartě prohlížeče: domek s cihlovou střechou, nebo cedulka s číslem domu (web.json → znak).
const PISMO = [21, 17, 13, 10];   // velikost číslic podle jejich počtu
const cedulka = (cislo) => { const p = PISMO[cislo.length - 1] ?? 10;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" aria-hidden="true"><rect x="1" y="4" width="30" height="24" rx="4" fill="#a3342b"/><rect x="3" y="6" width="26" height="20" rx="2.5" fill="none" stroke="#fff" stroke-width="1.3"/><text x="16" y="${(16 + p * 0.355).toFixed(1)}" text-anchor="middle" font-family="Helvetica Neue, Arial, sans-serif" font-weight="700" font-size="${p}" fill="#fff">${cislo}</text></svg>`; };
const domek = (stred) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" aria-hidden="true"><path d="M16 2.500 29.500 14.500h-27z" fill="#a3342b"/><path d="M5.500 16h21v13h-21z" fill="#e6b873"/><path d="M12.500 20.500h7V29h-7z" fill="${stred}"/></svg>`;
export const znak = (stred, cislo) => (cislo ? cedulka(String(cislo)) : domek(stred));
