"""Preise für den Preisvergleich auffrischen (läuft in GitHub Actions, siehe .github/workflows/preise.yml).

Liest die Angebote aus MARKT in index.html, ruft die Artikelseiten der Shops ab und schreibt preise.json:
  { "stand": "JJJJ-MM-TT", "p": { "<shop>|<Name>": { "v": Preis je Gebinde, "t": [[ab Gebinde, Preis]], "d": zuletzt gelesen } },
    "lauf": { "zeit": UTC, "shops": { "<shop>": [gelesen, versucht] }, "hinweise": [Fehler und Preisänderungen] } }
Regeln: robots.txt gilt, höchstens eine Anfrage je Sekunde und Shop, keine Wiederholung. Lehnt ein Shop ab oder zeigt er eine
Bot-Prüfung, bleibt er für diesen Lauf stehen und die alten Preise behalten ihr altes Datum. Hornbach (hb) steht bewusst nicht in LESER.
Große Sprünge (unter 60 % oder über 170 %) gelten erst, wenn der nächste Lauf sie bestätigt ("w").
Aufruf: python preise/aktualisieren.py [--ordner HTML-Zwischenspeicher] [--nur he,toom]
"""
import concurrent.futures as cf, datetime, hashlib, html, json, math, os, re, sys, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (compatible; Preisabgleich/1.0; private Nutzung, zweimal pro Woche)'
GELD = r'(\d[\d.]*,\d\d)'
zahl = lambda s: float(s.replace('.', '').replace(',', '.'))


def text(t):
    t = re.sub(r'(?s)<!--.*?-->', '', t)
    t = re.sub(r'(?s)<(script|style|svg|noscript)\b.*?</\1>', '', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def meta(t, o):
    m = re.search(r'itemprop="price"[^>]*?content="([\d.]+)"|product:price:amount"\s+content="([\d.]+)"', t)
    return m and (round(float(m[1] or m[2]), 2), [])


def heim(t, o):   # heim-baustoffe.de: „Statt … Nur … EUR“, Staffel in m²/m/Stück; mit Staffel zählt der Staffelpreis
    s = text(t); i = s.find('Startseite »'); s = s[i:s.find('Frage zum Produkt', i)]
    if i < 0 or 'Preis auf Anfrage' in s: return None
    st = [(zahl(a or b), u, zahl(p)) for a, b, u, p in re.findall(r'(?:(\d[\d.]*) - \d[\d.]*|> (\d[\d.]*)) ([A-Z]{2,5}): ' + GELD + ' EUR', s)]
    vpe = re.search(r'pro VPE \( ?([\d.]+) (QM|LFM)\)', s)
    haupt = re.search(r'(?:Nur )?' + GELD + r' EUR(?: / (QM|LFM|KG|STK|FL))?(?! pro VPE)', re.sub(r'Statt ' + GELD + ' EUR', '', re.sub(GELD + r' EUR pro VPE \([^)]*\)', '', s)))
    if not haupt: return None
    if vpe and (not st or st[0][1] in ('QM', 'LFM')):
        q = float(vpe[1])
        if o[3] != 1 and abs(q / o[3] - 1) > 0.04: return None   # Inhalt 1 = Zeile rechnet in Stück
        if not st: return round(q * zahl(haupt[1]), 2), []
        return round(q * st[0][2], 2), [[math.ceil(a / q - 1e-6), round(q * p, 2)] for a, _, p in st[1:]]
    if not st: return zahl(haupt[1]), []
    return st[0][2], [[math.ceil(a), p] for a, _, p in st[1:]]


def anker(shop, n):   # woran man den Artikel in einer Übersichtsseite erkennt
    fbh = shop in ('fs', 'fp')
    for rx, f in (
        (r'^Tackerplatte (\d+) mm', lambda m: rf'kPa-{m[1]}-\d mm' if fbh else rf'Tackersystem Tackerplatte Faltplatte {m[1]}-\d WLG 045 '),
        (r'^PE-RT (\d+) × 2, (\d+) m', lambda m: rf'{m[1]} x 2 mm (?:/|- Rolle-) ?{m[2]} m'),
        (r'^Tackernadeln, 300', lambda m: r'kurz / 300 Stück'),
        (r'^Tackernadeln, 1000', lambda m: r'Standard / 1\.000 Stück' if fbh else r'100110CL-1000(?!-)'),
        (r'^Randdämmstreifen .* 25 m$', lambda m: r'Folienschürze 150 x 8 mm , 25 m' if fbh else r'100101RD-2SK'),
        (r'^Verteiler Edelstahl, (\d+) ', lambda m: rf'(?<!\d){m[1]}er Heizkreisverteiler Edelstahl mit Durchfluss'),
        (r'^Verteilerschrank Unterputz, (\d+)(?: bis (\d+))? ', lambda m: rf'PREMIUM Unterputz [^|]*\| für {m[1]}{"-" + m[2] if m[2] else ""} Heizkreise'),
        (r'^Klemmverschraubung 16', lambda m: r'(?<!\d)16 x 2 Klemmverschraubung'),
        (r'^Stellantrieb 230 V, stromlos', lambda m: r'VA 80 \| 230 V \| NC'),
        (r'^Verbundrohr 16 × 2, 200 m', lambda m: r'erbundrohr, nur Heizung, 16 x 2 mm, 200 m'),
    ):
        m = re.search(rx, n)
        if m: return f(m)


def liste(t, o):   # fussbodenheizungdirekt.de und selfio.de: „… Name … Regulärer Preis: 42,90 €“
    rx = anker(o[0], o[2])
    if not rx or '/produkte/' in o[1]: return meta(t, o)
    s = text(t); a = 0; p = []
    for m in re.finditer('Regulärer Preis: ' + GELD + ' €', s):
        if re.search(rx, s[max(a, m.start() - 420):m.start()]): p.append(zahl(m[1]))
        a = m.end()
    return (min(p, key=lambda v: abs(v - o[4])), []) if p else None


def daemm(t, o):   # daemmung.shop: Tabelle mit einer Zeile je Dicke
    d = re.search(r'(\d+) mm$', o[2]); m = d and re.search(rf'(?<!\d){d[1]} mm(?:mm)? {GELD} EUR / m²(.*?)Lieferung', text(t))
    return m and (zahl(m[1]), [[int(a), zahl(p)] for a, p in re.findall(r'Ab (\d+) m² ' + GELD + ' EUR', m[2])])


def holz(t, o):
    m = re.search(r'Stückweise ab ' + GELD + ' € / m²', text(t))
    return m and (zahl(m[1]), [])


LESER = {'he': heim, 'to': meta, 'kd': meta, 'hp': meta, 'ni': meta, 'fs': liste, 'fp': liste, 'ss': liste, 'sp': liste, 'ds': daemm, 'hh': holz}


def angebote():
    s = open(os.path.join(HIER, 'index.html'), encoding='utf-8').read()
    basis = dict(re.findall(r"^  (\w\w): \{ n: '[^']*', u: '([^']+)'", s, re.M))
    i = s.index('\nconst MARKT = ['); block = s[i:s.index('\n];', i)]; dec = json.JSONDecoder(); A = {}
    for m in re.finditer(r'\["\w\w",', block):
        o = dec.raw_decode(block, m.start())[0]
        if o[0] in LESER and isinstance(o[1], str): A[f'{o[0]}|{o[2]}'] = [o[0], (basis.get(o[0], '') if o[1][0] == '/' else '') + o[1]] + o[2:]
    m = re.search(r"const FBH_SET = \{.*?url: q => `([^`]+)`.*?p: (\[\[.*?\]\])", s)
    for q, p in json.loads(m[2]): A[f'ni|{q}'] = ['ni', m[1].replace('${q}', str(q)), str(q), 1, p]
    return A


class Abruf:
    def __init__(self, ordner): self.ordner, self.robots, self.zu = ordner, {}, {}

    def _lade(self, u):
        r = urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': 'text/html,*/*', 'Accept-Language': 'de-DE,de;q=0.9'})
        with urllib.request.urlopen(r, timeout=25) as x:
            b = x.read(); cs = x.headers.get_content_charset() or (re.search(rb'charset=["\']?([\w-]+)', b[:4000]) or [0, b'utf-8'])[1].decode()
        return b.decode('cp1252' if cs.lower().startswith('iso-8859') else cs, 'replace')

    def seite(self, u):
        f = self.ordner and os.path.join(self.ordner, hashlib.md5(u.encode()).hexdigest()[:12] + '.html')
        if f and os.path.exists(f): return open(f, encoding='utf-8').read()
        h = urllib.parse.urlsplit(u).netloc
        if h in self.zu: raise RuntimeError(self.zu[h])
        if h not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try: rp.parse(self._lade(f'https://{h}/robots.txt').splitlines())
            except urllib.error.HTTPError as e:
                if e.code != 404: self.zu[h] = f'robots.txt {e.code}'; raise RuntimeError(self.zu[h])
                rp.parse([])
            self.robots[h] = rp; time.sleep(1)
        if not self.robots[h].can_fetch('Preisabgleich', u): raise RuntimeError('laut robots.txt nicht erlaubt')
        try: t = self._lade(u)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429, 503): self.zu[h] = f'Shop lehnt ab ({e.code})'
            raise RuntimeError(f'HTTP {e.code}')
        finally: time.sleep(1)
        if len(t) < 6000 and re.search(r'captcha|bot.?(check|protection|pr[üu]f)|are you human|cf-challenge', t, re.I): self.zu[h] = 'Bot-Prüfung'; raise RuntimeError(self.zu[h])
        if f: open(f, 'w', encoding='utf-8').write(t)
        return t


def shop_lauf(A, ordner):   # ein Shop nach dem anderen Artikel, Seiten nur einmal
    ab, S, out = Abruf(ordner), {}, {}

    def hol(u):
        if u not in S:
            try: S[u] = ab.seite(u)
            except Exception as e: S[u] = e
        if isinstance(S[u], Exception): raise S[u]
        return S[u]
    for k, o in A:
        try:
            r = LESER[o[0]](hol(o[1]), o)
            if not r and LESER[o[0]] is liste and anker(o[0], o[2]):
                for n in (2, 3):
                    r = LESER[o[0]](hol(f'{o[1]}?p={n}'), o)
                    if r: break
            out[k] = r or 'Preis auf der Seite nicht gefunden'
        except Exception as e: out[k] = str(e) or type(e).__name__
    return out


def main():
    arg = sys.argv[1:]; ordner = arg[arg.index('--ordner') + 1] if '--ordner' in arg else None; nur = arg[arg.index('--nur') + 1].split(',') if '--nur' in arg else None
    ziel = os.path.join(HIER, 'preise.json'); heute = datetime.date.today().isoformat()
    try: alt = json.load(open(ziel, encoding='utf-8'))['p']
    except (OSError, ValueError, KeyError): alt = {}
    A = angebote(); G = {}
    for k, o in A.items():
        if not nur or o[0] in nur: G.setdefault(urllib.parse.urlsplit(o[1]).netloc, []).append((k, o))
    R = {}
    with cf.ThreadPoolExecutor(len(G) or 1) as ex:
        for r in ex.map(lambda g: shop_lauf(g, ordner), G.values()): R.update(r)
    neu, zeilen, gut, shops = {}, [], 0, {}
    for k, o in A.items():
        a = alt.get(k); war = a['v'] if a else o[4]; r = R.get(k)
        if r is not None: z = shops.setdefault(o[0], [0, 0]); z[1] += 1; z[0] += isinstance(r, tuple)
        if isinstance(r, tuple) and r[0] > 0:
            v, t = r; gut += 1; t = [x for x in t if x[0] > 1 and x[1] < v]
            if 0.6 <= v / war <= 1.7 or (a and a.get('w') and abs(a['w'] / v - 1) < 0.02):
                neu[k] = {'v': v, **({'t': t} if t else {}), 'd': heute}
                if abs(v / war - 1) > 0.002: zeilen.append(f'{k}: {war:.2f} → {v:.2f} €')
            else: neu[k] = {**(a or {'v': o[4], 'd': ''}), 'w': v}; zeilen.append(f'{k}: Sprung {war:.2f} → {v:.2f} €, wartet auf Bestätigung')
        else:
            if a: neu[k] = a
            if r is not None: zeilen.append(f'{k}: {r}')
    kopf = f'{gut} von {len(R)} Preisen gelesen'; zeilen.insert(0, ', '.join(f'{k} {a}/{b}' for k, (a, b) in shops.items()))
    print(kopf); print('\n'.join(zeilen))
    if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write(f'### {kopf}\n\n' + '\n'.join('- ' + z for z in zeilen) + '\n')
    if not gut: sys.exit('Kein einziger Preis gelesen, preise.json bleibt unverändert.')
    with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{"stand": "%s", "p": {\n' % heute + ',\n'.join(f'{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in sorted(neu.items())) + '\n},\n"lauf": '
                + json.dumps({'zeit': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'shops': shops, 'hinweise': zeilen[1:60]}, ensure_ascii=False) + '}\n')


if __name__ == '__main__': main()
