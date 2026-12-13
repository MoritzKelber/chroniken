"""Suchlexikon: Musik im spätmittelalterlichen/frühneuzeitlichen Augsburger Chronikdeutsch.

Jede Kategorie hat Regex-Muster (case-insensitive, auf normalisiertem Text).
Normalisierung: ſ->s, Längezeichen entfernt, v/u und i/j/y werden NICHT vereinheitlicht,
sondern in den Mustern als Zeichenklassen abgedeckt.
Herkunft der Formen: Glossare der Bände 4, 5, 22, 23, 25 (CDS) + übliche Varianten.
"""
import re, unicodedata

CATS = {
    'Trompete/Posaune': [
        r'tr[uoü]m+[eö]t+', r'dr[uoü]m+[eö]t+', r'tr[uo]m+eter', r'tr[uo]mpet', r'trumer\b', r'trumethe',
        r'thrumet', r'\btrummen\b', r'\btrum(?:en|e)\b(?=[^.]{0,40}(?:pauk|baug|pfeif|plas|blas))',
        r'[bp][uoa]s[ua]+[nu]+', r'[bp]osaun', r'\bprus[uo]n', r'\bpr[uo]sun', r'pusaun', r'pusaum', r'pusauner', r'busan', r'basaun', r'herhorn', r'\bhorn(?:bl|bla)',
        r'zinck(?:en|isten|enbl)', r'zinkenbl', r'\bh[oö]rn(?:er|lin|le)\b(?=[^.]{0,30}(?:bl[aeo]s|pl[aeo]s))', r'j[eä]ger ?horn', r'waldhorn', r'posthorn', r'clarett?', r'\btuba\b', r'\btub(?:is|as|ae|arum)\b', r'tubic', r'buccin',
    ],
    'Pauke/Trommel': [
        r'[pb]a[uw]+[gc]?k', r'[pb]aug(?:en|e\b|k)', r'h[eöo]r[pb]a[uw]g', r'herpauk', r'kes+elpauk',
        r'tr[uo]m+el', r'tr[uo]mbschl', r'trum+enschl', r'trum+schl', r'tr[uo]m+[ae]l', r'umbschlagen',
        r'tympan', r'tamb[ou]r',
    ],
    'Pfeife/Holzblas': [
        r'pf(?:e?i|y)f+', r'pfif+', r'phei?f(?!f)', r'\bpif+er', r'pfeiffer', r'stat+pf(?:e?i|y)f', r'schweg(?:el|ler)',
        r'schalm[ae]y', r'schalmei', r'krum+horn', r'sackpf', r'dudel', r'\bfl[oö][iy]?t(?!t)', r'\btibi[ae]', r'fistul(?:a|is|ae|ator)',
    ],
    'Saiteninstrument': [
        r'lautensch', r'lautensl', r'lauten?mach', r'\bf[iy]dler', r'lutten', r'lautenist', r'\b(?:ain|ein|die|der) laut(?:e|en)\b(?! (?:also|als|wie))',
        r'(?<!sc)harpf', r'\bharf(?:e|en)\b', r'\bg[iy]g(?:e|en|er)\b', r'geig', r'\bvidel', r'\bfidel(?!e[ns]|is|i\b|ia\w*|ium|iter\w*|ior\w*|itas\w*)', r'fiedel', r'zit+er(?:n|spil)',
        r'hackbret', r'clavicord', r'cl[ae]vicymb', r'symbal', r'seit+enspil', r'sait+enspil', r'cithar', r'lyra\b',
        r'quintern', r'\bley?er(?:n|lin)?\b(?=[^.]{0,30}(?:spil|schlag|geig|pfeif|sing))', r'drehleier', r'\br[iy]beb', r'\bclavier', r'virginal', r'\bc[yi]mbel', r'\bz[iy]mbel', r'\bcymbal',
    ],
    'Orgel': [r'orgel', r'\borghel', r'orgl', r'organist', r'\borgan(?:um|a|is|orum|o)\b', r'positiv\b', r'regal\b(?=[^.]{0,40}(?:orgel|spil|schlag))'],
    'Spielleute/Instrumente allg.': [
        r'spil+[- ]?(?:man|leut|lüt|leit|lewt)', r'\bvar(?:e)?nde?\s+(?:man|leut|lüt|lewt)', r'\blotter(?:gelt|n)?\b', r'\bth?[uü]rmer\b', r'\bth?urner\b(?!\w)', r'spiel+[- ]?(?:man|leut)', r'(?<!s)(?<!riats)instrument(?!s?\s?brie|um\b|en\s+(?:und|der)\s+(?:brie|urk))',
        r'seitenspil', r'\bged[oö]n', r'musica', r'musicus', r'histrion', r'ioculator', r'joculator', r'\bmim(?:i|orum|is)\b', r'musik', r'music', r'hofier', r'ho[vf]ierer', r'pritschenmai',
        r'kurtzweil(?=[^.]{0,30}(?:spil|pfeif|sing))', r'spru[cg]hsprech', r'\bgau?c?kler', r'\bgockler', r'\bgaugler', r'[ck]apel+m[ae]i?ster', r'componist', r'musicant', r'musikant', r'instrumentist', r'\bs[ai]ngm[ae]i?ster',
    ],
    'Gesang/Liturgie': [
        r'\b(?:ge)?s[iu]ng(?:en|t|end|ent|ens)?\b', r'\bsang(?:en)?\b', r'\bbes[ua]ng', r'\bs[aå]ngen\b', r'gesang', r'lobgesang', r'besing', r'\bsinger',
        r'sengerin', r'meister(?:ge)?sing', r'meistergesang', r'cantor', r'canterei', r'cantorei', r'kantorei',
        r'kanterei', r'canterey', r'kanterey', r'\bchor(?:al|alis|schuler|knab|gesang|sing)', r'chorherrn? sung',
        r'te ?deum', r'salve regina', r'\bsalve\b', r'magnificat', r'antiff', r'antiphon', r'responsor', r'hymn',
        r'psal(?:m|lier)', r'figur(?:is|al|ir)', r'solff', r'\blied', r'liedl', r'\bleis\b', r'kirleis', r'litanei',
        r'letanei', r'\bkyrie', r'gloria in excelsis', r'cantic', r'cantar', r'\bcant(?:aver|abant|abat|abatur|ando|antes|atum|atur|atus|ata|ari|abitur)\w*', r'cantu[ms]\b', r'\bcantib', r'decantat', r'psall', r'discant', r'\btenor\b(?=[^.]{0,40}(?:sing|stim|alt|bass|discant))',
        r'gesungen', r'\blo[bfv]e?sa?n[gk]', r'\bmiserere\b(?=[^.]{0,40}(?:sing|sang|sung))', r'veni (?:creator|sancte)', r'regina c(?:o|oe|ae|e)li', r'(?:christ|crist|krist) (?:ist|is) (?:erstanden|uferstanden|upgestanden)' r'ampt\s+(?:ge)?s[iu]ng', r'mess\s+(?:ge)?s[iu]ng', r'n[oö]tt?en(?=[^.]{0,20}sing)',
    ],
    'Tanz': [
        r'\bt[ae]n[tz]+(?:e|en|et|hau|t\b|z\b)', r'\btantz', r'\bdantz', r'\bchore(?:a|ae|is|as)\b', r'tripudi', r'\btanz', r'statt?tan', r'gassen?tan',
        r'\br[ae]i(?:g)?en\b', r'\breigen', r'\braien', r'vertre[et]n?\b', r'mummerei', r'mumerei', r'schembart',
        r'schönbart', r'moriskentanz', r'hanentanz', r'ertantz',
    ],
    'Blasen/Signal': [
        r'auf+[- ]?(?:pl|bl)a[uw]?s', r'\ban+[- ]?(?:pl|bl)a[uw]?s', r'umbslah', r'auf+[- ]?dr[uo]m', r'auf+[- ]?tr[uo]m', r'auf+[- ]?pa[uw]g', r'auf+[- ]?ba[uw]g',
        r'\b(?:pl|bl)a[uw]?s(?:en|t|et)\b', r'gepla[uw]?sen', r'gebla[uw]?sen', r'umbschlag',
    ],
    'Klang/Lärm': [
        r'\berkl[ia]ng', r'\bklang\b', r'\bkling(?:end|ent|et|lin|el)\b', r'\bgeschall?\b', r'\berschall', r'wi(?:e)?derhall',
        r'\bl[eä]rm(?:an|en|ens)?\b', r'\blarman', r'\bjubel\b', r'jubilierung', r'\bjau?chz', r'\bjuchz', r'fr[eoö]u?[wd]+engeschr[ae][iy]',
    ],
    'Glocken/Läuten': [
        r'gl[oö]g+[ke]', r'gl[oö]ck', r'gl[oö]gen', r'l[aeäu]+[wu]?t(?:en|et|t)\b(?=[^.]{0,40}(?:gl[oö]|sturm|ave|messe|vesper|leich|tod|zeichen|all))',
        r'gel[eä]u[wt]', r'gelüt', r'gel[eä]wt', r'sturmgl', r'stundgl', r'campan(?=(?:a|ae|e|am|as|is|arum|ili|ile|ilis|ella|ellis|ellam|ellae|ula|ulam)\b)', r'\b(?:re|com)?pulsa(?:ta|tis|bant|vit|verunt|re|ri|tur|bantur)\b', r'urglog', r'ave ?maria ?l', r'\bschellen(?!berg)',
    ],
}

# Ausschlüsse (häufige Fehltreffer): Namen und Homographe
EXCLUDE = [
    r'\bzink\b', r'\bzinck\b(?!en)',                    # Burkard Zink
    r'pfeif+er\b(?=,? ?(?:hans|jörg|ulrich|conrad|cunrat|jacob|peter|caspar|der jung|der alt))',
    r'\b(?:hans|jörg|ulrich|conrad|cunrat|jacob|peter|caspar|michel|lienhart|lienhard)\s+pf[ei]+f+er',
    r'\bpaumgart', r'\bbaumgart', r'\bpaumg', r'\bpau(?:w)?m\b',      # Baum-/Paumgartner
    r'pfiffer\s+von', r'\bsingen\s+(?=\w*berg)',
    r'\bmusica?nt?\w*\s+de\b',
    # niederdeutsche/lateinische Homographe (Bände ab Braunschweig)
    r'\bl[ae]t(?:en|et)\b', r'videlicet', r'\bfidel(?:ibus|itat\w*|em|es|i|is)\b', r'liphef', r'\bflotele',
    r'\breigen(?:berch|borch|bern)', r'\blied(?:ingen|igen)', r'vorgel', r'sorgl', r'stromel', r'stubich',
    r'\bsang\.?\s*\d', r'codd?\.\s*sang', r'\bsangall', r'\bsanga(?:llen|ller)',
    r'geeign', r'\bgeign', r'baukost', r'tagesang', r'gesangab', r'gesangen(?:nahm|schaft)',
]

PAT = {cat: re.compile('|'.join('(?:%s)' % p for p in pats), re.I) for cat, pats in CATS.items()}
EXCL = re.compile('|'.join('(?:%s)' % p for p in EXCLUDE), re.I)


def norm(s):
    s = s.replace('ſ', 's').replace('ʒ', 'z').replace('ꝛ', 'r')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn' or ch in '̈')  # Umlautpunkte behalten
    s = unicodedata.normalize('NFC', s)
    return s

# Großgeschriebene Treffer am Wortanfang sind in den Editionen meist Eigennamen (Pfeiffer, Fideler, Sang ...)
def name_like(text, start):
    return start < len(text) and text[start].isupper() and (start == 0 or not text[start-1].isalpha())

# Zusatzformen für niederdeutsche, ripuarische und elsässische Bände
# (Braunschweig, Magdeburg, Lübeck, Lüneburg, Soest, Duisburg, Dortmund/Neuss, Köln, Mainz, Straßburg).
# Nur auf diese Bände angewandt, damit die bereits geprüften oberdeutschen Bände unverändert bleiben.
OLD_VOLS = ('A', 'N', 'R', 'ZC', 'BC', 'LI')
CATS_X = {
    'Trompete/Posaune': [r'bas+[uü]n', r'bassun', r'\btrump(?:e|en|er|ere|eter|etter)\b', r'trumm?et+er', r'trumpt',
                         r'\bhorn(?:e|en)?\b(?=[^.]{0,30}bl[aeo]s)'],
    'Pauke/Trommel': [r'\bbung(?:e|en|er|ere|enslager|enslegher)\b', r'\btromm?el', r'\btrumme(?:n|l|slager|sleger)\b', r'\bpuk(?:e|en)\b'],
    'Pfeife/Holzblas': [r'\bp[iy]p(?:e|en|er|ere|ers|eren)\b', r'pyffer', r'\bpiffer', r'schalm(?:ey|ei|ie)', r'kunstp[iy]p'],
    'Saiteninstrument': [r'\bharp(?:e|en)\b', r'\bvedel', r'\bfedel(?!e)', r'\bluten(?:sl|spel)', r'lutenist', r'\bluthen\b'],
    'Orgel': [r'\borgen\b', r'orgelen', r'orgelist'],
    'Spielleute/Instrumente allg.': [r'spe+l+[- ]?(?:man|manne|lude|lüde|luede|lude)', r'spil+[- ]?lude', r'spelman', r'\bmynstrel'],
    'Gesang/Liturgie': [r'\bsungh?en\b', r'\bsunghe\b', r'\bsingh?en\b', r'\bsank\b', r'\bgesank', r'\bgesange?\b', r'\bleyse\b', r'\bsunck'],
    'Tanz': [r'\bdans(?:e|en|ede|eden|ten|hus|huse)\b', r'\bdan[tc]z', r'\bdantzhus'],
    'Blasen/Signal': [r'\bbl[aeo]s(?:en|ede|eden)\b', r'\bgeblasen', r'\bblosen\b'],
    'Glocken/Läuten': [r'\b[ck]l[oe](?:ck|kk)', r'\bl[uü]d(?:en|ede|eden)\b(?=[^.]{0,30}(?:klok|clok|klock|clock|storm|stormklok))',
                       r'\bgel[uü]d(?:e|et)\b', r'\bluydd?en', r'\bluiden'],
}
PAT_X = {cat: re.compile('|'.join('(?:%s)' % p for p in pats), re.I) for cat, pats in CATS_X.items()}


# Zusatzformen für die lateinischen MGH-Editionen (Bandkürzel MG…)
CATS_L = {
    'Gesang/Liturgie': [r'\bcan(?:it|unt|ebat|ebant|ere|ens|entes|entibus|entium|endo|endum|tor|tores|toribus|toris|torum|trix)\b',
                        r'\bcecin(?:it|erunt|isset|issent|imus)\b', r'\bconcin(?:it|unt|ebant|entes|ens|ente|uit|uerunt)\b',
                        r'\bconcentu', r'cantilen', r'\bmodulat', r'\bmelod', r'\bneum(?:a|ae|is|atum|atibus)\b', r'\btrop(?:us|i|os|is|arium|arii)\b',
                        r'\bsymphoni', r'\bpr(?:a|ae|e)?cent(?:or|ore|oris|rix)', r'\bsuccent', r'\ball?el[uv]ia', r'\bchor(?:us|i|o|um|is|os)\b(?=[^.]{0,60}(?:cant|canen|psall|voc|sonu|laud|hymn|modul|organ))',
                        r'\blaudes\b(?=[^.]{0,40}(?:cant|canen|decant|resona|acclam|clam))', r'\bresponsor', r'\bversicul', r'\bymp?n(?:us|i|o|um|os|is|orum|ar\w*|ific\w*|iz\w*|odi\w*)\b', r'\bimn(?:us|i|o|um|os|is|orum)\b', r'\bsequenti(?:a|am)\b(?=[^.]{0,40}(?:cant|canen|decant|de sancto|sancti))'],
    'Trompete/Posaune': [r'\bcorn(?:u|ua|ibus|icen\w*)\b(?=[^.]{0,40}(?:can|son|clang|insonu|flat|infla|strep))', r'\bcornicen', r'\blitu(?:us|o|is|os)\b', r'\btubicin'],
    'Pauke/Trommel': [r'\btimpan', r'\bsistr(?:um|a|is|o)\b', r'tintinnab', r'\bcrotal'],
    'Saiteninstrument': [r'\blyr(?:a|ae|is|am)\b', r'citharoed', r'citharist', r'\bfidicin'],
    'Pfeife/Holzblas': [r'\btibicin', r'\btibicen', r'\bcalam(?:us|o|i)\b(?=[^.]{0,30}(?:can|son|infla))', r'\bfistula'],
    'Spielleute/Instrumente allg.': [r'\bscurr(?:a|ae|is|arum|ilis|ilit\w*)\b', r'\bmim(?:us|os)\b', r'thymel', r'\bmenestr', r'\bminstrel', r'\bmusic'],
    'Tanz': [r'\bsalta(?:t|re|ba|nt|ver|tio|tric|tor)', r'\bballa(?:t|re|ba|nt|tio)', r'\bchorea'],
    'Blasen/Signal': [r'\bclassic(?:um|o)\b', r'\bbuccina'],
    'Klang/Lärm': [r'\bclang', r'\bsonor', r'\bresona(?:bat|bant|vit|verunt|re|ns|nt|ntibus)\b', r'\btinnit', r'\bsonitu', r'\bconcrepu', r'\b[ij]ubila(?:t|nt|bant|tio|ns|nte|ntes|re|vit|verunt)'],
    'Glocken/Läuten': [r'\bsign(?:a|is|um|o)\b(?=[^.]{0,30}(?:puls|sonu|insonu|tange|tact|commot|resona))', r'\bclocc', r'\bglogg', r'campanari', r'\bcampanil'],
}
PAT_L = {cat: re.compile('|'.join('(?:%s)' % p for p in pats), re.I) for cat, pats in CATS_L.items()}


def patterns_for(vol):
    if vol.startswith(OLD_VOLS):
        return list(PAT.items())
    if vol.startswith('MG') or vol in ('LE', 'SP', 'AR'):
        return list(PAT.items()) + list(PAT_X.items()) + list(PAT_L.items())
    return list(PAT.items()) + list(PAT_X.items())


# Bandspezifische Ausschlüsse (Präfix des Bandkürzels -> Regex auf das Trefferwort)
EXCL_VOL = {
    'K': re.compile(r'^(?:leis|luiden|luidende|tenten?)$', re.I),   # ripuarisch leis = ließ, luide = Leute
    'WB': re.compile(r'^(?:leis|zittern|zitterde|zitterte|prelaten|laten|platen)$', re.I),
    'MG': re.compile(r'^(?:tante|tantet|figuris|claret|clarett|clareret|canes|canibus|tubi|corni|mendicant\w*)$', re.I),   # lat. Homographe
    'MZ': re.compile(r'^(?:geludet|gelut|gelutet)$', re.I),   # mainzisch: „wie die rede geludet hat“ = gelautet
    '': re.compile(r'^(?:tente|tenten)$', re.I),
}


def excluded_word(vol, word):
    if vol.startswith(OLD_VOLS):
        return False
    for pre, rx in EXCL_VOL.items():
        if vol.startswith(pre) and rx.match(word):
            return True
    return False
