r"""Generate the Pretty Fine Boots Fix plugin YAML -- never hand-edit its ArmorAddons/.

Report (curator, 2026-11-21): men in Fine Clothes 02 (FineClothesOutfit02withGloves 0F871A, e.g. the Ark tavern's
Tavern Customer 137871) had no shins. Pretty Enderal Clothing's boots addon FineBoots02AA 0CEE81 claims Feet + Calves,
because Pretty's boots for this outfit are knee-high (mesh z 0..31, partition 38), so the game hides the calf section of
Pretty's trousers (FineClothes02Torso01AA 0CEE7F, OutfitM_1). Pretty ships the women's knee boots at the addon's path
(BootsF_1), but the men's only under Clothes\FineClothes02\black\BootsM_*.nif. The addon's male path
Clothes\FineClothes02\BootsM_1.nif falls through to Tempered Skins for Males - Dressed Version's low shoes (z up to 12):
nothing draws the shins. Nothing else in the list overrides 0CEE81 (2026-11-21).

Fix: Pretty's record verbatim with the male world model pointed at Pretty's own knee boots in black\. Asserted: exactly
one line changes. Rerun after a Pretty update (re-serialize Pretty Enderal Clothing.esp into
reference/mods/PrettyEnderalClothing first).
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
NAME = "FineBoots02AA - 0CEE81_Skyrim.esm.yaml"
SRC = os.path.join(ROOT, "reference", "mods", "PrettyEnderalClothing", "ArmorAddons", NAME)
OUT = os.path.join(ROOT, "src", "PrettyFineBootsFix", "PrettyFineBootsFixESP", "ArmorAddons", NAME)
BS = chr(92)
OLD = "    File: Clothes" + BS + "FineClothes02" + BS + "BootsM_1.nif"
NEW = "    File: Clothes" + BS + "FineClothes02" + BS + "black" + BS + "BootsM_1.nif"
MESH = os.path.join("E:/Zenderal/mods/Pretty Enderal Armory/meshes/clothes/fineclothes02/black")


def main():
    text = open(SRC, encoding="utf-8", newline="").read()
    if text.count(OLD) != 1:
        raise SystemExit(f"{SRC}: expected exactly one '{OLD}'")
    assert "- Calves" in text, "Pretty's boots no longer claim Calves: recheck before shipping"
    for w in ("bootsm_0.nif", "bootsm_1.nif"):
        if not os.path.isfile(os.path.join(MESH, w)):
            raise SystemExit(f"Pretty's knee boot {w} missing in {MESH}")
    new = text.replace(OLD, NEW)
    nl = "\r\n" if "\r\n" in text else "\n"
    changed = [a for a, b in zip(text.split(nl), new.split(nl)) if a != b]
    assert len(changed) == 1, changed
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8", newline="").write(new)
    print(f"wrote {OUT}: male boots -> black{BS}BootsM_1.nif")


if __name__ == "__main__":
    main()
