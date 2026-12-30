#!/usr/bin/env python3
"""Build a single-file copy (trivia-pop.html). Usage: python3 -I bundle.py <folder with index.html and libraries/>"""
import json,sys
r=sys.argv[1]
libs=[json.load(open(f'{r}/libraries/{f}')) for f in json.load(open(f'{r}/libraries/manifest.json'))['libraries']]
h=open(f'{r}/index.html').read()
blob=json.dumps(libs,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
open(f'{r}/trivia-pop.html','w').write(h.replace('<script>',f'<script>window.EMBEDDED={blob}</script>\n<script>',1))
