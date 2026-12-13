"""OCR eines Bild-PDFs (Fraktur) in das Korpus-TSV-Format. Aufruf: pdfocr.py PDF KEY OUTDIR FIRST LAST"""
import sys,subprocess,csv,io,re,os
pdf,key,out,a,b=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
TD=os.path.expanduser('~/tess')
def fix(t): return t.replace('<','ch').replace('>','ck').replace('\t',' ')
for s in range(a,b+1):
    fn=f'{out}/{s:04d}.tsv'
    if os.path.exists(fn): continue
    png=f'/tmp/{key}_{s}'
    subprocess.run(['pdftoppm','-f',str(s),'-l',str(s),'-r','300','-gray','-singlefile',pdf,png],check=True)
    r=subprocess.run(['tesseract',png+'.pgm','-','--tessdata-dir',TD,'-l','deu_latf','--psm','3','-c','tessedit_create_tsv=1'],capture_output=True,text=True)
    os.remove(png+'.pgm')
    lines={}
    for row in csv.DictReader(io.StringIO(r.stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
        if row['level']!='5' or not row['text'].strip(): continue
        k=(int(row['block_num']),int(row['par_num']),int(row['line_num']))
        x,y,w,h=int(row['left']),int(row['top']),int(row['width']),int(row['height'])
        L=lines.setdefault(k,[x,y,x+w,y+h,[]])
        L[0]=min(L[0],x);L[1]=min(L[1],y);L[2]=max(L[2],x+w);L[3]=max(L[3],y+h);L[4].append(row['text'])
    ls=[(v[0],v[1],v[2],v[3],fix(' '.join(v[4]))) for k,v in sorted(lines.items())]
    # Seitenzahl aus Kopfzeile
    num=''
    if ls:
        m=re.match(r'^\s*(\d{1,3})\b',ls[0][4]) or re.search(r'\b(\d{1,3})\s*$',ls[0][4])
        if m: num=m.group(1)+' '
    lab=f'{num}({s:04d})'
    with open(fn+'.part','w') as f:
        for i,(x0,y0,x1,y1,t) in enumerate(ls): f.write(f'{s}\t{lab}\t{i}\t{x0},{y0},{x1},{y1}\t\t{t}\n')
    os.rename(fn+'.part',fn)
