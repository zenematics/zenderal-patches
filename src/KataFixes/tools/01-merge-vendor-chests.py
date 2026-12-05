#!/usr/bin/env python3
"""Merge the contested magic-vendor chests for Zenderal - Kata Fixes.esp.

Three mods add stock to the same three merchant chests and the last loader wins whole:
KataPUMBSpellPack (15 staves), xxOpenSpells (4 books), and the EGO SE Emberlord patch
(5 entries). Whatever the current load order makes the raw winner, the list's intended
resolution is EGO's BALANCE plus everyone's CONTENT:

  - EGO's record is the base. The Emberlord patch masters EGO and its Funkentanz record
    is exactly EGO's 79 entries plus its own 5 (verified 2026-10-14), so EGO is the
    lineage every overrider agrees on.
  - Each loser's OWN additions are re-appended. An addition is an Items entry whose
    FormKey suffix is the loser's own plugin - the same definition an xEdit conflict
    view would use.

HISTORY (base): until 2026-10-14 the base was EGO SE - Leveling Redone's record (its
trims cut Funkentanz 79 -> 62, Torius 128 -> 108, Tarhutie 80 -> 68). Leveling Redone
was removed from the list, so its trims went with it and EGO's record is the base again.
Do NOT re-master Leveling Redone: the plugin would then fail to load without it.

This plugin loads after every one of them, so the merge wins regardless of how the
upstream order shuffles - it moved once already (2026-08-20, the Kata block jumped
above Leveling Redone) without changing what the correct merged record is.

HISTORY: until 2026-08-27 this merged SEVEN chests, because Apocalypse - Magic of
Skyrim overrode six of them directly (160 tomes). Its v1.2.0 Enderal Patch moved all
vendor stock into Enderal's <Merchant>_CustomMerchandise hook lists and no longer
touches any container, so its four exclusive chests (Milbert 127928, Maxus 022BF2,
Barnabas 13824A, Ora 0F9320) are uncontested again and their overrides were DELETED -
keeping them would have double-stocked the tomes (chest entries + hook entries). The
CURATION stage (Apocalypse's 15 novice tomes copied to Tarhutie) went with it: the
hooks now sell every tome deterministically at exactly one shop, and upstream moved
the whole Apprentice tier to Tarhutie in Riverville, which covers the original
level-1-player rationale.

Chest 0465BB (_00E_Test_Container_Weapons) is deliberately NOT touched: it is a TEST
container players never see, and its winner (the EGO - KataPUMB Spell Package patch)
can keep its 5-stave version.

Inputs: the serialized reference trees (regenerate with /spriggit-decompile-reference):
  reference/mods/EGO                 (Enderal SE - Gameplay Overhaul.esp - the balance base)
  reference/mods/KataPUMB            (KataPUMBSpellPack.esp)
  reference/mods/xxOpenSpells       (xxOpenSpells.esp)
  reference/mods/KataEmberlord       (EGO SE - KataPUMB Spells - Emberlord sells all spells.esp)

Output: src/KataFixes/KataFixesESP/Containers/*.yaml. Asserts every count.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
REF = os.path.join(ROOT, "reference", "mods")
OUT = os.path.join(ROOT, "src", "KataFixes", "KataFixesESP", "Containers")

WINNER_TREE = os.path.join("EGO", "esp")    # the EGO tree keeps the plugin under esp/

# chest hex -> [(loser tree, loser plugin name, expected addition count)]
MERGES = {
    "102AD5": [  # _00E_Merchant_CCFunkentanz - Emberlord & Fireflash, Ark
        ("KataPUMB", "KataPUMBSpellPack.esp", 15),
        ("xxOpenSpells", "xxOpenSpells.esp", 4),
        ("KataEmberlord", "EGO SE - KataPUMB Spells - Emberlord sells all spells.esp", 5),
    ],
    "118050": [  # _00E_Merchant_STTurious - Torius, Sun Temple
        ("KataPUMB", "KataPUMBSpellPack.esp", 15),
    ],
    "05BCD6": [  # _00E_Merchant_FlusshaimTarhutieContainer - Tarhutie, Riverville
        ("KataPUMB", "KataPUMBSpellPack.esp", 15),
    ],
}

# Chests this plugin used to override and MUST NOT any more (see HISTORY above). The
# generator deletes a stale output file for these and fails if one reappears upstream.
RETIRED = {
    "127928": "_00E_Merchant_CCMilbert",
    "022BF2": "_00E_Merchant_MaxusTabbakus02",
    "13824A": "_00E_Merchant_UC_Barnabas",
    "0F9320": "_00E_Merchant_CCSteinschlag",
}

# Curated stock: chest hex -> [(source tree, source chest hex, selector name, expected count)].
# Unlike MERGES these entries were never in the destination chest under any plugin - we are
# choosing to sell them there. Empty since 2026-08-27 (see HISTORY above); the machinery
# stays because it is the shape a future list decision would use.
CURATION = {}

# Entries taken OUT of a chest: chest hex -> {FormKey: why}. Curator 2026-12-05: Torius sells Elementalism only
# (plus Triumvirate's tome bundles, which reach him through his CustomMerchandise hook 0302FE). His tomes now come from
# Magic Patches' ZP_Torius_ElementalismTomes, hung on that hook (Magic Patches tools/19), so the shared trader lists,
# Mark/Return and EGO's Mystical list leave his chest. The other merchants keep them.
DROP = {
    "118050": {
        "118209:Skyrim.esm": "_00ETraderSpellBooksLevelA", "11820A:Skyrim.esm": "_00ETraderSpellBooksLevelB",
        "1376C8:Skyrim.esm": "_00ETraderSpellBooksLevelC", "14479B:Skyrim.esm": "_00ETraderSpellBooksLevelD",
        "15100E:Skyrim.esm": "_00E_SpellBookTeleportMark", "15100F:Skyrim.esm": "_00E_SpellBookTeleportReturn",
        "01EC56:Enderal - Forgotten Stories.esm": "_00E_FS_MysticalSpellBooks",
    },
    # Curator 2026-12-05: Gabrielle sells Mentalism only (Magic Patches tools/20's ZP_Gabrielle_MentalismTomes, on her
    # hook 0302D5). Out: the shared trader lists, EGO's Mystical list and the Emberlord patch's five sell-all lists
    # (restored additions, dropped after the merge). Mark/Return (she is their only merchant), the xxOpenSpells books
    # (Ondusi's Key) and the hook stay.
    "102AD5": {
        "118209:Skyrim.esm": "_00ETraderSpellBooksLevelA", "11820A:Skyrim.esm": "_00ETraderSpellBooksLevelB",
        "1376C8:Skyrim.esm": "_00ETraderSpellBooksLevelC", "14479B:Skyrim.esm": "_00ETraderSpellBooksLevelD",
        "01EC56:Enderal - Forgotten Stories.esm": "_00E_FS_MysticalSpellBooks",
        "000800:EGO SE - KataPUMB Spells - Emberlord sells all spells.esp": "_00ETraderSpellBooksLevelAUSEALL",
        "000801:EGO SE - KataPUMB Spells - Emberlord sells all spells.esp": "_00ETraderSpellBooksLevelBUSEALL",
        "000802:EGO SE - KataPUMB Spells - Emberlord sells all spells.esp": "_00ETraderSpellBooksLevelCUSEALL",
        "000805:EGO SE - KataPUMB Spells - Emberlord sells all spells.esp": "_00E_FS_MysticalSpellBooksUSEALLLevel",
        "000806:EGO SE - KataPUMB Spells - Emberlord sells all spells.esp": "_00ETraderSpellBooksLevelDUSEALLLevel",
    },
}

ENTRY_RE = re.compile(
    r"- Item:\r?\n    Item: ([0-9A-Fa-f]{6}:[^\r\n]+)\r?\n(?:    Count: [^\r\n]+\r?\n)?")

SELECTORS = {}


def find_chest(tree, hexid):
    d = os.path.join(REF, tree, "Containers")
    if not os.path.isdir(d):
        sys.exit(f"missing reference tree: {d} - run /spriggit-decompile-reference")
    for fn in os.listdir(d):
        if f" - {hexid}_Skyrim.esm.yaml" in fn:
            return os.path.join(d, fn)
    sys.exit(f"chest {hexid} not found in {tree}")


def entries(text):
    """[(full entry block, formkey)] for every Items entry."""
    return [(m.group(0), m.group(1)) for m in ENTRY_RE.finditer(text)]


def main():
    os.makedirs(OUT, exist_ok=True)

    # Guard the HISTORY invariant: the Apocalypse Enderal Patch must stay out of the chest
    # war. If a future version overrides containers again, this merge table is stale.
    apo_containers = os.path.join(REF, "Apocalypse", "Containers")
    if os.path.isdir(apo_containers):
        overridden = [fn for fn in os.listdir(apo_containers)
                      if not fn.endswith("_Apocalypse - Magic of Skyrim.esp.yaml")]
        if overridden:
            sys.exit("reference/mods/Apocalypse overrides foreign Containers again - it "
                     "re-entered the chest war; re-derive MERGES (and check for double-stock "
                     f"vs its hooks): {overridden}")

    # Retired chests: their overrides double-stock now. Delete stale output.
    for hexid, editorid in RETIRED.items():
        stale = [fn for fn in os.listdir(OUT) if f" - {hexid}_Skyrim.esm.yaml" in fn]
        for fn in stale:
            os.remove(os.path.join(OUT, fn))
            print(f"{hexid}: removed retired override {fn}")

    for hexid, losers in MERGES.items():
        wpath = find_chest(WINNER_TREE, hexid)
        wtext = open(wpath, encoding="utf-8", newline="").read()
        wentries = entries(wtext)
        if not wentries:
            sys.exit(f"{hexid}: no Items parsed from winner - regex/shape drift")
        have = {fk for _, fk in wentries}

        additions = []
        for tree, plugin, expect in losers:
            ltext = open(find_chest(tree, hexid), encoding="utf-8", newline="").read()
            adds = [(block, fk) for block, fk in entries(ltext)
                    if fk.endswith(":" + plugin) and fk not in have]
            if len(adds) != expect:
                sys.exit(f"{hexid}: expected {expect} additions from {plugin}, found {len(adds)}"
                         " - load order or mod version changed, re-derive the table")
            additions.extend(adds)
        restored = len(additions)

        for tree, src_hex, selector, expect in CURATION.get(hexid, []):
            wanted = SELECTORS[selector]()
            stext = open(find_chest(tree, src_hex), encoding="utf-8", newline="").read()
            adds = [(block, fk) for block, fk in entries(stext)
                    if fk in wanted and fk not in have]
            if len(adds) != expect:
                missing = sorted(wanted[fk] for fk in wanted
                                 if fk not in {f for _, f in adds} and fk not in have)
                sys.exit(f"{hexid}: expected {expect} curated entries via {selector} from"
                         f" {tree}/{src_hex}, found {len(adds)} - not sourced: {missing}")
            additions.extend(adds)
        curated = len(additions) - restored

        drop = DROP.get(hexid, {})
        gone = [(b, fk) for b, fk in wentries if fk in drop]
        gone_adds = [(b, fk) for b, fk in additions if fk in drop]
        additions = [(b, fk) for b, fk in additions if fk not in drop]
        gone = gone + gone_adds
        if len(gone) != len(drop):
            sys.exit(f"{hexid}: expected to drop {sorted(drop.values())}, found {[drop[fk] for _, fk in gone]}")
        for blk, fk in gone:
            if (blk, fk) in gone_adds:
                continue                                    # never appended
            assert wtext.count(blk) == 1, blk
            wtext = wtext.replace(blk, "")
        wentries = [(b, fk) for b, fk in wentries if fk not in drop]

        # append after the last existing entry, preserving the winner's record otherwise
        last_block = wentries[-1][0]
        idx = wtext.rindex(last_block) + len(last_block)
        merged = wtext[:idx] + "".join(b for b, _ in additions) + wtext[idx:]

        out_n = len(entries(merged))
        want = len(wentries) + len(additions)
        if out_n != want:
            sys.exit(f"{hexid}: merged entry count {out_n} != expected {want}")
        if len({fk for _, fk in entries(merged)}) != out_n:
            sys.exit(f"{hexid}: duplicate Items entry in merged record")

        dst = os.path.join(OUT, os.path.basename(wpath))
        with open(dst, "w", encoding="utf-8", newline="") as f:
            f.write(merged)
        print(f"{hexid}: {len(wentries)} winner entries ({len(gone)} dropped) + {restored} restored"
              f" + {curated} curated -> {out_n}"
              f"  ({os.path.basename(wpath).split(' - ')[0]})")
    print("done - rebuild with build/build.ps1")


if __name__ == "__main__":
    main()
