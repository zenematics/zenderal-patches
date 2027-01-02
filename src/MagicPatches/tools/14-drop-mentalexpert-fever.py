#!/usr/bin/env python3
"""Drop Apocalypse 2.0's Mental Expert fever entry (0493DF) from its self-heals, so they tax Arcane Fever once.

Apocalypse - Enderal Patch 2.0 (2026-11-26) gives its self-heal spells and scrolls Enderal 2.1's fever pair: the base
effect _00E_IncreaseArcaneFeverFFSelf 11A4B6:Skyrim.esm and its Mental Expert variant
_00E_IncreaseArcaneFeverFFSelf_MentalExpert 0493DF:Skyrim.esm at 0.67x. In base 2.1 the two exclude each other through
conditions on the MAGIC EFFECTS (11A4B6: player lacks perk 069D07; 0493DF: player has it). In this list 11A4B6's winner
is EGO's 2.0-era record (forwarded by this plugin, MagicEffects/), which has no conditions, so a player with
Thaumaturge: Mental Expert would pay both: 1.67x the fever. Under EGO, Mental Expert does not touch fever at all (its
perk text: 30% cheaper expert Mental/Light spells only); EGO's heals reduce fever through its own Depth of
Concentration perks. No other live record uses 0493DF.

So each record here = the 2.0 record with its 0493DF entry removed, exactly the fever behaviour of Apocalypse 1.x and of
every other heal in the list. Records this plugin already overrides (02 + 03 wrote them) are edited in place; the rest
are written from reference/mods/Apocalypse. Every record must carry exactly one 11A4B6 and one 0493DF entry (asserted).

RUN AFTER 02 and 03 (02 rewrites the Apocalypse spells). Writes/deletes only *_Apocalypse - Magic of Skyrim.esp.yaml
files in Scrolls/, and edits Spells/ in place.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods', 'Apocalypse')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
APO = 'Apocalypse - Magic of Skyrim.esp'
BASE_FEVER = '11A4B6:Skyrim.esm'
EXPERT_FEVER = '0493DF:Skyrim.esm'
ENTRY = re.compile(r'^- BaseEffect: (\S+)\r?\n(?:  .*\r?\n)*', re.M)

if not os.path.isdir(REF):
    sys.exit(f'reference tree missing: {REF} - serialize the live Apocalypse esp first')


def drop_expert(text, name):
    entries = [m for m in ENTRY.finditer(text)]
    base = [m for m in entries if m.group(1) == BASE_FEVER]
    expert = [m for m in entries if m.group(1) == EXPERT_FEVER]
    assert len(base) == 1 and len(expert) == 1, (name, len(base), len(expert))
    out = text[:expert[0].start()] + text[expert[0].end():]
    assert EXPERT_FEVER not in out and out.count(BASE_FEVER) == 1, name
    return out


# every Apocalypse spell/scroll in the reference that carries the pair
targets = []
for folder in ('Spells', 'Scrolls'):
    for p in sorted(glob.glob(os.path.join(REF, folder, f'*_{APO}.yaml'))):
        t = open(p, encoding='utf-8', newline='').read()
        if EXPERT_FEVER in t:
            targets.append((folder, p))
assert len(targets) == 19, f'{len(targets)} records carry {EXPERT_FEVER} (expected 19 in Apocalypse 2.0) - revisit'

os.makedirs(os.path.join(ESP, 'Scrolls'), exist_ok=True)
for p in glob.glob(os.path.join(ESP, 'Scrolls', f'*_{APO}.yaml')):
    os.remove(p)

edited = written = 0
for folder, src in targets:
    name = os.path.basename(src)
    ours = os.path.join(ESP, folder, name)
    if os.path.exists(ours):          # an override 02/03 already wrote: keep its cost/fever edits
        text = open(ours, encoding='utf-8', newline='').read()
        edited += 1
    else:
        text = open(src, encoding='utf-8', newline='').read()
        written += 1
    out = drop_expert(text, name)
    with open(ours, 'w', encoding='utf-8', newline='') as f:
        f.write(out)
    print(f'{folder:7} {name[:-5]}')

print(f'{EXPERT_FEVER} dropped: {edited} existing overrides edited, {written} records newly overridden')
