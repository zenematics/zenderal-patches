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
import roster                                    # noqa: E402
from common import PLUGIN, ROOT                  # noqa: E402

ALL = sys.argv[1]
PLAN = os.path.join(HERE, 'camps.json')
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
    kept = [r for s in plan for r in s.get('refs', []) + s.get('prop_refs', [])]
    assert len(kept) == len(set(kept)), 'duplicate ref FormIDs in plan'
    fid = max([int(r, 16) + 1 for r in kept] + [FIRST_REF])
    items = collections.defaultdict(list)        # (gx, gy) -> ref blocks
    for s in sorted(plan, key=lambda s: (s['cell'][0], s['cell'][1], s['center'][0], s['center'][1])):
        fresh_m = len(s.get('refs', [])) != len(s['members'])
        fresh_p = len(s.get('prop_refs', [])) != len(s['props'])
        if fresh_m:
            s['refs'] = []
        if fresh_p:
            s['prop_refs'] = []
        for k, ((x, y, z, rot), role) in enumerate(zip(s['members'], s['roles'])):
            if role == 'undead':
                base = recs['undead'][rng.choice(roster.UNDEAD[s['tier']])]
            else:
                pool = recs['npcs'][f'{role}:{s["tier"]}']
                base = pool[turn[(role, s['tier'])] % len(pool)]
                turn[(role, s['tier'])] += 1
            if fresh_m:
                s['refs'].append(f'{fid:06X}')
                fid += 1
            items[B_cell(x, y)].append(['- MutagenObjectType: PlacedNpc', f'  FormKey: {s["refs"][k]}:{PLUGIN}',
                                        f'  Base: {base}', '  Placement:', f'    Position: {x}, {y}, {z + 8}',
                                        f'    Rotation: 0, 0, {rot}'])
        for k, (kind, base, x, y, z, rx, ry, rz, scale) in enumerate(s['props']):
            if fresh_p:
                s['prop_refs'].append(f'{fid:06X}')
                fid += 1
            blk = ['- MutagenObjectType: PlacedObject', f'  FormKey: {s["prop_refs"][k]}:{PLUGIN}', f'  Base: {base}']
            if scale != 1.0:
                blk.append(f'  Scale: {scale}')
            blk += ['  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: {rx}, {ry}, {rz}']
            items[B_cell(x, y)].append(blk)
    assert fid <= 0x1000, f'ESL range exhausted at {fid:X}'

    winners = collections.Counter()
    for (gx, gy), blocks in sorted(items.items()):
        cell_fk = cell_fk_of(src, gx, gy)
        found = [(p, B.cell_dir(r, gx, gy, cell_fk), r) for p, r in src]
        found = [(p, d, r) for p, d, r in found if d]
        assert found, cell_fk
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
    assert len({r for s in plan for r in s['refs'] + s['prop_refs']}) == n_m + n_p, 'duplicate ref FormIDs'
    print(f'{len(plan)} camps: {n_m} actors, {n_p} props in {len(items)} cells, last ref {fid - 1:X}; '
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
             '  Description: The Ebon Covenant, renegade Phasmalist necromancers and death knights, in ritual camps '
             'across Vyn.',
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


def B_cell(x, y):
    return int(x // 4096), int(y // 4096)


if __name__ == '__main__':
    main()
