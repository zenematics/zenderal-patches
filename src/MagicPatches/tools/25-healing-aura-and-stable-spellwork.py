"""Generate the Healing Aura and Stable Spellwork overrides -- never hand-edit their files.

Player reports (GreaseLord, 2026-11-17, both confirmed 2026-11-20):

1. Healing Aura + food = full Health in a second. EGO's Healing Aura (XionHealAura 0008A2, Rank II
   XionHealAura2 0008A5) is a PeakValueModifier on HealRate, +100 / +150. Base Enderal's player ability
   _00E_Game_AbHealRateDamageFull 01DA25 takes HealRateMult down by 99, to 1%, so the aura alone is
   100 x 1% = 1% of max Health a second (its text). Enderal Food & Harvest's food (Pretzel 0B360E:
   HealRate +1 and HealRateMult +100 for 180 s; 19 others up to +200) raises that multiplier to 101%,
   and the aura becomes ~100% of max Health a second. Each override = EGO's record verbatim with the
   archetype turned Script: ZMP_HealingAuraScript restores magnitude/100 % of max Health a second
   while the caster is out of combat (fCombatHealthRegenRateMult is 0: the old aura did nothing in
   combat either), whatever the food or regen gear does. Food's own regen adds on top, unmultiplied.

2. Stable Spellwork lengthened potions and food. EGO's perk XionSpellIncreasedDuration 0083E8
   (Rank I-III: x1.4 / x1.7 / x2 ModSpellDuration) filters the spell tab only for damage keywords, and
   the entry point also runs for ingestibles (a water bottle's 1 Stamina over 20 s ran 40 s). Each of
   its three entries gets five more spell-tab conditions: EPMagic_SpellHasKeyword VendorItemPotion /
   Food / FoodRaw / Poison / Ingredient == 0. SkyrimSE.exe 1.7.104's EPMagic_SpellHasKeyword calls
   the item's BGSKeywordForm::HasKeyword (vtable +0x20 = 0x140151AA0 for SpellItem, AlchemyItem and
   IngredientItem alike), which checks the item's own keywords (0x1401D89E0) before its effects', so
   an ALCH's vendor keyword counts. Of the 418 winning ALCH, only FS's werewolf Chymicums and
   Immersive Interactions' Training carry none of them and keep the bonus.

All four records: EGO wins them in Ultra (scan 2026-12-06). Writes and deletes only
*_Enderal SE - Gameplay Overhaul.esp.yaml files for these FormIDs, so it is independent of the other
steps' order. Needs Enderal SE - Gameplay Overhaul.esp as a master (already in RecordData.yaml).
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EGO = os.path.join(ROOT, "reference", "mods", "EGO")
ESP = os.path.join(ROOT, "src", "MagicPatches", "MagicPatchesESP")
SUF = "_Enderal SE - Gameplay Overhaul.esp.yaml"
CRLF = "\r\n"
AURAS = ("XionHealAura - 0008A2", "XionHealAura2 - 0008A5")
PERK = "XionSpellIncreasedDuration - 0083E8"
EXCLUDE = ("08CDEC:Skyrim.esm", "08CDEA:Skyrim.esm", "0A0E56:Skyrim.esm", "08CDED:Skyrim.esm",
           "08CDEB:Skyrim.esm")  # VendorItemPotion, Food, FoodRaw, Poison, Ingredient


def read(sub, name):
    with open(os.path.join(EGO, sub, name + SUF), encoding="utf-8", newline="") as f:
        return f.read()


def write(sub, name, text):
    os.makedirs(os.path.join(ESP, sub), exist_ok=True)
    with open(os.path.join(ESP, sub, name + SUF), "w", encoding="utf-8", newline="") as f:
        f.write(text)


def aura(text):
    lines = text.split(CRLF)
    a = lines.index("Archetype:")
    assert lines[a + 1:a + 3] == ["  MutagenObjectType: MagicEffectPeakValueModArchetype", "  ActorValue: HealRate"]
    lines[a + 1:a + 3] = ["  MutagenObjectType: MagicEffectArchetype", "  Type: Script"]
    e = lines.index("EditorID: " + lines[1].split(": ", 1)[1]) if lines[1].startswith("EditorID:") else 1
    lines[e + 1:e + 1] = ["VirtualMachineAdapter:", "  Scripts:", "  - Name: ZMP_HealingAuraScript"]
    return CRLF.join(lines)


def perk(text):
    lines = text.split(CRLF)
    out, i, done = [], 0, 0
    while i < len(lines):
        out.append(lines[i])
        if lines[i] == "  - RunOnTabIndex: 1":
            i += 1
            assert lines[i] == "    Conditions:", lines[i]
            out.append(lines[i])
            i += 1
            while lines[i].startswith("    - ") or lines[i].startswith("      "):
                out.append(lines[i])
                i += 1
            for kw in EXCLUDE:
                out += ["    - MutagenObjectType: ConditionFloat", "      Data:",
                        "        MutagenObjectType: EPMagic_SpellHasKeywordConditionData",
                        "        Keyword: " + kw]
            done += 1
            continue
        i += 1
    assert done == 3, done
    return CRLF.join(out)


def main():
    for name in AURAS:
        write("MagicEffects", name, aura(read("MagicEffects", name)))
    write("Perks", PERK, perk(read("Perks", PERK)))
    print("wrote 2 MGEF + 1 PERK overrides")


if __name__ == "__main__":
    main()
