r"""Generate the Elixir Rat Tail Fix plugin YAML -- never hand-edit its Quests/ or Books/.

Player reports (Scassy the Bulbasaur 2026-10-21, Zesty Resty 2026-11-28): Forgotten Stories' quest The Elixir
(FS_NQ05 01C82F) asks for "rat meat", and the Raw: Rat Meat in the inventory is not counted. The quest counts
SkeeverTail 03AD6F (property SkeeverTail, global _00E_FS_NQ05_SkeeverTailCountGlobal), which Enderal names Rat Meat.
Enderal Food & Harvest.esp renames 03AD6F to "Rat Tail" and gives the name "Raw: Rat Meat" to other items
(CharredSkeeverHide 052695, its own ALCH 0014E6), so the quest's words now point at the wrong item.

This plugin carries FS's quest and its recipe note (_00E_FS_NQ05_Rezept 01C84E) verbatim with only their three
English "rat meat" strings saying rat tail. No list plugin overrides either record (binary scan of Ultra, 2026-12-06).
"""
import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FS = os.path.join(ROOT, "reference", "base", "EnderalFS")
OUT = os.path.join(ROOT, "src", "ElixirRatTailFix", "ElixirRatTailFixESP")
RECORDS = {
    ("Quests", "FS_NQ05 - 01C82F_Enderal - Forgotten Stories.esm.yaml"): [
        ("String: Gather rat meat for the elixir (", "String: Gather a rat tail for the elixir ("),
    ],
    ("Books", "_00E_FS_NQ05_Rezept - 01C84E_Enderal - Forgotten Stories.esm.yaml"): [
        ("one portion of rat meat", "one rat tail"),
        ("Hack the rat meat into small pieces", "Hack the rat tail into small pieces"),
    ],
}

for (group, name), edits in RECORDS.items():
    with open(os.path.join(FS, group, name), "r", encoding="utf-8", newline="") as f:
        text = f.read()
    for old, new in edits:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{name}: '{old}' found {n} times")
        text = text.replace(old, new)
    path = os.path.join(OUT, group, name)
    if os.path.isdir(os.path.join(OUT, group)):
        shutil.rmtree(os.path.join(OUT, group))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"{group}/{name}: {len(edits)} string(s) changed")
