import json
"""Erzeugt die Belegtabelle (View 'belege') und exportiert sie als CSV/XLSX."""
import sqlite3, re, json, csv, sys
db = sys.argv[1]
c = sqlite3.connect(db)
VOLNAME = {'N1': 'Nürnberg 1 (CDS 1, 1862)', 'N2': 'Nürnberg 2 (CDS 2, 1864)', 'N3': 'Nürnberg 3 (CDS 3, 1864)',
           'N4': 'Nürnberg 4 (CDS 10, 1872)', 'N5': 'Nürnberg 5 (CDS 11, 1874)', 'R1': 'Regensburg, Landshut, Mühldorf, München (CDS 15, 1878)','A1': 'Augsburg 1 (CDS 4, 1865)', 'A2': 'Augsburg 2 (CDS 5, 1866)', 'A3': 'Augsburg 3 (CDS 22, 1892)',
           'A4': 'Augsburg 4 (CDS 23, 1894)', 'A5': 'Augsburg 5 (CDS 25, 1896)', 'A6': 'Augsburg 6 (CDS 29, 1906)', 'A7': 'Augsburg 7 (CDS 32, 1917)', 'A8': 'Augsburg 8 (CDS 33, 1928)',
           'A9': 'Augsburg 9 (CDS 34, 1929)',
           'RI': 'Richental, Konzilschronik (MGH 2019)', 'LI': 'Lirer, Schwäbische Chronik (Druck 1486)', 'BC1': 'Basler Chroniken 1 (1872)', 'BC2': 'Basler Chroniken 2 (1880)', 'BC3': 'Basler Chroniken 3 (1887)', 'BC4': 'Basler Chroniken 4 (1890)', 'BC5': 'Basler Chroniken 5 (1895)', 'BC6': 'Basler Chroniken 6 (1902)', 'ZC1': 'Zimmerische Chronik 1 (1881)', 'ZC2': 'Zimmerische Chronik 2 (1881)',
           'ZC3': 'Zimmerische Chronik 3 (1881)', 'ZC4': 'Zimmerische Chronik 4 (1882)',
           'BS1': 'Braunschweig 1 (CDS 6, 1868)', 'MD1': 'Magdeburg 1 (CDS 7, 1869)', 'S1': 'Straßburg 1 (CDS 8, 1870)',
           'S2': 'Straßburg 2 (CDS 9, 1871)', 'K1': 'Köln 1 (CDS 12, 1875)', 'K2': 'Köln 2 (CDS 13, 1876)',
           'K3': 'Köln 3 (CDS 14, 1877)', 'BS2': 'Braunschweig 2 (CDS 16, 1880)', 'MZ1': 'Mainz 1 (CDS 17, 1881)',
           'MZ2': 'Mainz 2 (CDS 18, 1882)', 'L1': 'Lübeck 1 (CDS 19, 1884)', 'DN': 'Dortmund, Neuss (CDS 20, 1887)',
           'SO': 'Soest (CDS 21, 1889)', 'SD': 'Soest und Duisburg (CDS 24, 1895)', 'L2': 'Lübeck 2 (CDS 26, 1899)',
           'MD2': 'Magdeburg 2 (CDS 27, 1899)', 'LG': 'Lüneburg (CDS 36, 1931)'}
sys.path.insert(0, __import__('os').path.dirname(__file__))
from mgh_meta import META as MGH_META, COMPOSED as MGH_COMPOSED
for _k, _v in MGH_META.items():
    VOLNAME[_k] = _v[1]
VOLNAME.update({'WB1': 'Buch Weinsberg 1 (1886)', 'WB2': 'Buch Weinsberg 2 (1887)', 'WB3': 'Buch Weinsberg 3 (1897)', 'WB4': 'Buch Weinsberg 4 (1898)', 'SP': 'Spalatins historischer Nachlass 1 (1851)', 'LR': 'Tagebuch des Lucas Rem (1861)', 'GM1': 'Gemeiner, Regensburgische Chronik 1 (1800)', 'GM2': 'Gemeiner, Regensburgische Chronik 2 (1803)', 'GM3': 'Gemeiner, Regensburgische Chronik 3 (1821)', 'GM4': 'Gemeiner, Regensburgische Chronik 4 (1824)', 'AR': 'Andreas von Regensburg, Sämtliche Werke (1903)', 'SA1': 'Sastrow, Herkommen 1 (1823)', 'SA2': 'Sastrow, Herkommen 2 (1824)', 'SA3': 'Sastrow, Herkommen 3 (1824)', 'LE': 'Leodius, Annales Palatini (1665)'})
src = dict(c.execute('select vol, source_id from volumes'))
ZONE = {'text': 'Quellentext', 'app': 'Anmerkung (Lesarten/Kommentar)', 'comm': 'Anmerkung (Kommentar)', 'head': 'Kolumnentitel'}
REL = {'J': 'Beleg', 'R': 'Randbeleg', 'G': 'Glocke/Signal', '?': 'unsicher'}
YEAR = re.compile(r'(?<!\d)(1[0-6]\d\d)(?!\d)')

def link(vol, seq):
    s = src[vol]
    if vol.startswith('KD'):
        return ''
    if s.startswith('bsb'):
        return f'https://www.digitale-sammlungen.de/de/view/{s}?page={seq}'
    if s.startswith('ia:'):
        return f'https://archive.org/details/{s[3:]}/page/n{seq - 1}/mode/1up'
    if s.startswith('mgh:'):
        lab = c.execute('select label from pages where vol=? and seq=?', (vol, seq)).fetchone()[0]
        m = re.search(r'\((a\d+)\)', lab)
        return 'https://edition.mgh.de/001/html/1a.html' + ('#' + m.group(1) if m else '')
    if s.startswith('ws:Lirer|'):
        return 'https://de.wikisource.org/wiki/Seite:' + s.split('|', 1)[1].replace(' ', '_') + f'/{seq}'
    if s.startswith('ws:'):
        b = re.search(r'Band (\d)', s).group(1)
        return f'https://de.wikisource.org/wiki/Seite:De_Zimmerische_Chronik_{b}_{seq:03d}.jpg'
    return f'https://digibus.ub.uni-stuttgart.de/viewer/image/{s}/{seq}/'

zt = {}
for vol, seq, zone, text in c.execute('select vol, seq, zone, text from zones'):
    zt[(vol, seq, zone)] = text

# Bereich: erstes Glied der Kategorie, das sich zuordnen lässt (z. B. "Orgel/Begräbnis" -> Orgel -> Liturgie/Kirche)
import os as _os
_df = _os.path.join(_os.path.dirname(__file__), '..', 'review', 'datierung_korrektur.json')
DFIX = {(a, b, c_, d): (y, bs) for a, b, c_, d, y, bs in (json.load(open(_df)) if _os.path.exists(_df) else [])}
TE_DEUM = re.compile(r'\bt[eco]\s*d[eo][uvn]m\b|\btedeum', re.I)
SALVE = re.compile(r'\bsal[uv]e\b(?!\s+(?:sancta|festa|parens|crux|sancte))', re.I)
def norm_ws(x): return re.sub(r'\s+', ' ', x)
SEG = [
    ('Glocken/Signale', ['glocke']),
    ('Klang/Lärm', ['klang', 'lärm', 'jubel']),
    ('Trompeter/Pauker', ['trompeter', 'pauker', 'herold']),
    ('Militär/Signale', ['militär', 'signal', 'trommler', 'trommel']),
    ('Stadtpfeifer/Spielleute', ['türmer', 'stadtpfeifer', 'spielleute', 'spielmann', 'fahrende', 'pfeifer', 'bläser']),
    ('Hofmusik/Herrscher', ['hofkapelle', 'hofmusik', 'herrscher']),
    ('Begräbnis/Totengedenken', ['begräbnis']),
    ('Schule/Bettelgesang', ['schule', 'chorknaben', 'neujahrssingen']),
    ('Liturgie/Kirche', ['liturgie', 'orgel', 'organist', 'kantor', 'kantorei', 'psalm', 'hymnus', 'mehrstimmigkeit', 'stiftung', 'gebet', 'kirche']),
    ('Tanz/Fest', ['tanz', 'tanzhaus', 'fastnacht', 'mummerei', 'fest', 'bankett', 'hochzeit', 'ständchen']),
    ('Lied/weltlicher Gesang', ['lied', 'meistergesang', 'gedicht', 'gesangbuch', 'spott', 'gesang']),
    ('Musiker/Instrumente', ['musiker', 'musizieren', 'musikerziehung', 'instrument', 'laute', 'geige', 'sackpfeife', 'hackbrett', 'saiten', 'pfeife', 'zinken', 'musik', 'eid']),
    ('Wissen/Legende', ['musiktheorie', 'musikgeschichte', 'wissenschaft', 'legende', 'spuk', 'sage']),
]
def bereich(typ):
    segs = [x.strip().lower() for x in (typ or '').split('/') if x.strip()]
    for sg in segs:
        for name, keys in SEG:
            if any(sg == k or sg.startswith(k) for k in keys):
                return name
    for sg in segs:   # zweiter Durchgang: Teilwort
        for name, keys in SEG:
            if any(k in sg for k in keys):
                return name
    return 'Sonstiges'
CITY = {'BS': 'Braunschweig', 'MD': 'Magdeburg', 'S1': 'Straßburg', 'S2': 'Straßburg', 'K': 'Köln', 'MZ': 'Mainz',
        'L1': 'Lübeck', 'L2': 'Lübeck', 'LG': 'Lüneburg', 'SO': 'Soest'}
def stadt(vol, work):
    if vol in MGH_META: return MGH_META[vol][2]
    if vol.startswith('WB'): return 'Köln'
    if vol == 'SP': return 'Kursachsen (Spalatin)'
    if vol == 'LR' or vol.startswith('KD'): return 'Augsburg'
    if vol.startswith('GM') or vol == 'AR': return 'Regensburg'
    if vol.startswith('SA'): return 'Stralsund (Sastrow)'
    if vol == 'LE': return 'Kurpfalz (Heidelberg)'
    if vol.startswith('A'): return 'Augsburg'
    if vol.startswith('N'): return 'Nürnberg'
    if vol == 'RI': return 'Konstanz'
    if vol == 'LI': return 'Schwaben (Lirer, Druck Ulm)'
    if vol.startswith('BC'): return 'Basel'
    if vol.startswith('ZC'): return 'Zimmern (Meßkirch)'
    w = work or ''
    if vol == 'DN': return 'Neuss' if 'Wierstraat' in w or 'Neu' in w else 'Dortmund'
    if vol == 'SD': return 'Duisburg' if 'Wassenberch' in w or 'Duisburg' in w else 'Soest'
    for pre, city in CITY.items():
        if vol.startswith(pre): return city
    w = work or ''
    return 'Regensburg' if 'Regensburg' in w else ('Landshut' if 'Landshut' in w else ('Mühldorf' if 'Mühldorf' in w else ('München' if 'Kazmair' in w else 'Bayerische Städte')))
rows = []
q = '''select h.hid, d.rel, d.typ, d.note, h.vol, h.seq, h.page_no, h.line_from, h.zone, h.work, h.part,
              h.year, h.margin, h.terms, h.context, h.snippet
       from hits h join decisions d using(hid) where h.kind='Quelle' and d.rel in ('J','R','G','?')
       order by h.vol, h.seq, h.line_from'''
# Zeitspanne je Werk: Jahreszahlen im Werktitel bzw. feste Angaben
SPAN_FIX = {'Gottfried Hagen': (1250, 1271), 'weverslaicht': (1369, 1371), 'nuwe boich': (1360, 1396),
            'Closener': (1000, 1362), 'Königshofen': (1, 1415), 'Koelhoff': (1, 1499), 'Schöppenchronik': (800, 1468),
            'Richental': (1414, 1418), 'Libellus de magnificentia': (1473, 1473), 'Adelberg Meyer': (1300, 1542), 'Lirer': (1, 1486), 'Gmünder Kaiserchronik': (1, 1462), 'Zimmerische Chronik': (1, 1566), 'Pfaffenbuch': (1400, 1418),
            'Schichtspiel': (1290, 1492), 'Schichtbuch': (1290, 1514), 'Chronik von alten Dingen': (1332, 1452)}
def span(work):
    w = work or ''
    for k, v in SPAN_FIX.items():
        if k in w:
            return v
    ys = [int(y) for y in re.findall(r'(1[0-7]\d\d)', w)]
    if ys:
        if len(ys) == 1:
            return (1, max(ys) + 5)
        if max(ys) - min(ys) <= 12:          # kurze Berichte (z. B. 'Historia 1524–1525'): eng
            return (min(ys) - 1, max(ys) + 1)
        return (min(ys) - 30, max(ys) + 5)
    return (1, 1700)
order = {}
pwork = {}
for vol, seq, w in c.execute("select vol, seq, work_m from pages order by vol, seq"):
    order.setdefault(vol, []).append(seq); pwork[(vol, seq)] = w
pos = {(v, s): i for v, ss in order.items() for i, s in enumerate(ss)}
YRX = re.compile(r'(?:anno|jarzal|zalt|gepurt|geburt|gebürte|gebort|im|in dem|des jars?|jar|jor)\D{0,25}?(1[0-6]\d\d)(?!\d)|(?<![\d\[])(1[0-6]\d\d)\s*(?:jar|jare|jars|jhar|jor|jore|jors|jaers)\b|(?:^|\s)(1[0-6]\d\d)\.\s|(?:^|\s)(1[0-6]\d\d)(?=\s*\n)', re.I)
def text_years(vol, seq, upto, lo, hi):
    """Jahresangaben im Quellentext vor dem Treffer: gleiche Seite bis zur Fundstelle, sonst bis zu zwei Seiten zurück."""
    parts = []
    i = pos.get((vol, seq), 0)
    for s2 in order.get(vol, [])[max(0, i - 2):i]:
        if pwork.get((vol, s2)) == pwork.get((vol, seq)):      # nur innerhalb desselben Werks
            parts.append(zt.get((vol, s2, 'text'), ''))
    parts.append(upto)
    t = re.sub(r'\[[^\]]{0,12}\]', ' ', '\n'.join(parts))[-3000:]   # [1352] = Handschriftenseite, keine Jahreszahl
    return [int(next(g for g in m.groups() if g)) for m in YRX.finditer(t) if lo <= int(next(g for g in m.groups() if g)) <= hi]
MGYR = re.compile(r'(?:^|\s)([5-9]\d\d|1[0-5]\d\d)\.(?=\s)|\banno\s+(?:domini(?:cae|ce)?\s+|incarnationis\s+(?:dominicae\s+|domini\s+)?|ab\s+incarnatione\s+domini\s+)?([5-9]\d\d|1[0-5]\d\d)\b', re.I)
def mg_years(vol, seq, upto, lo, hi):
    parts = []
    i = pos.get((vol, seq), 0)
    for s2 in order.get(vol, [])[max(0, i - 1):i]:
        parts.append(zt.get((vol, s2, 'text'), ''))
    parts.append(upto)
    t = '\n'.join(parts)[-4000:]
    return [int(next(g for g in m.groups() if g)) for m in MGYR.finditer(t) if lo <= int(next(g for g in m.groups() if g)) <= hi]
for hid, rel, typ, note, vol, seq, pn, lf, zone, work, part, yr, mg, terms, ctx, snip in c.execute(q).fetchall():
    lo, hi = span(work)
    if vol in MGH_META:
        lo, hi = MGH_META[vol][3], MGH_META[vol][4]
    lo = max(lo, 1); hi = min(hi, 1700)
    if yr is not None and not (lo <= yr <= hi):
        yr = None                       # Kolumnentitel-Jahr außerhalb der Werkspanne (z. B. Verszahlen)
    text = zt.get((vol, seq, 'text'), '')
    i = ctx.find('«')
    # Position der Fundstelle im Seitentext (nur Quellentext); bei Anmerkungen gilt die ganze Seite
    upto = text
    if zone == 'text' and i >= 0:
        k = text.find(ctx[max(0, i - 60):i].replace('«', '').replace('»', ''))
        if k >= 0:
            upto = text[:k + 60]
    # 1. Jahresangabe im selben Satz wie der Treffer (nächste zur Fundstelle)
    near = None
    if i >= 0:
        j0 = ctx.find('»')
        a0 = max(ctx.rfind('. ', 0, i), i - 200, 0)
        b1 = ctx.find('. ', j0) if j0 >= 0 else -1
        b1 = min(b1 if b1 >= 0 else j0 + 150, j0 + 150)
        win = re.sub(r'\[[^\]]{0,12}\]', ' ', ctx[a0:b1])
        cands = [(abs(m.start() - (i - a0)), int(next(g for g in m.groups() if g))) for m in YRX.finditer(win)]
        cands = [(d, y) for d, y in cands if lo <= y <= hi]
        if cands:
            near = min(cands)[1]
    pre_ys = []
    if i >= 0 and near is None:
        pre_ys = [int(next(g for g in m.groups() if g)) for m in YRX.finditer(re.sub(r'\[[^\]]{0,12}\]', ' ', ctx[:i]))]
        pre_ys = [y for y in pre_ys if lo <= y <= hi and (yr is None or abs(y - yr) <= 15)]
    ys = text_years(vol, seq, upto, lo, hi)
    if yr is not None:
        ys = [y for y in ys if abs(y - yr) <= 15]
    if pre_ys and not near:
        near = pre_ys[-1]
    if near:
        est, basis = near, 'Jahresangabe im selben Satz'
    elif ys:
        est, basis = ys[-1], 'Jahresangabe im Text davor'
    elif yr is not None:
        est, basis = yr, 'Kolumnentitel/Seitenkontext'
    else:
        est, basis = None, ''
    if vol == 'RI' and not (est and 1414 <= est <= 1418):
        est, basis = 1415, 'Werk (Konzil 1414–1418)'
    if vol == 'A5' and pn.isdigit() and 361 <= int(pn) < 410:
        if not (est and 1529 <= est <= 1531):
            est, basis = 1530, 'Werk (Beilage 1530)'
    ty = [int(y) for y in re.findall(r'(1[0-7]\d\d)', work or '')]
    if est is None and len(ty) >= 2 and max(ty) - min(ty) <= 12:
        est, basis = (min(ty) + max(ty)) // 2, f'Werktitel {min(ty)}–{max(ty)} (Mitte)'
    elif est is None and hi - lo <= 30 and lo > 1:
        est, basis = (lo + hi) // 2, f'Werkspanne {lo}–{hi} (Mitte)'
    # Jahreszahl, die bei der Bewertung aus dem Text übernommen wurde, geht unsicheren Schätzungen vor
    ny = [int(y) for y in re.findall(r'(?<!\d)(1[0-6]\d\d)(?!\d)', note or '')]
    if len(set(ny)) == 1 and lo <= ny[0] <= hi and (est is None or (abs(est - ny[0]) > 30 and not basis.startswith('selber Satz'))):
        est, basis = ny[0], 'Jahresangabe in der Bewertung'
    # Magdeburger Schöppenchronik: Kopfzeilen „Buch III. 1364-1365“ sind die Datierung des Herausgebers
    if vol == 'MD1' and est is not None:
        rng = None
        for s_ in (seq, seq + 1, seq - 1):
            h_ = c.execute('SELECT head FROM pages WHERE vol=? AND seq=?', (vol, s_)).fetchone()
            m_ = re.search(r'Buch [IVX]+\.\s*(1[0-5]\d\d)(?:\s*[-–]\s*(1[0-5]\d\d))?', (h_[0] or '') if h_ else '')
            if m_:
                rng = (int(m_.group(1)), int(m_.group(2) or m_.group(1))); break
        if rng and not (rng[0] - 1 <= est <= rng[1] + 1) and not basis.startswith('Jahresangabe im selben'):
            est, basis = rng[0], f'Kolumnentitel Buch {rng[0]}' + (f'–{rng[1]}' if rng[1] != rng[0] else '')
    if vol in MGH_META:
        nym = [int(y) for y in re.findall(r'(?<![\d,.])([5-9]\d\d|1[0-5]\d\d)(?![\d,])', note or '') if lo <= int(y) <= hi]
        if len(set(nym)) == 1:
            est, basis = nym[0], 'Jahresangabe in der Bewertung'
        elif not basis.startswith('Jahresangabe im selben'):
            ysm = mg_years(vol, seq, upto, lo, hi)
            if ysm:
                est, basis = ysm[-1], 'Jahresangabe/Randjahr der Edition davor'
            elif hi - lo <= 60 and lo > 1:
                est, basis = (lo + hi) // 2, f'Werkspanne {lo}–{hi} (Mitte)'
            elif est is None and vol in MGH_COMPOSED:
                est, basis = MGH_COMPOSED[vol], 'Abfassungszeit des Werks (ungefähr)'
    if vol.startswith(('KD', 'GM')) and not basis.startswith('Jahresangabe'):
        # Kölderer: Jahr steht meist in einer früheren Überschrift; rückwärts über die Blätter suchen
        for s_ in range(seq - 1, max(seq - 25, 0), -1):
            yy = [int(y) for y in YEAR.findall(zt.get((vol, s_, 'text'), '')) if lo <= int(y) <= hi]
            if yy:
                est, basis = yy[-1], 'Jahresangabe auf früherem Blatt'
                break
    kk = DFIX.get((vol, seq, zone, lf))
    if kk is not None:
        est, basis = kk
    j = ctx.find('»')
    # Te Deum und Salve Regina eigens kennzeichnen (im markierten Trefferbereich)
    hitspan = norm_ws(ctx[max(0, i - 80): j + 80]) if i >= 0 else ''
    tags = []
    if TE_DEUM.search(hitspan): tags.append('Te Deum')
    if SALVE.search(hitspan): tags.append('Salve Regina')
    if tags and rel != 'N':
        typ = (typ + '; ' if typ else '') + ' / '.join(tags)
    quote = ctx[max(0, i - 220): j + 220].replace('\n', ' ').strip() if i >= 0 else ctx[:450]
    rows.append({
        'Bewertung': REL.get(rel, rel), 'Bereich': bereich(typ), 'Jahr (geschätzt)': est, 'Datierungsgrundlage': basis,
        'Kurzbeschreibung': note, 'Kategorie': typ, 'Band': VOLNAME[vol], 'Seite': pn, 'Zeile': lf + 1 if lf is not None else '',
        'Stadt': stadt(vol, work), 'Werk': work, 'Teil': part, 'Zone': ZONE.get(zone, zone), 'Randdatum': mg or '',
        'Zitat (OCR, Treffer in «»)': quote, 'Suchbegriffe': terms, 'Digitalisat': link(vol, seq), 'ID': hid,
    })

c.execute('drop table if exists belege')
cols = list(rows[0].keys())
c.execute('create table belege(' + ','.join('"%s"' % k for k in cols) + ')')
c.executemany('insert into belege values(' + ','.join('?' * len(cols)) + ')', [tuple(r.values()) for r in rows])
c.commit()
with open('belege.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), 'Belege')
