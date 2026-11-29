r"""Write Zenderal - Settings' QuickLootIE.json: QuickLoot IE's own config + Enderal's quest containers blacklisted.

Report (GreaseLord + 2 players, 2026-11-24/25): Forgotten Stories' "Cuthbert's Legacy" (FS_NQ07 01CA09) stalled after
digging up Maxus' belongings; `setstage FS_NQ07 320` moved it on. The dirt mound (_00E_FS_NQ07_TreasureMound 024A7D)
runs _00E_FS_NQ07_ErdhaufenScript: BlockActivation(), and OnActivate opens the container and moves 310 -> 320. QuickLoot
IE shows a container's loot when you look at it and takes items without the container's OnActivate, so the stage never
moves. QuickLoot's own config ships a containerBlacklist for exactly this ("Gunjar ... must be interacted with directly
to progress the intro quest"); a blacklisted container opens the vanilla menu, which runs the script.

Scanned 2026-11-28: of Enderal's 17 scripts that BlockActivation and set a stage/objective in OnActivate, two sit on
containers: the FS mound (base) and the main quest's MQ06 chest ref 03BE55 (_00E_MQ06_ChestScript: MQ06 27 -> 28 and
30 -> 31 on activation; base _00E_MQ05Container 03BE54). The NQ09 casket (0C91E0) advances on OnHit, not activation:
left alone.

Copies QuickLoot IE's JSON text verbatim (comments kept) and appends entries to containerBlacklist. Asserted: each
entry lands once. Rerun after a QuickLoot IE update.
"""
import json
import os
import re

MODS = "E:/Zenderal/mods"
SRC = os.path.join(MODS, "QuickLoot IE", "SKSE", "Plugins", "QuickLootIE.json")
OUT = os.path.join(MODS, "Zenderal - Settings", "SKSE", "Plugins", "QuickLootIE.json")
ADD = [
    ("Enderal - Forgotten Stories.esm|024A7D", "Cuthbert's Legacy: the dirt mound moves FS_NQ07 310 -> 320 on activation"),
    ("Skyrim.esm|03BE55", "Main quest: MQ06's chest moves the quest 27 -> 28 and 30 -> 31 on activation"),
]


def main():
    text = open(SRC, encoding="utf-8").read()
    m = re.search(r'"containerBlacklist"\s*:\s*\[(.*?)\n(\s*)\]', text, re.S)
    assert m, "containerBlacklist not found"
    body, indent = m.group(1), m.group(2)
    item_indent = indent + "\t"
    for key, _ in ADD:
        assert key.lower() not in body.lower(), f"already blacklisted upstream: {key}"
    new_body = body.rstrip()
    if not new_body.rstrip().endswith(","):
        new_body += ","
    for i, (key, why) in enumerate(ADD):
        new_body += f"\n{item_indent}// Zenderal: {why}\n{item_indent}\"{key}\"" + ("," if i < len(ADD) - 1 else "")
    new = text[:m.start(1)] + new_body + text[m.end(1):]
    stripped = re.sub(r"^\s*//.*$", "", new, flags=re.M)
    data = json.loads(stripped)
    for key, _ in ADD:
        assert data["containerBlacklist"].count(key) == 1, key
    if os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == new:
        print("unchanged:", OUT)
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="").write(new)
    print(f"wrote {OUT}: {len(data['containerBlacklist'])} blacklisted containers")


if __name__ == "__main__":
    main()
