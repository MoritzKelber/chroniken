"""Wikisource-JSON der Zimmerischen Chronik -> OCR-TSV mit vorgegebenen Zonen (Z:text / Z:comm)."""
import json, re, sys, unicodedata
src, out = sys.argv[1:3]
d = json.load(open(src))
def clean(t):
    t = re.sub(r'<noinclude>.*?</noinclude>', '', t, flags=re.S)
    t = re.sub(r'<section[^>]*/>', '', t)
    t = re.sub(r'<pagequality[^>]*/>', '', t)
    t = re.sub(r'\{\{(?:Seitenstatus2|Seitenstatus)[^}]*\}\}', '', t)
    return t
def plain(t):
    t = re.sub(r'\{\{zczeile\|\d+\}\}', ' ', t)
    t = re.sub(r'\{\{[^{}|]*\|([^{}|]*)\}\}', r'\1', t)       # einfache Vorlagen -> Inhalt
    t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[\[([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'{2,}", '', t)
    t = re.sub(r'<nowiki>(.*?)</nowiki>', r'\1', t)
    t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'\s+', ' ', t).strip()
def strip_comb(t):
    t = unicodedata.normalize('NFC', t)
    return ''.join(ch for ch in t if not unicodedata.combining(ch))
def chunks(t, n=75):
    t = strip_comb(t).replace('»', '"').replace('«', '"')
    words, cur, res = t.split(), '', []
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            res.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur: res.append(cur)
    return res
keys = sorted([k for k in d if re.search(r'(\d+) (\d+)\.jpg', k)], key=lambda k: tuple(int(x) for x in re.findall(r'(\d+) (\d+)\.jpg', k)[0]))
f = open(out, 'w')
cur_band = None
for k in keys:
    band, page = map(int, re.findall(r'(\d+) (\d+)\.jpg', k)[0])
    if band != cur_band:
        cur_band = band
        f.write(f'# ZC{band}\tws:Zimmerische Chronik Band {band}\tZimmerische Chronik, hrsg. von K. A. Barack, 2. Aufl., Band {band} (1881/82)\n')
    t = clean(d[k])
    refs = re.findall(r'<ref[^>/]*>(.*?)</ref>', t, flags=re.S)
    t = re.sub(r'<ref[^>/]*>.*?</ref>', '', t, flags=re.S)
    li = 0; y = 200
    lab = f'{page} ({page:04d})'
    for para in re.split(r'\n\s*\n', t):
        for line in chunks(plain(para)):
            f.write(f'{page}\t{lab}\t{li}\t200,{y},1400,{y+40}\tZ:text\t{line}\n'); li += 1; y += 50
    y += 60
    for r in refs:
        for line in chunks(plain(r), 90):
            f.write(f'{page}\t{lab}\t{li}\t200,{y},1400,{y+28}\tZ:comm\t{line}\n'); li += 1; y += 34
print(len(keys))
