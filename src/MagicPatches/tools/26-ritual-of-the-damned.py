"""Generate the Ritual of the Damned overrides (KataPUMB_SpellPackage.esp) -- never hand-edit the two files.

1. Text (player report evLRise, 2026-11-17): the spell promises -80% cost for Entropy spells, but it gives +2 summons.
   The spell (SPEL Kata_Spell_CowlOfDeath 00717D, tome 00717E) has one effect, the cloak Kata_CowlOfDeath_Cast 007179.
   Its description (the spell menu's text) still reads like the Cowl of Death it was copied from: "all <Entropy> spells
   cost <80>% less, last <50>% more and are <10>% stronger". What the spell does is the ability Kata_AB_CowlOfDeath
   007178: Health -50 and Stamina -50 (00717B/00717C), with perk Kata_RitualOfTheDamnedPerk 007E9A ("Erodan's
   Recital") = ModCommandedActorLimit +2 for summon/raise-dead spells (keywords 1091CF, 024823, 024829-02482B).
   00717B's own text says the same. Override = Kata's 007179 with the description telling what the spell does.

2. Dual casting (player report 2026-12-29): with 422 Mana and a menu cost of 197, recasting to switch the ritual off
   failed with "not enough Mana". The spell is two-handed but lacks NoDualCastModification, so once the caster has
   Sinistrope's Practiced Ritualist (069D22, CanDualCastSpell for Entropy and Psionics) every cast is a dual cast and
   costs EGO's fMagicDualCastingCostMult 2.3 times as much: 197 x 2.3 = 453. The menu never shows that. With the flag
   the engine does not start a dual cast at all. Override = Kata's 00717D with the flag.

Only Kata defines both records (arch-docs/magic provenance). Writes only those two files.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SRC = os.path.join(ROOT, "reference", "mods", "KataPUMB_SpellPackage")
OUT = os.path.join(ROOT, "src", "MagicPatches", "MagicPatchesESP")
EFFECT = os.path.join("MagicEffects", "Kata_CowlOfDeath_Cast - 007179_KataPUMB_SpellPackage.esp.yaml")
SPELL = os.path.join("Spells", "Kata_Spell_CowlOfDeath - 00717D_KataPUMB_SpellPackage.esp.yaml")
OLD_TEXT = ("  Value: You loose permanently <50> points of health and <50> points of stamina. In exchange of your life "
            "force all <Entropy> spells cost <80>% less, last <50>% more and are <10>% stronger. Recast to remove the effect.")
NEW_TEXT = ("  Value: You permanently lose <50> points of Health and <50> points of Stamina. In exchange for your life "
            "force you can have <2> more summoned or raised minions. Recast to remove the effect.")
OLD_FLAGS = "Flags:\r\n- ManualCostCalc\r\nChargeTime:"
NEW_FLAGS = "Flags:\r\n- ManualCostCalc\r\n- NoDualCastModification\r\nChargeTime:"


def override(name, old, new):
    with open(os.path.join(SRC, name), encoding="utf-8", newline="") as f:
        text = f.read()
    assert text.count(old) == 1, "Kata's record changed, read it again: " + name
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        f.write(text.replace(old, new))
    print("wrote", name)


def main():
    override(EFFECT, OLD_TEXT, NEW_TEXT)
    override(SPELL, OLD_FLAGS, NEW_FLAGS)


if __name__ == "__main__":
    main()
