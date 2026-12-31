"""Turn camps.json (02-plan-camps.py) into the placed refs of `Zenderal - Necromancers.esp`, and write the plugin
header. Run 01-build-records.py first (records.json). Never hand-edit NecromancersESP/Worldspaces or RecordData.yaml.

Every member, raised undead and prop is a NEW placed ref (FormIDs from FIRST_REF); no existing ref is touched. A ref
goes into the cell its position is in (a camp spans up to ~800 units, so it can cross a cell border). Spriggit needs
the worldspace and every touched cell as overrides around the refs (arch-docs/workspace/spriggit.md), so this
forwards, per guardrail 5, exactly as Zenderal - Goblins / Enemy Density do (their helpers, imported):
  * the Vyn WRLD header from its LAST overrider in the Ultra load order;
  * each touched cell's header (and its trailing MajorFlags) from that cell's LAST overrider, and its block and
    sub-block group files;
Sources: Enderal 2.1's masters (reference/base-2.1.4.4), then every enabled plugin in <all dir> in plugins.txt order
up to where this plugin loads (right before PG_1.esp / DynDOLOD.esp). Re-run 02 and 03 whenever a plugin that edits
a Vyn cell changes. Masters are computed from every FormKey the plugin writes.

Usage:  python -I 03-build-camps.py <all dir>
"""
import collections
import importlib.util
import json
import os
import random
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
_spec = importlib.util.spec_from_file_location('goblins_build', os.path.join(REPO, 'src', 'Goblins', 'tools', '03-build-packs.py'))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)                      # reads sys.argv[1] (<all dir>) like this script
import build_ritual                              # noqa: E402
import roster                                    # noqa: E402
import zen                                       # noqa: E402
from common import PLUGIN, ROOT                  # noqa: E402

ALL = sys.argv[1]
PLAN = os.path.join(HERE, 'camps.json')
ZEN_PLAN = os.path.join(HERE, 'zen.json')
ZEN_FIRST_REF = 0xF00                            # Zen's arena: 0xF00-0xF7F
# Zen's outdoor arena (zen.json) is no longer placed: curator 2026-12-04 ("a tiny little metal circle", "he needs an
# entire Boss arena"): he lives in his hall, Zenderal - Necromancers Hall.esp (08-build-hall.py). 02 still plans it.
ZEN_OUTDOORS = False
# new camp refs: the free IDs of 0xA00-0xDFF, then 0xF80-0xFFF (2026-12-04: the ritual circles' ten candles and the
# decal outgrew the first block)
REF_BLOCKS = (range(0xA00, 0xE00), range(0xF80, 0x1000), range(0xF1F, 0xF80), range(0x8B0, 0x8F0),
              range(0x878, 0x8B0), range(0x980, 0x9C0))
#   then 0xF1F-0xF7F and 0x8B0-0x8EF (2026-12-08: the five camps re-sited onto even ground, 189 refs; Zen's retired
#   outdoor arena was 0xF00-0xF1E; 0x8B0-0x8EF is the top of the gap between the gear records (to 0x870) and the belt
#   texture sets / NPCs (from 0x8F0): never give a record an ID there)
#   then 0x878-0x8AF and 0x980-0x9BF (2026-12-09: three camps re-sited off cliff edges, 108 refs; taken from the
#   tops of build_npcs' MISC and NPC blocks, which now end at 0x878 / 0x980)
RECORDS = os.path.join(HERE, 'records.json')
LOAD_BEFORE = 'PG_1.esp'
FIRST_REF = 0xA00
BASE21 = [('Skyrim.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'Skyrim')),
          ('Update.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'Update')),
          ('Enderal - Forgotten Stories.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'EnderalFS'))]
SEED = 20261129


def sources():
    out = list(BASE21)
    for ln in open(B.PLUGINS, encoding='utf-8'):
        if not ln.startswith('*'):
            continue
        p = ln[1:].strip()
        if p == LOAD_BEFORE:
            break
        if p == PLUGIN:
            continue
        d = os.path.join(ALL, re.sub(r'[^A-Za-z0-9]', '', p))
        if os.path.isdir(os.path.join(d, 'Worldspaces', B.WS)):
            out.append((p, d))
    return out


def cell_fk_of(src, gx, gy):
    """The FormKey of the Vyn cell at grid (gx, gy): the first source that defines it."""
    blk, sub = B.block_dirs(gx, gy)
    for _, root in src:
        d = os.path.join(root, 'Worldspaces', B.WS, blk, sub)
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            path = os.path.join(d, f, 'RecordData.yaml')
            if os.path.isfile(path):
                with open(path, encoding='utf-8') as fh:
                    head = fh.read(4000)
                m = re.search(r'^  Point: (-?\d+), (-?\d+)', head, re.M)
                if m and (int(m.group(1)), int(m.group(2))) == (gx, gy):
                    return head.split('\n', 1)[0].split('FormKey: ', 1)[1].strip()
    raise AssertionError(('no cell at', gx, gy))


def main():
    plan = json.load(open(PLAN, encoding='utf-8'))
    recs = json.load(open(RECORDS, encoding='utf-8'))
    src = sources()
    shutil.rmtree(os.path.join(ROOT, 'Worldspaces'), ignore_errors=True)
    outws = os.path.join(ROOT, 'Worldspaces', B.WS)

    wrld = [(p, os.path.join(r, 'Worldspaces', B.WS, 'RecordData.yaml')) for p, r in src
            if os.path.isfile(os.path.join(r, 'Worldspaces', B.WS, 'RecordData.yaml'))]
    wplugin, wpath = wrld[-1]
    B.write(os.path.join(outws, 'RecordData.yaml'), B.header(B.read(wpath)))
    print(f'WRLD Vyn header <- {wplugin}')

    # bases: each (role, tier)'s records in turn; undead drawn from the tier's list
    rng = random.Random(SEED)
    turn = collections.Counter()
    for s in plan:                               # a plan whose counts changed keeps none of its refs
        if len(s.get('refs', [])) != len(s['members']):
            s['refs'] = [''] * len(s['members'])
        if len(s.get('prop_refs', [])) != len(s['props']):
            s['prop_refs'] = [''] * len(s['props'])
    kept = [r for s in plan for r in s['refs'] + s['prop_refs'] + [s.get('ritual_ref', '')] if r]
    assert len(kept) == len(set(kept)), 'duplicate ref FormIDs in plan'
    used = {int(r, 16) for r in kept}
    retired = {int(r, 16) for s in plan for r in s.get('retired_refs', [])}   # a re-sited / re-laid camp's old refs:
    used |= retired                                                          # never reused (saves keep them where they were)
    free = (i for blk in REF_BLOCKS for i in blk if i not in used)

    def new_ref():
        i = next(free)
        assert i < build_ritual.ID_LINK or i >= 0xF1F or 0x8B0 <= i < 0x8F0, f'camp refs ran into the records: {i:X}'
        return f'{i:06X}'
    items = collections.defaultdict(list)        # (gx, gy) -> ref blocks
    for s in sorted(plan, key=lambda s: (s['cell'][0], s['cell'][1], s['center'][0], s['center'][1])):
        s['refs'] = [r or new_ref() for r in s['refs']]
        s['prop_refs'] = [r or new_ref() for r in s['prop_refs']]
        if not s.get('ritual_ref'):
            s['ritual_ref'] = new_ref()
        pent = f'{s["ritual_ref"]}:{PLUGIN}'
        assert 'ritual' in s, ('camp not relaid by 02 (rerun 02-plan-camps.py)', s['center'])
        for k, ((x, y, z, rot), role) in enumerate(zip(s['members'], s['roles'])):
            if role == 'undead':
                base = recs['undead'][rng.choice(roster.UNDEAD[s['tier']])]
            else:
                pool = recs['npcs'][f'{role}:{s["tier"]}']
                base = pool[turn[(role, s['tier'])] % len(pool)]
                turn[(role, s['tier'])] += 1
            blk = ['- MutagenObjectType: PlacedNpc', f'  FormKey: {s["refs"][k]}:{PLUGIN}', f'  Base: {base}']
            if role in build_ritual.RITUALISTS:        # the casters hold the rite: ZNC_RitualScript finds them by this
                blk += ['  LinkedReferences:', f'  - KeywordOrReference: {build_ritual.ID_LINK:06X}:{PLUGIN}',
                        f'    Reference: {pent}']
            blk += ['  Placement:', f'    Position: {x}, {y}, {z + 8}', f'    Rotation: 0, 0, {rot}']
            items[B_cell(x, y)].append(blk)
        light = sigil = glyph = None
        for k, (kind, base, x, y, z, rx, ry, rz, scale) in enumerate(s['props']):
            if kind == 'candlelight':
                light = s['prop_refs'][k]
            if kind == 'sigil':
                sigil = s['prop_refs'][k]
            if kind == 'glyph':
                glyph = s['prop_refs'][k]
            blk = ['- MutagenObjectType: PlacedObject', f'  FormKey: {s["prop_refs"][k]}:{PLUGIN}', f'  Base: {base}']
            if kind == 'corpse':                 # the crucified corpse: our activator on its model, linked to the
                assert base == build_ritual.POST_SRC and scale == 1.0, (base, scale)   # circle (examined, it breaks
                blk = blk[:2] + [f'  Base: {build_ritual.ID_POST:06X}:{PLUGIN}',       # the rite: ZNC_RitualPostScript)
                                 '  LinkedReferences:', f'  - Reference: {pent}']
            if scale != 1.0:
                blk.append(f'  Scale: {scale}')
            blk += ['  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: {rx}, {ry}, {rz}']
            items[B_cell(x, y)].append(blk)
        # the dead floating over the circle (02's relay_ritual): ZNC_RitualScript, linked to its circle's light and
        # its sigil and glyph (put out when the rite is broken)
        assert light and sigil and glyph, s['center']
        x, y, z, yaw = s['ritual']
        blk = ['- MutagenObjectType: PlacedObject', f'  FormKey: {pent}',
               f'  Base: {build_ritual.ID_PENT0 + s["tier"] - 1:06X}:{PLUGIN}'] + build_ritual.sigil_links(light, sigil, glyph) + [
               '  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: 0, 0, {yaw}']
        items[B_cell(x, y)].append(blk)
    n_zen = zen_refs(items) if ZEN_OUTDOORS else 0

    winners = collections.Counter()
    for (gx, gy), blocks in sorted(items.items()):
        cell_fk = cell_fk_of(src, gx, gy)
        found = [(p, B.cell_dir(r, gx, gy, cell_fk), r) for p, r in src]
        found = [(p, d, r) for p, d, r in found if d and os.path.isfile(os.path.join(d, 'RecordData.yaml'))]
        assert found, cell_fk                   # (a plugin that only places refs in the cell has no header to forward)
        plugin, cdir, root = found[-1]
        winners[plugin] += 1
        text = B.read(os.path.join(cdir, 'RecordData.yaml'))
        assert text.startswith(f'FormKey: {cell_fk}'), cdir
        body = ['Temporary:'] + [ln for b in blocks for ln in b]
        blkd, sub = B.block_dirs(gx, gy)
        rel = os.path.relpath(cdir, os.path.join(root, 'Worldspaces', B.WS))
        B.write(os.path.join(outws, rel, 'RecordData.yaml'), B.header(text) + B.NL.join(body) + B.NL + B.trailer(text))
        for g in ((blkd,), (blkd, sub)):
            gsrc = [os.path.join(r, 'Worldspaces', B.WS, *g, 'GroupRecordData.yaml') for _, r in src]
            gsrc = [p for p in gsrc if os.path.isfile(p)]
            shutil.copyfile(gsrc[-1], os.path.join(outws, *g, 'GroupRecordData.yaml'))
    n_m = sum(len(s['refs']) for s in plan)
    n_p = sum(len(s['prop_refs']) for s in plan)
    assert len({r for s in plan for r in s['refs'] + s['prop_refs'] + [s['ritual_ref']]}) == n_m + n_p + len(plan), \
        'duplicate ref FormIDs'
    last = max(int(r, 16) for s in plan for r in s['refs'] + s['prop_refs'] + [s['ritual_ref']] if int(r, 16) < 0xE00)
    spill = sorted(int(r, 16) for s in plan for r in s['refs'] + s['prop_refs'] + [s['ritual_ref']] if int(r, 16) >= 0xF1F)
    gap = sorted(int(r, 16) for s in plan for r in s['refs'] + s['prop_refs'] + [s['ritual_ref']] if 0x8B0 <= int(r, 16) < 0x8F0)
    print(f'{len(plan)} camps: {n_m} actors, {n_p} props + {len(plan)} floating dead in {len(items)} cells, last ref {last:X}'
          + (f' (+{len(spill)} from F1F: {spill[0]:X}-{spill[-1]:X})' if spill else '')
          + (f' (+{len(gap)} in 8B0-8EF: {gap[0]:X}-{gap[-1]:X})' if gap else '') + f'; {len(retired)} retired; '
          f'Zen arena: {n_zen} refs; '
          f'cell headers from: ' + ', '.join(f'{p} {c}' for p, c in winners.most_common()))

    # plugin header: masters from every FormKey written
    used = set()
    top = os.path.join(ROOT, 'RecordData.yaml')
    for dirpath, _, files in os.walk(ROOT):
        for f in files:
            path = os.path.join(dirpath, f)
            if f.endswith('.yaml') and path != top:
                used |= set(re.findall(r'[0-9A-F]{6}:([^\r\n:]+?\.(?:esm|esp|esl))', B.read(path)))
    used.discard(PLUGIN)
    order = [ln[1:].strip() for ln in open(B.PLUGINS, encoding='utf-8') if ln.startswith('*')]
    missing = sorted(used - set(order) - set(B.BASE_MASTERS))
    assert not missing, ('masters not enabled in Ultra', missing)
    extra = sorted(used - set(B.BASE_MASTERS), key=lambda p: order.index(p))
    masters = B.BASE_MASTERS + extra
    lines = ['SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', f'ModKey: {PLUGIN}',
             'GameRelease: EnderalSE', 'ModHeader:', '  Flags:', '  - Small', '  Stats:', '    Version: 1.7',
             '  Author: Zenderal',
             '  Description: The Unsent, Phasmalists who learned of the Cycle from its dead and mean to stop it '
             'happening again, in camps across Vyn.',
             '  MasterReferences:']
    for m in masters:
        lines += [f'  - Master: {m}', '    FileSize: 0']
    lines += ['  INTV: 1']
    B.write(top, B.NL.join(lines) + B.NL)
    B.write(os.path.join(ROOT, 'spriggit-meta.json'), json.dumps(
        {'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': PLUGIN},
        indent=2) + '\n')
    print('masters: ' + ', '.join(masters))
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as fh:    # the plan keeps each camp's ref FormIDs
        json.dump(plan, fh, indent=1)
        fh.write('\n')


def zen_refs(items):
    """Zen's arena (zen.json from 02): his hub marker, Zen (linked to the hub: ZNC_ZenScript's centre), the props.
    FormIDs from ZEN_FIRST_REF, kept in zen.json while the arena stays put."""
    site = json.load(open(ZEN_PLAN, encoding='utf-8'))
    fid = ZEN_FIRST_REF
    if not site.get('prop_refs'):
        site['prop_refs'] = [f'{fid + k:06X}' for k in range(len(site['props']))]
        site['zen_ref'] = f'{fid + len(site["props"]):06X}'
    hub = None
    for (kind, base, x, y, z, rx, ry, rz, scale), ref in zip(site['props'], site['prop_refs']):
        blk = ['- MutagenObjectType: PlacedObject', f'  FormKey: {ref}:{PLUGIN}', f'  Base: {base}']
        if scale != 1.0:
            blk.append(f'  Scale: {scale}')
        blk += ['  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: {rx}, {ry}, {rz}']
        items[B_cell(x, y)].append(blk)
        if kind == 'hub':
            hub = ref
    assert hub, 'zen.json has no hub'
    x, y, z, yaw = site['zen']
    items[B_cell(x, y)].append(['- MutagenObjectType: PlacedNpc', f'  FormKey: {site["zen_ref"]}:{PLUGIN}',
                                f'  Base: {zen.ID_ZEN:06X}:{PLUGIN}', '  LinkedReferences:',
                                f'  - KeywordOrReference: {zen.ID_HUB_LINK:06X}:{PLUGIN}', f'    Reference: {hub}:{PLUGIN}',
                                '  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: 0, 0, {yaw}'])
    last = max(int(r, 16) for r in site['prop_refs'] + [site['zen_ref']])
    assert last < 0xF80, f'Zen arena refs ran into the camps\' spill block at {last:X}'
    with open(ZEN_PLAN, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(site, fh, indent=1)
        fh.write('\n')
    print(f'Zen at {x}, {y}, {z} (ref {site["zen_ref"]}), cell {B_cell(x, y)}, near {site["near"]}')
    return len(site['prop_refs']) + 1


def B_cell(x, y):
    return int(x // 4096), int(y // 4096)


if __name__ == '__main__':
    main()
