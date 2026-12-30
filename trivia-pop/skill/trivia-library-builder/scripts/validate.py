#!/usr/bin/env python3
"""Validate libraries. Usage: python3 -I validate.py <libraries dir> [--min 500]
Errors fail the run; a short library is reported and, with --strict, also fails."""
import json,sys,re,collections,os
d=sys.argv[1]; mn=int(sys.argv[sys.argv.index('--min')+1]) if '--min' in sys.argv else 500
bad=0; short=0
for fn in json.load(open(f'{d}/manifest.json'))['libraries']:
    L=json.load(open(os.path.join(d,fn))); errs=[]; ids=set(); qs=set()
    for q in L['questions']:
        i=q.get('id')
        if i in ids: errs.append(f'{i}: duplicate id')
        ids.add(i)
        t=re.sub(r'\W','',q['q'].lower())
        if t in qs: errs.append(f'{i}: duplicate question')
        qs.add(t)
        c=q['choices']
        if len(c)!=4 or len({str(x).strip().lower() for x in c})!=4: errs.append(f'{i}: needs 4 distinct choices')
        if not 0<=q['answer']<len(c): errs.append(f'{i}: bad answer index')
        s=set(q['sources'])
        if not s<=set(L['sources']): errs.append(f'{i}: unknown source')
        hosts={re.sub(r'^https?://(www\.)?','',L['sources'][x]['url']).split('/')[0 if 'github.com' not in L['sources'][x]['url'] else 1] for x in s if x in L['sources']}
        if len(hosts)<2: errs.append(f'{i}: fewer than 2 independent publishers')
    if any(q.get('basis')=='episode-text' for q in L['questions']) and L.get('status')!='beta': errs.append('library uses the episode-text tier but is not tagged beta')
    n=len(L['questions']); short+=n<mn; bad+=len(errs)
    print(f"{L['name']}{' [BETA]' if L.get('status')=='beta' else ''}: {n} questions, {len(errs)} errors"+(f' — SHORT of {mn} by {mn-n}' if n<mn else ''))
    for e in errs[:20]: print('  ',e)
sys.exit(1 if bad or ('--strict' in sys.argv and short) else 0)
