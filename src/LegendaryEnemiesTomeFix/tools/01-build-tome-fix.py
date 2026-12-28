r"""Generate the Legendary Enemies Tome Fix plugin YAML -- never hand-edit its LeveledItems/.

Report (Puffer, 2026-11-17): a minotaur in the Old Tunnel (AlterStollen 04D5B1) dropped "Spell Tome: Panic
(Rank II)" whose text reads "This spell is no longer used in the Gameplay Overhaul". Value 40 = base Enderal's
_09E_SpellBookPanic 137454 (EGO's Rank II tome is 137455, value 65). EGO took that tome out of every loot and trader
list; the only winning list still carrying it is Enderal Legendary Enemies Enhanced's own reward lists
LEE_RewardSpellTome_L01..L40 (000F52-000F56), built from base Enderal's tomes. They carry 52 retired-tome entries
(Fire Ball, Frostwind, Chain Lightning, Flamebite, Ice Breath, Grounding, Panic, Life Absorption, Death Breath,
Lightning Cowl, Fire Cloak, Winter Skin ranks EGO replaced). Nothing else in the list overrides these lists
(2026-11-19), and Magic Patches loads before LEE, so it cannot own them.

Second cut (2026-12-28): Master tomes that belong to one merchant or one enemy (Magic Patches' tools/24 writes them to
src/MagicPatches/tools/exclusive-tomes.json) come out too: L20, L30 and L40 dropped them. This plugin is the only owner
of the five lists, so rerun it when that file changes.

Fix: each of the five lists verbatim minus every entry whose tome is retired or exclusive. Retired = the winning BOOK (EGO, else
FS, else base) or the winning SPELL it teaches says "no longer used" (EGO's replacement text). Asserted: each list
loses at least one entry and keeps at least ten. Rerun after an LEE or EGO update (re-serialize LEE into
reference/mods/LegendaryEnemiesEnhanced first).
"""
import glob
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
REF = os.path.join(ROOT, "reference")
LEE = os.path.join(REF, "mods", "LegendaryEnemiesEnhanced", "LeveledItems")
OUT = os.path.join(ROOT, "src", "LegendaryEnemiesTomeFix", "LegendaryEnemiesTomeFixESP", "LeveledItems")
BASE = "base-2.1.4.4" if os.path.isdir(os.path.join(REF, "base-2.1.4.4")) else "base"
EGO = "mods/EGO/esp" if os.path.isdir(os.path.join(REF, "mods", "EGO", "esp")) else "mods/EGO"
BOOKS = [EGO + "/Books", BASE + "/EnderalFS/Books", BASE + "/Skyrim/Books"]
SPELLS = [EGO + "/Spells", BASE + "/EnderalFS/Spells", BASE + "/Skyrim/Spells"]
EXCLUSIVE = json.load(open(os.path.join(ROOT, "src", "MagicPatches", "tools", "exclusive-tomes.json"), encoding="utf-8"))
LISTS = ["000F52", "000F53", "000F54", "000F55", "000F56"]
MARK = "no longer used"


def winner(dirs, fid):
    for d in dirs:
        hits = glob.glob(os.path.join(REF, d, "* - %s_*.yaml" % fid))
        if hits:
            return open(hits[0], encoding="utf-8").read()
    return None


def retired(fid):
    book = winner(BOOKS, fid)
    if book is None:
        return False
    if MARK in book:
        return True
    m = re.search(r"Spell: (\w{6}):", book)
    spell = winner(SPELLS, m.group(1)) if m else None
    return bool(spell and MARK in spell)


def main():
    for d in BOOKS + SPELLS:
        assert os.path.isdir(os.path.join(REF, d)), "missing reference folder: " + d
    total, out = 0, {}
    for fid in LISTS:
        src, = glob.glob(os.path.join(LEE, "* - %s_*.yaml" % fid))
        text = open(src, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in text else "\n"
        head, sep, body = text.partition(nl + "Entries:" + nl)
        assert sep, src
        blocks = re.split(r"(?=^- Data:)", body, flags=re.M)
        assert blocks[0] == "", blocks[0][:80]
        keep, dropped = [], []
        for b in blocks[1:]:
            m = re.search(r"Reference: (\w{6}):Skyrim\.esm", b)
            assert m, b
            (dropped if retired(m.group(1)) or m.group(1) + ":Skyrim.esm" in EXCLUSIVE else keep).append(b)
        assert dropped and len(keep) >= 10, (src, len(keep), len(dropped))
        new = head + sep + "".join(keep)
        if not new.endswith(nl):
            new += nl
        out[os.path.basename(src)] = new
        total += len(dropped)
        print("%s: kept %d, dropped %d" % (os.path.basename(src)[:40], len(keep), len(dropped)))
    os.makedirs(OUT, exist_ok=True)             # every list passed its asserts: only now replace the old ones
    for old in glob.glob(os.path.join(OUT, "*.yaml")):
        os.remove(old)
    for name, new in out.items():
        open(os.path.join(OUT, name), "w", encoding="utf-8", newline="").write(new)
    print("dropped %d retired or exclusive entries" % total)


if __name__ == "__main__":
    main()
