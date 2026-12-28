"""Generate the Ritual of the Damned text override -- never hand-edit its MagicEffects/ file.

Player report (evLRise, 2026-11-17): the spell's text promises -80% cost for Entropy spells, but it gives +2 summons.

KataPUMB_SpellPackage.esp's Ritual of the Damned (SPEL Kata_Spell_CowlOfDeath 00717D, tome 00717E) has one effect,
the cloak Kata_CowlOfDeath_Cast 007179. Its description (the spell menu's text) still reads like the Cowl of Death it
was copied from: "all <Entropy> spells cost <80>% less, last <50>% more and are <10>% stronger". What the spell does
is the ability Kata_AB_CowlOfDeath 007178: Health -50 and Stamina -50 (00717B/00717C), with perk
Kata_RitualOfTheDamnedPerk 007E9A ("Erodan's Recital") = ModCommandedActorLimit +2 for summon/raise-dead spells
(keywords 1091CF, 024823, 024829-02482B). 00717B's own text says the same. Nothing in the pack lowers Entropy costs.

The override = Kata's record verbatim with the description telling what the spell does. Only Kata defines 007179
(arch-docs/magic provenance). Writes only that one file.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
NAME = "Kata_CowlOfDeath_Cast - 007179_KataPUMB_SpellPackage.esp.yaml"
SRC = os.path.join(ROOT, "reference", "mods", "KataPUMBSpellPackage", "MagicEffects", NAME)
OUT = os.path.join(ROOT, "src", "MagicPatches", "MagicPatchesESP", "MagicEffects", NAME)
OLD = ("  Value: You loose permanently <50> points of health and <50> points of stamina. In exchange of your life "
       "force all <Entropy> spells cost <80>% less, last <50>% more and are <10>% stronger. Recast to remove the effect.")
NEW = ("  Value: You permanently lose <50> points of Health and <50> points of Stamina. In exchange for your life "
       "force you can have <2> more summoned or raised minions. Recast to remove the effect.")


def main():
    with open(SRC, encoding="utf-8", newline="") as f:
        text = f.read()
    assert text.count(OLD) == 1, "Kata's description changed: read 007179 again"
    text = text.replace(OLD, NEW)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("wrote", NAME)


if __name__ == "__main__":
    main()
