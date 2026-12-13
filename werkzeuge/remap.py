"""Überträgt gespeicherte Bewertungen (decisions_keyed.json) auf die neu erzeugte Treffertabelle."""
import sqlite3, json, sys
db, keyed = sys.argv[1], sys.argv[2]
c = sqlite3.connect(db)
dec = json.load(open(keyed))
hits = c.execute('select hid,vol,seq,zone,line_from,line_to,snippet,terms from hits').fetchall()
by = {}
for h in hits: by.setdefault((h[1], h[2]), []).append(h)
c.execute('drop table if exists decisions')
c.execute('create table decisions(hid INT PRIMARY KEY, rel TEXT, typ TEXT, note TEXT)')
order = {'J': 0, 'G': 1, 'R': 2, '?': 3, 'N': 4}
used, lost = set(), []
for vol, seq, zone, lf, lt, snip, terms, rel, typ, note in dec:
    cands = [h for h in by.get((vol, seq), []) if h[4] <= lt + 1 and h[5] >= lf - 1 and
             (set(h[7].split('; ')) & set(terms.split('; ')) or h[6] == snip)]
    cands.sort(key=lambda h: (h[3] != zone, abs(h[4] - lf)))
    if not cands:
        lost.append((vol, seq, zone, lf, snip, rel)); continue
    hid = cands[0][0]
    if hid in used:
        cur = c.execute('select rel from decisions where hid=?', (hid,)).fetchone()[0]
        if order.get(rel, 5) < order.get(cur, 5):
            c.execute('update decisions set rel=?,typ=?,note=? where hid=?', (rel, typ, note, hid))
        continue
    used.add(hid); c.execute('insert into decisions values(?,?,?,?)', (hid, rel, typ, note))
c.commit()
print('übernommen', len(used), 'verloren', len(lost), [l for l in lost if l[5] != 'N'])
print('offen:', c.execute("select vol,count(*) from hits where kind='Quelle' and hid not in (select hid from decisions) group by vol").fetchall())
