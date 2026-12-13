#!/bin/sh
# Gesamtneuaufbau der Datenbank aus allen TSV-Dateien
set -e
cd "$(dirname "$0")/../data"
rm -f new.db
python3 ../scripts/load.py new.db augsburg_bd1-5_ocr.tsv augsburg_bd8-9_ocr.tsv cds_ocr_A6.tsv cds_ocr_A7.tsv nuernberg_ocr_teil1.tsv nuernberg5_regensburg_ocr_teil2.tsv cds_ocr_teil3_braunschweig1_magdeburg1_strassburg.tsv cds_ocr_teil4_koeln.tsv cds_ocr_BS2_ia.tsv cds_ocr_L1_ia.tsv cds_RI.tsv cds_ZC.tsv cds_ocr_MZ1.tsv cds_ocr_MZ2.tsv cds_ocr_MD2.tsv cds_ocr_SO.tsv cds_ocr_SD.tsv cds_ocr_DN.tsv cds_ocr_L2.tsv cds_LI.tsv $(ls cds_ocr_WB*.tsv cds_ocr_SP.tsv cds_ocr_LE.tsv cds_ocr_LR.tsv cds_ocr_SA1.tsv cds_ocr_SA2.tsv cds_ocr_SA3.tsv cds_ocr_GM1.tsv cds_ocr_GM2.tsv cds_ocr_GM3.tsv cds_ocr_GM4.tsv cds_ocr_AR.tsv 2>/dev/null) $(ls cds_ocr_BC*.tsv 2>/dev/null) $(ls mgh/cds_ocr_MG*.tsv 2>/dev/null) >/dev/null
python3 ../scripts/works.py new.db >/dev/null
python3 ../scripts/search.py new.db >/dev/null
python3 ../scripts/remap.py new.db ../review/decisions_keyed_all.json | tail -1 | cut -c1-200
python3 ../scripts/fix_open.py new.db | tail -1
python3 ../scripts/export.py new.db | tail -1
cp new.db chroniken.db
cd .. && python3 scripts/outputs.py data/chroniken.db | tail -1
