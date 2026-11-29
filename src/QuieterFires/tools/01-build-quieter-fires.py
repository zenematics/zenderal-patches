"""Turn the world's fire sounds down for Zenderal - Quieter Fires.esp.

Why (curator 2026-11-21): "fire noise in general is too loud" - the cooking fire by The Honest Penny's door in the
Undercity Marketplace drowned out Ostric and Brakk. That fire is Enderal's own campfire loop
(_00E_FXFireCampfireLPSD 131576, StaticAttenuation 0 = the loudest a descriptor can be; nothing in the list touches
it). Reverb and Ambiance Overhaul - Enderal (RAO) wins most of Skyrim's fire loops and, as with the waterfalls
(QuieterWaterfalls), took back Audio Overhaul's quieter levels: forge/fireplace embers 8.37/8.75 -> 1, the sconce
8 -> 2. Fires share their category with other sounds, so a category volume cannot target them.

Rule: every descriptor in 00-scan's TARGETS gets
  StaticAttenuation = the live winner's value + EXTRA_DB   (dB; higher = quieter; absent = 0)
Source record = the live winner as tools/fire-sounds.json names it: RAO's YAML, Audio Overhaul's, or base Enderal
2.1's; the winner's value in the YAML is asserted equal to the scanned one. Everything else is forwarded verbatim.
The torch in the hand (OBJTorchBurnLPSD) is left alone.

Inputs: tools/fire-sounds.json (run 00-scan-fire-sounds.py first: it reads the Ultra profile's load order),
  reference/base-2.1.4.4/Skyrim/SoundDescriptors, reference/mods/RAO, reference/mods/PrettyContext/Audio Overhaul Skyrim
Output: src/QuieterFires/QuieterFiresESP/SoundDescriptors/*.yaml (regenerated)
Run from the repo root: python -I src/QuieterFires/tools/01-build-quieter-fires.py
"""
import glob
import json
import os
import re
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SCAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fire-sounds.json')
SOURCES = {
    'Skyrim.esm': os.path.join(ROOT, 'reference', 'base-2.1.4.4', 'Skyrim', 'SoundDescriptors'),
    'Reverb and Ambiance Overhaul - Enderal.esp': os.path.join(ROOT, 'reference', 'mods', 'RAO', 'SoundDescriptors'),
    'Audio Overhaul Skyrim.esp': os.path.join(ROOT, 'reference', 'mods', 'PrettyContext', 'Audio Overhaul Skyrim',
                                              'SoundDescriptors'),
}
OUT = os.path.join(ROOT, 'src', 'QuieterFires', 'QuieterFiresESP', 'SoundDescriptors')
MASTERS = {'Skyrim.esm', 'Enderal - Forgotten Stories.esm', 'Reverb and Ambiance Overhaul - Enderal.esp'}

EXTRA_DB = 8.0
EXPECTED = 18


def index(folder):
    out = {}
    for f in glob.glob(os.path.join(folder, '*.yaml')):
        t = open(f, encoding='utf-8').read()
        out[re.search(r'^FormKey: ([^\r\n]+)', t, re.M).group(1)] = (f, t)
    return out


def fmt(x):
    return str(int(x)) if float(x).is_integer() else f'{x:.2f}'.rstrip('0')


def main():
    scan = json.load(open(SCAN, encoding='utf-8'))
    indexes = {k: index(v) for k, v in SOURCES.items()}
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    rows = []
    for fk, r in sorted(scan.items(), key=lambda kv: kv[1]['edid']):
        if not r['target']:
            continue
        winner, att, _, _ = r['chain'][-1]
        if winner not in indexes:
            sys.exit(f'{r["edid"]}: won by {winner}, which this script has no YAML for - serialize it first')
        path, text = indexes[winner][fk]
        m = re.search(r'^StaticAttenuation: ([\d.]+)$', text, re.M)
        old = float(m.group(1)) if m else 0.0
        if abs(old - att) > 0.011:
            sys.exit(f'{r["edid"]}: {winner}\'s YAML says {old}, its plugin {att} - re-serialize {winner}')
        for ref in set(re.findall(r'\b[0-9A-F]{6}:([^\r\n]+?\.es[mpl])$', text, re.M)):
            if ref not in MASTERS:
                sys.exit(f'{r["edid"]}: references a form of {ref}, not a master of this patch')
        new = min(old + EXTRA_DB, 100.0)
        line = f'StaticAttenuation: {fmt(new)}'
        if m:
            text = text[:m.start()] + line + text[m.end():]
        else:
            text, n = re.subn(r'^(Priority: \d+)$', lambda mm: mm.group(1) + '\n' + line, text, count=1, flags=re.M)
            if n != 1:
                sys.exit(f'{fk}: no Priority line to anchor StaticAttenuation after')
        with open(os.path.join(OUT, os.path.basename(path)), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
        rows.append(f'{r["edid"][:40]:<40} {winner[:26]:<26} {fmt(old):>6} -> {fmt(new)}')
    for row in rows:
        print(row)
    if len(rows) != EXPECTED:
        sys.exit(f'expected {EXPECTED} fire descriptors, wrote {len(rows)} - review before updating EXPECTED')
    print(f'OK: {len(rows)} fire sounds +{fmt(EXTRA_DB)} dB')


if __name__ == '__main__':
    main()
