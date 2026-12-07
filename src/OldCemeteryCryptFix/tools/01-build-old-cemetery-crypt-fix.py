"""Generate the Old Cemetery Crypt Fix plugin YAML.

ETATU's Complex Material plugin (Enderal TAT CM Fixes.esp, "Save compatible" 0.92a) re-bases the Old
Cemetery's house shell 016A98 (cell Friedhof 001FF8, Vyn) from SStyrrsHouse 037F05 to its own static
0039C5 "SStyrrsHouse ark", whose model Architecture\\Solitude\\SStyrrsHouse ark.nif ships in no ETATU
archive. A missing mesh renders nothing, so only the crypt door 01D188 is left standing in the open.

This copies ETATU's override of 016A98 verbatim and points Base back at 037F05:Skyrim.esm. The cell and
worldspace headers are forwarded verbatim from ETATU, the last overrider of both (FS and
GargoylesInEnderal touch the cell earlier; nothing after ETATU does).

Since 2026-12-07 it also carries ETATU's hay-cover decal _00E_DecalHayCover 0C6653 without the parallax ETATU
adds (Parallax flag + ParallaxScale 1 -> 10): on the prologue ship's deck (MQP02 SC5, camera at floor level)
the straw flickered between two patterns frame to frame, with frame generation off. ETATU's Complex Material
env mask and cubemap are kept; only the Parallax flag goes and the scale is base Enderal's 1.

Reads reference/mods/ETATUCMFixes (gitignored); re-serialize it with spriggit-decompile-reference
before re-running.
"""
import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
WSNAME = "Vyn - 001D3C_Skyrim.esm"
ETATU = os.path.join(ROOT, "reference", "mods", "ETATUCMFixes", "Worldspaces", WSNAME)
OUT = os.path.join(ROOT, "src", "OldCemeteryCryptFix", "OldCemeteryCryptFixESP")
OUTWS = os.path.join(OUT, "Worldspaces", WSNAME)
SUB = ("-1, -1", "-1, -1")
CELL = "Friedhof - 001FF8_Skyrim.esm"
REF = "016A98:Skyrim.esm"
OLD_BASE = "  Base: 0039C5:Enderal TAT CM Fixes.esp"
NEW_BASE = "  Base: 037F05:Skyrim.esm"
CRLF = "\r\n"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


if os.path.isdir(os.path.join(OUT, "Worldspaces")):
    shutil.rmtree(os.path.join(OUT, "Worldspaces"))

# Worldspace header + block/sub-block scaffolding (Spriggit drops the tree without them).
write(os.path.join(OUTWS, "RecordData.yaml"), read(os.path.join(ETATU, "RecordData.yaml")))
for rel in [(SUB[0], "GroupRecordData.yaml"), (SUB[0], SUB[1], "GroupRecordData.yaml")]:
    os.makedirs(os.path.join(OUTWS, *rel[:-1]), exist_ok=True)
    shutil.copyfile(os.path.join(ETATU, *rel), os.path.join(OUTWS, *rel))

cell = read(os.path.join(ETATU, *SUB, CELL, "RecordData.yaml"))
if cell.count("  FormKey: ") != 1 or ("  FormKey: " + REF + CRLF) not in cell:
    raise SystemExit(f"ETATU's {CELL} no longer holds exactly {REF}; re-check before building")
if cell.count(OLD_BASE + CRLF) != 1:
    raise SystemExit(f"{REF}: expected ETATU's base 0039C5 once; ETATU may have fixed it - retire this patch?")
write(os.path.join(OUTWS, *SUB, CELL, "RecordData.yaml"), cell.replace(OLD_BASE + CRLF, NEW_BASE + CRLF))
print(f"wrote {REF} -> 037F05 SStyrrsHouse in", OUTWS)

# Hay-cover decal: base Enderal's record verbatim (round 3, 2026-12-07). Round 1 kept ETATU's record minus the
# Parallax flag; the straw still flickered. ETATU's Complex Material mask DecalStrawPile_m.dds carries a height map
# in its alpha (113-126 of 255), which Complex Material reads as parallax with or without the decal's flag, so the
# env mask and cubemap go too. ETATU's 4x normal map (a texture, not the record) still applies.
# Round 4: no override of the decal any more (base Enderal's flickered too); ETATU's record wins again everywhere.
OVERRIDE_HAY_DECAL = False
if os.path.isdir(os.path.join(OUT, "TextureSets")):
    shutil.rmtree(os.path.join(OUT, "TextureSets"))
if OVERRIDE_HAY_DECAL:
    HAY = "_00E_DecalHayCover - 0C6653_Skyrim.esm.yaml"
    hay = read(os.path.join(ROOT, "reference", "base", "Skyrim", "TextureSets", HAY))
    if "EnvironmentMaskOrSubsurfaceTint" in hay or "  - Parallax" in hay:
        raise SystemExit("0C6653: base Enderal's record is not the plain decal this patch expects")
    if os.path.isdir(os.path.join(OUT, "TextureSets")):
        shutil.rmtree(os.path.join(OUT, "TextureSets"))
    write(os.path.join(OUT, "TextureSets", HAY), hay)
    print("wrote 0C6653 _00E_DecalHayCover = base Enderal's record")

# Round 2 (same day) disabled the overlapping hay decals 0DB52A/0DB52C in the ship's persistent cell; the straw
# still flickered, so round 3 took it out again (the deck keeps all four decals, as SureAI placed them). The
# code is kept below, switched off, in case the overlap turns out to matter after all.
# Round 4 (same day): base Enderal's decal flickered too, so the curator asked for the straw patch to go: all four
# deck decals are disabled (the switch is on again, for every one of them).
# Round 5 (same day, curator: "its not the straw thats flickering its some paper decal underneath"): the straw is
# back as SureAI placed it, and the deck's two _00E_DecalPapers1 06C765 decals 0DB527/0DB528 are disabled instead.
# Round 6 (same day, curator: "straw flickers too, remove the straw still"): all six deck decals are disabled.
DISABLE_OVERLAPPING_DECALS = True
SHIPDIR = os.path.join(OUT, "Worldspaces", "MQP02Ship - 07731A_Skyrim.esm")
if os.path.isdir(SHIPDIR):
    shutil.rmtree(SHIPDIR)
if DISABLE_OVERLAPPING_DECALS:
    # ship, whose mesh has no straw texture: the straw is the four hay decals 0DB529-0DB52C projected onto the deck.
    # They are 116-160 units apart and each 128-164 wide, so they overlap; two alpha-blended decals on one surface,
    # drawn in an order that can change from frame to frame, show two straw patterns in turn. 0DB52A and 0DB52C
    # overlap the others; with them disabled (xEdit-style: InitiallyDisabled, enable parent = player, opposite,
    # z -30000), 0DB52B and 0DB529 are 280 units apart and cannot overlap. Nothing else in the list edits the ship's
    # worldspace, so its header and persistent cell header are base Enderal's verbatim.
    SHIPWS = "MQP02Ship - 07731A_Skyrim.esm"
    base_ws = read(os.path.join(ROOT, "reference", "base", "Skyrim", "Worldspaces", SHIPWS, "RecordData.yaml"))
    nl = CRLF if CRLF in base_ws else chr(10)
    head, rest = base_ws.split("  Persistent:" + nl, 1)
    persistent, tail = rest.rsplit(nl + "  MajorFlags:" + nl, 1)
    persistent += nl
    blocks = persistent.split("  - MutagenObjectType: ")
    picked = []
    for fk, kind in (("0DB527:Skyrim.esm", "06C765"), ("0DB528:Skyrim.esm", "06C765"), ("0DB529:Skyrim.esm", "0C6653"),
                     ("0DB52A:Skyrim.esm", "0C6653"), ("0DB52B:Skyrim.esm", "0C6653"), ("0DB52C:Skyrim.esm", "0C6653")):
        hits = [b for b in blocks if b.startswith("PlacedObject" + nl + "    FormKey: " + fk + nl)]
        if len(hits) != 1:
            raise SystemExit(f"{fk}: expected once in the ship's persistent cell, found {len(hits)}")
        b = hits[0]
        if "    Base: " + kind + ":Skyrim.esm" + nl not in b or "    MajorRecordFlagsRaw: 1024" + nl not in b:
            raise SystemExit(f"{fk}: not the hay decal record this patch expects")
        b = b.replace("    MajorRecordFlagsRaw: 1024" + nl, "    MajorRecordFlagsRaw: 3072" + nl)
        b = b.replace("    - 0x400" + nl, "    - 0x400" + nl + "    - InitiallyDisabled" + nl, 1)
        b = b.replace("    Placement:" + nl, "    EnableParent:" + nl + "      Reference: 000014:Skyrim.esm" + nl
                      + "      Flags:" + nl + "      - SetEnableStateToOppositeOfParent" + nl
                      + "      Unknown: 0x000000" + nl + "    Placement:" + nl, 1)
        pos = b.split("      Position: ", 1)[1].split(nl, 1)[0]
        x, y, _ = pos.split(", ")
        b = b.replace("      Position: " + pos + nl, f"      Position: {x}, {y}, -30000" + nl, 1)
        picked.append("  - MutagenObjectType: " + b)
    ship = head + "  Persistent:" + nl + "".join(picked) + "  MajorFlags:" + nl + tail
    shipdir = os.path.join(OUT, "Worldspaces", SHIPWS)
    write(os.path.join(shipdir, "RecordData.yaml"), ship)
    print("wrote the deck's six decals (paper 0DB527/0DB528, straw 0DB529-0DB52C) disabled in", shipdir)
