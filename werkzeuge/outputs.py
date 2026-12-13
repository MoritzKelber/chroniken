"""Erzeugt musikbelege_alle.xlsx und die Viewer-Daten aus chroniken.db"""
import sqlite3, json, sys
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Alignment
from openpyxl.utils import get_column_letter
db = sys.argv[1]
c = sqlite3.connect(db)
order = ['Bewertung','Bereich','Jahr (geschätzt)','Datierungsgrundlage','Stadt','Kurzbeschreibung','Kategorie','Band','Seite','Zeile','Werk','Teil','Zone','Randdatum','Zitat (OCR, Treffer in «»)','Suchbegriffe','Digitalisat','ID']
q = 'select '+','.join('"%s"'%k for k in order)+' from belege order by case Bewertung when "Beleg" then 0 when "Randbeleg" then 1 when "unsicher" then 2 else 3 end, "Jahr (geschätzt)" is null, "Jahr (geschätzt)", Band, Seite+0'
wb = Workbook(); ws = wb.active; ws.title = 'Belege alle Städte'; ws.append(order)
for r in c.execute(q): ws.append(list(r))
for i, w in enumerate([90,150,70,150,100,340,150,170,50,50,240,90,170,80,420,140,200,50], 1): ws.column_dimensions[get_column_letter(i)].width = w/7
for cell in ws[1]: cell.fill = PatternFill('solid', fgColor='F3F3F3')
for row in ws.iter_rows(min_row=2):
    for x in row: x.alignment = Alignment(wrap_text=x.column_letter in 'FO', vertical='top')
    if row[16].value: row[16].hyperlink = row[16].value
ws.freeze_panes = 'A2'
wb.save('data/musikbelege_alle.xlsx')
cols = [d[0] for d in c.execute('select * from belege limit 1').description]
json.dump({'cols': cols, 'rows': c.execute('select * from belege').fetchall()}, open('viewer/data/belege.json','w'), ensure_ascii=False, separators=(',',':'))
vols = {v: {'src': s, 'title': t} for v, s, t in c.execute('select vol,source_id,title from volumes')}
z = [[v,pn,s,zn,k[0],t] for v,pn,s,zn,k,t in c.execute("select z.vol,p.page_no,z.seq,z.zone,p.kind,z.text from zones z join pages p using(vol,seq) where p.part<>'Glossar/Register' order by z.vol,z.seq")]
# Volltext in Teile von höchstens ca. 12 MB (Grenze je Datei: 20 MB)
import glob, os
for f in glob.glob('viewer/data/korpus*.json'): os.remove(f)
parts, cur, size = [], [], 0
for row in z:
    n = len(json.dumps(row, ensure_ascii=False).encode()) + 1
    if cur and size + n > 12_000_000:
        parts.append(cur); cur, size = [], 0
    cur.append(row); size += n
if cur: parts.append(cur)
for i, p in enumerate(parts, 1):
    json.dump({'vols': vols if i == 1 else {}, 'zones': p}, open(f'viewer/data/korpus{i}.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump({'parts': len(parts)}, open('viewer/data/korpus_index.json','w'))
print(ws.max_row-1, 'Belege;', len(z), 'Zonen')
