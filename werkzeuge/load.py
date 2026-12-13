"""Lädt OCR-TSV-Dateien (MDZ hOCR / digibus ALTO, vorverarbeitet) in SQLite.

TSV-Format pro Zeile: seq \t label \t lineidx \t x0,y0,x1,y1 \t size \t text
Kopfzeilen '# KEY \t ID \t TITEL' leiten einen Band ein.

Zonen pro Seite:
  head  - Kolumnentitel (Jahr, Seitenzahl)
  text  - Haupttext (Chronik bzw. Einleitung/Register)
  app   - Lesartenapparat (kleiner Satz, volle Breite)
  comm  - Sachkommentar (kleiner Satz, meist zweispaltig)
"""
import sqlite3, sys, re, json, statistics, collections

DB = sys.argv[1]
FILES = sys.argv[2:]

LINENUM = re.compile(r'^(5|10|15|20|25|30|35|40)\s+(?=\S)')
LINENUM_END = re.compile(r'\s+(5|10|15|20|25|30|35|40)$')
MONTHS = r'(?:Jan|Febr?|März|Mär|Apr|Mai|Juni|Juli|Aug|Sept?|Oct|Okt|Nov|Dec|Dez)'
MARGDATE = re.compile(r'^((?:\d{1,2}\.\s?(?:u\.\s?\d{1,2}\.\s?)?)'+MONTHS+r'\.?)\s+')
MARGDATE_END = re.compile(r'\s+((?:\d{1,2}\.\s?(?:u\.\s?\d{1,2}\.\s?)?)'+MONTHS+r'\.?)$')
YEAR = re.compile(r'\b(1[0-7]\d\d)\b')
# MGH-Versausgaben: durchlaufende Verszählung (45, 100, 1225 ...)
LINENUM_MG = re.compile(r'^(\d{0,3}[05])\s+(?=\S)')
LINENUM_MG_END = re.compile(r'\s+(\d{0,3}[05])$')
CUR = {'mg': False}


def parse(files):
    vol = None
    for f in files:
        for raw in open(f, encoding='utf-8'):
            raw = raw.rstrip('\n')
            if not raw:
                continue
            if raw.startswith('#'):
                key, ident, title = (raw[2:].split('\t') + ['', ''])[:3]
                vol = key
                yield ('vol', key, ident, title)
                continue
            seq, label, li, bb, size, text = raw.split('\t', 5)
            if not bb:
                continue
            x0, y0, x1, y1 = map(int, bb.split(','))
            yield ('line', vol, int(seq), label, int(li), x0, y0, x1, y1, text, size)


def classify(lines, vol_h=None, vol_lead=None):
    """lines: list of dicts for one page; sets 'zone' and 'clean'."""
    if not lines:
        return
    widths = [l['x1'] - l['x0'] for l in lines]
    maxw = max(widths)
    # Grundschrift: Höhe der obersten breiten Zeilen (Haupttext steht oben, Anmerkungen unten)
    top_w = sorted([l for l in lines if (l['x1'] - l['x0']) > 0.7 * maxw], key=lambda l: l['y0'])[:4]
    hs = [l['y1'] - l['y0'] for l in top_w]
    body_h = statistics.median(hs) if hs else statistics.median([l['y1'] - l['y0'] for l in lines])
    forced = False
    if vol_h and body_h < 0.85 * vol_h:
        body_h = vol_h  # Seite ohne Haupttext (nur Anmerkungen)
        forced = True
    top = min(l['y0'] for l in lines)
    # Kopfzeile: kurze Zeilen ganz oben
    for l in lines:
        l['zone'] = None
        if l['y0'] < top + 0.6 * body_h + 10 and len(l['text']) < 75:
            l['zone'] = 'head'
    body = [l for l in lines if l['zone'] is None]
    if not body:
        return finish(lines)
    mid = (min(l['x0'] for l in body) + max(l['x1'] for l in body)) / 2
    # (a) Beginn engeren Zeilenabstands (Apparat/Kommentar), gemessen an breiten Zeilen
    # Zeilen gleicher Höhe zu Reihen zusammenfassen (zerstückelte Apparatzeilen)
    rows = []
    for l in sorted(body, key=lambda l: l['y0']):
        if rows and abs(l['y0'] - rows[-1]['y0']) < 12:
            r = rows[-1]; r['x0'] = min(r['x0'], l['x0']); r['x1'] = max(r['x1'], l['x1']); r['n'] += 1
            r['h'] = max(r['h'], l['y1'] - l['y0'])
        else:
            rows.append(dict(y0=l['y0'], x0=l['x0'], x1=l['x1'], n=1, h=l['y1'] - l['y0']))
    wide = [r for r in rows if (r['x1'] - r['x0']) > 0.4 * maxw]
    lead = vol_lead or 50
    y1 = None
    for i in range(len(wide) - 2):
        d1 = wide[i + 1]['y0'] - wide[i]['y0']
        d2 = wide[i + 2]['y0'] - wide[i + 1]['y0']
        if d1 < 0.8 * lead and d2 < 0.8 * lead and d1 > 5 and d2 > 5:
            y1 = wide[i]['y0']
            break
    # (b) Beginn zweispaltigen Satzes (Kommentar): zwei schmale Zeilen auf gleicher Höhe links/rechts
    narrow = [l for l in body if (l['x1'] - l['x0']) < 0.56 * maxw and len(l['text']) > 8]
    lefts = [l for l in narrow if l['x1'] < mid + 30]
    rights = [l for l in narrow if l['x0'] > mid - 30]
    pairs = []
    for L in lefts:
        for R in rights:
            if abs(L['y0'] - R['y0']) < 18:
                pairs.append(min(L['y0'], R['y0']))
                break
    pairs.sort()
    y2 = pairs[0] if len(pairs) >= 3 else None
    # Einzelne Apparatzeilen direkt vor dem zweispaltigen Kommentar: nach großer Lücke, kleiner Satz
    if y2 is not None:
        before = [r for r in rows if r['y0'] < y2 - 3]
        k = len(before)
        j = k - 1
        while j > 0 and (before[j]['y0'] - before[j - 1]['y0']) < 1.35 * lead:
            j -= 1
        if 0 < j < k:
            seg = before[j:]
            if (before[j]['y0'] - before[j - 1]['y0']) >= 1.35 * lead and \
               statistics.mean(r['h'] for r in seg) < 0.8 * (vol_h or body_h) and len(seg) <= 6:
                y1 = before[j]['y0'] if y1 is None else min(y1, before[j]['y0'])
    # Einzelne kleine Apparatzeile nach großer Lücke (z. B. Buchstabenapparat a) b) in Bd. 8/9)
    for i in range(1, len(rows)):
        r = rows[i]
        gap = r['y0'] - rows[i - 1]['y0']
        if gap >= 1.35 * lead and r['h'] < 0.75 * (vol_h or body_h) and (r['x1'] - r['x0']) > 0.5 * maxw:
            rest = rows[i:]
            if all(x['h'] < 0.92 * (vol_h or body_h) for x in rest):
                y1 = r['y0'] if y1 is None else min(y1, r['y0'])
            break
    cands = [y for y in (y1, y2) if y is not None]
    if forced and body:
        cands.append(min(l['y0'] for l in body))
    notes_y = min(cands) if cands else None
    for l in body:
        if notes_y is not None and l['y0'] >= notes_y - 3:
            if y2 is not None and l['y0'] >= y2 - 3:
                l['zone'] = 'comm'
            else:
                l['zone'] = 'app'
        else:
            l['zone'] = 'text'
    return finish(lines)


def finish(lines):
    maxw = max(l['x1'] - l['x0'] for l in lines)
    # Zeilenzähler und Randdaten entfernen
    tl = [l for l in lines if l['zone'] == 'text']
    left = statistics.median([l['x0'] for l in tl]) if tl else 0
    right = statistics.median([l['x1'] for l in tl]) if tl else 0
    for l in lines:
        t = l['text']
        l['margin'] = ''
        l['linenum'] = False
        if l['zone'] == 'text' and re.fullmatch(r'\s*(\d{0,3}[05])\s*' if CUR['mg'] else r'\s*(5|10|15|20|25|30|35|40)\s*', t) and (l['x0'] > right - 5 or l['x1'] < left + 5):
            l['linenum'] = True
            l['clean'] = ''
            continue
        if l['zone'] == 'text':
            if l['x0'] < left - 15:
                t2 = (LINENUM_MG if CUR['mg'] else LINENUM).sub('', t)
                if t2 != t:
                    l['linenum'] = True
                t = t2
                m = MARGDATE.match(t)
                if m and l['x0'] < left - 40:
                    l['margin'] = m.group(1).strip()
                    t = t[m.end():]
            if l['x1'] > right + 15:
                t2 = (LINENUM_MG_END if CUR['mg'] else LINENUM_END).sub('', t)
                if t2 != t:
                    l['linenum'] = True
                t = t2
                m = MARGDATE_END.search(t)
                if m:
                    l['margin'] = m.group(1).strip()
                    t = t[:m.start()]
        l['clean'] = t


def join_zone(ls):
    """Fügt Zeilen mit Silbentrennung zusammen; gibt Text + Offset-Liste zurück."""
    out, offs = '', []
    for l in ls:
        t = l['clean'].strip()
        if not t:
            continue
        if out.endswith('-') or out.endswith('=') or out.endswith('⸗'):
            out = out[:-1]
        elif out:
            out += ' '
        offs.append((len(out), l['li']))
        out += t
    return out, offs


def main():
    con = sqlite3.connect(DB)
    c = con.cursor()
    c.executescript('''
    DROP TABLE IF EXISTS volumes; DROP TABLE IF EXISTS pages; DROP TABLE IF EXISTS lines;
    DROP TABLE IF EXISTS zones; DROP TABLE IF EXISTS zones_fts;
    CREATE TABLE volumes(vol TEXT PRIMARY KEY, source_id TEXT, title TEXT, source TEXT);
    CREATE TABLE pages(vol TEXT, seq INT, label TEXT, page_no TEXT, head TEXT, work TEXT, section TEXT, year_head INT, year_ctx INT, has_linenum INT,
                       PRIMARY KEY(vol, seq));
    CREATE TABLE lines(vol TEXT, seq INT, li INT, zone TEXT, x0 INT, y0 INT, x1 INT, y1 INT,
                       text TEXT, clean TEXT, margin TEXT, year INT, PRIMARY KEY(vol, seq, li));
    CREATE TABLE zones(id INTEGER PRIMARY KEY, vol TEXT, seq INT, zone TEXT, text TEXT, offsets TEXT);
    CREATE VIRTUAL TABLE zones_fts USING fts5(text, content='zones', content_rowid='id',
                       tokenize="unicode61 remove_diacritics 2");
    ''')
    pages = collections.OrderedDict()
    seen_lines = set()
    for rec in parse(FILES):
        if rec[0] == 'vol':
            _, key, ident, title = rec
            src = 'MDZ' if ident.startswith('bsb') else ('Internet Archive' if ident.startswith('ia:') else ('Wikisource' if ident.startswith('ws:') else ('MGH' if ident.startswith('mgh:') else 'digibus')))
            c.execute('INSERT OR REPLACE INTO volumes VALUES(?,?,?,?)', (key, ident, title, src))
            continue
        _, vol, seq, label, li, x0, y0, x1, y1, text, size = rec
        if (vol, seq, li) in seen_lines:  # doppelt abgerufene Seiten
            continue
        seen_lines.add((vol, seq, li))
        pages.setdefault((vol, seq, label), []).append(
            dict(li=li, x0=x0, y0=y0, x1=x1, y1=y1, text=text, preset=size[2:] if size.startswith('Z:') else None))
    # Band-weite Grundschrifthöhe: Median der Höhen breiter Zeilen
    vol_h = {}
    tmp = collections.defaultdict(list)
    for (vol, seq, label), ls in pages.items():
        mw = max(l['x1'] - l['x0'] for l in ls)
        tmp[vol] += [l['y1'] - l['y0'] for l in ls if (l['x1'] - l['x0']) > 0.8 * mw and len(l['text']) > 40]
    for v, hs in tmp.items():
        vol_h[v] = statistics.median(hs) if hs else 40
    vol_lead = {}
    tmp = collections.defaultdict(list)
    for (vol, seq, label), ls in pages.items():
        mw = max(l['x1'] - l['x0'] for l in ls)
        w = sorted([l for l in ls if (l['x1'] - l['x0']) > 0.8 * mw and (l['y1'] - l['y0']) > 0.85 * vol_h[vol]], key=lambda l: l['y0'])
        tmp[vol] += [b['y0'] - a['y0'] for a, b in zip(w, w[1:]) if 0 < b['y0'] - a['y0'] < 3 * vol_h[vol]]
    for v, ds in tmp.items():
        vol_lead[v] = statistics.median(ds) if ds else 50
    print('Grundschrift/Zeilenabstand je Band:', {v: (vol_h[v], vol_lead[v]) for v in vol_h})
    last_year = {}
    work = {}
    section = {}
    for (vol, seq, label), ls in pages.items():
        if all(l.get('preset') for l in ls):  # vorgegebene Zonen (Transkriptionen)
            for l in ls:
                l['zone'] = l['preset']; l['clean'] = l['text']; l['margin'] = ''; l['linenum'] = l['preset'] == 'text'
        else:
            CUR['mg'] = vol.startswith('MG')
            classify(ls, vol_h.get(vol), vol_lead.get(vol))
        head = ' | '.join(l['clean'] for l in ls if l['zone'] == 'head')
        yh = None
        segs = [x.strip() for x in head.split(' | ') if x.strip()]
        even = bool(segs) and re.fullmatch(r'[\dIVXLCivxlc]+\.?', segs[0]) is not None and len(segs) > 1
        for i, seg in enumerate(segs):
            if re.fullmatch(r'[\dIVXLCivxlc]+\.?', seg):
                continue
            m = re.fullmatch(r'(1[0-7]\d\d)\s*(?:[.,]\s*)?(?:[-–]\s*(1?\d{1,3})\.?|1[0-7]\d\d\.?\s*)*\.?', seg)
            if m:
                yh = int(m.group(1))
            elif even and len(seg) > 8:
                w = re.sub(r'^[IVXL]+\.\s*', '', seg).rstrip('.,').strip()
                if w != work.get(vol):
                    work[vol] = w
                    section[vol] = ''
            elif not even and len(seg) > 3:
                section[vol] = seg.rstrip('.,')
        if yh:
            last_year[vol] = yh
        page_no = label.split(' ')[0]
        nln = sum(1 for l in ls if l['linenum'])
        c.execute('INSERT INTO pages VALUES(?,?,?,?,?,?,?,?,?,?)',
                  (vol, seq, label, page_no, head, work.get(vol, ''), section.get(vol, ''), yh,
                   yh or last_year.get(vol), nln))
        cur = yh or last_year.get(vol)
        for l in sorted(ls, key=lambda l: l['li']):
            if l['zone'] == 'text':
                m = re.fullmatch(r'\s*(1[0-7]\d\d)\.?\s*', l['clean'])
                if m:
                    cur = int(m.group(1)); last_year[vol] = cur
            l['year'] = cur if l['zone'] == 'text' else (yh or last_year.get(vol))
        c.executemany('INSERT INTO lines VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                      [(vol, seq, l['li'], l['zone'], l['x0'], l['y0'], l['x1'], l['y1'], l['text'], l['clean'],
                        l['margin'], l['year']) for l in ls])
        for z in ('text', 'app', 'comm'):
            zl = [l for l in ls if l['zone'] == z]
            if not zl:
                continue
            if z == 'comm':  # zweispaltig: links vor rechts
                mid = (min(x['x0'] for x in zl) + max(x['x1'] for x in zl)) / 2
                zl.sort(key=lambda l: (l['x0'] > mid - 20, l['y0']))
            txt, offs = join_zone(zl)
            c.execute('INSERT INTO zones(vol,seq,zone,text,offsets) VALUES(?,?,?,?,?)',
                      (vol, seq, z, txt, json.dumps(offs)))
    c.execute("INSERT INTO zones_fts(zones_fts) VALUES('rebuild')")
    con.commit()
    for row in c.execute('SELECT vol, COUNT(*) FROM pages GROUP BY vol'):
        print('pages', row)
    for row in c.execute('SELECT zone, COUNT(*) FROM lines GROUP BY zone'):
        print('lines', row)


if __name__ == '__main__':
    main()
