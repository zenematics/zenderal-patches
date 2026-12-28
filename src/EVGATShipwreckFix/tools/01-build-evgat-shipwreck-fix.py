r"""Generate the EVGAT Shipwreck Fix plugin YAML -- never hand-edit its Worldspaces/.

Player report (evLRise, 2026-12-01, screenshot): "EVG random marker near the Galleon Wreck" - an EVG Animated
Traversal climb prompt ("Up") and its marker hanging in the air beside the wreck on the coast (map marker 0E09EF).

EVG Animated Traversal - Enderal Addon (EVGAT_Enderal.esp) puts a climb set at about (-34730, -62580), z 258-366:
markers 000998 / 00099A, the climb trigger 000999 (persistent, Vyn's persistent cell) and the light 00099B (temporary,
cell 0052A8). They climb SureAI's ShipwreckLarge04 020F4B (base 03CCDE) 635 units away. Ships of the First Vassals
sinks that wreck to z -30000 (its way of removing it), so the set climbs nothing.

This disables all four the xEdit way (InitiallyDisabled, enable parent PlayerRef opposite, z -30000), copied verbatim
from EVGAT_Enderal.esp. Headers forwarded from the plugins before it in the Ultra load order:
  WRLD Vyn 001D3C + persistent cell 001D40 <- Zenderal - Jespar Lean Fix.esp (src/JesparLeanFix)
  CELL 0052A8                              <- EVGAT_Enderal.esp (last overrider before it; only Occlusion.esp after)
Load it directly after Zenderal - Jespar Lean Fix.esp. Rerun after either plugin's headers change.
"""
import os
import re
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
WS = "Vyn - 001D3C_Skyrim.esm"
EVGAT = os.path.join(ROOT, "reference", "mods", "EVGATEnderal", "Worldspaces", WS)
PREV = os.path.join(ROOT, "src", "JesparLeanFix", "JesparLeanFixESP", "Worldspaces", WS, "RecordData.yaml")
OUT = os.path.join(ROOT, "src", "EVGATShipwreckFix", "EVGATShipwreckFixESP")
OUTWS = os.path.join(OUT, "Worldspaces", WS)
CRLF = "\r\n"
BLOCK, SUB, CELL = "-1, -1", "-2, -2", "0052A8_Skyrim.esm"
PERSISTENT = ["000998:EVGAT_Enderal.esp", "000999:EVGAT_Enderal.esp", "00099A:EVGAT_Enderal.esp"]
TEMPORARY = ["00099B:EVGAT_Enderal.esp"]
SECTIONS = re.compile(r"^(Temporary|Persistent|NavigationMeshes|Landscape|SubCells|TopCell|MajorFlags):")


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read().replace(CRLF, "\n").replace("\n", CRLF)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def block(text, fk):
    """One '- MutagenObjectType:' list item, dedented so its fields sit at two spaces."""
    lines = text.split(CRLF)
    hits = [i for i, l in enumerate(lines) if l.strip() == "FormKey: " + fk and lines[i - 1].lstrip().startswith("- MutagenObjectType:")]
    if len(hits) != 1:
        raise SystemExit(f"{fk}: found {len(hits)} times")
    start = hits[0] - 1
    ind = lines[start][: len(lines[start]) - len(lines[start].lstrip())]
    end = start + 1
    while end < len(lines) and lines[end].startswith(ind + "  "):
        end += 1
    return [l[len(ind):] for l in lines[start:end]]


def disabled(blk, fk):
    """PerpetuumTheaterEVGATFix's xEdit-style disable; asserts each edit lands once."""
    if any("InitiallyDisabled" in l or l.startswith("  EnableParent:") for l in blk):
        raise SystemExit(f"{fk}: already disabled or enable-parented upstream")
    out = []
    n_flag = n_ep = n_z = 0
    has_flags = any(l == "  SkyrimMajorRecordFlags:" for l in blk)
    for l in blk:
        if l.startswith("  MajorRecordFlagsRaw: "):
            l = "  MajorRecordFlagsRaw: %d" % (int(l.split(":")[1]) | 0x800)
        if l == "  FormKey: " + fk and not any(x.startswith("  MajorRecordFlagsRaw:") for x in blk):
            out += [l, "  MajorRecordFlagsRaw: 2048", "  SkyrimMajorRecordFlags:", "  - InitiallyDisabled"]
            n_flag += 1
            continue
        if l.startswith("  Placement:"):
            out += ["  EnableParent:", "    Reference: 000014:Skyrim.esm", "    Flags:",
                    "    - SetEnableStateToOppositeOfParent", "    Unknown: 0x000000"]
            n_ep += 1
        m = re.match(r"^(    Position: [^,]+, [^,]+, )(.+)$", l)
        if m:
            l = m.group(1) + "-30000"
            n_z += 1
        l = l.replace("Rotation: 0, -0, ", "Rotation: 0, 0, ")
        out.append(l)
        if l == "  SkyrimMajorRecordFlags:" and has_flags:
            out.append("  - InitiallyDisabled")
            n_flag += 1
    if (n_flag, n_ep, n_z) != (1, 1, 1):
        raise SystemExit(f"{fk}: edit counts {n_flag}/{n_ep}/{n_z}, expected 1/1/1")
    return out


def header(text):
    out = []
    for line in text.split(CRLF):
        if SECTIONS.match(line):
            break
        out.append(line)
    return CRLF.join(out).rstrip(CRLF) + CRLF


evgat_top = read(os.path.join(EVGAT, "RecordData.yaml"))
pers = []
for fk in PERSISTENT:
    pers += ["  " + l for l in disabled(block(evgat_top, fk), fk)]

prev = read(PREV)
head = prev[: prev.index(CRLF + "  Persistent:" + CRLF)] + CRLF
trail = "  MajorFlags:" + CRLF + "  - Persistent" + CRLF + "  - 0x40000" + CRLF
assert prev.endswith(trail), "persistent cell flags moved in the Jespar Lean Fix's YAML"
wrld = head + "  Persistent:" + CRLF + CRLF.join(pers) + CRLF + trail

cell_src = read(os.path.join(EVGAT, BLOCK, SUB, CELL, "RecordData.yaml"))
temp = []
for fk in TEMPORARY:
    temp += disabled(block(cell_src, fk), fk)
cell = header(cell_src) + "Temporary:" + CRLF + CRLF.join(temp) + CRLF

if os.path.isdir(os.path.join(OUT, "Worldspaces")):
    shutil.rmtree(os.path.join(OUT, "Worldspaces"))
write(os.path.join(OUTWS, "RecordData.yaml"), wrld)
os.makedirs(os.path.join(OUTWS, BLOCK, SUB), exist_ok=True)
shutil.copyfile(os.path.join(EVGAT, BLOCK, "GroupRecordData.yaml"), os.path.join(OUTWS, BLOCK, "GroupRecordData.yaml"))
shutil.copyfile(os.path.join(EVGAT, BLOCK, SUB, "GroupRecordData.yaml"), os.path.join(OUTWS, BLOCK, SUB, "GroupRecordData.yaml"))
write(os.path.join(OUTWS, BLOCK, SUB, CELL, "RecordData.yaml"), cell)

n = sum(read(os.path.join(dp, f)).count("- InitiallyDisabled") for dp, _, fs in os.walk(OUTWS) for f in fs)
if n != 4:
    raise SystemExit(f"expected 4 disabled refs, wrote {n}")
print("wrote 4 disabled refs to", OUTWS)
