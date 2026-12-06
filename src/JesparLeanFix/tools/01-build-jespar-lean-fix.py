r"""Generate the Jespar Lean Fix plugin YAML -- never hand-edit its Worldspaces/.

Player report (Puffer, 2026-11-21): "Jespar glitches into a tree during the dialogue after getting the Word of the Dead."
MQ07A's last scene (SC13, objective "Search for Jespar") sends Jespar to the lean marker MQ07a_SC13_JesparLean
(10A759, persistent, base 052FF5) 45 units from the dead pine 020915 (TreePineForest02Dead 0B927B) and plays his
final dialogue leaning on it. Vanilla's TreePineForestDead02.nif trunk reaches 36-44 units toward the marker at every
height; Happy Little Trees' replacement reaches 77 at his feet, 54 at the knees, 50 at the waist and 43 at the chest
(measured on its mesh), so he stood inside the trunk.

This plugin moves only that marker along the same line from the tree, 45 -> 62 units out (vanilla's gap to the trunk
at waist/chest height); rotation, height and everything else verbatim from base Enderal.
Headers are forwarded from the plugin before it in the Ultra load order, Zenderal - EPPI Shortcut Lever Fix.esp
(src/EppiShortcutLeverFix: WRLD from Water for Enderal CS, persistent cell from Last Watch Trapdoor Fix). Load it
directly after that plugin. Rerun after either plugin's headers change.
"""
import math
import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
WS = "Vyn - 001D3C_Skyrim.esm"
BASE = os.path.join(ROOT, "reference", "base", "Skyrim", "Worldspaces", WS, "RecordData.yaml")
PREV = os.path.join(ROOT, "src", "EppiShortcutLeverFix", "EppiShortcutLeverFixESP", "Worldspaces", WS, "RecordData.yaml")
OUT = os.path.join(ROOT, "src", "JesparLeanFix", "JesparLeanFixESP")
CRLF = "\r\n"
MARKER = "10A759:Skyrim.esm"
TREE_XY = (-61223.64, -72078.664)     # 020915 TreePineForest02Dead, cell MQ07aManorEntry, no rotation, scale 1
OLD_XY = (-61230.13, -72034.11)
NEW_DIST = 62.0


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read().replace(CRLF, "\n").replace("\n", CRLF)


def block(text, fk):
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


ref = block(read(BASE), MARKER)
assert "  EditorID: MQ07a_SC13_JesparLean" in ref and "  Base: 052FF5:Skyrim.esm" in ref, ref
pos = [i for i, l in enumerate(ref) if l.startswith("    Position: ")]
assert len(pos) == 1, ref
x, y, z = (float(v) for v in ref[pos[0]].split(":", 1)[1].split(","))
assert abs(x - OLD_XY[0]) < 0.01 and abs(y - OLD_XY[1]) < 0.01, (x, y)
dx, dy = x - TREE_XY[0], y - TREE_XY[1]
d = math.hypot(dx, dy)
assert abs(d - 45.1) < 0.5, d
nx, ny = TREE_XY[0] + dx / d * NEW_DIST, TREE_XY[1] + dy / d * NEW_DIST
ref[pos[0]] = f"    Position: {nx:.2f}, {ny:.2f}, {ref[pos[0]].split(',')[2].strip()}"
ref = [l.replace("Rotation: 0, -0, ", "Rotation: 0, 0, ") for l in ref]  # Spriggit writes -0 as 0

prev = read(PREV)
head = prev[: prev.index(CRLF + "  Persistent:" + CRLF)] + CRLF
trail = "  MajorFlags:" + CRLF + "  - Persistent" + CRLF + "  - 0x40000" + CRLF
assert prev.endswith(trail), "persistent cell flags moved in the EPPI lever fix's YAML"
wrld = head + "  Persistent:" + CRLF + CRLF.join("  " + l for l in ref) + CRLF + trail

if os.path.isdir(os.path.join(OUT, "Worldspaces")):
    shutil.rmtree(os.path.join(OUT, "Worldspaces"))
path = os.path.join(OUT, "Worldspaces", WS, "RecordData.yaml")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8", newline="") as f:
    f.write(wrld)
print(f"{MARKER}: {x:.2f}, {y:.2f} -> {nx:.2f}, {ny:.2f} ({d:.1f} -> {NEW_DIST:.0f} from the tree)")
