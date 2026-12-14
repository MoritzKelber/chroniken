"""Baut die Online-Fassung aus dem lokalen Viewer-Export (viewer/index.html, viewer/data/*).
Bände, die nicht online gehen sollen (z. B. die Kölderer-Transkription, KD*), werden herausgefiltert.
Aufruf: python3 build_site.py QUELL_VIEWER_ORDNER ZIEL_REPO_ORDNER [musikbelege_alle.xlsx]"""
import json,re,os,sys
SRC,DST=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/'
EXCL=re.compile(r'^KD')            # ausgeschlossene Bandkürzel
EXCL_NAME='Kölderer'              # ausgeschlossene Bandbezeichnungen in belege.json
os.makedirs(DST+'data',exist_ok=True)
b=json.load(open(SRC+'data/belege.json')); ci=b['cols'].index('Band')
b['rows']=[r for r in b['rows'] if EXCL_NAME not in str(r[ci])]
json.dump(b,open(DST+'data/belege.json','w'),ensure_ascii=False,separators=(',',':'))
import subprocess
subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'merge_duplicates.py'),DST+'data/belege.json'],check=True)
vols={};zones=[]
for i in range(1,json.load(open(SRC+'data/korpus_index.json'))['parts']+1):
    k=json.load(open(SRC+f'data/korpus{i}.json'))
    vols.update({v:x for v,x in k['vols'].items() if not EXCL.match(v)})
    zones+=[z for z in k['zones'] if not EXCL.match(z[0])]
for f in os.listdir(DST+'data'):
    if f.startswith('korpus'): os.remove(DST+'data/'+f)
parts=[];cur=[];size=0
for z in zones:
    s=len(json.dumps(z,ensure_ascii=False))
    if size+s>11_500_000 and cur: parts.append(cur);cur=[];size=0
    cur.append(z);size+=s
parts.append(cur);tot=0
for i,p in enumerate(parts,1):
    fn=DST+f'data/korpus{i}.json'
    json.dump({'vols':vols if i==1 else {},'zones':p},open(fn,'w'),ensure_ascii=False,separators=(',',':'));tot+=os.path.getsize(fn)
json.dump({'parts':len(parts)},open(DST+'data/korpus_index.json','w'))
h=open(SRC+'index.html').read()
h=re.sub(r' · Georg Kölderers[^·<]*·',' ·',h); h=re.sub(r"KD\d:'[^']*',",'',h)
h=re.sub(r'ca\. \d+ MB',f'ca. {round(tot/1e6)} MB',h)
h=re.sub(r'(<p class="sub">.*?</p>)',r'\1\n  <p class="sub">Herunterladen: <a href="download/musikbelege.xlsx">Excel</a> · <a href="download/musikbelege.csv">CSV</a> · <a href="https://github.com/MoritzKelber/chroniken">Quellcode und Bewertungen</a></p>',h,count=1,flags=re.S)
open(DST+'index.html','w').write(h)
if len(sys.argv)>3:
    import openpyxl,csv
    os.makedirs(DST+'download',exist_ok=True)
    m=json.load(open(DST+'data/belege.json'))   # zusammengefasste Belege
    wb=openpyxl.Workbook(); ws=wb.active; ws.title='Belege'; ws.append(m['cols'])
    for row in m['rows']: ws.append(row)
    wb.save(DST+'download/musikbelege.xlsx')
    w=csv.writer(open(DST+'download/musikbelege.csv','w',newline='',encoding='utf-8-sig')); w.writerow(m['cols']); w.writerows(m['rows'])
print(len(b['rows']),'Belege;',len(zones),'Zonen;',len(parts),'Korpusteile;',round(tot/1e6),'MB')
