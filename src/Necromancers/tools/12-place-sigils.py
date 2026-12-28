"""Bring every camp's ritual circle in the plugin as it is built up to build_ritual's current look, without rerunning
03 (03 reads the whole load order's serialization, which may not be on this machine). Writes what 02 + 03 would:

  * the sigil (the violet flames, build_ritual.ID_SIGIL, 11-build-ritual-sigil.py): added if missing, else its
    placement refreshed from build_ritual.sigil_prop (since the second round, 2026-12-05: on the ground's fitted
    plane, no lift);
  * the glyph (the glowing pentagram decal, build_ritual.ID_GLYPH0..): added if missing, on the scorch decal's own
    placement (build_ritual.glyph_prop);
  * the skeleton's linked refs: light, sigil, glyph (build_ritual.sigil_links).

A new prop and its ref go into camps.json right after the decal (a new glyph at index 1, a new sigil after it), with
03's next free ref FormIDs in 03's camp order, so a later 03 run keeps every ref; its PlacedObject goes after the
decal's in the cell file. Idempotent: a second run changes nothing. Prints each circle's worst gap between the
sigil's plane and the ground.

Usage:  python -I 12-place-sigils.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_ritual  # noqa: E402
from common import PLUGIN, ROOT  # noqa: E402

PLAN = os.path.join(HERE, 'camps.json')
WS = os.path.join(ROOT, 'Worldspaces', 'Vyn - 001D3C_Skyrim.esm')
REF_BLOCKS = (range(0xA00, 0xE00), range(0xF80, 0x1000))     # = 03-build-camps.py's (03 reads argv at import)


def b_cell(x, y):
    return int(x // 4096), int(y // 4096)                   # = 03's B_cell


def used_ids():
    out = set()
    for dp, _, fn in os.walk(ROOT):
        for f in fn:
            if f.endswith('.yaml'):
                with open(os.path.join(dp, f), encoding='utf-8') as fh:
                    out |= {int(h, 16) for h in re.findall(r'([0-9A-F]{6}):' + re.escape(PLUGIN), fh.read())}
    return out


def cell_files():
    out = []
    for dp, _, fn in os.walk(WS):
        if 'RecordData.yaml' in fn and dp != WS:
            out.append(os.path.join(dp, 'RecordData.yaml'))
    return out


def block_span(lines, fk):
    """(start, end) of the list item whose FormKey line is `  FormKey: fk`."""
    hit = [i for i, ln in enumerate(lines) if ln == f'  FormKey: {fk}']
    assert len(hit) == 1, (fk, len(hit))
    start = hit[0] - 1
    assert lines[start].startswith('- MutagenObjectType: '), lines[start]
    end = hit[0] + 1
    while end < len(lines) and lines[end].startswith('  '):
        end += 1
    return start, end


def placed(ref, prop):
    _, base, x, y, z, rx, ry, rz, scale = prop
    blk = ['- MutagenObjectType: PlacedObject', f'  FormKey: {ref}:{PLUGIN}', f'  Base: {base}']
    if scale != 1.0:
        blk.append(f'  Scale: {scale}')
    return blk + ['  Placement:', f'    Position: {x}, {y}, {z}', f'    Rotation: {rx}, {ry}, {rz}']


def main():
    plan = json.load(open(PLAN, encoding='utf-8'))
    taken = used_ids() | {int(r, 16) for s in plan for r in s['refs'] + s['prop_refs'] + [s['ritual_ref']] if r}
    free = (i for blk in REF_BLOCKS for i in blk if i not in taken)
    files = cell_files()
    texts = {}

    def file_of(fk):
        hits = []
        for f in files:
            if f not in texts:
                with open(f, encoding='utf-8', newline='') as fh:
                    texts[f] = fh.read()
            if f'  FormKey: {fk}' in texts[f]:
                hits.append(f)
        assert len(hits) == 1, (fk, hits)
        return hits[0]

    added, moved, relinked, gaps = [], 0, 0, []
    for s in sorted(plan, key=lambda s: (s['cell'][0], s['cell'][1], s['center'][0], s['center'][1])):
        assert s['props'][0][0] == 'decal' and len(s['prop_refs']) == len(s['props']), s['center']
        decal_fk = f'{s["prop_refs"][0]}:{PLUGIN}'
        f = file_of(decal_fk)
        assert file_of(f'{s["ritual_ref"]}:{PLUGIN}') == f, 'the skeleton and its decal in different cells'
        nl = '\r\n' if '\r\n' in texts[f] else '\n'
        lines = texts[f].split(nl)
        sig, gap, n = build_ritual.sigil_prop(s)
        gaps.append((gap, s['near'], s['tier'], n))
        for kind, prop in (('sigil', sig), ('glyph', build_ritual.glyph_prop(s))):
            kinds = [p[0] for p in s['props']]
            assert b_cell(prop[2], prop[3]) == b_cell(s['props'][0][2], s['props'][0][3])
            if kind in kinds:
                k = kinds.index(kind)
                if s['props'][k] != prop:
                    a, b = block_span(lines, f'{s["prop_refs"][k]}:{PLUGIN}')
                    lines[a:b] = placed(s['prop_refs'][k], prop)
                    s['props'][k] = prop
                    moved += 1
                continue
            i = next(free)
            assert i >= 0xF80, f'ref {i:X}: outside the spill block'
            ref = f'{i:06X}'
            s['props'].insert(1, prop)
            s['prop_refs'].insert(1, ref)
            _, end = block_span(lines, decal_fk)
            lines[end:end] = placed(ref, prop)
            added.append(f'{kind} {ref}')
        refs = dict(zip([p[0] for p in s['props']], s['prop_refs']))
        new = build_ritual.sigil_links(refs['candlelight'], refs['sigil'], refs['glyph'])
        a, b = block_span(lines, f'{s["ritual_ref"]}:{PLUGIN}')
        at = lines.index('  LinkedReferences:', a, b)
        end = at + 1
        while end < b and lines[end].startswith(('  - ', '    ')):
            end += 1
        if lines[at:end] != new:
            lines[at:end] = new
            relinked += 1
        texts[f] = nl.join(lines)
    for f, t in texts.items():
        with open(f, 'w', encoding='utf-8', newline='') as fh:
            fh.write(t)
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(plan, fh, indent=1)
        fh.write('\n')
    for gap, near, tier, n in sorted(gaps, reverse=True)[:8]:
        print(f'  tier {tier} {near}: the sigil plane within {gap:.1f} of the ground over {n} samples')
    print(f'{len(added)} props added ({", ".join(added[:2])}{" .." if len(added) > 2 else ""}), {moved} moved, '
          f'{relinked} skeletons relinked')


if __name__ == '__main__':
    main()
