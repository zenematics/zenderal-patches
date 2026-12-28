r"""Generate the NPC Bubble Wards plugin YAML -- never hand-edit its Spells/.

Report (cptflame, Discord 2026-11-18): NPCs cast the vanilla front-facing concentration ward, while the player's
Spell Ward ranks are a fire-and-forget bubble. The bubble is Levin's Enderal Spell Ward Rework 2.0 (Enderal Nexus
685, WardsShellVariantEnderal.esp): it overrides only the player's six ranks and says NPC wards stay as they are.
Curator (2026-11-19): "Give enemies Bubbles over standard".

Each NPC ward spell = its winning record verbatim (EGO's NPCWard1-4; base Enderal's / FS's _NPC ranks), with
  - CastType Concentration -> FireAndForget, plus the shell mod's ChargeTime (0.3);
  - its effects swapped for the shell mod's: WardConcSelf0 00014C -> ShellWardSelf0 000800, WardConcSelf50
    05AD61 -> ShellWardSelf50 000805 (they differ only in MinimumSkillLevel, like the vanilla pair), ShieldConcSelf
    0FCC62 -> ShieldWardSelf0 000803; magnitudes kept (EGO's NPC tuning);
  - Duration and cost from the player rank of nearest strength (base Enderal magnitude closest to the NPC
    spell's ward magnitude): Duration = that rank's shell duration (10 s + 1 per rank), BaseCost = the NPC's own
    per-second cost x that rank's shell/base cost ratio (3.5, Rank VI 3.0), rounded half up.
No Thaumaturgy (Depth Concentration) effects: the NPC spells never had them; they are player perks.

Why the AI still casts it (SkyrimSE.exe 1.7.104, disassembled 2026-11-19, see arch-docs/patches/NpcBubbleWards.md):
the combat AI picks CombatMagicCasterWard from a table keyed by (archetype family, actor value WardPower, self,
not hostile); casting type is not in the key, and the ward caster's start check never reads it.

Checks: every source record is the live winner (tools/winners.json from 00-scan-winners.py) and its YAML values
equal the winner's binary values; every text edit is asserted by count. Rerun 00 then 01 after an EGO, Enderal or
Spell Ward Rework update (re-serialize the rework into reference/mods/WardsShellVariantEnderal first).
"""
import json
import os
import shutil

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "src", "NpcBubbleWards", "NpcBubbleWardsESP", "Spells")
REF = os.path.join(ROOT, "reference")
SHELL = "WardsShellVariantEnderal.esp"
EGO = "Enderal SE - Gameplay Overhaul.esp"
FS = "Enderal - Forgotten Stories.esm"

# player ranks: (FormKey, EditorID) -- base record in reference/base/Skyrim, shell record in reference/mods/WardsShell...
RANKS = [
    ("085607:Skyrim.esm", "_01E_SpellSpellWard"),
    ("085654:Skyrim.esm", "_10E_SpellSpellWard"),
    ("085655:Skyrim.esm", "_20E_SpellSpellWard"),
    ("0F858C:Skyrim.esm", "_30E_SpellSpellWard"),
    ("0F858E:Skyrim.esm", "_40E_SpellSpellWard"),
    ("0F858D:Skyrim.esm", "_50E_SpellSpellWard"),
]
# NPC ward spells: (FormKey, EditorID of the winner, winning plugin, reference folder holding the winner's YAML)
NPC_WARDS = [
    ("013018:Skyrim.esm", "NPCWard1", EGO, "mods/EGO"),
    ("072319:Skyrim.esm", "NPCWard2", EGO, "mods/EGO"),
    ("0211F0:Skyrim.esm", "NPCWard3", EGO, "mods/EGO"),
    ("07231B:Skyrim.esm", "NPCWard4", EGO, "mods/EGO"),
    ("048013:Skyrim.esm", "_01E_SpellSpellWard_NPC", "Skyrim.esm", "base/Skyrim"),
    ("047FF5:Skyrim.esm", "_10E_SpellSpellWard_NPC", "Skyrim.esm", "base/Skyrim"),
    ("00F4F9:" + FS, "_30E_SpellSpellWard_NPC", FS, "base/EnderalFS"),
    ("00F4FA:" + FS, "_40E_SpellSpellWard_NPC", FS, "base/EnderalFS"),
    ("00F4FD:" + FS, "_50E_SpellSpellWard_NPC", FS, "base/EnderalFS"),
]
EFFECT_SWAP = {
    "00014C:Skyrim.esm": "000800:" + SHELL,    # WardConcSelf0   -> ShellWardSelf0
    "05AD61:Skyrim.esm": "000805:" + SHELL,    # WardConcSelf50  -> ShellWardSelf50
    "0FCC62:Skyrim.esm": "000803:" + SHELL,    # ShieldConcSelf  -> ShieldWardSelf0
}
WARD_EFFECTS = {"00014C:Skyrim.esm", "05AD61:Skyrim.esm"}


def yaml_path(folder, edid, fk):
    hexid, plugin = fk.split(":", 1)
    return os.path.join(REF, *folder.split("/"), "Spells", f"{edid} - {hexid}_{plugin}.yaml")


def load(path):
    text = open(path, encoding="utf-8", newline="").read()
    return text, yaml.safe_load(text)


def check_against_binary(fk, data, live):
    """The YAML we copy must hold exactly what the live winner holds (cost, cast type, effects)."""
    assert data["BaseCost"] == live["baseCost"], (fk, data["BaseCost"], live["baseCost"])
    assert data["CastType"] == live["castType"], (fk, data["CastType"], live["castType"])
    effects = [(e["BaseEffect"], float(e["Data"]["Magnitude"]), int(e["Data"].get("Duration", 0))) for e in data["Effects"]]
    binary = [(e["baseEffect"], float(e["magnitude"]), int(e["duration"])) for e in live["effects"]]
    assert effects == binary, (fk, effects, binary)


def main():
    winners = json.load(open(os.path.join(HERE, "winners.json"), encoding="utf-8"))
    chains, live = winners["chains"], winners["spells"]

    ranks = []
    for fk, edid in RANKS:
        assert chains[fk][-1] == SHELL, (fk, chains[fk])
        _, base = load(yaml_path("base/Skyrim", edid, fk))
        _, shell = load(yaml_path("mods/WardsShellVariantEnderal", edid, fk))
        check_against_binary(fk, shell, live[fk])
        durations = {int(e["Data"]["Duration"]) for e in shell["Effects"]}
        assert len(durations) == 1, (fk, durations)
        assert shell["CastType"] == "FireAndForget" and base["CastType"] == "Concentration", fk
        ranks.append({
            "fk": fk, "edid": edid,
            "baseMagnitude": float(base["Effects"][0]["Data"]["Magnitude"]),
            "mult": shell["BaseCost"] / base["BaseCost"],
            "duration": durations.pop(),
            "chargeTime": shell["ChargeTime"],
        })

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for fk, edid, winner, folder in NPC_WARDS:
        assert chains[fk] and chains[fk][-1] == winner, (fk, chains[fk], winner)
        src = yaml_path(folder, edid, fk)
        text, data = load(src)
        assert data["FormKey"] == fk and data["EditorID"] == edid, src
        check_against_binary(fk, data, live[fk])
        assert data["CastType"] == "Concentration", fk
        effects = data["Effects"]
        assert {e["BaseEffect"] for e in effects} <= set(EFFECT_SWAP), (fk, effects)
        ward = [float(e["Data"]["Magnitude"]) for e in effects if e["BaseEffect"] in WARD_EFFECTS]
        assert len(ward) == 1, (fk, effects)
        rank = min(ranks, key=lambda r: (abs(r["baseMagnitude"] - ward[0]), r["baseMagnitude"]))
        cost = int(data["BaseCost"] * rank["mult"] + 0.5)

        nl = "\r\n" if "\r\n" in text else "\n"
        new = text
        for old_line, new_line in [
            (f"BaseCost: {data['BaseCost']}{nl}", f"BaseCost: {cost}{nl}"),
            (f"CastType: Concentration{nl}", f"ChargeTime: {rank['chargeTime']}{nl}CastType: FireAndForget{nl}"),
        ]:
            assert new.count(old_line) == 1, (fk, old_line)
            new = new.replace(old_line, new_line)
        assert "ChargeTime" not in text and "Duration:" not in text, fk
        for old_fk, new_fk in EFFECT_SWAP.items():
            n = sum(1 for e in effects if e["BaseEffect"] == old_fk)
            assert new.count(f"- BaseEffect: {old_fk}{nl}") == n, (fk, old_fk)
            new = new.replace(f"- BaseEffect: {old_fk}{nl}", f"- BaseEffect: {new_fk}{nl}")
        lines = new.split(nl)
        out_lines = []
        for line in lines:
            out_lines.append(line)
            if line.startswith("    Magnitude: "):
                out_lines.append(f"    Duration: {rank['duration']}")
        assert len(out_lines) == len(lines) + len(effects), fk
        new = nl.join(out_lines)

        check = yaml.safe_load(new)
        assert check["CastType"] == "FireAndForget" and check["BaseCost"] == cost, fk
        assert [e["BaseEffect"] for e in check["Effects"]] == [EFFECT_SWAP[e["BaseEffect"]] for e in effects], fk
        assert [e["Data"]["Magnitude"] for e in check["Effects"]] == [e["Data"]["Magnitude"] for e in effects], fk
        assert all(e["Data"]["Duration"] == rank["duration"] for e in check["Effects"]), fk
        open(os.path.join(OUT, os.path.basename(src)), "w", encoding="utf-8", newline="").write(new)
        print(f"{fk:42} {edid:26} ward {ward[0]:>5g} ~ {rank['edid']:20} cost {data['BaseCost']}/s -> {cost}, "
              f"{rank['duration']} s")
    print(f"wrote {len(NPC_WARDS)} spells to {OUT}")


if __name__ == "__main__":
    main()
