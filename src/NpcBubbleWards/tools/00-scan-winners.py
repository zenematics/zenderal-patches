"""Which active plugins define/override the ward records NPC Bubble Wards copies or points at?

Master-aware header scan of the live load order (profile Ultra; ClockworkThunder's scanner): every enabled
plugin's records, FormIDs resolved through the plugin's own MAST list (ESL-flagged plugins use the light FormID
space). For every target it records the override chain (last = winner) and, for spells, the winner's cost, cast
type, charge time and effects as the engine reads them from the binary. Writes tools/winners.json, which
01-build-npc-bubble-wards.py checks against the reference/ YAML it copies, so it never copies a stale record.

It also lists every SPEL in the load order whose winning effects include a WardPower ward effect (vanilla
WardConcSelf* or the shell mod's ShellWardSelf*), so a new NPC ward from a later mod shows up here.

Usage:  python src/NpcBubbleWards/tools/00-scan-winners.py
"""
import json
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MO2 = TOOLS['modlistRoot']
PROFILE = os.path.join(MO2, 'profiles', 'Ultra')
MODS = os.path.join(MO2, 'mods')
GAME_DATA = TOOLS['gameDataDir']
OUT = os.path.join(HERE, 'winners.json')
SHELL = 'WardsShellVariantEnderal.esp'

# The NPC ward spells this patch overrides, plus every record it copies values from or points at.
TARGETS = {
    '013018:Skyrim.esm': 'SPEL NPCWard1 (EGO)',
    '072319:Skyrim.esm': 'SPEL NPCWard2 (EGO)',
    '0211F0:Skyrim.esm': 'SPEL NPCWard3 (EGO)',
    '07231B:Skyrim.esm': 'SPEL NPCWard4 (EGO)',
    '048013:Skyrim.esm': 'SPEL _01E_SpellSpellWard_NPC',
    '047FF5:Skyrim.esm': 'SPEL _10E_SpellSpellWard_NPC',
    '00F4F9:Enderal - Forgotten Stories.esm': 'SPEL _30E_SpellSpellWard_NPC',
    '00F4FA:Enderal - Forgotten Stories.esm': 'SPEL _40E_SpellSpellWard_NPC',
    '00F4FD:Enderal - Forgotten Stories.esm': 'SPEL _50E_SpellSpellWard_NPC',
    # the player's six ranks: the shell mod's version is the model (duration, cost multiplier, charge time)
    '085607:Skyrim.esm': 'SPEL _01E_SpellSpellWard (player, Rank I)',
    '085654:Skyrim.esm': 'SPEL _10E_SpellSpellWard (player, Rank II)',
    '085655:Skyrim.esm': 'SPEL _20E_SpellSpellWard (player, Rank III)',
    '0F858C:Skyrim.esm': 'SPEL _30E_SpellSpellWard (player, Rank IV)',
    '0F858E:Skyrim.esm': 'SPEL _40E_SpellSpellWard (player, Rank V)',
    '0F858D:Skyrim.esm': 'SPEL _50E_SpellSpellWard (player, Rank VI)',
    # effects swapped (vanilla concentration -> shell fire-and-forget)
    '00014C:Skyrim.esm': 'MGEF WardConcSelf0',
    '05AD61:Skyrim.esm': 'MGEF WardConcSelf50',
    '0FCC62:Skyrim.esm': 'MGEF ShieldConcSelf',
    '000800:' + SHELL: 'MGEF ShellWardSelf0',
    '000805:' + SHELL: 'MGEF ShellWardSelf50',
    '000803:' + SHELL: 'MGEF ShieldWardSelf0',
}
CAST = {0: 'ConstantEffect', 1: 'FireAndForget', 2: 'Concentration', 3: 'Scroll'}
WARD_POWER = 63          # ActorValue WardPower


def plugin_paths():
    mods = [l[1:].strip() for l in open(os.path.join(PROFILE, 'modlist.txt'), encoding='utf-8') if l.startswith('+')]
    loc = {}
    for f in os.listdir(GAME_DATA):
        if f.lower().endswith(('.esm', '.esp', '.esl')):
            loc[f.lower()] = os.path.join(GAME_DATA, f)
    for m in reversed(mods):           # modlist.txt is highest priority first; later assignment wins
        d = os.path.join(MODS, m)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith(('.esm', '.esp', '.esl')):
                    loc[f.lower()] = os.path.join(d, f)
    order = ['Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm']
    for l in open(os.path.join(PROFILE, 'plugins.txt'), encoding='utf-8'):
        l = l.strip()
        if l.startswith('*') and l[1:] not in order:
            order.append(l[1:])
    return [(p, loc[p.lower()]) for p in order if p.lower() in loc]


def subrecords(body):
    p, big = 0, None
    while p + 6 <= len(body):
        t = body[p:p + 4]
        s = struct.unpack_from('<H', body, p + 4)[0]
        if t == b'XXXX':
            big = struct.unpack_from('<I', body, p + 6)[0]
            p += 6 + s
            continue
        if big is not None:
            s, big = big, None
        yield t, body[p + 6:p + 6 + s]
        p += 6 + s


def scan(path):
    """Yield (formkey, type, body, resolver) for every SPEL/MGEF record of one plugin."""
    data = open(path, 'rb').read()
    hdr_size = struct.unpack_from('<I', data, 4)[0]
    flags = struct.unpack_from('<I', data, 8)[0]
    masters = [m.decode('utf-8', 'replace') for m in re.findall(rb'MAST..([^\x00]*)\x00', data[24:24 + hdr_size])]
    self_name = os.path.basename(path)

    def fk(fid):
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else self_name
        local = fid & 0xFFFFFF
        if idx >= len(masters) and flags & 0x200:
            local = fid & 0xFFF
        return '%06X:%s' % (local, owner)

    pos = 24 + hdr_size
    while pos < len(data):
        typ = data[pos:pos + 4]
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if typ == b'GRUP':
            pos += 24
            continue
        if typ in (b'SPEL', b'MGEF'):
            rflags = struct.unpack_from('<I', data, pos + 8)[0]
            body = data[pos + 24:pos + 24 + size]
            if rflags & 0x40000:
                body = zlib.decompress(body[4:])
            yield fk(struct.unpack_from('<I', data, pos + 12)[0]), typ.decode(), body, fk
        pos += 24 + size


def spell_values(body, fk):
    out = {'effects': []}
    for t, d in subrecords(body):
        if t == b'EDID':
            out['editorId'] = d.rstrip(b'\0').decode('cp1252')
        elif t == b'SPIT':
            cost, fl, styp, charge, cast, tgt = struct.unpack_from('<IIIfII', d)
            out.update(baseCost=cost, castType=CAST.get(cast, cast), chargeTime=round(charge, 4))
        elif t == b'EFID':
            out['effects'].append({'baseEffect': fk(struct.unpack('<I', d)[0])})
        elif t == b'EFIT':
            mag, area, dur = struct.unpack('<fII', d)
            out['effects'][-1].update(magnitude=round(mag, 4), duration=dur)
    return out


def mgef_ward(body):
    for t, d in subrecords(body):
        if t == b'DATA':
            archetype, av = struct.unpack_from('<Ii', d, 0x40)
            return av == WARD_POWER and archetype in (0, 32)      # ValueModifier / AccumulateMagnitude
    return False


def main():
    chains = {fk: [] for fk in TARGETS}
    winners = {}
    spells, ward_mgefs = {}, {}
    for name, path in plugin_paths():
        for fk, typ, body, resolve in scan(path):
            if fk in chains:
                chains[fk].append(name)
                if typ == 'SPEL':
                    winners[fk] = spell_values(body, resolve)
            if typ == 'SPEL':
                spells[fk] = (name, spell_values(body, resolve))
            else:
                ward_mgefs[fk] = mgef_ward(body)
    all_wards = {}
    for fk, (name, vals) in sorted(spells.items()):
        if any(ward_mgefs.get(e['baseEffect']) for e in vals['effects']):
            all_wards[fk] = {'winner': name, 'editorId': vals.get('editorId'), 'castType': vals.get('castType')}
    result = {'chains': chains, 'spells': winners, 'allWardSpells': all_wards}
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=1, sort_keys=True)
    for fk, chain in sorted(chains.items()):
        print('%s  %s\n    %s' % (fk, TARGETS[fk], ' -> '.join(chain) or '(not found)'))
    print('\nEvery winning SPEL with a WardPower ward effect:')
    for fk, w in all_wards.items():
        print('  %-48s %-45s %-14s %s' % (fk, w['editorId'], w['castType'], w['winner']))
    missing = [fk for fk, c in chains.items() if not c]
    if missing:
        raise SystemExit('not found in the load order: %s' % missing)


if __name__ == '__main__':
    sys.exit(main())
