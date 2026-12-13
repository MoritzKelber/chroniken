"""MGH-TEI der Richental-Chronik (A-Version) -> TSV mit vorgegebenen Zonen. Einheit = Kapitel."""
import unicodedata, re, sys, xml.etree.ElementTree as ET
src, out = sys.argv[1:3]
NS = '{http://www.tei-c.org/ns/1.0}'
root = ET.parse(src).getroot()
body = root.find(f'.//{NS}body')
def collect(el, main, notes):
    tag = el.tag.replace(NS, '')
    if tag == 'note':
        notes.append((el.get('type'), ' '.join(''.join(el.itertext()).split())))
        if el.tail: main.append(el.tail)
        return
    if tag == 'linkGrp':
        if el.tail: main.append(el.tail)
        return
    if el.text: main.append(el.text)
    for ch in el:
        collect(ch, main, notes)
    if el.tail: main.append(el.tail)
def strip_comb(t):
    t = unicodedata.normalize('NFC', t)
    return ''.join(ch for ch in t if not unicodedata.combining(ch))
def chunks(t, n=75):
    t = strip_comb(t).replace('»', '"').replace('«', '"')
    res, cur = [], ''
    for w in t.split():
        if len(cur) + len(w) + 1 > n and cur: res.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: res.append(cur)
    return res
chap = {}
order = []
for div in body.iter(f'{NS}div'):
    if div.get('type') != 'div': continue
    n = div.get('n'); c = re.match(r'(\d+)', n).group(1)
    main, notes = [], []
    for ch in div:
        if ch.tag == f'{NS}div': continue
        collect(ch, main, notes)
    if c not in chap: chap[c] = ([], [], div.get('{http://www.w3.org/XML/1998/namespace}id')); order.append(c)
    chap[c][0].append(' '.join(''.join(main).split()))
    chap[c][1].extend(notes)
f = open(out, 'w')
f.write('# RI\tmgh:001\tUlrich Richental, Chronik des Konzils von Konstanz (A-Version), hg. von Th. M. Buck, MGH Digitale Editionen 1 (2019)\n')
for seq, c in enumerate(order, 1):
    texts, notes, xid = chap[c]
    lab = f'{c} ({xid})'
    li, y = 0, 200
    for t in texts:
        for line in chunks(t):
            f.write(f'{seq}\t{lab}\t{li}\t200,{y},1400,{y+40}\tZ:text\t{line}\n'); li += 1; y += 50
    y += 60
    for typ, t in notes:
        z = 'app' if typ == 'app' else 'comm'
        for line in chunks(t, 90):
            f.write(f'{seq}\t{lab}\t{li}\t200,{y},1400,{y+28}\tZ:{z}\t{line}\n'); li += 1; y += 34
print(len(order))
