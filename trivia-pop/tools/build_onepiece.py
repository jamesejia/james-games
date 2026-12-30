#!/usr/bin/env python3
"""Cross-check One Piece datasets; emit only facts two separate projects agree on.
Usage: python3 -I build_onepiece.py <dir holding the cloned repos> <out.json> <notes.md>"""
import json,re,sys,random,collections,unicodedata
src,out,notes=sys.argv[1:4]; R=random.Random(7)
def rd(p): return open(f'{src}/{p}',encoding='utf-8-sig').read()
def jsvar(p,name):
    t=rd(p); i=t.index('=',t.index(name))+1
    return json.JSONDecoder().raw_decode(t[i:].lstrip())[0]
SOURCES={
 'gacha':('DweilenG/one-piece-gacha (Chinese-language profile table)','https://github.com/DweilenG/one-piece-gacha','464a7e5'),
 'tracker':('fccview/devil-fruits-tracker','https://github.com/fccview/devil-fruits-tracker','7877346'),
 'dle':('tmyridis/onepiecedle (character table)','https://github.com/tmyridis/onepiecedle','477f763'),
 'floakz':('Floakz/OnePieceDevilFruits','https://github.com/Floakz/OnePieceDevilFruits','5924030'),
 'nuotsu':('nuotsu/onepiece-chapters','https://github.com/nuotsu/onepiece-chapters','56eb371')}
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]','',s)
def names(s):
    for part in s.split(';'):
        yield nk(re.sub(r'\(.*?\)','',part))
ALIAS={'trafalgardwaterlaw':'trafalgarlaw'}
def key(n): return ALIAS.get(n,n)
C=jsvar('one-piece-gacha/data.js','CHARACTERS'); D=jsvar('one-piece-gacha/details.js','DETAILS')
chars={}  # key -> {name, src:{field:{source:value}}}
F=collections.defaultdict(lambda:collections.defaultdict(dict)); NAME={}
def put(k,field,s,v):
    if v not in (None,''): F[k][field][s]=v
def num(s,pat):
    m=re.search(pat,s or ''); return int(m.group(1).replace(',','')) if m else None
SEA={'东海':'East Blue','西海':'West Blue','南海':'South Blue','北海':'North Blue','伟大航线':'Grand Line'}
MONTHS='January February March April May June July August September October November December'.split()
for c in C:
    k=nk(c[3]); d=D.get(str(c[0]))
    if not d or k in NAME: continue
    NAME[k]=c[3]
    put(k,'debut','gacha',num(d[0],r'第(\d+)话'))
    m=re.match(r'(\d+)月(\d+)日',d[9]); put(k,'birthday','gacha',m and f'{MONTHS[int(m[1])-1]} {int(m[2])}')
    put(k,'blood','gacha',d[12] if d[12] in ('F','X','S','XF') else None)
    put(k,'height','gacha',num(d[13],r'^(\d+) cm$'))
    put(k,'sea','gacha',SEA.get(d[14].split(' /')[0].strip().split(' ')[0]))
    put(k,'bounty','gacha',num(d[15],r'^([\d,]+) 贝里'))
def find(n):
    for x in names(n):
        if key(x) in NAME: return key(x)
for o in json.loads(rd('devil-fruits-tracker/scripts/data/owners.json')):
    k=find(o['englishName'])
    if not k: continue
    put(k,'debut','tracker',num(o.get('debut'),r'Chapter (\d+)'))
    m=re.match(r'([A-Z][a-z]+) (\d+)',o.get('birthday') or ''); put(k,'birthday','tracker',m and m[1] in MONTHS and f'{m[1]} {int(m[2])}' or None)
    put(k,'blood','tracker',o.get('bloodType') if o.get('bloodType') in ('F','X','S','XF') else None)
    put(k,'sea','tracker',next((s for s in SEA.values() if (o.get('origin') or '').startswith(s)),None))
    put(k,'bounty','tracker',num(o.get('bounty'),r'^([\d,]{4,})'))
    put(k,'fruit','tracker',o.get('devilFruitName') if o.get('devilFruitName') not in ('N/A',None) else None)
s=rd('onepiecedle/postgresql-scripts/postgres_public_characters.sql')
rx=re.compile(r"VALUES \(\d+, '((?:[^']|'')*)', '[^']*', '(?:[^']|'')*', '(?:[^']|'')*', '\{[^}]*\}', (\d+), ([\d.]+), '((?:[^']|'')*)', '(?:[^']|'')*', '((?:[^']|'')*)', '((?:[^']|'')*)'")
for n,b,h,origin,first,fruit in rx.findall(s):
    k=find(n.replace("''","'"))
    if not k: continue
    put(k,'bounty','dle',int(b) or None); put(k,'height','dle',round(float(h)*100) or None)
    put(k,'sea','dle',origin if origin in SEA.values() else None)
    put(k,'debut','dle',num(first,r'Chapter (\d+)'))
    put(k,'fruit','dle',fruit if fruit not in ('None','N/A') else None)
FR=json.loads(rd('OnePieceDevilFruits/public/data/fruits_v16.json'))
for x in FR:
    k=find(x.get('user') or '')
    if k: put(k,'fruit','floakz',x['romanizedName'])
Q=[]; conflicts=[]
def add(cat,q,ans,pool,srcs,chapter=None):
    pool=sorted({p for p in pool if str(p)!=str(ans)},key=str)
    if len(pool)<3: return
    Q.append({'id':f'op-{len(Q)+1:04d}','category':cat,'q':q,'choices':[str(ans)]+[str(p) for p in R.sample(pool,3)],
      'answer':0,'sources':sorted(srcs),**({'chapter':chapter} if chapter else {})})
def agreed(k,field,norm=lambda v:v):
    """Value only if 2+ sources give it and none disagrees."""
    vals=F[k].get(field,{})
    if len(vals)<2: return None
    if len({norm(v) for v in vals.values()})>1:
        conflicts.append((NAME[k],field,dict(vals))); return None
    return next(vals[s] for s in ('gacha','tracker','dle','floakz') if s in vals),list(vals)
def pool(field): return [v for k in F for v in F[k].get(field,{}).values()]
fnorm=lambda v:nk(v).replace('model','')
for k in sorted(F):
    n=NAME[k]; d=agreed(k,'debut'); ch=d[0] if d else F[k].get('debut',{}).get('gacha')
    if d: add('First appearances',f'In which manga chapter does {n} first appear?',f'Chapter {d[0]}',[f'Chapter {x}' for x in pool('debut') if abs(x-d[0])>15],d[1],ch)
    for field,cat,text,fmt in [('birthday','Birthdays','What is {n}\'s birthday?',str),
        ('bounty','Bounties','What is {n}\'s listed bounty (the latest both sources record)?',lambda v:f'{v:,} berries'),
        ('height','Heights','How tall is {n}?',lambda v:f'{v} cm'),('sea','Origins','Which sea or region does {n} come from?',str),
        ('blood','Blood types','What is {n}\'s blood type (One Piece system)?',str)]:
        a=agreed(k,field)
        if not a: continue
        p=['F','X','S','XF'] if field=='blood' else list(SEA.values()) if field=='sea' else pool(field)
        add(cat,text.format(n=n),fmt(a[0]),[fmt(v) for v in p],a[1],ch)
    a=agreed(k,'fruit',fnorm)
    if a: add('Devil Fruit users',f'Which Devil Fruit is {n} recorded as having eaten?',a[0],[x['romanizedName'] for x in FR if fnorm(x['romanizedName'])!=fnorm(a[0])],a[1],ch)
# Fruit type: tracker fruit list vs Floakz
TE={nk_j:x for x in json.loads(rd('devil-fruits-tracker/scripts/data/fruits.json')) for nk_j in [x.get('japaneseName','').strip()] if nk_j}
for x in FR:
    t=TE.get((x.get('japaneseName') or '').strip())
    if not t: continue
    base=lambda s:next((b for b in ('Paramecia','Logia','Zoan') if b in s),None)
    if base(t['type']) and base(t['type'])==base(x['type']):
        add('Devil Fruit types',f'What class of Devil Fruit is the {x["name"]} ({x["romanizedName"]})?',base(x['type']),['Paramecia','Logia','Zoan','SMILE (artificial, separate class)'],['tracker','floakz'])
    else: conflicts.append((x['name'],'fruit type',{'tracker':t['type'],'floakz':x['type']}))
# Chapter titles: exact match after removing case, punctuation and "the"
t=rd('onepiece-chapters/src/data/chapters.yml')
nu={int(a):b.strip().strip('\'"') if b.startswith(("'",)) else b.strip() for a,b in re.findall(r'^"?(\d+)"?:\s*\n(?:[ \t]+ja:.*\n)?[ \t]+en:[ \t]*(.*)$',t,re.M)}
dv={c['id']:c['title'] for c in json.loads(rd('devil-fruits-tracker/scripts/data/chapters.json'))}
tn=lambda s:nk(re.sub(r'\bthe\b','',s,flags=re.I))
titles=[k for k in sorted(set(nu)&set(dv)) if tn(nu[k]) and tn(nu[k])==tn(dv[k])]
for k in titles:
    add('Chapter titles',f'What is the title of chapter {k}?',nu[k],[nu[j] for j in titles if tn(nu[j])!=tn(nu[k])],['nuotsu','tracker'],k)
lib={'id':'one-piece','name':'One Piece (manga)','description':'Characters, Devil Fruits and chapters from Eiichiro Oda\'s manga.','version':'1.0.0','compiled':'2026-12-30',
 'sources':{k:{'name':a,'url':b,'commit':c} for k,(a,b,c) in SOURCES.items()},'questions':Q}
json.dump(lib,open(out,'w'),ensure_ascii=False,separators=(',',':'))
cats=collections.Counter(q['category'] for q in Q)
with open(notes,'w') as f:
    f.write(f'# One Piece build report\n\n{len(Q)} questions\n\n'+''.join(f'- {a}: {b}\n' for a,b in cats.most_common()))
    f.write(f'\n## Excluded because sources disagree ({len(conflicts)})\n\n'+''.join(f'- {a} / {b}: {c}\n' for a,b,c in conflicts))
print(len(Q),dict(cats),'conflicts',len(conflicts))
for q in R.sample(Q,8): print(q['q'],q['choices'][0],q['sources'])
