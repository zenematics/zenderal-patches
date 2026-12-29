"""Generate the enemy-frost-Stamina overrides -- never hand-edit the files this writes.

Curator (2026-12-08): "in general turn down the amount of stamina enemies drain from you with frost by 75%" -
"its so aggressive at the moment, 1 frost spell just renders you useless".

Every frost damage effect in the list is a DualValueModifier on Health with Stamina as the second actor value, and
SecondActorValueWeight (1, or 2 on the wisps' bite, the Ice Elemental's fist and the trap Ice Storm) says how much
Stamina goes per point of Health. The survey (arch-docs/magic/data, 2026-12-08: 95 winning frost effects with a Stamina
second value; which of their 166 spells enemies get was read from the NPC records and leveled spell lists of Skyrim.esm,
FS, EGO, Kata and Apocalypse) gives three kinds of record:

(A) ENEMY_EFFECTS - effects only enemy-side spells use (the NPC* and _xxE_Spell*_NPC spells, the wisps, the Ice
    Elemental, the frost traps, MQ07a's battlemage, FS's NPC Wall of Frost): the winner's record with the weight x FACTOR.
    Three of them (Skyrim's FrostDamageConcAimed / FFAimed / FFAimedArea) are shared with ONE player spell each
    (_01E_Frostbite, _01E_Eispfeil, the Chaos Rune talent) and the player's Ice Spike scroll and frost staffs, so
(P) PLAYER_COPIES + REPOINT - those three get a verbatim copy at full weight (new records 0x800-0x802) and the player's
    spell, scroll and staff enchantments are re-pointed at the copy. A staff in an enemy's hand keeps the full drain.
(C) NPC_COPIES + CONDITIONED - five player-rank spells (_10E/_38E_Eispfeil, _32E_Frostbite, _34E_Frostwind,
    _28E_SpellWallOfFrost) are also handed to NPCs (eight records: MQ07a's battlemage, MQ12b's harbor arcanist, MQ16's
    Echo boss, Bentelor, Sabat Dunkelhand, Kata's summonable lich; EGO's XionElementalSpell_30 lists give every level-30
    elemental mage the Wall of Frost). The same record serves both sides, so each gets its damage effect twice: the
    original gated on the caster being the player (GetIsID Player 000007 run on Target - in a spell's effect conditions
    Target is the caster, the gun hit spell's gates proved it) and a HideInUI copy at FACTOR gated on the caster not
    being the player (new records 0x803-0x807). A follower or summon casting the player's own rank drains the reduced
    amount; none in the list does.

Left alone, and why (arch-docs/patches/MagicPatches.md has the list): Apocalypse's _NPC frost spells (no NPC record or
leveled list in the load order hands them out: Apocalypse's distribution is dead in Enderal), Kata's frost spells
(player-only), the frost HAZARDS (HazardFrostDamageFFContact serves the player's Wall of Frost and Diamond Wall as much
as an enemy's), weapon enchantments (EnchFrostDamageFFContact x2 is every frost weapon's, the player's included), the
trap Ice Spike effect (shared with the Owl Bow's ice rain), the dragon frost breath (no list NPC in the scanned plugins
carries it; Prophecy's Centurion does), and every player-only effect.

Reads the winners from reference/ (Skyrim.esm, FS, EGO); writes only MagicEffects/, Spells/, Scrolls/ and
ObjectEffects/ files no other step writes, so it is independent of the other steps' order. Masters needed: Skyrim.esm,
Enderal - Forgotten Stories.esm, Enderal SE - Gameplay Overhaul.esp (all present).
"""
import glob
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
REF = {
    "Skyrim": os.path.join(ROOT, "reference", "base", "Skyrim"),
    "FS": os.path.join(ROOT, "reference", "base", "EnderalFS"),
    "EGO": os.path.join(ROOT, "reference", "mods", "EGO - Enderal Gameplay Overhaul"),
}
OUT = os.path.join(ROOT, "src", "MagicPatches", "MagicPatchesESP")
PLUGIN = "Zenderal - Magic Patches.esp"
FACTOR = 0.25
PLAYER_BASE = "000007:Skyrim.esm"   # Player, the player's own NPC_ record

# (A) the winner's record with SecondActorValueWeight x FACTOR
ENEMY_EFFECTS = [
    ("Skyrim", "FrostDamageConcAimed - 013CAA_Skyrim.esm"),       # NPCFrostbite*, _xxE_SpellIceBreath_NPC*, the wisps' breath
    ("Skyrim", "FrostDamageFFAimed - 01CEA2_Skyrim.esm"),         # NPCIceSpike*, _xxE_SpellIceSpike_NPC*
    ("Skyrim", "FrostDamageFFAimedArea - 01CEA3_Skyrim.esm"),     # NPCIceStorm*, _xxE_SpellFrostwind_NPC*, the wisp's storm
    ("Skyrim", "WispFrostConcShortRange - 0F117F_Skyrim.esm"),
    ("Skyrim", "WispIceVolleyEffect - 0EFC60_Skyrim.esm"),        # weight 2
    ("Skyrim", "crAtronachFrostDamageFFContact - 078C11_Skyrim.esm"),   # the Ice Elemental's fist, weight 2
    ("Skyrim", "TrapFrostDamageConcAimed - 101930_Skyrim.esm"),
    ("Skyrim", "TrapFrostDamageFFAimedArea - 10192E_Skyrim.esm"),       # weight 2
    ("Skyrim", "_00E_MQ07a_MageFrostME - 10A6F4_Skyrim.esm"),
    ("Skyrim", "_00E_MQ07a_MageFrostStorm - 10A6F8_Skyrim.esm"),        # weight 1.3
    ("FS", "BarrierFrostConcAimed0 - 0101A2_Enderal - Forgotten Stories.esm"),   # _28E_SpellWallOfFrost_NPC
    ("EGO", "crFrostDamageConcAimedElemental - 001DCE_Enderal SE - Gameplay Overhaul.esp"),  # the Ice Elemental's cloak
    ("EGO", "crWispMelee - 001F4D_Enderal SE - Gameplay Overhaul.esp"),                      # weight 2
]

# (P) verbatim copies at full weight for the player's own records
PLAYER_COPIES = {
    "013CAA:Skyrim.esm": (0x800, "ZMP_FrostDamageConcAimed_Player", "Skyrim", "FrostDamageConcAimed - 013CAA_Skyrim.esm"),
    "01CEA2:Skyrim.esm": (0x801, "ZMP_FrostDamageFFAimed_Player", "Skyrim", "FrostDamageFFAimed - 01CEA2_Skyrim.esm"),
    "01CEA3:Skyrim.esm": (0x802, "ZMP_FrostDamageFFAimedArea_Player", "Skyrim", "FrostDamageFFAimedArea - 01CEA3_Skyrim.esm"),
}
REPOINT = [  # (winner tree, folder, file stem, the shared effect it uses)
    ("EGO", "Spells", "_01E_Frostbite - 015A82_Skyrim.esm", "013CAA:Skyrim.esm"),
    ("EGO", "Spells", "_01E_Eispfeil - 067294_Skyrim.esm", "01CEA2:Skyrim.esm"),
    ("Skyrim", "Spells", "_00E_A2_ChaosruneExplosionSP - 0EEE75_Skyrim.esm", "01CEA3:Skyrim.esm"),
    ("EGO", "Scrolls", "01E_RolleEispfeil - 01D18D_Skyrim.esm", "01CEA2:Skyrim.esm"),
    ("EGO", "ObjectEffects", "StaffEnchFrostbite - 029B5B_Skyrim.esm", "013CAA:Skyrim.esm"),
    ("EGO", "ObjectEffects", "StaffEnchIceSpike - 04DED7_Skyrim.esm", "01CEA2:Skyrim.esm"),
    ("EGO", "ObjectEffects", "StaffEnchIceSpike40 - 001CF1_Enderal SE - Gameplay Overhaul.esp", "01CEA2:Skyrim.esm"),
    ("EGO", "ObjectEffects", "StaffEnchIceStorm - 029B5A_Skyrim.esm", "01CEA3:Skyrim.esm"),
    ("EGO", "ObjectEffects", "StaffEnchIceStorm2 - 001F47_Enderal SE - Gameplay Overhaul.esp", "01CEA3:Skyrim.esm"),
]

# (C) HideInUI copies at FACTOR for the enemy's casts of a player-rank spell
NPC_COPIES = {
    "144775:Skyrim.esm": (0x803, "ZMP_FrostDamageFFAimed25_NPC", "Skyrim", "FrostDamageFFAimed25 - 144775_Skyrim.esm"),
    "144783:Skyrim.esm": (0x804, "ZMP_FrostDamageConcAimed50_NPC", "Skyrim", "FrostDamageConcAimed50 - 144783_Skyrim.esm"),
    "144780:Skyrim.esm": (0x805, "ZMP_FrostDamageFFAimedArea75_NPC", "Skyrim", "FrostDamageFFAimedArea75 - 144780_Skyrim.esm"),
    "10F7F0:Skyrim.esm": (0x806, "ZMP_FrostDamageFFAimed75_NPC", "Skyrim", "FrostDamageFFAimed75 - 10F7F0_Skyrim.esm"),
    "08F3F7:Skyrim.esm": (0x807, "ZMP_BarrierFrostConcAimed75_NPC", "EGO", "BarrierFrostConcAimed75 - 08F3F7_Skyrim.esm"),
}
CONDITIONED = [  # (winner tree, file stem, the effect to gate and copy) - all EGO's records
    ("EGO", "_10E_Eispfeil - 08564F_Skyrim.esm", "144775:Skyrim.esm"),
    ("EGO", "_32E_Frostbite - 12E12B_Skyrim.esm", "144783:Skyrim.esm"),
    ("EGO", "_34E_Frostwind - 12E15F_Skyrim.esm", "144780:Skyrim.esm"),
    ("EGO", "_38E_Eispfeil - 12E143_Skyrim.esm", "10F7F0:Skyrim.esm"),
    ("EGO", "_28E_SpellWallOfFrost - 14479D_Skyrim.esm", "08F3F7:Skyrim.esm"),
]


def read(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def newline(text):
    return "\r\n" if "\r\n" in text else "\n"


def ref_path(tree, folder, stem):
    path = os.path.join(REF[tree], folder, stem + ".yaml")
    assert os.path.isfile(path), path
    return path


def record_key(text):
    first = text.split(newline(text), 1)[0]
    assert first.startswith("FormKey: "), first
    return first[len("FormKey: "):]


def assert_frost_stamina(text, stem):
    assert "SecondActorValue: Stamina" in text, stem
    assert "ResistValue: ResistFrost" in text or "- 01CEAE:Skyrim.esm" in text, stem   # MagicDamageFrost


def scale_weight(text, stem):
    m = re.findall(r"^SecondActorValueWeight: ([0-9.]+)\r?$", text, re.M)   # CRLF files: $ alone never matches
    assert len(m) == 1, (stem, m)
    old = float(m[0])
    new = "%g" % (old * FACTOR)
    out = text.replace("SecondActorValueWeight: " + m[0], "SecondActorValueWeight: " + new)
    assert out.count("SecondActorValueWeight: " + new) == 1, stem
    return out, old, float(new)


def recopy(text, new_id, edid):
    nl = newline(text)
    lines = text.split(nl)
    assert lines[0].startswith("FormKey: ") and lines[1].startswith("EditorID: "), lines[:2]
    lines[0] = "FormKey: %06X:%s" % (new_id, PLUGIN)
    lines[1] = "EditorID: " + edid
    return nl.join(lines)


def hide_in_ui(text, stem):
    nl = newline(text)
    lines = text.split(nl)
    i = lines.index("Flags:")
    assert lines[i + 1].startswith("- "), (stem, lines[i + 1])
    if "- HideInUI" not in lines[i + 1:i + 20]:
        lines.insert(i + 1, "- HideInUI")
    return nl.join(lines)


def repoint(text, old_key, new_key, stem):
    old = "- BaseEffect: " + old_key
    assert text.count(old) == 1, (stem, text.count(old))
    return text.replace(old, "- BaseEffect: " + new_key)


def caster_condition(value):
    """Spell effect conditions: Target is the caster. GetIsID Player == value."""
    return ["  Conditions:",
            "  - MutagenObjectType: ConditionFloat",
            "    Data:",
            "      MutagenObjectType: GetIsIDConditionData",
            "      RunOnType: Target",
            "      Object: " + PLAYER_BASE,
            "    ComparisonValue: %d" % value]


def conditioned(text, old_key, copy_key, stem):
    nl = newline(text)
    lines = text.split(nl)
    hits = [i for i, l in enumerate(lines) if l == "- BaseEffect: " + old_key]
    assert len(hits) == 1, (stem, hits)
    i = hits[0]
    j = i + 1
    while j < len(lines) and lines[j].startswith("  "):
        j += 1
    block = lines[i:j]
    assert any(l == "  Data:" for l in block) and not any(l.startswith("  Conditions") for l in block), (stem, block)
    full = block + caster_condition(1)
    reduced = ["- BaseEffect: " + copy_key] + block[1:] + caster_condition(0)
    lines[i:j] = full + reduced
    return nl.join(lines)


def main():
    outputs = {}   # path -> text, written only once everything is computed and checked
    summary = []

    def plan(folder, stem, text):
        path = os.path.join(OUT, folder, stem + ".yaml")
        assert path not in outputs, path
        outputs[path] = text

    for tree, stem in ENEMY_EFFECTS:
        text = read(ref_path(tree, "MagicEffects", stem))
        assert_frost_stamina(text, stem)
        text, old, new = scale_weight(text, stem)
        plan("MagicEffects", stem, text)
        summary.append("  x%g  %-46s weight %g -> %g" % (FACTOR, stem.split(" - ")[0], old, new))

    for key, (new_id, edid, tree, stem) in PLAYER_COPIES.items():
        text = read(ref_path(tree, "MagicEffects", stem))
        assert record_key(text) == key, (key, stem)
        assert_frost_stamina(text, stem)
        plan("MagicEffects", "%s - %06X_%s" % (edid, new_id, PLUGIN), recopy(text, new_id, edid))
        summary.append("  copy %-45s = %s, full weight (the player's)" % (edid, stem.split(" - ")[0]))

    for tree, folder, stem, key in REPOINT:
        text = read(ref_path(tree, folder, stem))
        new_id, edid = PLAYER_COPIES[key][0], PLAYER_COPIES[key][1]
        plan(folder, stem, repoint(text, key, "%06X:%s" % (new_id, PLUGIN), stem))
        summary.append("  re-point %-10s %-40s %s -> %s" % (folder, stem.split(" - ")[0], key.split(":")[0], edid))

    for key, (new_id, edid, tree, stem) in NPC_COPIES.items():
        text = read(ref_path(tree, "MagicEffects", stem))
        assert record_key(text) == key, (key, stem)
        assert_frost_stamina(text, stem)
        text, old, new = scale_weight(text, stem)
        text = hide_in_ui(recopy(text, new_id, edid), stem)
        plan("MagicEffects", "%s - %06X_%s" % (edid, new_id, PLUGIN), text)
        summary.append("  copy %-45s = %s x%g (HideInUI), weight %g -> %g" % (edid, stem.split(" - ")[0], FACTOR, old, new))

    for tree, stem, key in CONDITIONED:
        text = read(ref_path(tree, "Spells", stem))
        new_id, edid = NPC_COPIES[key][0], NPC_COPIES[key][1]
        plan("Spells", stem, conditioned(text, key, "%06X:%s" % (new_id, PLUGIN), stem))
        summary.append("  gate     %-40s %s for the player, %s for anyone else" % (stem.split(" - ")[0], key.split(":")[0], edid))

    # no other step may own an override we write; our own earlier output is fine to replace
    for path in outputs:
        if os.path.exists(path):
            old = read(path)
            assert "ZMP_Frost" in old or "ZMP_Barrier" in old or "SecondActorValueWeight" in old, path
    # every effect our spell/scroll/enchantment overrides name exists somewhere we can see
    known = set()
    for tree in REF.values():
        for f in glob.glob(os.path.join(tree, "MagicEffects", "*.yaml")):
            known.add(os.path.basename(f).split(" - ", 1)[1][:-5].replace("_", ":", 1))
    for f in glob.glob(os.path.join(OUT, "MagicEffects", "*.yaml")):
        known.add(os.path.basename(f).split(" - ", 1)[1][:-5].replace("_", ":", 1))
    for path, text in outputs.items():
        if os.path.basename(os.path.dirname(path)) == "MagicEffects":
            known.add(os.path.basename(path).split(" - ", 1)[1][:-5].replace("_", ":", 1))
    for path, text in outputs.items():
        if os.path.basename(os.path.dirname(path)) != "MagicEffects":
            for key in re.findall(r"^- BaseEffect: (.+?)\r?$", text, re.M):
                assert key in known, (path, key)

    for path, text in outputs.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(text.encode("utf-8"))
    print("enemy frost Stamina x%g: %d files written" % (FACTOR, len(outputs)))
    print("\n".join(summary))


if __name__ == "__main__":
    main()
