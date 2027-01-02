"""Sheer Cap and Whisperweed: eating one must not paralyse the player.

EGO put AlchParalysis (073F30) FIRST on both, and eating an ingredient applies its first effect. Players who ate one
were frozen for good (reload needed), although the effect lasts 1-2 s. This copies each load-order-winning record and
adds `GetIsID Player == 0` to that first effect. Brewing still uses the effect; every other field is untouched.
Winners: Sheer Cap = EGO, Whisperweed = Immersive Replacements (both load before this plugin).
Re-serialize both mods into reference/mods before re-running after an update.
"""
import glob, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "src", "EGO21Compat", "EGO21CompatESP", "Ingredients")
REF = os.path.join(ROOT, "reference", "mods")
SOURCES = [
    (os.path.join(REF, "EGO - Enderal Gameplay Overhaul"), "04DA23", 1),
    (os.path.join(REF, "ImmersiveReplacements"), "034934", 2),
]
COND = ("  Conditions:\n"
        "  - MutagenObjectType: ConditionFloat\n"
        "    Data:\n"
        "      MutagenObjectType: GetIsIDConditionData\n"
        "      Object: 000007:Skyrim.esm\n")

os.makedirs(OUT, exist_ok=True)
for mod, fid, dur in SOURCES:
    hits = glob.glob(os.path.join(mod, "Ingredients", f"*{fid}_Skyrim.esm.yaml"))
    assert len(hits) == 1, (fid, hits)
    with open(hits[0], encoding="utf-8", newline="") as f:
        text = f.read().replace("\r\n", "\n")
    first = f"Effects:\n- BaseEffect: 073F30:Skyrim.esm\n  Data:\n    Duration: {dur}\n"
    assert text.count(first) == 1 and "Conditions:" not in text, fid
    new = text.replace(first, first + COND)
    with open(os.path.join(OUT, os.path.basename(hits[0])), "w", encoding="utf-8", newline="") as f:
        f.write(new.replace("\n", "\r\n"))
    print("wrote", os.path.basename(hits[0]))
