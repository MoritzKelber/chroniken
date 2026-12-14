"""Fasst Belege zusammen, die dieselbe Stelle mehrfach zeigen: gleicher Band, gleiche Bewertung,
gleiche Kurzbeschreibung und höchstens zwei Seiten Abstand (mehrere Suchtreffer in einem Abschnitt); bei knappen Beschreibungen
nur auf derselben Seite und höchstens zehn Zeilen auseinander.
Seiten, Suchbegriffe und Zitate werden vereinigt; Jahr, Zeile, Digitalisat und ID stammen vom ersten Treffer.
Aufruf: python3 merge_duplicates.py data/belege.json"""
import json,re,sys
fn=sys.argv[1]; b=json.load(open(fn)); c=b['cols']; r=b['rows']
B,S,Z,K,BW,Q,T=[c.index(x) for x in ['Band','Seite','Zeile','Kurzbeschreibung','Bewertung','Zitat (OCR, Treffer in «»)','Suchbegriffe']]
def pn(s):
    m=re.match(r'\d+',str(s)); return int(m.group()) if m else -999
order={id(x):i for i,x in enumerate(r)}
rows=sorted(r,key=lambda x:(x[B],pn(x[S]),x[Z] or 0))
groups=[];last={}
for x in rows:
    k=(x[B],x[K],x[BW]); p=pn(x[S])
    zl=x[Z] or 0
    if k in last and p>=0:
        lp,g,lz=last[k]
        # spezifische Beschreibung: gleicher Abschnitt bis 2 Seiten; knappe (z. B. 'Sturmglocke'): nur dieselbe Seite, max. 10 Zeilen
        same = (p-lp<=2) if len(x[K])>25 else (p==lp and abs(zl-lz)<=10)
        if same:
            g.append(x); last[k]=(p,g,zl); continue
    g=[x]; groups.append(g); last[k]=(p,g,zl)
out=[]
def core(q):
    i=q.find('«'); return q[max(0,i-25):i+25] if i>=0 else q[:50]
for g in groups:
    x=list(g[0])
    if len(g)>1:
        pages=[]
        for y in g:
            if str(y[S]) not in pages: pages.append(str(y[S]))
        x[S]=pages[0] if len(pages)==1 else f'{pages[0]}–{pages[-1]}'
        terms=[]
        for y in g:
            for t in str(y[T]).split(';'):
                t=t.strip()
                if t and t not in terms: terms.append(t)
        x[T]='; '.join(terms)
        quotes=[g[0][Q]]
        for y in g[1:]:
            if core(y[Q]) not in ' '.join(quotes): quotes.append(y[Q])
        x[Q]=' […] '.join(quotes)
    out.append(x)
idpos={y[c.index('ID')]:i for i,y in enumerate(r)}
out.sort(key=lambda x:idpos[x[c.index('ID')]])
b['rows']=out
json.dump(b,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
print(len(r),'->',len(out),'Belege')
