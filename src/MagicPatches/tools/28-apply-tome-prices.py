#!/usr/bin/env python3
"""Write tome-prices.json (27) into Books/: one override per tome, only Value differs from the winning record.

A tome this plugin already overrides (09-11, 16-18) keeps that copy, so run this last of the generators that write
Books. Any other tome is copied from the last reference tree that has it (SOURCES is load order).
--check compares instead of writing.
"""
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
BOOKS = os.path.join(ESP, 'Books')
SOURCES = {'base/Skyrim': 'Skyrim.esm', 'base/EnderalFS': 'Enderal - Forgotten Stories.esm',
           'mods/EGO/esp': 'Enderal SE - Gameplay Overhaul.esp', 'mods/xxOpenSpells': 'xxOpenSpells.esp',
           'mods/KataPUMB_SpellPackage': 'KataPUMB_SpellPackage.esp', 'mods/KataPUMB': 'KataPUMBSpellPack.esp',
           'mods/KataEGOPatch': 'EGO - KataPUMB Spell Package.esp',
           'mods/TriumvirateEnderalPatch': 'Triumvirate - Mage Archetypes.esp',
           'mods/Gargoyles': 'GargoylesInEnderal.esp', 'mods/Apocalypse': 'Apocalypse - Magic of Skyrim.esp'}
ME = 'Zenderal - Magic Patches.esp'
CHECK = '--check' in sys.argv


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def index(folder):
    out = {}
    for p in glob.glob(os.path.join(folder, '*.yaml')):
        m = re.search(r'^FormKey: (.+?)\r?$', read(p), re.M)
        out[m[1].lower()] = p
    return out


def english_only(t):
    """Base Enderal's names are localized (`Values:`); this plugin is not."""
    t = re.sub(r"^(  TargetLanguage: English\r?\n)  Values:\r?\n((?:  - Language: .*\r?\n    String: .*\r?\n(?:      .*\r?\n)*)+)",
               lambda m: m[1] + '  Value: ' + re.search(r'- Language: English\r?\n    String: (.*\r?\n)', m[2])[1], t, flags=re.M)
    assert '  Values:' not in t
    return re.sub(r'^(  TargetLanguage: English(\r?\n))(?!  Value)', r"\g<1>  Value: ''\g<2>", t, flags=re.M)


tomes = json.load(open(os.path.join(HERE, 'tome-prices.json'), encoding='utf-8'))['tomes']
mine, trees = index(BOOKS), [(plugin, index(os.path.join(REF, *tree.split('/'), 'Books'))) for tree, plugin in SOURCES.items()]
new = changed = 0
for r in tomes:
    if r['fk'] in mine:
        src = mine[r['fk']]
    else:
        plugin, src = [(plugin, ix[r['fk']]) for plugin, ix in trees if r['fk'] in ix][-1]
        assert plugin == r['winner'], f"{r['fk']} {r['name']}: live winner {r['winner']}, reference {plugin}"
        new += 1
    t = read(src)
    assert re.search(r'^  Spell: ', t, re.M), src
    out, n = re.subn(r'^Value: \d+(?=\r?$)', f"Value: {r['value']}", t, flags=re.M)
    assert n == 1, (src, n)
    out = english_only(out)
    changed += out != t
    if not CHECK:
        with open(os.path.join(BOOKS, os.path.basename(src)), 'w', encoding='utf-8', newline='') as f:
            f.write(out)

print(f'{len(tomes)} tomes: {new} new overrides, {changed} values changed')
if CHECK:
    sys.exit(bool(new or changed))

# every plugin a Books record names must be a master
head = read(os.path.join(ESP, 'RecordData.yaml'))
masters = set(re.findall(r'^  - Master: (.+?)\r?$', head, re.M))
named = {m for p in glob.glob(os.path.join(BOOKS, '*.yaml')) for m in re.findall(r'\b[0-9A-F]{6}:(.+?\.es[mpl])\b', read(p))}
print('masters to add to RecordData.yaml:', sorted(named - masters - {ME}) or 'none')
