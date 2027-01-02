"""Point the Psionic "also affects undead, elementals and mechanical creatures" variants at Enderal's perk -- never
hand-edit the MagicEffects/ files it writes.

Tester report (2026-12-09): Harrowing Dirge does nothing to undead, even with the Sinistrope perk that makes Psionic
spells affect undead.

Apocalypse ships each Illusion spell that refuses undead/elementals/automatons as a PAIR of effects: the normal one
(conditions `IsUndead == 0`, `HasKeyword ActorTypeUndead/Daedra/Dwarven == 0`) and a "_Perk" twin that lands on exactly
those creatures (OR'd keywords + `IsUndead == 1`) when the CASTER has `HasPerk 059B76:Skyrim.esm` (Run On Target) =
vanilla Skyrim's Master of the Mind. Enderal's Skyrim.esm has no record 059B76 (it is only Ordinator's
`ORD_Ill60_MasterOfTheMind_Perk_60_WasMasterOfTheMind`, not installable here), so the twin never lands.

Enderal's own rule lives in `_00E_Class_Sinistrope_P08_C_Abyss 069E5D:Skyrim.esm` (EGO's text: "Psionikzauber wirken
nun auch auf Untote, Elementarwesen und mechanische Kreaturen"; base Enderal's Illusionist), and Enderal/EGO effects
gate on it the same way: `HasPerk 069E5D` Run On Target (29 FS effects, e.g. `_00E_FS_Dreameater_ExtraDamage_ME_Illusionist
02F3D7`; EGO points vanilla's PerkMasterMind* effects at it too). So each twin = the live winner verbatim with only the
perk swapped.

Since 2026-12-29 the winners are read from reference/mods/Apocalypse (Apocalypse - Enderal Patch 2.1.0, as rebuilt by
the NAVI Fix) and reference/mods/Triumvirate (Triumvirate - Enderal Conversion 2.0.1); the Triumvirate Tome Fix is
retired. Re-serialize both and rerun this step after every Apocalypse or Triumvirate update. Was tools/18 before the
merge with the 1.0 magic branch.

Seven Apocalypse twins (all of Apocalypse's 059B76 uses) and Triumvirate's Traitorous Shadow 3727BE (its automaton gate
names 059B76 too). Winners: `Zenderal - Apocalypse NAVI Fix` / `Zenderal - Triumvirate Tome Fix` (the same-named
rebuilds that win in MO2; serialized into reference/mods/ 2026-12-09 -- they differ from the older reference/mods/
Apocalypse and Triumvirate folders: Update.esm keyword, a Dawnguard condition). No other plugin in the list defines
or overrides these eight (arch-docs/magic provenance 2026-12-08: chain = the defining plugin only). Magic Patches'
existing Harrowing Dirge etc. SPELL overrides (02/11) are spells, not these effects. Writes only these eight files.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
APOC = os.path.join(ROOT, "reference", "mods", "Apocalypse", "MagicEffects")
TVR = os.path.join(ROOT, "reference", "mods", "Triumvirate", "MagicEffects")
OUT = os.path.join(ROOT, "src", "MagicPatches", "MagicPatchesESP", "MagicEffects")
FILES = [
    (APOC, "WB_Ill_Command3_Effect_CompellingWhispers_Perk - 05865D_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_Command4_Effect_EnslaveTheWeak_Perk - 0791A0_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_PassthroughDmg2_Effect_SharedTrauma_Perk - 0CD2D9_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_PassthroughDmg4_Effect_EmpathicAgony_Perk - 0321BF_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_PassthroughDmg5_Effect_HarrowingDirge_Perk - 0C74E9_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_TempDmg5_Effect_ScreamOfPain_Perk - 0321C0_Apocalypse - Magic of Skyrim.esp.yaml"),
    (APOC, "WB_Ill_Vision2_Effect_MindVision_Perk - 042189_Apocalypse - Magic of Skyrim.esp.yaml"),
    (TVR, "TVR_Shadow_Possess_Effect_TraitorousShadow - 3727BE_Triumvirate - Mage Archetypes.esp.yaml"),
]
OLD = "    Perk: 059B76:Skyrim.esm"
NEW = "    Perk: 069E5D:Skyrim.esm"
RUN_ON_TARGET = "    RunOnType: Target\r\n" + OLD


def main():
    # every 059B76 use in the two winners is in FILES
    for folder in (APOC, TVR):
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), encoding="utf-8", newline="") as f:
                if "059B76:Skyrim.esm" in f.read():
                    assert (folder, name) in FILES, f"new 059B76 user: {name}"
    for folder, name in FILES:
        with open(os.path.join(folder, name), encoding="utf-8", newline="") as f:
            text = f.read()
        assert text.count("059B76") == 1 and text.count(RUN_ON_TARGET) == 1, f"{name}: perk condition changed"
        text = text.replace(OLD, NEW)
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print("wrote", name)


if __name__ == "__main__":
    main()
