import re, unicodedata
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
