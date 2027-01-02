#!/usr/bin/env python3
"""Two-handed spells never count as dual casts: add NoDualCastModification where the author forgot it.

A two-handed spell without the flag becomes a dual cast as soon as the caster has the school's dual-cast memory
(Sinistrope's Practiced Ritualist 069D22 and its Elementalist and Thaumaturge counterparts) and then costs EGO's
fMagicDualCastingCostMult 2.3 times the Mana the menu shows. Found through Ritual of the Damned (step 26 owns that
one, 00717D). These ten are the other taught two-handed spells without the flag (arch-docs/magic, 2026-12-29).

Left alone: Mark and Return 03C5F5/03C5F6. EGO's effects have no magic school, so no dual-cast memory covers them.

Run after 02, 06, 12, 16, 17 and 18: Deep Storage, Acceleration Rune and Conjure Leviathan are written by those steps
and only get the flag here. The other seven are their winning record verbatim plus the flag. Safe to rerun.
"""
import glob
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
MODS = os.path.join(ROOT, 'reference', 'mods')
OUT = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP', 'Spells')
FLAG = 'NoDualCastModification'
COPY = [                                        # (FormID_defining plugin, folder of the winning record)
    ('00081A_EGO - KataPUMB Spell Package.esp', 'KataEGOPatch'),      # Summon Ghostly War Horse
    ('002E84_KataPUMBSpellPack.esp', 'KataEGOPatch'),                 # Summon Ghostly Horse
    ('002E86_KataPUMBSpellPack.esp', 'KataEGOPatch'),                 # Summon Ghostly Spider
    ('002E90_KataPUMBSpellPack.esp', 'KataEGOPatch'),                 # Summon Ghostly Vatyr
    ('003B14_KataPUMBSpellPack.esp', 'KataPUMB'),                     # Ritual of the damned (+1 summon)
    ('003B1B_KataPUMBSpellPack.esp', 'KataPUMB'),                     # Soul Cloak (Rank II)
    ('002238_KataPUMB_SpellPackage.esp', 'KataPUMB_SpellPackage'),    # Recital of Erodan
]
OURS = [
    '003907_Apocalypse - Magic of Skyrim.esp',                        # Deep Storage (Spectral Chest IV)
    '124EC9_Apocalypse - Magic of Skyrim.esp',                        # Acceleration Rune
    '22E328_Triumvirate - Mage Archetypes.esp',                       # Conjure Leviathan
]


def only(folder, key):
    hits = glob.glob(os.path.join(folder, '* - ' + key + '.yaml'))
    assert len(hits) == 1, (key, hits)
    return hits[0]


def flagged(text, key):
    assert re.search(r'^EquipmentType: 013F45:Skyrim\.esm\r?$', text, re.M), key + ' is not two-handed'
    if re.search(r'^- ' + FLAG + r'\r?$', text, re.M):
        return text
    text, n = re.subn(r'^(Flags:(\r?\n)(?:- \w+\r?\n)+)', r'\g<1>- ' + FLAG + r'\g<2>', text, flags=re.M)
    assert n == 1, (key, n)
    return text


jobs = [(only(os.path.join(MODS, d, 'Spells'), k), k) for k, d in COPY] + [(only(OUT, k), k) for k in OURS]
for src, key in jobs:
    with open(src, encoding='utf-8', newline='') as f:
        text = flagged(f.read(), key)
    with open(os.path.join(OUT, os.path.basename(src)), 'w', encoding='utf-8', newline='') as f:
        f.write(text)
print(len(jobs), 'two-handed spells carry', FLAG)
