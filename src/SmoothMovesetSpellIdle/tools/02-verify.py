"""Who plays MLh_Idle for the player with a one-handed weapon right and a spell left? Reads every enabled mod's OAR
submods as OAR does (user.json over config.json, winning MO2 copy) and tries every stance, in and out of combat, TDM
lock, all 16 combinations of Smooth's states, and every combination of the weapon keywords (and anything else it does
not model), each with one value for all submods, as in game. Fails if a Start or move submod wins, except that right
after a draw, calm, state 801 alone, a family with a Non-Combat Start must play it.
The legacy DAR sets holding the clip all rank below 1,000,000, Smooth above 83,000,000.
"""
import collections, importlib.util, itertools, os, subprocess, sys
from pathlib import Path

DRAWS = {'age0': None, 'fresh': 'fresh', 'old': 'old'}
if len(sys.argv) < 2:                               # the three parts share nothing: run them side by side
    parts = [subprocess.Popen([sys.executable, __file__, d]) for d in DRAWS]
    sys.exit(max([p.wait() for p in parts]))
DRAW = DRAWS[sys.argv.pop(1)]                      # popped: the overlay module reads argv too
T = Path(__file__).resolve().parents[2] / 'StanceMovesets' / 'tools'
sys.path.insert(0, str(T))
spec = importlib.util.spec_from_file_location('ov', T / '01-build-stance-overlays.py')
ov = importlib.util.module_from_spec(spec); spec.loader.exec_module(ov)
ss = ov.ss
import json

subs = []
for f in ov.oar_submods():
    if 'mlh_idle' not in f['clips']:
        continue
    p = os.path.join(ov.MODS, ss.OVERLAY_MOD, *f['rel'].split('/'), 'user.json')
    cfg = dict(f['cfg'], **json.load(open(p, encoding='utf-8-sig'))) if os.path.exists(p) else f['cfg']
    if not cfg.get('disabled'):
        subs.append((cfg['priority'], f['rel'].split(ss.OAR + '/')[1], cfg['conditions']))
subs.sort(key=lambda s: -s[0])
PERKS = {s['perk'].upper().lstrip('0'): s['key'] for s in ss.STANCES}


unknown = {}


def key(c):
    return json.dumps({k: v for k, v in c.items() if k not in ('negated', 'requiredVersion', 'comment')}, sort_keys=True)


def tri(c, s):
    n = c['condition']
    if n in ('AND', 'OR'):
        v = [tri(x, s) for x in c['Conditions']]
        a, z = (False, True) if n == 'AND' else (True, False)
        r = a if a in v else None if None in v else z
    elif n == 'IsEquippedType':
        r = s['L' if c.get('Left hand') else 'R'] == int(c['Type']['value'])
    elif n == 'CompareValues' and c.get('Value B', {}).get('graphVariable') == 'iLeftHandType':
        r = c['Value A']['value'] == 9
    elif n == 'HasMagicEffect':
        e = c['Magic effect']; k = (e['pluginName'], e['formID'].upper().lstrip('0'))
        r = k[1] in s['smooth'] if k[0] == 'Smooth Moveset.esp' else \
            s['tdm'] if k == ('TrueDirectionalMovement.esp', '804') else None
    elif n == 'MagicEffectElapsedTime':
        v = {None: 0.0, 'fresh': 1.2, 'old': 60.0}[s['draw']]   # None: an age stuck at 0
        r = '801' in s['smooth'] and (v > c['Numeric value']['value'] if c['Comparison'] == '>'
                                      else v < c['Numeric value']['value'])
    elif n == 'HasPerk':
        k = c['Perk']['formID'].upper().lstrip('0')
        r = PERKS[k] == s['stance'] if k in PERKS else None
    elif n == 'IsActorBase':
        r = c['Actor base']['formID'].lstrip('0') == '7'
    elif n in ('IsInCombat', 'IsCombatState'):
        r = s['combat']
    elif n == 'IsWeaponDrawn':
        r = True
    elif n in ('IsMenuOpen', 'IsAttacking', 'IsSprinting', 'IsInFaction'):
        r = False
    else:
        r = None
    if r is None:
        unknown.setdefault(key(c), len(unknown))
        r = s['free'].get(key(c)) if 'free' in s else None
    return None if r is None else r != bool(c.get('negated'))


bad = cases = 0
wrong = collections.Counter()
table = collections.defaultdict(set)
states = [set(x) for n in range(5) for x in itertools.combinations(('801', '802', '803', '804'), n)]
scenes = [dict(R=R, L=L, stance=stance, combat=combat, tdm=tdm, smooth=sm, draw=draw)
          for draw in (DRAW,) for stance in [None, *PERKS.values()]
          for R, L, combat, tdm, sm in itertools.product((1, 2, 3, 4), (14,), (True, False), (True, False), states)
          if draw != 'fresh' or sm == {'801'}]      # weaponDraw leaves 801 alone
for s in scenes:                                    # collect the conditions it cannot decide
    for _p, _rel, conds in subs:
        for c in conds:
            tri(c, s)
names = list(unknown)
print(len(names), 'free conditions:', *(n[:150] for n in names), sep='\n  ')
assert len(names) <= 8
for s in scenes:
    for vals in itertools.product((True, False), repeat=len(names)):
        s['free'] = dict(zip(names, vals))
        cases += 1
        win = next((rel for _p, rel, conds in subs if all(tri(c, s) for c in conds)), 'below Smooth Moveset')
        where = 'combat' if s['combat'] else 'tdm lock' if s['tdm'] else 'calm'
        table[(s['stance'] or 'none', where, s['draw'] or 'age 0', s['R'])].add(win)
        before = bad
        calm_start = win.lower().endswith('non-combat idle start')
        if s['draw'] == 'fresh' and where == 'calm':
            bad += win.startswith('Smooth Moveset') and not calm_start and '1hm Non-Combat' not in win
        elif 'Smooth Moveset' in win and win.lower().endswith(('start', 'move')):
            bad += 1
        if bad > before:
            wrong[(s['stance'], where, s['draw'], s['R'], win, tuple(k[:90] for k, v in s['free'].items() if v))] += 1
for k, v in wrong.most_common(12):
    print('WRONG', v, *k)
for k, v in sorted(table.items()):
    print(*k, '->', '; '.join(sorted(x.split('/')[-1] for x in v)))
print(f'{len(subs)} submods with the clip, {cases} cases, {bad} wrong')
sys.exit(1 if bad else 0)
