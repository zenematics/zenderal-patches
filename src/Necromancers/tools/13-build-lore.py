"""The Unsent's lore without rerunning 01-03 (build_lore.py has the what and why): writes the lore quest, its lines and
the recording sheet, the eight documents and their ten chests, then gives each camp's chest in camps.json and in the built
cells the copy holding its document (build_lore.assign_chests; 02-plan-camps.py does the same on a new plan, and
01-build-records.py writes the same records). Idempotent: a second run changes nothing.

Usage:  python -I 13-build-lore.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_lore  # noqa: E402
from common import PLUGIN, ROOT, write_seq  # noqa: E402

PLAN = os.path.join(HERE, 'camps.json')
WS = os.path.join(ROOT, 'Worldspaces', 'Vyn - 001D3C_Skyrim.esm')


def cell_files():
    out = []
    for dp, _, fn in os.walk(WS):
        if 'RecordData.yaml' in fn and dp != WS:
            out.append(os.path.join(dp, 'RecordData.yaml'))
    return out


def main():
    chests = build_lore.build()
    plan = json.load(open(PLAN, encoding='utf-8'))
    before = {tuple(s['center']): s['props'][[p[0] for p in s['props']].index('chest')][1] for s in plan}
    docs = build_lore.assign_chests(plan)
    texts = {}
    for f in cell_files():
        with open(f, encoding='utf-8', newline='') as fh:
            texts[f] = fh.read()
    swapped, per_doc = 0, {}
    for s in plan:
        k = [p[0] for p in s['props']].index('chest')
        ref, base = s['prop_refs'][k], s['props'][k][1]
        assert base == chests[docs[tuple(s['center'])]]
        per_doc[docs[tuple(s['center'])]] = per_doc.get(docs[tuple(s['center'])], 0) + 1
        head = f'  FormKey: {ref}:{PLUGIN}'
        hits = [f for f, t in texts.items() if head in t]
        assert len(hits) == 1, (ref, hits)
        t = texts[hits[0]]
        nl = '\r\n' if '\r\n' in t else '\n'
        at = t.index(head + nl) + len(head + nl)
        end = t.index(nl, at)
        line = t[at:end]
        assert line.startswith('  Base: '), (ref, line)
        want = f'  Base: {base}'
        if line != want:
            assert line[len('  Base: '):] in (before[tuple(s['center'])], base) or line.endswith(':' + PLUGIN), line
            texts[hits[0]] = t[:at] + want + t[end:]
            swapped += 1
    for f, t in texts.items():
        with open(f, 'w', encoding='utf-8', newline='') as fh:
            fh.write(t)
    with open(PLAN, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(plan, fh, indent=1)
        fh.write('\n')
    for d in build_lore.DOCS:                          # every personal document lies in exactly one chest
        if d[0] != build_lore.CIRCULATED[d[3]]:
            assert per_doc.get((d[0], d[3])) == 1, (d[0], per_doc)
    print(f'{swapped} camp chests swapped; documents per camp: ' +
          ', '.join(f'{k} T{tier} {v}' for (k, tier), v in sorted(per_doc.items(), key=lambda kv: (kv[0][1], kv[0][0]))))
    write_seq()                                        # the lore quest's dialogue on existing saves


if __name__ == '__main__':
    main()
