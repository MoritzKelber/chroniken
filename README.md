# Musik in den Städtechroniken

Online-Datenbank zu Musik, Klang, Glocken, Gesang, Tanz, Instrumenten und Liturgie
(einschließlich Te Deum und Salve Regina) in deutschen Stadtchroniken und weiteren
Chroniken bis 1700.

**Online:** https://moritzkelber.github.io/chroniken/

## Inhalt

- **Belege** (`data/belege.json`): 3.273 gesichtete Fundstellen mit Bewertung
  (Musikbeleg, Glocke/Signal, Randbeleg), geschätzter Datierung und Datierungsgrundlage,
  Band, Seite, Zeile, Stadt, Werk, Textbereich, Zitat und Link zum Digitalisat.
- **Volltext** (`data/korpus*.json`, ca. 110 MB): alle indexierten Seiten zum Durchsuchen,
  geladen erst beim Öffnen des Tabs „Volltextsuche“.
- **Downloads** (`download/`): alle Belege als Excel- und CSV-Datei.

## Quellen

- Die Chroniken der deutschen Städte vom 14. bis ins 16. Jahrhundert: Augsburg (Bd. 1–9),
  Nürnberg, Regensburg u. a., Braunschweig, Magdeburg, Straßburg, Köln, Lübeck, Mainz,
  Soest, Duisburg, Dortmund, Neuss
- Basler Chroniken (6 Bände)
- Monumenta Germaniae Historica, Scriptores rerum Germanicarum (50 Bände)
- Richental, Konzilschronik; Zimmerische Chronik; Lirer, Schwäbische Chronik
- Das Buch Weinsberg (Bd. 1–4); Spalatin, Leben Friedrichs des Weisen;
  Leodius, Annales Palatini; Sastrow, Herkommen und Lauf seines Lebens (3 Teile);
  Tagebuch des Lucas Rem
- Regensburg: Andreas von Regensburg, Sämtliche Werke (hg. Leidinger 1903);
  Carl Theodor Gemeiner, Reichsstadt Regensburgische Chronik (4 Bände, 1800–1824;
  spätere Darstellung bis 1525, mit zahlreichen Zitaten aus den Ratsakten)

Volltexte: OCR der Münchener Digitalisierungsbibliothek (MDZ), digibus (UB Stuttgart),
Internet Archive und Wikisource; Augsburg Bd. 6 und 7 eigene Fraktur-OCR (Tesseract).
Die Texterkennung ist ungeprüft; Zitate bitte am Digitalisat kontrollieren.

## Verfahren

1. Laden der Seiten-OCR und Zuordnung zu Werk und Textbereich
   (Quellentext, Kommentar, Apparat, Einleitung, Register).
2. Suche mit einem Wortverzeichnis für Deutsch (frühneuhochdeutsche Schreibungen)
   und Latein.
3. Manuelle Sichtung jedes Treffers im Quellentext; Bewertungen in
   `bewertungen/decisions_keyed_all.json`.
4. Mehrere Suchtreffer im selben Abschnitt werden zu einem Beleg zusammengefasst
   (`werkzeuge/merge_duplicates.py`).
5. Datierung aus Jahresangaben im Satz, im vorangehenden Text, aus Randdaten,
   Kolumnentiteln oder dem Berichtszeitraum des Werks.

Die Skripte liegen in `werkzeuge/` (`rebuild.sh` baut die Datenbank aus den OCR-Dateien,
`build_site.py` erzeugt daraus diese Online-Fassung). Die OCR-Rohdaten selbst sind wegen
ihrer Größe nicht im Repository.

## Favoriten

Favoriten werden nur im eigenen Browser gespeichert (localStorage).
