"""Wikisource-JSON der Schwäbischen Chronik (Lirer, Druck Ulm 1486) -> TSV mit vorgegebenen Zonen."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from zimmern2tsv_lib import clean, plain, chunks
src, out = sys.argv[1:3]
d = json.load(open(src))
f = open(out, 'w')
f.write('# LI\tws:Lirer|Thomas Lirer Schwäbische Chronik.djvu\tThomas Lirer, Schwäbische Chronik, mit Gmünder Kaiserchronik (Druck Ulm: Konrad Dinckmut, 12. Jan. 1486; Wikisource)\n')
for lab, t in d['map']:
    seq = int(t.split('/')[-1])
    s = d['pages'].get('Seite:' + t) or ''
    s = clean(s)
    refs = re.findall(r'<ref[^>/]*>(.*?)</ref>', s, flags=re.S)
    s = re.sub(r'<ref[^>/]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<sup>(.*?)</sup>', r'\1', s)
    li = 0; y = 200; L = f'{lab} ({seq:04d})'
    for para in re.split(r'\n\s*\n', s):
        for line in chunks(plain(para)):
            f.write(f'{seq}\t{L}\t{li}\t200,{y},1400,{y+40}\tZ:text\t{line}\n'); li += 1; y += 50
    y += 60
    for r in refs:
        for line in chunks(plain(r), 90):
            f.write(f'{seq}\t{L}\t{li}\t200,{y},1400,{y+28}\tZ:comm\t{line}\n'); li += 1; y += 34
