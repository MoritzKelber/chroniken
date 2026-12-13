"""Durchsucht alle Zonen nach dem Lexikon und schreibt Fundstellen in die Tabelle 'hits'.

Nahe beieinander liegende Treffer (gleiche Seite/Zone, < GAP Zeichen) werden zu einer
Fundstelle zusammengefasst. Kontext: der umgebende Satzabschnitt (±CTX Zeichen).
"""
import sqlite3, sys, json, re, bisect
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lexicon import PAT, EXCL, norm, patterns_for, excluded_word

GAP, CTX = 120, 260
FS_VOLS = ('L1', 'BS2')
FS_EXCL = re.compile(r'(?:ge)?sangen|singer\b|pfalm|instrument|sanghen\b|sang(?:e|en)? (?:unde|und|vnde)', re.I)


def line_of(offs, pos):
    starts = [o for o, _ in offs]
    i = bisect.bisect_right(starts, pos) - 1
    return offs[max(i, 0)][1]


def main(db):
    con = sqlite3.connect(db)
    c = con.cursor()
    c.executescript('''DROP TABLE IF EXISTS hits;
    CREATE TABLE hits(hid INTEGER PRIMARY KEY, vol TEXT, seq INT, page_no TEXT, zone TEXT, kind TEXT,
        work TEXT, part TEXT, line_from INT, line_to INT, year INT, margin TEXT,
        cats TEXT, terms TEXT, snippet TEXT, context TEXT);''')
    rows = c.execute('''SELECT z.vol, z.seq, z.zone, z.text, z.offsets, p.page_no, p.kind, p.work_m, p.part
                        FROM zones z JOIN pages p USING(vol, seq) ORDER BY z.vol, z.seq''').fetchall()
    n = 0
    for vol, seq, zone, text, offs, page_no, kind, work, part in rows:
        if part == 'Glossar/Register':
            continue
        offs = json.loads(offs)
        t = norm(text)
        ms = []
        # Fraktur-OCR des Internet Archive (Lübeck 1, Braunschweig 2) liest langes s oft als f:
        # zusätzlich auf einer Lesung f->s suchen (gleiche Länge, Offsets bleiben gültig)
        variants = [t] + ([t.replace('f', 's').replace('F', 'S')] if vol in FS_VOLS else [])
        seen = set()
        for tv in variants:
          for cat, pat in patterns_for(vol):
            for m in pat.finditer(tv):
                if (m.start(), cat) in seen:
                    continue
                if tv is not t and FS_EXCL.match(tv[m.start():]):
                    continue
                seen.add((m.start(), cat))
                # Ausschluss prüfen im Umfeld
                win = t[max(0, m.start() - 25): m.end() + 25]
                if EXCL.search(win) and EXCL.search(t[max(0, m.start() - 25): m.end() + 25]):
                    ex = [e for e in EXCL.finditer(win)]
                    s0 = max(0, m.start() - 25)
                    if any(s0 + e.start() <= m.start() < s0 + e.end() or m.start() <= s0 + e.start() < m.end() for e in ex):
                        continue
                ws_, we_ = m.start(), m.end()
                while ws_ > 0 and t[ws_-1].isalpha(): ws_ -= 1
                while we_ < len(t) and t[we_].isalpha(): we_ += 1
                if excluded_word(vol, t[ws_:we_]):
                    continue
                ms.append((m.start(), m.end(), cat, t[m.start():m.end()]))
        if not ms:
            continue
        ms.sort()
        groups, cur = [], [ms[0]]
        for m in ms[1:]:
            if m[0] - cur[-1][1] < GAP:
                cur.append(m)
            else:
                groups.append(cur); cur = [m]
        groups.append(cur)
        for g in groups:
            s, e = g[0][0], max(x[1] for x in g)
            # Wortgrenzen erweitern
            ws = t.rfind(' ', 0, s) + 1
            we = t.find(' ', e); we = len(t) if we < 0 else we
            cs, ce = max(0, s - CTX), min(len(t), e + CTX)
            ctx = ('…' if cs > 0 else '') + text[cs:s] + '«' + text[s:e] + '»' + text[e:ce] + ('…' if ce < len(t) else '')
            lf, lt = line_of(offs, s), line_of(offs, e)
            yr, mg = c.execute('SELECT year, margin FROM lines WHERE vol=? AND seq=? AND li=?', (vol, seq, lf)).fetchone() or (None, '')
            # Randdatum: nächstes Randdatum bis 3 Zeilen davor
            if not mg:
                r = c.execute("SELECT margin FROM lines WHERE vol=? AND seq=? AND li BETWEEN ? AND ? AND margin<>'' ORDER BY li DESC LIMIT 1",
                              (vol, seq, lf - 3, lf)).fetchone()
                mg = r[0] if r else ''
            cats = sorted(set(x[2] for x in g))
            terms = sorted(set(text[x[0]:x[1]].lower() for x in g))
            c.execute('INSERT INTO hits(vol,seq,page_no,zone,kind,work,part,line_from,line_to,year,margin,cats,terms,snippet,context) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                      (vol, seq, page_no, zone, kind, work, part, lf, lt, yr, mg, '; '.join(cats), '; '.join(terms), text[ws:we], ctx))
            n += 1
    con.commit()
    print('Fundstellen:', n)
    for r in c.execute("SELECT kind, zone, COUNT(*) FROM hits GROUP BY 1,2"):
        print(r)
    for r in c.execute("SELECT cats, COUNT(*) FROM hits WHERE kind='Quelle' AND zone='text' GROUP BY 1 ORDER BY 2 DESC LIMIT 25"):
        print(r)


if __name__ == '__main__':
    main(sys.argv[1])
