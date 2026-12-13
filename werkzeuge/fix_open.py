"""Nach remap: zwei bekannte Treffer (A1 Name 'Schellen', A3 Kommentar Glockenguss) setzen, die remap nicht wiederfindet."""
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
for hid, vol, ctx in c.execute("select hid,vol,context from hits where kind='Quelle' and hid not in (select hid from decisions) and vol in ('A1','A3')").fetchall():
    r = ('R', 'Glocke/Signal', 'Kommentar: Glockenguss') if 'Glocke' in ctx else ('N', '', 'Name')
    c.execute('insert or replace into decisions values(?,?,?,?)', (hid,) + r)
c.commit()
print('offen:', c.execute("select vol,count(*) from hits where kind='Quelle' and hid not in (select hid from decisions) group by 1").fetchall())
