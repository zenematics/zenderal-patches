r"""The guild's knotwork on Vel'dun's two knotwork movies, as Knotwork ID 46.

The Pathless Hand is Zenderal's own, so its piece is not in Enderal Knotworks (IDs 37-45, enderal-mods repo). This
takes the two movies that mod's Vel'dun patch ships and adds one piece to each: interface/jelidity/knotwork.swf
(the journal) and its copy under InfinityUI (the compass quest list, with a black outline). The tracing, placing
and checking code is enderal-mods' own (src/EnderalKnotworks/tools/02-build-veldun-knotwork.py), imported and
pointed at one piece; that repo is only read. The build fails if anything but frame 46 changes.
SKSE/Plugins/Knotwork/zenderal-pathless-hand.ini gives the quests the ID.

A third file, interface/questjournal.swf, is the quest page of Quest Journal Overhaul - Enderal Conversion's Vel'dun UI
patch (enderal-mods' src/QuestJournalOverhaul/tools/07). That page stores where each piece starts, measured when it is
built, and knows only a shorter placeholder on 46: the hand would sit 27 px too far left, its arrow cut off. So the
page is built again here from the journal movie above. The Misc Objectives screen also moves from Q and X, which
open Wheeler over the journal in Zenderal (curator, 2026-12-31), to N and the left stick click. Nothing else in the page
may differ. The
backdrop must reach past 16:9 (enderal-mods' 07 since 2027-01-01), and the build fails if it does not. It
is an overwrite: that patch stays as its Nexus download.

Source: art/knotwork-veldun.svg (gitignored: its arrow and right end are Vel'dun's art, by Nithog; keep a copy)
        <enderal-mods>/src/EnderalKnotworks/veldun/interface (gitignored there: run its 02 first), and
        QJO's 02 and 07 there for the page
Output: src/PathlessHand/knotwork/interface (gitignored: Nithog's and Jelidity's files with our pieces added).
        Install it in "Zenderal - Patch Collection", above Enderal Knotworks' and Quest Journal
        Overhaul's Vel'dun UI patches (Nexus Enderal SE 1229 and 1238). Rebuild after every update of either mod.
Run:    py -I src/PathlessHand/tools/05-build-knotwork.py [path to enderal-mods, default: beside this repo]
Needs what enderal-mods' 02 needs: Java, its tools.json "ffdec", and the numpy, pillow, potracer, svgelements packages.
"""
import hashlib
import importlib.util
import pathlib
import re
import sys
import tempfile

LABEL, ID = "PathlessHand", 46
# the Misc Objectives key and gamepad button: (old, new, how often) in the page's script. gotoAndStop's numbers are the
# icons' frames in skyui/buttonArtDD.swf: scan code 16 = Q, 49 = N; 278 = X, 272 = left stick click
MISC_KEY = [("details.code == 81 ", "details.code == 78 ", 2),
            ("NavigationCode.GAMEPAD_X)", "NavigationCode.GAMEPAD_L3)", 2),
            ("this.showMiscButton.gotoAndStop(16);", "this.showMiscButton.gotoAndStop(49);", 1),
            ("this.showMiscButton.gotoAndStop(278);", "this.showMiscButton.gotoAndStop(272);", 1)]
MOD = pathlib.Path(__file__).resolve().parents[1]
REPO = MOD.parents[1]


def load(name, path):
    if not path.is_file():
        sys.exit(f"FAIL: no {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def page_script(ek, cfg, swf, tmp):
    """{script: its lines}, without bare member declarations: FFDec lists a different set of them on every export."""
    ek.ffdec(cfg, "-export", "script", str(tmp), str(swf))
    return {p.relative_to(tmp).as_posix(): [v for v in p.read_text(encoding="utf-8").splitlines() if not re.fullmatch(r"\s*var \w+;", v)]
            for p in tmp.rglob("*.as")}


def move_misc_key(q, script):
    for a, b, n in MISC_KEY:
        if script.count(a) != n or b in script:
            q.die(f"the Misc Objectives key is not where it was: {a}")
        script = script.replace(a, b)
    return script


def build_page(ek, enderal, journal, out):
    """The Vel'dun quest page, its positions measured from our journal movie."""
    q = load("veldun_page", enderal / "src" / "QuestJournalOverhaul" / "tools" / "07-build-veldun.py")
    stock = q.OUT / "questjournal.swf"
    cfg = q.tools("modsDir", "gameDataDir")
    q.KNOTWORKS, q.OUT = journal, out
    sys.modules["swfpatch"].REPO = REPO  # it prints the output's path relative to this
    menu_script = q.menu_script
    q.menu_script = lambda t, place: move_misc_key(q, menu_script(t, place))
    q.build_menu(cfg)
    with tempfile.TemporaryDirectory(prefix="ph-page-") as tmp:
        a, b = (page_script(ek, cfg, f, pathlib.Path(tmp) / n) for f, n in ((stock, "a"), (out / stock.name, "b")))
    if a.keys() != b.keys() or any(len(a[k]) != len(b[k]) for k in a):
        ek.die(f"the scripts differ from {stock} by more than positions: re-run QJO's 07?")
    # Vel'dun's "expanded" backdrop must reach past the 1280 px stage, or screens wider than 16:9 see it cut off
    if sum("var strips = [[-" in line for lines in b.values() for line in lines) != 1:
        ek.die("the page cuts the backdrop at the stage's edge: update enderal-mods and re-run QJO's 07")
    diff = [(k, x, y) for k in a for x, y in zip(a[k], b[k], strict=True) if x != y]
    keys = [d for d in diff if "details.code ==" in d[1] or "showMiscButton" in d[1]]
    rest = [d for d in diff if d not in keys]
    if len(keys) != 4 or len(rest) != 1:
        ek.die(f"{len(diff)} script lines differ from {stock}, expected the key's four and the positions: re-run QJO's 07?")
    x, y = (re.search(r"\[(.+)\]", v)[1].split(",") for v in rest[0][1:])
    if [i + 1 for i, (m, n) in enumerate(zip(x, y, strict=True)) if m != n] != [ID]:
        ek.die(f"positions besides {ID}'s changed")
    print(f"    {ID} starts at x {y[ID - 1]} on the quest page (placeholder: {x[ID - 1]})")
    for _, old, new in keys:
        print(f"    - {old.strip()[:100]}\n    + {new.strip()[:100]}")


def main():
    enderal = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else REPO.parent / "enderal-mods").resolve()
    script = enderal / "src" / "EnderalKnotworks" / "tools" / "02-build-veldun-knotwork.py"
    sys.dont_write_bytecode = True
    ek = load("veldun_knotwork", script)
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
    build_page(ek, enderal, journal, out)


if __name__ == "__main__":
    main()
