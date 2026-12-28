#!/bin/sh
# Rebuild the Word file from the lesson text and pictures.
cd "$(dirname "$0")" && node draw_pictures.js . && cat part1.md part2.md part3.md part4.md part5.md > /tmp/note.md && pandoc /tmp/note.md --resource-path=. -f markdown-implicit_figures -o ../How_to_Approach_Life_2027.docx && python3 style.py
