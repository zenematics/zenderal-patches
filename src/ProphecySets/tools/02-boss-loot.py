"""Each Prophecy armor set drops from a unique endgame boss (curator 2026-12-07: "put all the armors on unique endgame
bosses instead of just laying around"; the bosses and why: tools/bosses.py).

For each boss:
  * a leveled item ZPS_<set>_BossLoot (Use All): the boss's own death item first (EGO's, if it has one), then every
    piece of its set, one each: counted pieces, alternative heads, extras, and for the Faith set the Knight of the
    Path's shield (its only source since its forge recipe went, 2026-12-06),
  * an override of the boss's NPC record: its winning record (EGO's, checked against tools/bosses.json, which
    00-scan-bosses.py writes from the live load order) copied verbatim with only DeathItem pointing at that list.
    The death item is handed out at death, so the boss never wears the set.
A set with a '<set>.light' boss is split: its LightArmor pieces, and the extras whose model lies in their folder,
drop from that boss; the rest from the set's own.

The sets lay on dungeon floors until 2026-12-07 (02-place-sets.py, retired): their placed refs 0xA80-0xACF and
0xB40-0xB5F are retired, and the plugin no longer touches a cell. Never reuse those IDs (a save may hold the refs);
this script fails if a record of the plugin has one.

Run 01-build-sets.py and 00-scan-bosses.py first. Usage:  python src/ProphecySets/tools/02-boss-loot.py
"""
import glob
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP = os.path.join(HERE, '..', 'ProphecySetsESP')
REF = os.path.join(REPO, 'reference')
PLUGIN = 'Zenderal - Prophecy Armor Sets.esp'
EGO_ESP = 'Enderal SE - Gameplay Overhaul.esp'
# the serializations a boss's winning record may be copied from, by plugin
READ = {EGO_ESP: os.path.join(REF, 'mods', 'EGO')}
sys.path.insert(0, HERE)
from bosses import BOSSES  # noqa: E402

LIGHT = '.light'           # a bosses.py key '<set>.light': the set's light variant, on a boss of its own
LOOT_FIRST = 0xBC0         # the bosses' leveled items, one each in bosses.py order: 0xBC0-0xBCD
# items from another of our plugins dropped with a set (a master of this plugin)
FOREIGN = {'LightbornPenitent': [os.path.join(REPO, 'src', 'KnightOfThePath', 'KnightOfThePathESP', 'Armors',
                                              'ZEN_KnightOfThePathShield - 000811_Zenderal - Knight of the Path.esp.yaml')]}
RETIRED = set(range(0xA80, 0xAD0)) | set(range(0xB40, 0xB60))     # the placed refs until 2026-12-07
OUT_DIRS = ('LeveledItems', 'Npcs')
GONE_DIRS = ('Cells',)      # written by the retired placement


def read(p):
    return open(p, encoding='utf-8-sig').read().replace('\r\n', '\n')


def write(sub, name, text):
    d = os.path.join(ESP, sub)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text)


def pieces(key):
    """[(EditorID, FormKey)] of the pieces this boss drops."""
    light_boss = key.endswith(LIGHT)
    base = key[:-len(LIGHT)] if light_boss else key
    out = []
    for p in sorted(glob.glob(os.path.join(ESP, 'Armors', f'ZPS_{base}_* - *.yaml'))) + FOREIGN.get(base, []):
        assert os.path.isfile(p), p
        t = read(p)
        edid = re.search(r'^EditorID: (.+?)\s*$', t, re.M).group(1)
        fk = re.search(r'^FormKey: (.+?)\s*$', t, re.M).group(1)
        model = re.search(r'^WorldModel:\n  Male:\n    Model:\n      File: (.+?)\s*$', t, re.M)
        assert model, (edid, 'no male world model')
        typ = re.search(r'^\s+ArmorType: (\w+)\s*$', t, re.M)
        out.append((edid, fk, model.group(1), typ.group(1) if typ else None))
    assert out, key
    if base + LIGHT not in BOSSES:
        return [(e, f) for e, f, _, _ in out]
    dirs = {os.path.dirname(m.lower()) for _, _, m, t in out if t == 'LightArmor'}
    light = {e for e, _, m, t in out if t == 'LightArmor' or (t == 'Clothing' and os.path.dirname(m.lower()) in dirs)}
    assert light and len(light) < len(out), (key, 'no light/heavy split', sorted(light))
    return [(e, f) for e, f, _, _ in out if (e in light) == light_boss]


def edid_of(key):
    return 'ZPS_%s_BossLoot' % (key[:-len(LIGHT)] + 'Light' if key.endswith(LIGHT) else key)


def boss_record(key, boss, chains):
    """(file name, text) of the boss's winning NPC record, read from its serialization."""
    chain = chains.get(boss['npc'])
    assert chain, (key, boss['npc'], 'not in bosses.json: run 00-scan-bosses.py')
    winner = chain[-1]
    assert winner in READ, (key, boss['name'], 'its winning record is', winner, '- serialize it and add it to READ')
    local, plugin = boss['npc'].split(':', 1)
    hits = glob.glob(os.path.join(READ[winner], 'Npcs', '* - %s_%s.yaml' % (local, plugin)))
    assert len(hits) == 1, (key, boss['npc'], hits)
    t = read(hits[0])
    assert re.search(r'^FormKey: %s\s*$' % re.escape(boss['npc']), t, re.M), hits[0]
    assert not re.search(r'^Template: ', t, re.M), (key, boss['name'], 'is templated: its death item may not be its own')
    return os.path.basename(hits[0]), t


def with_death_item(t, loot_fk):
    """(record with DeathItem = loot_fk, the death item it had or None)."""
    m = re.search(r'^DeathItem: (.+?)\s*$', t, re.M)
    if m:
        t2 = t[:m.start()] + 'DeathItem: ' + loot_fk + t[m.end():]
        return t2, m.group(1)
    # Spriggit's NPC layout: DeathItem sits between Factions and Voice (or Race when there is no Voice)
    m = re.search(r'^(?:Voice|Race): ', t, re.M)
    assert m, 'no Voice/Race to put DeathItem before'
    return t[:m.start()] + 'DeathItem: ' + loot_fk + '\n' + t[m.start():], None


def masters():
    t = read(os.path.join(ESP, 'RecordData.yaml'))
    return re.findall(r'^  - Master: (.+?)\s*$', t, re.M) + [PLUGIN]


def main():
    chains = json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf-8'))
    for d in OUT_DIRS + GONE_DIRS:
        shutil.rmtree(os.path.join(ESP, d), ignore_errors=True)
    known = masters()
    dropped = {}
    for i, (key, boss) in enumerate(BOSSES.items()):
        loot_fk = '%06X:%s' % (LOOT_FIRST + i, PLUGIN)
        name, npc = boss_record(key, boss, chains)
        npc2, own = with_death_item(npc, loot_fk)
        assert npc2.count('DeathItem: ') == 1
        items = pieces(key)
        for e, f in items:
            assert f not in dropped, (e, 'drops from two bosses', dropped[f], key)
            dropped[f] = key
        entries = ([own] if own else []) + [f for _, f in items]
        lvli = ('FormKey: %s\nEditorID: %s\nFlags:\n- UseAll\nEntries:\n' % (loot_fk, edid_of(key)) +
                ''.join('- Data:\n    Level: 1\n    Reference: %s\n    Count: 1\n' % f for f in entries))
        write('LeveledItems', '%s - %s.yaml' % (edid_of(key), loot_fk.replace(':', '_', 1)), lvli)
        write('Npcs', name, npc2)
        print('  %-24s %-26s L%-3d %-38s %d pieces%s' % (key, boss['name'], boss['level'], boss['where'], len(items),
                                                          ' + its own loot ' + own if own else ''))
    # every armor of the plugin drops from exactly one boss
    armors = {re.search(r'^FormKey: (.+?)\s*$', read(p), re.M).group(1)
              for p in glob.glob(os.path.join(ESP, 'Armors', '*.yaml'))}
    assert armors <= set(dropped), ('armor that no boss drops', sorted(armors - set(dropped)))
    # every form the new records name is one of the plugin's masters' (or its own)
    for sub in OUT_DIRS:
        for p in glob.glob(os.path.join(ESP, sub, '*.yaml')):
            for plugin in set(re.findall(r'\b[0-9A-F]{6}:(.+?\.es[mpl])\b', read(p))):
                assert plugin in known, (os.path.basename(p), 'names a form of', plugin, '- not a master')
    # the retired refs' IDs stay unused
    for p in glob.glob(os.path.join(ESP, '**', '*.yaml'), recursive=True):
        for local in re.findall(r'^FormKey: ([0-9A-F]{6}):' + re.escape(PLUGIN), read(p), re.M):
            assert int(local, 16) not in RETIRED, (p, local, 'is a retired ref ID')
    print('%d bosses drop %d pieces' % (len(BOSSES), len(dropped)))


if __name__ == '__main__':
    sys.exit(main())
