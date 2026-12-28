#!/bin/sh
# Rebuild the Word file: draw pictures, check quotes and sources, convert, style.
set -e
cd "$(dirname "$0")"
OUT=../How_to_Approach_Life_2027.docx
node draw_pictures.js .
python3 make.py
pandoc note.md --resource-path=. -f markdown-implicit_figures -o "$OUT"
python3 style.py "$OUT"
