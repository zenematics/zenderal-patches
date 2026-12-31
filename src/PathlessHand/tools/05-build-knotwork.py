r"""The guild's knotwork on Vel'dun's two knotwork movies, as Knotwork ID 46.

The Pathless Hand is Zenderal's own, so its piece is not in Enderal Knotworks (IDs 37-45, enderal-mods repo). This
takes the two movies that mod's Vel'dun patch ships and adds one piece to each: interface/jelidity/knotwork.swf
(the journal) and its copy under InfinityUI (the compass quest list, with a black outline). The tracing, placing
and checking code is enderal-mods' own (src/EnderalKnotworks/tools/02-build-veldun-knotwork.py), imported and
pointed at one piece; that repo is only read. The build fails if anything but frame 46 changes.
SKSE/Plugins/Knotwork/zenderal-pathless-hand.ini gives the quests the ID.

Source: art/knotwork-veldun.svg (gitignored: its arrow and right end are Vel'dun's art, by Nithog; keep a copy)
        <enderal-mods>/src/EnderalKnotworks/veldun/interface (gitignored there: run its 02 first)
Output: src/PathlessHand/knotwork/interface (gitignored: Nithog's and Jelidity's files with our pieces added).
        Install it so that it wins over "Enderal Knotworks - Vel'dun UI Patch". Rebuild after every update of that mod.
Run:    py -I src/PathlessHand/tools/05-build-knotwork.py [path to enderal-mods, default: beside this repo]
Needs what enderal-mods' 02 needs: Java, its tools.json "ffdec", and the numpy, pillow, potracer, svgelements packages.
"""
import hashlib
import importlib.util
import pathlib
import sys
import tempfile

LABEL, ID = "PathlessHand", 46
MOD = pathlib.Path(__file__).resolve().parents[1]
REPO = MOD.parents[1]


def main():
    enderal = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else REPO.parent / "enderal-mods").resolve()
    script = enderal / "src" / "EnderalKnotworks" / "tools" / "02-build-veldun-knotwork.py"
    if not script.is_file():
        sys.exit(f"FAIL: no {script}")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("veldun_knotwork", script)
    ek = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ek)
    if ID in ek.IDS.values():
        ek.die(f"Enderal Knotworks uses ID {ID} now: pick a free one here and in zenderal-pathless-hand.ini")
    ek.LABELS, ek.IDS, ek.REPO = [LABEL], {LABEL: ID}, REPO
    ek.knot.GREY = ek.COLOUR  # the tracer's fill, which outlined() turns black
    ek.pin_source = lambda src, _: print(f"    from {src.parent.parent.name}/{src.name} "
                                         f"{hashlib.sha256(src.read_bytes()).hexdigest()[:12]}")
    cfg = ek.tools()
    piece = ek.redrawn(MOD / "art" / "knotwork-veldun.svg")
    print(f"    {ID} {LABEL}: box {piece[1]}")
    out = MOD / "knotwork" / "interface"
    journal = out / "jelidity" / "knotwork.swf"
    with tempfile.TemporaryDirectory(prefix="ph-knot-") as tmp:
        tmp = pathlib.Path(tmp)
        ek.build(cfg, ek.SWF, None, journal, [piece], {ek.COLOUR}, tmp / "journal")
        ek.ffdec(cfg, "-zoom", str(ek.ZOOM), "-format", "sprite:png", "-selectid", ek.SPRITE, "-export", "sprite",
                 str(tmp / "png"), str(journal))
        png = [p for p in (tmp / "png").rglob("*.png") if p.stem == str(ID)]
        if len(png) != 1:
            ek.die(f"frame {ID} did not render")
        ek.build(cfg, ek.HUD_SWF, None, out / ek.HUD, [ek.outlined(png[0], *piece)], {ek.COLOUR, "#000000"},
                 tmp / "compass")


if __name__ == "__main__":
    main()
