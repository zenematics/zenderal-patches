"""Build the records of `Zenderal - Necromancers.esp` (curator 2026-11-29): the Unsent (named
2026-12-03), renegade Phasmalists in robes and wardens in plate, allied with the undead, hostile like bandits.

  * gear (build_gear.py, stats in gear.py): Ebonwraith's armor and weapons under our own records;
  * faction, weapon lists, outfits, NPCs (build_npcs.py, roster in roster.py).

Donor NPCs are read as they WIN in the Ultra load order: Enderal 2.1's masters (reference/base-2.1.4.4), then every
enabled plugin's serialization in <all dir> (src/UnresolvedRefsCleanup/tools/00a-serialize-all.py output), in
plugins.txt order. The camps that place the NPCs are 02-plan-camps.py -> 03-build-camps.py.
Never hand-edit NecromancersESP: regenerate.

Usage:  python -I 01-build-records.py <all dir>
"""
import collections
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BASE21, EGO, NAME, PLUGIN, REF, ROOT, index_defined, read, write_seq)   # noqa: E402
import build_gear                         # noqa: E402
import build_npcs                         # noqa: E402
import build_ritual                       # noqa: E402
import roster                             # noqa: E402
import zen                                # noqa: E402
import build_lore                         # noqa: E402
import undead_copies                      # noqa: E402

ALL = sys.argv[1]
PLUGINS_TXT = 'E:/Zenderal/profiles/Ultra/plugins.txt'
KATA = os.path.join(REF, 'mods', 'KataPUMBSpellPackage')
GENERATED = ['ArmorAddons', 'Armors', 'Weapons', 'Statics', 'Factions', 'LeveledItems', 'Outfits', 'Npcs',
             'TextureSets', 'Activators', 'Keywords', 'FormLists', 'CombatStyles', 'Perks', 'Spells', 'MagicEffects',
             'EffectShaders', 'Globals', 'Quests', 'DialogTopics', 'VoiceTypes', 'MusicTypes', 'MusicTracks',
             'ObjectEffects', 'Books', 'Containers']
TRUEHUD_INI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'SKSE', 'Plugins', 'TrueHUD',
                           'TrueHUD_ZenderalNecromancers.ini')


def chain():
    """Serialized roots in load order: 2.1 masters, then every enabled plugin dumped in <all dir>."""
    out = list(BASE21)
    for ln in open(PLUGINS_TXT, encoding='utf-8'):
        if not ln.startswith('*'):
            continue
        p = ln[1:].strip()
        if p == PLUGIN:
            break
        d = os.path.join(ALL, re.sub(r'[^A-Za-z0-9]', '', p))
        if os.path.isdir(d):
            out.append(d)
    return out


def index_root(root, defined):
    for d in os.listdir(root):
        if not os.path.isdir(os.path.join(root, d)) or d in ('Worldspaces', 'Cells', 'DialogTopics', 'Quests'):
            continue
        for f in os.listdir(os.path.join(root, d)):
            m = NAME.match(f)
            if m:
                defined.setdefault(f'{m.group(2)}:{m.group(3)}', (d, m.group(1), os.path.join(root, d, f)))


def main():
    for d in GENERATED:
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    defined = index_defined()
    for root in (EGO, KATA):                           # our only masters beyond Enderal's own
        index_root(root, defined)
    roots = chain()
    print(f'{len(roots)} serialized sources (2.1 masters + {len(roots) - 3} plugins)')
    by_edid = {}                                       # EGO renames many NPCs: index every source's EditorIDs
    for root in list(BASE21) + [EGO, KATA]:
        if not os.path.isdir(os.path.join(root, 'Npcs')):
            continue
        for f in os.listdir(os.path.join(root, 'Npcs')):
            m = NAME.match(f)
            if m:
                by_edid.setdefault(m.group(1), f'{m.group(2)}:{m.group(3)}')

    def kind_of(fk):
        v = defined.get(fk)
        return (v[0], v[1]) if v else ('?', '')

    def edid_fk(edid):
        assert edid in by_edid, ('unknown NPC EditorID', edid)
        return by_edid[edid]

    def winner_text(edid, fk=None):
        fk = fk or edid_fk(edid)
        fid, plugin = fk.split(':', 1)
        tail = f' - {fid}_{plugin}.yaml'
        hit = None
        for root in roots:
            d = os.path.join(root, 'Npcs')
            if os.path.isdir(d):
                for f in os.listdir(d):
                    if f.endswith(tail):
                        hit = os.path.join(d, f)
        assert hit, edid
        t = read(hit)
        flags = re.search(r'^Configuration:\n  Flags:\n((?:  - .+\n)+)', t, re.M)
        bad = [f for f in re.findall(r'- (\S+)', flags.group(1)) if f in ('Unique', 'Essential', 'Protected')] if flags else []
        assert not bad, (edid, bad)
        return os.path.basename(os.path.dirname(os.path.dirname(hit))), t

    counts = collections.Counter()
    gear_fk = build_gear.build(defined, counts)
    fac_fk, relations = build_npcs.build_faction(REF)
    counts['FACT'] += 1
    print('faction ' + fac_fk + ': ' + ', '.join(f'{r} {fk}' for fk, r in relations))
    ids = build_npcs.Ids()
    outfits = build_npcs.build_outfits(ids, gear_fk, counts)
    own = {}
    index_root(ROOT, own)                             # what we just wrote is "defined" for the NPCs too
    defined.update(own)
    build_npcs.CAMP_PACKAGE = roster.CAMP_PACKAGE
    npcs = build_npcs.build_all(ids, gear_fk, outfits, defined, kind_of, winner_text, edid_fk, counts)
    print(', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    # the undead each tier places beside the Covenant: resolved and checked here (03-build-camps.py places them)
    undead = {}
    for tier, edids in list(roster.UNDEAD.items()) + [('Zen', roster.ZEN_UNDEAD)]:
        for e in edids:
            if e in undead:
                continue
            src, t = winner_text(e)
            race = re.search(r'^Race: (\S+)', t, re.M)
            assert not (race and race.group(1).endswith(':mihailancientskeletons.esp')), (e, 'Mihail skeleton')
            assert src != 'mihailancientskeletonsesp', (e, 'won by Mihail')
            undead[e] = edid_fk(e)
            if e in roster.UNDEAD_COPIES:                  # a unique in its loot (Selna's Vizor): our own copy
                local, copy_edid, strip = roster.UNDEAD_COPIES[e]
                tpl = re.search(r'^Template: (\S+)', t, re.M).group(1)
                undead[e] = undead_copies.write_copy(t, winner_text(e, tpl)[1], local, copy_edid, strip)
            print(f'  undead T{tier} {e:36} {undead[e]:28} wins: {src}')
    # the ritual circles (build_ritual.py) and Zen, First of the Unsent (zen.py)
    by_tier = {t: [undead[e] for e in roster.UNDEAD[t]] for t in roster.UNDEAD}
    build_ritual.build(by_tier, counts)
    _, donor = winner_text(zen.FACE_DONOR)
    own = {}
    index_root(ROOT, own)
    defined.update(own)
    zen_fk = zen.build(gear_fk, fac_fk, [undead[e] for e in roster.ZEN_UNDEAD], donor, defined, counts)
    zen.truehud_ini(TRUEHUD_INI)
    build_lore.build()                                 # the Unsent's lines, documents and chests
    print(f'ritual circles + Zen {zen_fk}: ' + ', '.join(f'{k} {v}' for k, v in sorted(counts.items()) if 'ritual' in k or 'ZEN' in k))
    # what 03-build-camps.py places: every (role, tier)'s records and the undead bases
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'records.json'), 'w', encoding='utf-8',
              newline='\n') as fh:
        json.dump({'npcs': {f'{r}:{t}': v for (r, t), v in npcs.items()}, 'undead': undead, 'gear': gear_fk,
                   'zen': zen_fk}, fh, indent=1)
        fh.write('\n')
    write_seq()                                        # start-game quests' dialogue on existing saves


if __name__ == '__main__':
    main()
