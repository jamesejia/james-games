#!/usr/bin/env python3
"""Build libraries/solarballs.json. usage: python3 -I build_solarballs.py <datasets dir> <libraries dir>
Datasets: CelestiaContent, stellarium, nasa-data-scraper, chart (ICS). Prose facts: sources/*.psv|tsv"""
import sys, re, json, csv, math, random, os, statistics, datetime
D, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(7)
Q, LOG = [], []
CAT = {'P':'Plate tectonics','H':'Earth history','C':'Atmosphere & climate','E':'Ecosystems','S':'The Sun',
       'D':'Dwarf planets & small bodies','M':'Moons','N':'Planets','Z':'Size & composition'}
def add(c, q, right, wrong, src):
    ch = [right] + list(wrong)[:3]
    if len(set(ch)) != 4: LOG.append(f'skipped (choices not distinct): {q}'); return
    Q.append(dict(category=CAT[c], q=q, choices=ch, answer=0, sources=src))

# ---------- prose ----------
for line in open(f'{HERE}/sources/solarballs_facts.psv'):
    if line.startswith('#') or not line.strip(): continue
    c, q, a, w, s = line.rstrip('\n').split('|')
    add(c, q, a, w.split(';'), s.split(','))

# ---------- catalogs ----------
def cel():
    out = {}
    for fn in ('solarsys.ssc', 'dwarfplanets.ssc'):
        name = None; depth = 0; rec = None
        for line in open(f'{D}/CelestiaContent/data/{fn}', encoding='utf-8'):
            l = line.split('#')[0].rstrip()
            m = re.match(r'^"([^":]+)[^"]*"\s+"(Sol[^"]*)"', l)
            if m and depth == 0:
                name = m[1]; rec = out.setdefault(name, {'parent': m[2].split('/')[-1].split(':')[0]})
            if rec is not None and depth == 1:
                if x := re.match(r'\s*Radius\s+([\d.e+]+)', l): rec['radius'] = float(x[1])
                if x := re.match(r'\s*SemiAxes\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)', l):
                    rec['radius'] = float(x[1]) if rec['parent'] == 'Sol' else (float(x[1])*float(x[2])*float(x[3]))**(1/3)
                if x := re.match(r'\s*Mass<kg>\s+([\d.e+]+)', l): rec['mass'] = float(x[1])
            if rec is not None and depth == 2:
                if x := re.match(r'\s*Period\s+([\d.]+)\s*$', l): rec.setdefault('period', float(x[1]))
            depth += l.count('{') - l.count('}')
    return out
def stel():
    out, rec = {}, None
    for l in open(f'{D}/stellarium/data/ssystem_major.ini', encoding='utf-8'):
        l = l.strip()
        if l.startswith('['): rec = {}
        elif '=' in l and rec is not None:
            k, v = l.split('=', 1); rec[k] = v.split('#')[0].strip()
            if k == 'name': out[v] = rec
    return out
CEL, STE = cel(), stel()
NP = {p['name']: p for p in json.load(open(f'{D}/nasa-data-scraper/data/json/planets.json'))}
NS = {}
for r in csv.DictReader(open(f'{D}/nasa-data-scraper/data/csv/satellites.csv', encoding='utf-8')):
    val = lambda k: (float(m[0]) if (m := re.match(r'[\d.]+', r[k] or '')) else None)
    NS[r['name']] = dict(parent=r['planet'], radius=val('radius'), gm=val('gm'), density=val('density'))
G = 6.6743e-11
def agree(label, vals, tol):
    """vals {sourceId: number|None}: need 2+ sources, none disagreeing by more than tol"""
    v = {k: x for k, x in vals.items() if x}
    if len(v) < 2: return None
    if (max(v.values()) - min(v.values())) / min(v.values()) > tol:
        LOG.append(f'conflict {label}: {v}'); return None
    return statistics.median(v.values()), sorted(v)
def sig(x, n=2):
    r = round(x, -int(math.floor(math.log10(abs(x)))) + n - 1)
    return f'{r:,.0f}' if r >= 100 else f'{r:g}'
def numq(c, q, val, fmt, src, factors=(0.25, 0.5, 2, 4)):
    f = rng.sample(factors, 3)
    add(c, q, fmt(val), [fmt(val*k) for k in f], src)
def nameq(c, q, right, pool, src):
    add(c, q, right, rng.sample([p for p in pool if p != right], 3), src)

PL = ['Mercury','Venus','Earth','Mars','Jupiter','Saturn','Uranus','Neptune']
ORD = ['first','second','third','fourth','fifth','sixth','seventh','eighth']
stv = lambda n, k: float(STE[n][k]) if n in STE and STE[n].get(k) not in (None, '') else None
P = {}
for n in PL:
    np_, c, rec = NP[n], CEL.get(n, {}), {}
    mr = agree(f'{n} radius', {'NDS': np_['diameter']/2, 'CEL': c.get('radius'), 'STE': stv(n, 'radius')}, 0.02)
    mm = agree(f'{n} mass', {'NDS': np_['mass']*1e24, 'CEL': c.get('mass')}, 0.02)
    op = agree(f'{n} orbital period', {'NDS': np_['orbitalPeriod'], 'STE': stv(n, 'orbit_Period')}, 0.01)
    rp = agree(f'{n} rotation', {'NDS': abs(np_['rotationPeriod']), 'STE': abs(stv(n, 'rot_periode') or 0)}, 0.03)
    P[n] = dict(r=mr, m=mm, op=op, rp=rp)
days = lambda d: f'About {sig(d/365.25, 2)} Earth years' if d > 700 else f'About {sig(d, 2)} Earth days'
hours = lambda h: f'About {sig(h/24, 2)} Earth days' if h > 48 else f'About {sig(h, 2)} hours'
for i, n in enumerate(PL):
    x = P[n]
    if x['r']: numq('Z', f'About what is the diameter of {n}?', 2*x['r'][0], lambda v: f'{sig(v)} km', x['r'][1])
    if x['op']: numq('N', f'About how long is one year on {n}?', x['op'][0], days, x['op'][1])
    if x['rp']: numq('N', f'About how long does {n} take to spin once on its axis?', x['rp'][0], hours, x['rp'][1], (0.2, 0.4, 2.5, 5))
    if x['m'] and n != 'Earth':
        numq('Z', f"{n}'s mass is about how many times Earth's mass?", x['m'][0]/P['Earth']['m'][0], lambda v: f'{sig(v)} × Earth', sorted(set(x['m'][1]+P['Earth']['m'][1])), (0.2, 0.4, 2.5, 5))
    if x['m'] and x['r']:
        rho = x['m'][0] / (4/3*math.pi*(x['r'][0]*1000)**3) / 1000
        ms = sorted(set(x['m'][1]) | set(x['r'][1]))
        numq('Z', f'About what is the average density of {n}?', rho, lambda v: f'{v:.1f} g/cm³', ms, (0.35, 0.55, 1.8, 2.6))
        g = G*x['m'][0]/(x['r'][0]*1000)**2
        numq('Z', f'Ignoring spin, about how strong is gravity at the "surface" radius of {n}?', g, lambda v: f'{v:.1f} m/s²', ms, (0.3, 0.55, 1.8, 3))
for key, word, c in (('r', 'largest by diameter', 'Z'), ('m', 'most massive', 'Z')):
    if all(P[n][key] for n in PL):
        rank = sorted(PL, key=lambda n: -P[n][key][0])
        src = sorted(set.intersection(*[set(P[n][key][1]) for n in PL]))
        for i, n in enumerate(rank):
            nameq(c, f'Which planet is the {word.replace("largest", ORD[i]+" largest").replace("most", ORD[i]+" most") if i else word}?', n, PL, src)
# order by period: both catalogs give periods, so position follows (Kepler)
order = sorted(PL, key=lambda n: P[n]['op'][0])
for i, n in enumerate(order):
    nameq('N', f'Which planet is {ORD[i]} from the Sun?', n, PL, P[n]['op'][1])

# ---------- moons ----------
NOTABLE = ['Moon','Phobos','Deimos','Io','Europa','Ganymede','Callisto','Amalthea','Himalia','Thebe','Metis','Adrastea',
 'Mimas','Enceladus','Tethys','Dione','Rhea','Titan','Hyperion','Iapetus','Phoebe','Janus','Epimetheus','Pan','Atlas','Prometheus','Pandora',
 'Miranda','Ariel','Umbriel','Titania','Oberon','Puck','Cordelia','Ophelia','Triton','Nereid','Proteus','Larissa','Charon','Nix','Hydra','Kerberos','Styx']
PARENTS = ['Earth','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']
M = {}
for i, n in enumerate(NOTABLE):
    c, s, d = CEL.get(n, {}), STE.get(n, {}), NS.get(n, {})
    par = {k: v for k, v in (('CEL', c.get('parent')), ('STE', s.get('parent')), ('NDS', d.get('parent'))) if v}
    disp = 'our Moon' if n == 'Moon' else n
    if len(par) < 2 or len(set(par.values())) != 1: LOG.append(f'moon parent not confirmed {n}: {par}'); continue
    rad = agree(f'{n} radius', {'CEL': c.get('radius'), 'STE': stv(n, 'radius'), 'NDS': d.get('radius')}, 0.05)
    mass = agree(f'{n} mass', {'CEL': c.get('mass'), 'NDS': d.get('gm') and d['gm']/G*1e9}, 0.05)
    per = agree(f'{n} period', {'CEL': c.get('period'), 'STE': stv(n, 'orbit_Period')}, 0.02)
    M[n] = dict(p=par, r=rad, m=mass, per=per)
    if n != 'Moon':
        lead = "Astrodude's pop quiz: " if i % 6 == 0 else ''
        nameq('M', f'{lead}{n} is a moon of which world?', par[min(par)], PARENTS, sorted(par))
    if rad and rad[0] > 190:
        numq('Z', f'About what is the diameter of {disp}?', 2*rad[0], lambda v: f'{sig(v)} km', rad[1])
    if per:
        numq('M', f'About how long does {disp} take to orbit its planet?', per[0], lambda v: f'About {sig(v)} days' if v >= 2 else f'About {sig(v*24)} hours', per[1])
    if rad and mass and rad[0] > 190:
        src = sorted(set(rad[1]) | set(mass[1])); R = rad[0]*1000
        numq('Z', f'About what is the average density of {disp}?', mass[0]/(4/3*math.pi*R**3)/1000, lambda v: f'{v:.2f} g/cm³', src, (0.45, 0.65, 1.55, 2.1))
        numq('M', f'About how strong is surface gravity on {disp}?', G*mass[0]/R**2, lambda v: f'{sig(v)} m/s²', src, (0.2, 0.45, 2.3, 5))
majors = sorted([n for n in M if M[n]['r'] and M[n]['r'][0] > 190 and M[n]['m']], key=lambda n: -M[n]['r'][0])
disp = lambda n: "Earth's Moon" if n == 'Moon' else n
for i, n in enumerate(majors[:8]):
    nameq('Z', f'Which is the {ORD[i]+" " if i else ""}largest moon in the Solar System by diameter?', disp(n), [disp(x) for x in majors], M[n]['r'][1])
for par in ['Mars','Saturn','Jupiter','Uranus','Neptune','Pluto']:
    ms = sorted([n for n in M if set(M[n]['p'].values()) == {par} and M[n]['r']], key=lambda n: -M[n]['r'][0])
    if ms: nameq('M', f"Which is the largest of {par}'s moons?", ms[0], ms[1:]+['Europa','Titania','Rhea'] if len(ms) < 4 else ms, M[ms[0]]['r'][1])
luna = M['Moon']
for n in majors:
    if n != 'Moon' and luna['m']:
        numq('Z', f"Compared with Earth's Moon, {n}'s mass is about what?", M[n]['m'][0]/luna['m'][0], lambda v: f'{sig(v)} × the Moon', sorted(set(M[n]['m'][1]+luna['m'][1])), (0.2, 0.4, 2.5, 5))

# ---------- geologic time (ICS data vs Wikipedia table) ----------
ttl = open(f'{D}/chart/chart.ttl', encoding='utf-8').read()
ICS = {}
for m in re.finditer(r'^gtsd:(\w+)\n(.*?)\n\.\n', ttl, re.S | re.M):
    if x := re.search(r'"A time period from ([\d.]+) to ([\d.]+|the present)[^"]*"@en', m[2]):
        ICS[m[1]] = float(x[1])
WPG = dict(Hadean=4567.3, Archean=4031, Phanerozoic=538.8, Cenozoic=66, Mesozoic=251.902, Paleozoic=538.8,
 Quaternary=2.58, Neogene=23.04, Paleogene=66, Cretaceous=143.1, Jurassic=201.4, Triassic=251.902, Permian=298.9,
 Carboniferous=358.86, Devonian=419.62, Silurian=443.1, Cambrian=538.8, Ediacaran=635, Cryogenian=720, Tonian=1000,
 Holocene=0.0117, Pleistocene=2.58, Pliocene=5.333, Miocene=23.04, Oligocene=33.9, Eocene=56, Paleocene=66)
# Second source is Earth@Home: separately compiled, unlike Wikipedia's table which follows ICS. It gives no epoch or Precambrian period ages.
EAH = dict(Hadean=4540, Archean=4000, Phanerozoic=541, Cenozoic=66, Mesozoic=252, Paleozoic=541, Quaternary=2.6, Neogene=23, Paleogene=66,
 Cretaceous=145, Jurassic=201, Triassic=252, Permian=299, Carboniferous=359, Devonian=419, Silurian=444, Ordovician=485, Cambrian=541)
T = {k: v[0] for k in EAH if (v := agree(f'{k} start', {'ICS': ICS.get(k), 'EAH': EAH[k]}, 0.02))}
both = ['ICS','EAH']
ago = lambda v: f'About {sig(v, 2 if v < 10 else 3)} million years ago' if v < 1000 else f'About {sig(v/1000, 2)} billion years ago'
dur = lambda v: f'About {sig(v)} million years'
PER = ['Cambrian','Ordovician','Silurian','Devonian','Carboniferous','Permian','Triassic','Jurassic','Cretaceous','Paleogene','Neogene','Quaternary']
ERA = {**{p:'Paleozoic' for p in PER[:6]}, **{p:'Mesozoic' for p in PER[6:9]}, **{p:'Cenozoic' for p in PER[9:]}}
for i, n in enumerate(PER):
    if n in T: numq('H', f'About when did the {n} Period begin?', T[n], ago, both, (0.3, 0.55, 1.7, 2.6))
    if i+1 < len(PER):
        nameq('H', f'Which period came immediately after the {n}?', PER[i+1], [x for x in PER if x != n], both)
        if n in T and PER[i+1] in T:
            numq('H', f'About how long did the {n} Period last?', T[n]-T[PER[i+1]], dur, both, (0.35, 0.55, 1.8, 2.7))
    nameq('H', f'The {n} Period belongs to which era?', ERA[n], ['Paleozoic','Mesozoic','Cenozoic','Proterozoic'], both)
for n, kind in (('Hadean','Eon'),('Archean','Eon'),('Phanerozoic','Eon'),('Mesozoic','Era'),('Cenozoic','Era'),('Paleozoic','Era')):
    if n in T: numq('H', f'About when did the {n} {kind} begin?', T[n], ago, both, (0.3, 0.55, 1.7, 2.6))

# ---------- write ----------
src = dict(l.rstrip('\n').split('\t')[0:1] + [l.rstrip('\n').split('\t')[1:]] for l in open(f'{HERE}/sources/solarballs_sources.tsv') if l.strip())
used = sorted({s for q in Q for s in q['sources']})
for i, q in enumerate(Q): q['id'] = f'sb-{i+1:04d}'
lib = dict(id='solarballs', name='SolarBalls - Earth and Space',
  description='Earth and space science up to 12th-grade level, with a SolarBalls theme. No knowledge of the show needed.',
  version='1.0.0', compiled='2026-12-30',
  sources={k: {'name': src[k][0], 'url': src[k][1]} for k in used}, questions=Q)
json.dump(lib, open(f'{OUT}/solarballs.json', 'w'), ensure_ascii=False, indent=0)
open(f'{HERE}/../notes/solarballs-build-report.md','w').write(f'# SolarBalls build report\n\n{len(Q)} questions\n\n## Exclusions and conflicts\n\n' + ''.join(f'- {l}\n' for l in LOG))
import collections
print(len(Q), dict(collections.Counter(q['category'] for q in Q))); print(len(LOG)); print('\n'.join(LOG[:60]))
