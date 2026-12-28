r"""Generate the Scarlett Night Hood Fix plugin YAML -- never hand-edit its Armors/.

Report (evLRise, 2026-11-29): the Eye of the Scarlett Night (_30E_LSet_ScarlettNightsHood 0E1F17, the hood of the Set
of the Scarlett Night) "doesn't exist in game": 0E1F17 shows as "Ancient Shrouded Cowl" with a 23% bow damage
enchantment. 0E1F17 is Skyrim's DBArmorHelmetSP. Beard Mask Fix's BeardMaskFix.esp (a Skyrim plugin; it adds the beard
slot 44 to the Dark Brotherhood cowls) overrides it with Skyrim's whole record: Skyrim's name, its Fortify Marksman
enchantment 0BE00D instead of the set's 01EB41, no _00E_ArmorSetScript (no set bonus), Skyrim's value/weight/armor.
Unresolved References Cleanup (loads last) carried that copy too; its 0E1F17 was dropped by hand (see the doc).

Fix: Enderal 2.1's record verbatim, plus Beard Mask Fix's one deliberate change, first-person flag 0x4000 (slot 44),
so a beard still hides under the hood. Asserted: exactly one line added. Load after BeardMaskFix.esp.
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
NAME = "_30E_LSet_ScarlettNightsHood - 0E1F17_Skyrim.esm.yaml"
SRC = os.path.join(ROOT, "reference", "base-2.1.4.4", "EnderalFS", "Armors", NAME)
OUT = os.path.join(ROOT, "src", "ScarlettNightHoodFix", "ScarlettNightHoodFixESP", "Armors", NAME)


def main():
    text = open(SRC, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in text else "\n"
    old = "  - Circlet" + nl + "  ActsLike44: True"
    if text.count(old) != 1:
        raise SystemExit(f"{SRC}: expected exactly one Hair/Circlet first-person block")
    for must in ("_00E_ArmorSetScript", "ObjectEffect: 01EB41:Enderal - Forgotten Stories.esm",
                 "(Set of the Scarlett Night) Eye of the Scarlett Night"):
        assert must in text, f"2.1 hood no longer has {must!r}: recheck before shipping"
    assert "010AA2" not in text, "the 2.1 record should not name the deleted Levelsystem quest"
    new = text.replace(old, "  - Circlet" + nl + "  - 0x4000" + nl + "  ActsLike44: True")
    a, b = text.split(nl), new.split(nl)
    assert len(b) == len(a) + 1 and [l for l in b if l not in a] == ["  - 0x4000"], "unexpected diff"
    # Our plugin is not Localized: Spriggit writes the English string only (what the deserialized plugin holds),
    # so the YAML says that and round-trips exactly.
    lines, out, i = new.split(nl), [], 0
    while i < len(lines):
        out.append(lines[i])
        if lines[i] in ("Name:", "Description:"):
            assert lines[i + 1] == "  TargetLanguage: English", lines[i + 1]
            out.append(lines[i + 1])
            j, english = i + 2, ""
            if j < len(lines) and lines[j] == "  Values:":
                j += 1
                while j < len(lines) and lines[j].startswith("  - Language:"):
                    if lines[j] == "  - Language: English":
                        english = lines[j + 1].split("String: ", 1)[1]
                    j += 2
                assert english, "no English name"
            out.append("  Value: " + (english or "''"))
            i = j
            continue
        i += 1
    new = nl.join(out)
    assert "Value: (Set of the Scarlett Night) Eye of the Scarlett Night" in new
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="").write(new)
    print(f"wrote {OUT}: Enderal 2.1's hood + slot 44 flag")


if __name__ == "__main__":
    main()
