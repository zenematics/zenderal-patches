#!/usr/bin/env python3
"""Price table for Adept, Expert and Master spell tomes (curator, 2026-12-28).

Zenderal pays better than Enderal does (the Pathless Hand's jobs have no daily limit), and a Master tome cost about
1,050 pennies at Rhetoric 50 while the Learning Books for a skill's last 25 points cost 14,000. New base values:

    value = TIER * sqrt(spell's Magicka cost / median cost of its tier and cast type), clamped to CLAMP, rounded to 25

Concentration spells (cost per second) are compared with each other only. A higher rank of a line is never cheaper than
a lower one in the same tier. Shops multiply the value by 3.3 - Rhetoric/100 (EGO's fBarterMax 3.3 / fBarterMin 2.3).

Reads the LIVE list (tools.json: modlistRoot, modlistProfile), so costs are the winning ones. Priced: every tome of the
three tiers that a leveled list or container holds, plus EXTRA (placed, dropped, or granted). Left alone:
  - PAID: the spell packs with their own injector quests; their authors price them at or above these tiers;
  - spells SureAI/EGO retired (EditorID "unused") and tomes only SureAI's test container holds.

Writes tome-prices.json, which 28 applies. "was" and "winner" keep the tome as it was before this step (a rerun sees our own override).
Rerun after a change to spell costs, tiers or what is sold; install the new Magic Patches first, then run 27 and 28.
"""
import json
import os
import re
import statistics
import struct
import sys
import zlib
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(HERE, 'tome-prices.json')
TIER = {'Adept': 200, 'Expert': 370, 'Master': 1200}
CLAMP = (0.8, 1.3)
ME = 'Zenderal - Magic Patches.esp'
PAID = {'aero.esl', 'kittyspellpack01.esl', 'kittyspellpack02.esl', 'supernova.esl', 'shatterveil.esp', 'ghostlight.esl'}
TEST_CONTAINER = '0465ae:skyrim.esm'            # _00E_Test_Container_Book
TVR = 'triumvirate - mage archetypes.esp'
EXTRA = {'01efe0:enderal - forgotten stories.esm',                       # Mesmerize II: placed, and a boss carries it
         '000880:gargoylesinenderal.esp', '000874:gargoylesinenderal.esp',     # Conjure Gargoyle (placed), Thrall (boss)
         f'419b29:{TVR}', f'419b1e:{TVR}', f'41ec88:{TVR}', f'414a08:{TVR}',    # in Triumvirate's all-tomes list only
         f'419b22:{TVR}', f'419b23:{TVR}'}
SCHOOL = {'Destruction': 'Elementalism', 'Conjuration': 'Entropy', 'Restoration': 'Light Magic',
          'Alteration': 'Mentalism', 'Illusion': 'Psionics'}
ROMAN = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X'.split(), 1)}


def load_order():
    cfg = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
    prof = os.path.join(cfg['modlistRoot'], 'profiles', cfg['modlistProfile'])

    def lines(f):
        return [x.strip() for x in open(os.path.join(prof, f), encoding='utf-8-sig') if x.strip() and x[0] != '#']
    active = {x[1:].strip().lower() for x in lines('plugins.txt') if x[0] == '*'}
    active |= {'skyrim.esm', 'update.esm', 'enderal - forgotten stories.esm'}
    files = {}
    folders = [cfg['gameDataDir']] + [os.path.join(cfg['modsDir'], x[1:].strip())
                                      for x in reversed(lines('modlist.txt')) if x[0] == '+']
    for d in folders:
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith(('.esp', '.esm', '.esl')):
                    files[f.lower()] = os.path.join(d, f)
    return [(n, files[n.lower()]) for n in lines('loadorder.txt') if n.lower() in active and n.lower() in files]


def text(b):
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        return b.decode('cp1252', 'replace')


def subrecords(d):
    o = 0
    while o + 6 <= len(d):
        size = struct.unpack_from('<H', d, o + 4)[0]
        yield d[o:o + 4].decode('latin1'), d[o + 6:o + 6 + size]
        o += 6 + size


def records(path, name, types):
    """(type, FormKey, FormKey resolver, record data) for the top groups in types."""
    with open(path, 'rb') as f:
        head = f.read(24)
        masters = [c[:-1].decode('cp1252').lower() for s, c in subrecords(f.read(struct.unpack_from('<I', head, 4)[0]))
                   if s == 'MAST'] + [name.lower()]

        def key(i):
            return f'{i & 0xFFFFFF:06x}:{masters[min(i >> 24, len(masters) - 1)]}'
        while True:
            g = f.read(24)
            if len(g) < 24:
                return
            size, label = struct.unpack_from('<I', g, 4)[0] - 24, g[8:12].decode('latin1')
            if label not in types:
                f.seek(size, 1)
                continue
            b, o = f.read(size), 0
            while o < len(b):
                n, flags, fid = struct.unpack_from('<III', b, o + 4)
                d = b[o + 24:o + 24 + n]
                o += 24 + n
                yield label, key(fid), key, zlib.decompress(d[4:]) if flags & 0x40000 else d


rec = defaultdict(dict)
for name, path in load_order():
    for kind, fk, key, d in records(path, name, {'BOOK', 'SPEL', 'PERK', 'LVLI', 'CONT'}):
        r = {'winner': name, 'items': set()}
        for s, c in subrecords(d):
            if s == 'EDID':
                r['edid'] = c.rstrip(b'\0').decode('cp1252')
            elif s == 'FULL' and 'name' not in r:
                r['name'] = text(c.rstrip(b'\0'))
            elif s == 'DATA' and kind == 'BOOK' and c[0] & 4:
                r['spell'], r['value'] = key(struct.unpack_from('<I', c, 4)[0]), struct.unpack_from('<I', c, 8)[0]
            elif s == 'SPIT' and kind == 'SPEL':
                r['cost'], r['cast'] = struct.unpack_from('<I', c, 0)[0], struct.unpack_from('<I', c, 16)[0]
                r['perk'] = key(struct.unpack_from('<I', c, 32)[0])
            elif s == 'LVLO':
                r['items'].add(key(struct.unpack_from('<I', c, 4)[0]))
            elif s == 'CNTO':
                r['items'].add(key(struct.unpack_from('<I', c, 0)[0]))
        rec[kind][fk] = r

held = set().union(*(r['items'] for k in ('LVLI', 'CONT') for fk, r in rec[k].items() if fk != TEST_CONTAINER))
rows = []
for fk, b in rec['BOOK'].items():
    sp = rec['SPEL'].get(b.get('spell'))
    if not sp or fk.split(':', 1)[1] in PAID or not (fk in held or fk in EXTRA):
        continue
    m = re.fullmatch(r'(Destruction|Conjuration|Restoration|Alteration|Illusion)(Adept|Expert|Master)\d+',
                     rec['PERK'].get(sp['perk'], {}).get('edid', ''))
    if not m or 'unused' in sp.get('edid', '').lower():
        continue
    assert sp['cost'] > 0, fk
    rows.append({'fk': fk, 'edid': b['edid'], 'name': b.get('name', ''), 'tier': m[2], 'school': SCHOOL[m[1]],
                 'cost': sp['cost'], 'cast': 'conc' if sp['cast'] == 2 else 'ff', 'was': b['value'], 'winner': b['winner']})
missing = EXTRA - {r['fk'] for r in rows}
assert not missing, missing

med = {g: statistics.median(r['cost'] for r in rows if (r['tier'], r['cast']) == g) for g in {(r['tier'], r['cast']) for r in rows}}
for r in rows:
    f = (r['cost'] / med[r['tier'], r['cast']]) ** 0.5
    r['value'] = int(TIER[r['tier']] * min(CLAMP[1], max(CLAMP[0], f)) / 25 + 0.5) * 25
lines = defaultdict(list)
for r in rows:
    m = re.search(r'^(.*?) \(Rank ([IVX]+)\)', r['name'])
    if m:
        lines[r['tier'], r['school'], m[1]].append((ROMAN[m[2]], r))
for k, v in lines.items():
    v.sort(key=lambda x: x[0])
    for (_, lo), (_, hi) in zip(v, v[1:]):
        if hi['value'] < lo['value']:
            print(f"rank order: {hi['name']} {hi['value']} -> {lo['value']}")
            hi['value'] = lo['value']

if os.path.exists(OUT):
    old = {t['fk']: t for t in json.load(open(OUT, encoding='utf-8'))['tomes']}
    for r in rows:                                # once installed, our own override wins: keep what it was built from
        if r['fk'] in old and r['winner'] == ME:
            r['was'], r['winner'] = old[r['fk']]['was'], old[r['fk']]['winner']
rows.sort(key=lambda r: (list(TIER).index(r['tier']), r['school'], -r['value'], r['name'], r['fk']))
for a, b in (('Adept', 'Expert'), ('Expert', 'Master')):
    assert max(r['value'] for r in rows if r['tier'] == a) < min(r['value'] for r in rows if r['tier'] == b)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'medians': {f'{t} {c}': v for (t, c), v in sorted(med.items())}, 'tomes': rows}, f, indent=1, ensure_ascii=False)
    f.write('\n')
for t in TIER:
    v = [r for r in rows if r['tier'] == t]
    print(f"{t}: {len(v)} tomes, average {statistics.mean(r['was'] for r in v):.0f} -> {statistics.mean(r['value'] for r in v):.0f} "
          f"({min(r['value'] for r in v)}-{max(r['value'] for r in v)}), at Rhetoric 50: {statistics.mean(r['value'] for r in v) * 2.8:.0f}")
