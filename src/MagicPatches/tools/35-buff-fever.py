#!/usr/bin/env python3
"""Buff spells cost Arcane Fever (2026-12-29): one flat charge per cast, the same at every rank of a line.

The list, the prices and what stays free: arch-docs/magic/buff-fever-proposal.md. Each of the 53 spells is its winning
record plus the fever effect as the LAST effects, so existing effect indices do not move.

Two shapes. Depth of Concentration (069CFE / 085638) multiplies every magnitude of a spell that has an effect with a
Light Magic or Mentalism school keyword by 1.14 / 1.26, the fever included, so those spells get EGO's own three-way
block (copied from Flash Heal I, 0E7677): the full charge without the perk, charge / 1.14 and charge / 1.26 with it.
The other spells are never multiplied and get the plain effect.

Run after 02, 03, 11 and 14: the three Apocalypse spells are edited in place in the files those steps write. The rest
are copied from reference/. Safe to rerun: an earlier charge is taken off first. --check compares instead of writing.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
MODS = os.path.join(ROOT, 'reference', 'mods')
OUT = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP', 'Spells')
CHECK = '--check' in sys.argv
SKY, EGO = 'Skyrim.esm', 'Enderal SE - Gameplay Overhaul.esp'
KATA, PACK = 'KataPUMBSpellPack.esp', 'KataPUMB_SpellPackage.esp'
APO = 'Apocalypse - Magic of Skyrim.esp'
FROM = {SKY: 'EGO/esp', EGO: 'EGO/esp', KATA: 'KataEGOPatch', PACK: 'KataPUMB_SpellPackage'}   # who wins; APO = ours
DEPTH, PLAIN = True, False
LINES = [   # (name in the record, charge, shape, defining plugin, FormIDs)
    ('Blessing of Life', 1.5, DEPTH, SKY, '0F858F 0F8581 0F8582 12E169 04623D'),
    ('Healing Aura', 5, DEPTH, EGO, '0008A3 0008A4'),
    ('Resistance against Poison', 1, PLAIN, EGO, '0008A8 0008A9'),
    ('Aegis', 1, DEPTH, KATA, '00D230 00D237 00D233 00D235'),
    ('Sealed Resolve', 1, PLAIN, APO, '01FCCA'),
    ('Tree Rings', 1, PLAIN, APO, '13DA15'),
    ('Divine Shield', 1, DEPTH, SKY, '03F74E 085653 0F8586 0F8585 0F8584 0F8583'),
    ('Protection from Magic', 1, DEPTH, SKY, '085610 135737 135736'),
    ('Fire Shield', 1, DEPTH, PACK, '0049E1 0049E4 0049E2 0049E3 0049E8'),
    ('Frost Shield', 1, DEPTH, PACK, '0049EA 0049EC 0049EE 0049F0 0049F2'),
    ('Shock Shield', 1, DEPTH, PACK, '0049F4 0049F6 0049FB 0049F8 00570C'),
    ('Stable Spellwork', 1.5, DEPTH, EGO, '0083E6 0083EB 0083F9'),
    ('Empower Magic', 0.5, DEPTH, KATA, '002DD4 002DD6 002DDA 002DDC'),
    ('Battletide', 1, PLAIN, APO, '05ECEE'),
    ('Mantra of', 1, PLAIN, PACK, '00B341 00B340 00B347 00B345'),
    ('Mantra of', 2, PLAIN, PACK, '00B343 00B349'),
]
FEVER, HIDDEN = '11A4B6:Skyrim.esm', '0083D0:' + EGO
ENTRY = re.compile(r'^- BaseEffect: (.+?)\r?\n(?:  .*\r?\n)*', re.M)


def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def only(folder, key):
    hits = glob.glob(os.path.join(folder, f'* - {key}.yaml'))
    assert len(hits) == 1, (folder, key, hits)
    return hits[0]


def fever_entries(text):
    return [m for m in ENTRY.finditer(text) if m[1] in (FEVER, HIDDEN)]


flash = [m[0].replace('\r\n', '\n') for m in fever_entries(read(only(os.path.join(MODS, 'EGO/esp', 'Spells'), '0E7677_' + SKY)))]
assert [re.search(r'Magnitude: (\S+)', b)[1] for b in flash] == ['1.5', '1.3158', '1.1904'], 'EGO changed Flash Heal I'


def block(charge, shape):
    if shape == PLAIN:
        return f'- BaseEffect: {FEVER}\n  Data:\n    Magnitude: {charge:g}\n    Duration: 1\n'
    out = ''
    for b, div in zip(flash, (1, 1.14, 1.26)):
        out += re.sub(r'(?<=Magnitude: )\S+', f'{round(charge / div, 4):g}', b)
    return out


done = stale = 0
for name, charge, shape, plugin, ids in LINES:
    for fid in ids.split():
        key = f'{fid}_{plugin}'
        src = only(OUT if plugin == APO else os.path.join(MODS, *FROM[plugin].split('/'), 'Spells'), key)
        text = read(src)
        assert re.search(rf'^  Value: {re.escape(name)}', text, re.M), (key, name)
        assert re.search(r'^- ManualCostCalc\r?$', text, re.M) and re.search(r'^CastType: FireAndForget\r?$', text, re.M), key
        assert 'TargetType' not in text, key + ' is not a Self spell'
        old = fever_entries(text)
        assert plugin == APO or not old, key + ' already charges fever in its winning record'
        for m in reversed(old):
            text = text[:m.start()] + text[m.end():]
        assert list(ENTRY.finditer(text))[-1].end() == len(text), key + ' does not end with its effects'
        nl = '\r\n' if '\r\n' in text else '\n'
        text += block(charge, shape).replace('\n', nl)
        assert len(fever_entries(text)) == (3 if shape else 1), key
        path = os.path.join(OUT, os.path.basename(src))
        if not os.path.exists(path) or read(path).replace('\r\n', '\n') != text.replace('\r\n', '\n'):
            stale += 1
            if not CHECK:
                with open(path, 'w', encoding='utf-8', newline='') as f:
                    f.write(text)
        done += 1
assert done == 53, done
print(f'{done} buff spells, {stale} ' + ('differ' if CHECK else 'written'))
sys.exit(bool(CHECK and stale))
