"""Smooth Moveset's idles with a one-handed weapon right and a spell left: stop the Start / move idle replaying forever.

The graph plays MLh_Idle there. Smooth Moveset's Start and move submods ship an mlh_idle.hkx WITHOUT the Smooth_Combat /
Smooth_loop / Smooth_Stop annotation their 1hm_idle.hkx carries, so the state effects (802, 804) that let the Loop
submod take over never change. With a spell or scroll in the left hand:
  - every Loop / Loop2 submod holding an mlh_idle.hkx: each OR group testing a Smooth state also accepts the spell hand;
  - every "move" submod holding one: refuses the spell hand;
  - every Non-Combat Loop with a Non-Combat Start beside it: waits, after a draw, until that Start has risen out of the
    draw's crouch (2026-12-27). weaponDraw puts effect 801 on, so its age is the clock (see settle()).
Reads and edits Patch Collection's config.json (the winning copies, already carrying the NPC and menu fixes) in place.
Idempotent. `--check` only verifies. MO2 mod folder: E:/Zenderal/mods (argument 1 overrides).
"""
import json, re, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith('--')]
CHECK = '--check' in sys.argv
MODS = Path(args[0] if args else 'E:/Zenderal/mods')
OAR = 'meshes/actors/character/animations/OpenAnimationReplacer'
SRC = MODS / 'Smooth Moveset - OAR' / OAR
DST = MODS / 'Zenderal - Patch Collection' / OAR
MARK = 'Zenderal: spell or scroll in the left hand'
SMOOTH_EVENT = re.compile(rb'smooth_\w+', re.I)


def spell_hand(negated=False):
    left = lambda v: {'condition': 'IsEquippedType', 'requiredVersion': '1.0.0.0', 'Type': {'value': float(v)},
                      'Left hand': True}
    c = {'condition': 'OR', 'requiredVersion': '1.0.0.0', 'comment': MARK}
    if negated:
        c['negated'] = True
    c['Conditions'] = [
        {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0', 'Value A': {'value': 9.0}, 'Comparison': '==',
         'Value B': {'graphVariable': 'iLeftHandType', 'graphVariableType': 'Int'}},
        *[left(v) for v in range(12, 18)]]          # OAR's spell schools 12-16, scroll 17
    return c


# Seconds after weaponDraw at which the 1hm_idle twin of the family's Non-Combat Start hands over to its Loop:
# end of the draw (WeapEquip_Out, or the clip's end) - weaponDraw at 0.5 + Smooth_loop's time in the Start clip.
# Every Start clip runs on 0.8 s or more past its hand-over, so it never wraps before the Loop takes it.
SETTLE = {'Dagger': 3.5, 'Axe': 4.2, 'Mace': 4.2, 'Katana': 3.2}


def settle(seconds):
    """NOT(spell hand, drawn less than `seconds` ago). The lower bound is a failsafe: were the effect's age ever stuck
    at 0, the Loop plays at once (a hard cut) instead of the Start replaying forever."""
    age = lambda op, v: {'condition': 'MagicEffectElapsedTime', 'requiredVersion': '3.0.0.0',
                         'Magic effect': {'pluginName': 'Smooth Moveset.esp', 'formID': '801'},
                         'Active effects only': True, 'Comparison': op, 'Numeric value': {'value': v}}
    return {'condition': 'AND', 'requiredVersion': '1.0.0.0', 'negated': True, 'comment': MARK,
            'Conditions': [spell_hand(), age('>', 0.2), age('<', seconds)]}


def smooth_state(c):
    return c['condition'] == 'HasMagicEffect' and c['Magic effect']['pluginName'] == 'Smooth Moveset.esp'


def unmark(conds):
    out = []
    for c in conds:
        if c.get('comment') == MARK:
            continue
        if 'Conditions' in c:
            c['Conditions'] = unmark(c['Conditions'])
        out.append(c)
    return out


loops = moves = groups = changed = waits = 0
for clip in sorted(SRC.rglob('*')):
    if clip.name.lower() != 'mlh_idle.hkx':
        continue
    sub = clip.parent.relative_to(SRC)
    name = sub.name.lower()
    if SMOOTH_EVENT.search(clip.read_bytes()):
        sys.exit(f'{sub}: mlh_idle.hkx now carries a Smooth event; is this fix still needed?')
    if name.endswith('start'):
        continue                                    # outranked by its Loop now
    cfg = DST / sub / 'config.json'
    assert cfg.exists(), f'{cfg}: Patch Collection has no copy'
    assert not (DST / sub / 'user.json').exists() and not (SRC / sub / 'user.json').exists(), sub
    old = cfg.read_text(encoding='utf-8-sig')
    data = json.loads(old)
    conds = unmark(data['conditions'])
    if name.endswith('move'):
        conds.append(spell_hand(negated=True))
        moves += 1
    else:
        assert re.search(r'loop2?$', name), sub
        n = 0
        for c in conds:
            if c['condition'] == 'OR' and any(smooth_state(x) for x in c['Conditions']):
                c['Conditions'].append(spell_hand())
                n += 1
            else:
                assert not smooth_state(c), f'{sub}: bare Smooth state test'
        assert n == 2, f'{sub}: {n} groups'
        if 'non-combat' in name and any(x.name.lower().endswith('non-combat idle start')
                                        for x in clip.parent.parent.iterdir()):
            conds.append(settle(SETTLE[sub.parent.name.split(' - ')[1]]))
            waits += 1
        groups += n
        loops += 1
    data['conditions'] = conds
    if data != json.loads(old):
        changed += 1
        if not CHECK:
            cfg.write_bytes(json.dumps(data, indent=4, ensure_ascii=False).replace('\n', '\r\n').encode('utf-8'))

print(f'{loops} loop submods ({groups} groups), {moves} move submods, {waits} waiting for their Start, {changed} ' + ('to change' if CHECK else 'changed'))
assert (loops, moves, waits) == (12, 5, 5)
if CHECK and changed:
    sys.exit(1)
