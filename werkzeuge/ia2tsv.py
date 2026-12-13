"""IA djvu.xml -> OCR-TSV (seq, label, line, bbox, size, text). Aufruf: ia2tsv.py KEY IA-ID TITEL xml seitenzahlen.tsv out.tsv"""
import sys, xml.etree.ElementTree as ET
key, idd, title, xmlf, pnf, outf = sys.argv[1:7]
labs = {}
for l in open(pnf):
    i, n, p = l.rstrip('\n').split('\t')
    labs[(i, int(n))] = p
out = open(outf, 'w')
out.write(f'# {key}\tia:{idd}\t{title}\n')
n = 0
for seq, obj in enumerate(ET.parse(xmlf).getroot().iter('OBJECT'), 1):
    p = labs.get((idd, seq), '')
    lab = (p + ' ' if p else '') + f'({seq:04d})'
    li = 0
    for L in obj.iter('LINE'):
        ws = list(L.iter('WORD'))
        if not ws:
            continue
        cs = [list(map(int, w.get('coords').split(',')[:4])) for w in ws]
        x0 = min(c[0] for c in cs); x1 = max(c[2] for c in cs); y0 = min(c[3] for c in cs); y1 = max(c[1] for c in cs)
        t = ' '.join(' '.join((w.text or '') for w in ws).split()).replace('ſ', 's').replace('⸗', '-')
        if t:
            out.write(f'{seq}\t{lab}\t{li}\t{x0},{y0},{x1},{y1}\t\t{t}\n'); li += 1; n += 1
print(seq, n)
