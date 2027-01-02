"""Volitelné přihlášení účtem Google přes Cloudflare Access: kód, který export vloží do brány webu.

web.json → prihlaseni.google = {"tym": "<jméno týmu>", "aud": "<AUD tag aplikace>"}. Bez něj zůstává jen heslo; s ním je heslo nepovinné.
Nástroj se nespouští sám, používá ho export_web.py. Návod: reference/web.md, Přihlášení účtem Google.
"""
import json, os, re, secrets

BEZ_GOOGLE = "// <pristup> jen heslo\nconst googlePusti = async () => false;\n// </pristup>"


def chyba_google(login):
    """Popis chyby v prihlaseni.google, nebo None."""
    login = login or {}
    g = login.get("google")
    if g is None:
        return None
    if not isinstance(g, dict) or set(g) != {"tym", "aud"}:
        return "prihlaseni.google má mít právě dvě položky: tym a aud (e-maily patří jen do Cloudflare)"
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", str(g["tym"])):
        return "prihlaseni.google.tym je jen jméno týmu, tedy to před .cloudflareaccess.com"
    if not re.fullmatch(r"[0-9a-f]{64}", str(g["aud"])):
        return "prihlaseni.google.aud má být AUD tag aplikace z Cloudflare Access (64 znaků 0–9 a–f)"
    if login.get("otevreny") or login.get("hosting"):
        return "prihlaseni.google nejde použít s otevreny ani hosting"
    return None


def priprav(login):
    """Google bez hesla: místo odpovědi náhodná, kterou nikdo nezná. Všechny brány tak zůstanou zavřené a dovnitř pustí jen Google."""
    login = login or {}
    if login.get("google") and not str(login.get("odpoved") or "").strip():
        login.update(odpoved=secrets.token_hex(32), jen_google=True)
    return login


def jen_cloudflare(login, na_cloudflare):
    """Upozornění: přihlášení jen Googlem jinde než za Cloudflare Access nikoho nepustí (web zůstane zavřený)."""
    if (login or {}).get("jen_google") and not na_cloudflare:
        print("POZOR: přihlášení jen účtem Google funguje jen na webu nasazeném na Cloudflare s vlastní doménou. "
              "Jinde se nepřihlásí nikdo, tam nastavte i prihlaseni.odpoved.")


def stranka(html, login):
    """Přihlašovací stránka bez políčka na heslo, když se přihlašuje jen Googlem. Vidí ji, koho Cloudflare pustil, ale brána ne."""
    if not (login or {}).get("jen_google"):
        return html
    html = re.sub(r"<form\b.*?</form>", '<p data-jen-google>Přihlášení účtem Google se nepovedlo ověřit. Zkuste to za chvíli znovu.</p>\n'
                  '    <p><a href="/">Zkusit znovu</a> · <a href="/cdn-cgi/access/logout">Přihlásit se jiným účtem</a></p>', html, count=1, flags=re.S)
    return re.sub(r"  <script>.*?</script>\n", "", html, count=1, flags=re.S)


def vloz(brana, login, web):
    """Šablona brány s vloženým ověřením. `web` = složka se souborem pristup.sablona.js."""
    g = (login or {}).get("google")
    if not g:
        return brana.replace("{{PRISTUP}}", BEZ_GOOGLE)
    sablona = os.path.join(web, "pristup.sablona.js")
    if "{{PRISTUP}}" not in brana or not os.path.exists(sablona):
        raise SystemExit("CHYBA: brána webu přihlášení účtem Google neumí. Aktualizujte projekt: "
                         "python3 -I <skill>/tools/novy_projekt.py <složka projektu>")
    with open(sablona, encoding="utf-8") as f:
        kod = f.read().strip()
    return brana.replace("{{PRISTUP}}", kod.replace("{{GOOGLE}}", json.dumps({"tym": g["tym"], "aud": g["aud"]})))
