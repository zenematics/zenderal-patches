"""Generate the resistance-depletion quest and compile its script -- never hand-edit the quest file this writes.

Curator (2026-12-08): "make it so resistances deplete but a small percentage per hit from said element / magic. so if
you have 75% fire resistance and you get hit by a firebolt, your resistance is dropped to 70, let it drop in 5% for
single cast spells. for channeled spells have it drop by 1% per second they hit you."

The player only. ZMP_ResistDepletion (0x808) is a start-game quest whose player alias runs ZMP_ResistDepletionScript:
OnMagicEffectApply on the player reads each landing effect's own resistance (SKSE MagicEffect.GetResistance: FireResist,
FrostResist, ElectricResist, MagicResist), its casting type (fire-and-forget = 5 points a cast, concentration = 1 point a
second of contact) and its delivery (contact = enchanted weapons, creature claws and bites, ground hazards: not counted,
the three share that delivery and cannot be told apart at runtime). The rest of the rules, and why, are in the script's
comments and arch-docs/patches/MagicPatches.md.

Writes only Quests/ZMP_ResistDepletion - 000808_Zenderal - Magic Patches.esp.yaml and Scripts/compiled/
ZMP_ResistDepletionScript.pex, so it is independent of the other steps' order. Masters: Skyrim.esm (PlayerRef), present.
"""
import json
import os
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PATCH = os.path.join(ROOT, "src", "MagicPatches")
ESP = os.path.join(PATCH, "MagicPatchesESP")
SCRIPT = "ZMP_ResistDepletionScript"
PSC = os.path.join(PATCH, "Scripts", "source", SCRIPT + ".psc")
PEX_DIR = os.path.join(PATCH, "Scripts", "compiled")
PLUGIN = "Zenderal - Magic Patches.esp"
QUEST_ID = "000808"
QUEST_EDID = "ZMP_ResistDepletion"
CRLF = "\r\n"

with open(os.path.join(ROOT, ".claude", "config", "tools.json"), encoding="utf-8") as f:
    TOOLS = json.load(f)

QUEST = [
    f"FormKey: {QUEST_ID}:{PLUGIN}",
    f"EditorID: {QUEST_EDID}",
    "VirtualMachineAdapter:",
    "  FileName: ''",
    "  Aliases:",
    "  - Property:",
    "      Name: ''",
    f"      Object: {QUEST_ID}:{PLUGIN}",
    "      Alias: 0",
    "    Scripts:",
    f"    - Name: {SCRIPT}",
    "      Properties:",
    "      - MutagenObjectType: ScriptObjectProperty",
    "        Name: PlayerRef",
    "        Object: 000014:Skyrim.esm",
    "Flags:",
    "- StartGameEnabled",
    "- RunOnce",
    "NextAliasID: 1",
    "Aliases:",
    "- Name: PlayerAlias",
    "  Flags: []",
    "  ForcedReference: 000014:Skyrim.esm",
    "  VoiceTypes: Null",
    "",
]


def write_quest():
    folder = os.path.join(ESP, "Quests")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{QUEST_EDID} - {QUEST_ID}_{PLUGIN}.yaml")
    clash = [n for n in os.listdir(folder) if n.endswith(f"{QUEST_ID}_{PLUGIN}.yaml") and n != os.path.basename(path)]
    assert not clash, f"FormID {QUEST_ID} already taken: {clash}"
    text = CRLF.join(QUEST)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("wrote", os.path.relpath(path, ROOT))


def compile_script():
    src = TOOLS["papyrusSource"]
    # First wins: our own folder, then Enderal's tree (55 names shadow vanilla's), SKSE, vanilla, frameworks.
    imports = ";".join([os.path.dirname(PSC), src["enderal"], src["skse"], src["vanilla"]] + TOOLS.get("importDirs", []))
    with tempfile.TemporaryDirectory() as out:
        r = subprocess.run([TOOLS["papyrusCompiler"], PSC, "-f=" + TOOLS.get("papyrusFlags", "TESV_Papyrus_Flags.flg"),
                            "-i=" + imports, "-o=" + out, "-op"], capture_output=True, text=True)
        assert "1 succeeded" in r.stdout, r.stdout + r.stderr
        with open(os.path.join(out, SCRIPT + ".pex"), "rb") as f:
            pex = f.read()
    for needle in (b"ElectricResist", b"fPlayerMaxResistance", b"[ZMP resist]"):
        assert needle in pex, f"compiled script lacks {needle!r}: wrong source compiled?"
    os.makedirs(PEX_DIR, exist_ok=True)
    with open(os.path.join(PEX_DIR, SCRIPT + ".pex"), "wb") as f:
        f.write(pex)
    print("compiled", SCRIPT + ".pex", len(pex), "bytes")


if __name__ == "__main__":
    write_quest()
    compile_script()
