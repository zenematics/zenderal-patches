"""Per-character recording scripts from the line sheet, for generating the voices in Motion Array.

Reads src/PathlessHand/dialogue/lines.csv (the source of truth) and writes one text file per character into
src/PathlessHand/dialogue/recording/ (gitignored, regenerated on every run): the character's casting note, then every
line in sheet order with the file name to save it under, the situation, the direction and the exact text. The text is
also the subtitle and drives the lip sync, so a recording that changes the wording means changing the sheet too.

    python src/PathlessHand/tools/00-recording-scripts.py [--only Ostric,Bram] [--quest PH05]
    python src/PathlessHand/tools/00-recording-scripts.py --missing "<folder of recordings>"

--missing writes only the lines with no <file>.mp3 / .wav in that folder yet, into recording/left/ (emptied first,
so a character with nothing left has no file), plus recording/left/_Summary.txt.
"""
import argparse
import csv
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.normpath(os.path.join(HERE, '..', 'dialogue', 'lines.csv'))
OUT = os.path.normpath(os.path.join(HERE, '..', 'dialogue', 'recording'))

CASTING = {   # keep in step with arch-docs/patches/PathlessHand.md, "Casting"
    'Ostric': 'Male, 50s, refined and fussy, comic. Lines marked THE MASK SLIPS drop into a low, cold, rougher '
              'Undercity voice; from PH06_OST_002 on, every line is that rough voice. Same voice, not a second actor.',
    'Halfcrown': 'Female, 40s, low and unhurried, dry. Never raises her voice, except once in the purge.',
    'Brakk': 'Male, 30s, deep, gruff, deadpan humour.',
    'Bram': 'Male, 30s, deeper still; one-word lines and grunts. Same voice family as Brakk (twins).',
    'Tilda': 'Female, 30s, quick, bright, cheeky.',
    'Odo': 'Male, 60s, thin and precise, a little nasal.',
    'Benno': 'Male, 70s, gravelly, warm storyteller, wheezy laugh.',
    'Thug': 'Male, rough Undercity drawl.',
    'Raid Captain': 'Male, 40s, hard and clipped, military.',
    'Treasurer': 'Male, 50s, reedy, a panicking clerk.',
    'Commander': 'Male, 50s, smooth authority that cracks into fear.',
    'Client (male)': 'Male, weary prisoner, rough.',
    'Client (female)': 'Female, weary prisoner, rough.',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', help='comma-separated character names')
    ap.add_argument('--quest', help='only lines whose quest starts with this, e.g. PH05')
    ap.add_argument('--missing', help='folder of recordings: write only the lines not recorded yet, into recording/left/')
    a = ap.parse_args()
    rows = list(csv.DictReader(io.open(SHEET, encoding='utf-8-sig')))
    only = set(a.only.split(',')) if a.only else None
    out_dir = OUT
    recorded = set()
    if a.missing:
        recorded = {os.path.splitext(f)[0] for f in os.listdir(a.missing)
                    if os.path.splitext(f)[1].lower() in ('.wav', '.mp3', '.m4a', '.ogg', '.flac')}
        stray = sorted(recorded - {r['file'] for r in rows})
        assert not stray, f'recordings not in the sheet (renamed?): {stray}'
        out_dir = os.path.join(OUT, 'left')
        if os.path.isdir(out_dir):
            for f in os.listdir(out_dir):
                os.remove(os.path.join(out_dir, f))
    os.makedirs(out_dir, exist_ok=True)
    by_npc = {}
    for r in rows:
        if only and r['npc'] not in only:
            continue
        if a.quest and not r['quest'].startswith(a.quest):
            continue
        if r['file'] in recorded:
            continue
        by_npc.setdefault(r['npc'], []).append(r)
    if a.missing:
        summary = [f'Still to record: {sum(len(v) for v in by_npc.values())} of {len(rows)} lines '
                   f'({len(recorded)} recorded in {a.missing})', '']
        for npc, lines in sorted(by_npc.items(), key=lambda kv: -len(kv[1])):
            quests = sorted({r['file'][:4] for r in lines})
            summary.append(f'{npc:16} {len(lines):3}   {", ".join(quests)}')
        with open(os.path.join(out_dir, '_Summary.txt'), 'w', encoding='utf-8-sig', newline='\r\n') as f:
            f.write('\n'.join(summary) + '\n')
        print('\n'.join(summary) + '\n')
    for npc, lines in by_npc.items():
        assert npc in CASTING, f'no casting note for {npc}'
        path = os.path.join(out_dir, re.sub(r'[^A-Za-z0-9]+', '_', npc).strip('_') + '.txt')
        out = [f'{npc}: {len(lines)} lines', f'Voice: {CASTING[npc]}',
               'Save each recording as <file>.wav (or .mp3). Say exactly the TEXT line.', '']
        for r in lines:
            out.append(f'--- {r["file"]}   [{r["quest"]} / {r["scene"]} / {r["kind"]}]')
            if r['prompt'] and r['prompt'] != '(continues)':
                out.append(f'    player chose: {r["prompt"]}')
            elif r['prompt'] == '(continues)':
                out.append('    (continues the line before)')
            if r['condition']:
                out.append(f'    when: {r["condition"]}')
            if r['direction']:
                out.append(f'    direction: {r["direction"]}')
            out.append(f'    TEXT: {r["text"]}')
            out.append('')
        with open(path, 'w', encoding='utf-8-sig', newline='\r\n') as f:
            f.write('\n'.join(out))
        print(f'{npc:16} {len(lines):3} lines -> {path}')


if __name__ == '__main__':
    main()
