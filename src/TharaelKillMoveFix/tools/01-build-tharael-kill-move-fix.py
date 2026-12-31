"""Zenderal - Tharael Kill Move Fix: Tharael beheads Brother Sorrow again at the end of Dark Corners of Our Mind.

Forgotten Stories' FS_NQR05 (0438D2), scene FS_NQR05_SC19_FatherStory 02A070, phase 32 OnStart: SureAI's
_00E_FS_NQR05_Functions.killLetho has Tharael say "NO!" and PlayIdleWithTarget(pa_KillMoveDualWieldDecap 0F46A0)
on Letho (Brother Sorrow, 01C902). The paired event pa_KillMoveDWDecap lives in 1hm_behavior: it is only taken
while Tharael has one-handed weapons out. SureAI's own DebugKillLetho and StartSC19_02 call TharaelEquipDaggers
first; killLetho does not. In a player's video (2026-12-09) the kill move never played: Tharael stood inside
Letho, who stayed on his feet through the rest of the scene.

This copies SureAI's script (ScriptsEnderal.zip 2.1.4.4) and swaps killLetho's PlayIdleWithTarget for ZP_KillLetho
(daggers equipped and drawn, kill move, one retry, logged) and adds ZP_EnsureLethoDead before the death sound
(Letho killed by Tharael if he still stands), plus fix_body.psc.txt (no new properties). Checks as
EventualityWeaponFix: SureAI's source rebuilds to the shipped .pex; the fork keeps every string and property.

Usage (repo root): python src/TharaelKillMoveFix/tools/01-build-tharael-kill-move-fix.py
"""
import json
import os
import re
import struct
import subprocess
import sys
import tempfile

import lz4.frame

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT_SRC = os.path.join(HERE, "..", "Scripts", "source")
OUT_PEX = os.path.join(HERE, "..", "Scripts", "compiled")
TOOLS = json.load(open(os.path.join(REPO, ".claude", "config", "tools.json"), encoding="utf-8-sig"))
SRC = TOOLS["papyrusSource"]["enderal"]
DATA = os.path.join(TOOLS["gameRoot"], "Data")
SCRIPT = "_00E_FS_NQR05_Functions"
BSAS = ("E - Misc.bsa", "E - Update.bsa", "Enderal - Forgotten Stories.bsa", "Skyrim - Misc.bsa")

OLD_IDLE = b"\tFS_NQR05_TharaelREF.PlayIdleWithTarget(pa_2HMKillMoveDualWieldDecap, FS_NQR03_LethoREF)"
NEW_IDLE = b"\t; ZP: daggers drawn, kill move, retry (Tharael Kill Move Fix)\n\tZP_KillLetho()"
OLD_SOUND = b"\t_00E_FS_NQR05_BrotherSorrowDeathM.Play(FS_NQR03_LethoREF)"
NEW_SOUND = b"\t; ZP: never leave Letho standing (Tharael Kill Move Fix)\n\tZP_EnsureLethoDead()\n" + OLD_SOUND
FIX = open(os.path.join(HERE, "fix_body.psc.txt"), encoding="ascii").read()


def bsa_file(bsa, want):
    """Bytes of one file from an SSE v105 BSA, or None."""
    f = open(bsa, "rb")
    _, ver, _, aflags, nfold, _, _, lfile, _ = struct.unpack("<4sIIIIIIII", f.read(36))
    folders = [struct.unpack("<QIIQ", f.read(24)) for _ in range(nfold)]
    recs = []
    for _, cnt, _, _ in folders:
        n = f.read(1)[0]
        name = f.read(n)[:-1].decode("cp1252")
        for _ in range(cnt):
            _, size, off = struct.unpack("<QII", f.read(16))
            recs.append((name, size, off))
    names = f.read(lfile).split(b"\0")
    for (folder, size, off), name in zip(recs, names):
        if (folder + "\\" + name.decode("cp1252")).lower() != want.lower():
            continue
        comp = bool(aflags & 4) ^ bool(size & 0x40000000)
        f.seek(off)
        data = f.read(size & 0x3FFFFFFF)
        if aflags & 0x100:
            data = data[1 + data[0]:]
        return lz4.frame.decompress(data[4:]) if comp else data
    return None


def pex_strings(data):
    i = 16
    for _ in range(3):
        i += 2 + struct.unpack_from(">H", data, i)[0]
    n = struct.unpack_from(">H", data, i)[0]
    i += 2
    out = []
    for _ in range(n):
        ln = struct.unpack_from(">H", data, i)[0]
        out.append(data[i + 2:i + 2 + ln].decode("latin1"))
        i += 2 + ln
    return out


def normal(strings):
    return {s.lower() for s in strings if not s.startswith("::temp")}


TYPE_NAMES = {"float", "int", "bool", "string"}
PROPERTY = re.compile(rb"(?im)^\s*[\w\[\]]+\s+Property\s+(\w+)")


def compile_one(psc, outdir, imports):
    # The compiler resolves the script by NAME through -i, first wins: without psc's own folder first it
    # silently compiles SureAI's copy of the same name from the Enderal source tree (it did, 2026-11-14).
    imports = os.path.dirname(os.path.abspath(psc)) + ";" + imports
    r = subprocess.run([TOOLS["papyrusCompiler"], psc, "-f=" + TOOLS.get("papyrusFlags", "TESV_Papyrus_Flags.flg"),
                        "-i=" + imports, "-o=" + outdir, "-op"], capture_output=True, text=True)
    assert "1 succeeded" in r.stdout, r.stdout + r.stderr
    return open(os.path.join(outdir, os.path.splitext(os.path.basename(psc))[0] + ".pex"), "rb").read()


def main():
    os.makedirs(OUT_SRC, exist_ok=True)
    os.makedirs(OUT_PEX, exist_ok=True)
    imports = ";".join([SRC, TOOLS["papyrusSource"]["skse"], TOOLS["papyrusSource"]["vanilla"]] + TOOLS.get("importDirs", []))
    raw = open(os.path.join(SRC, SCRIPT.lower() + ".psc"), "rb").read()
    assert re.match(rb"(?i)\s*scriptname\s+" + SCRIPT.encode(), raw), "not SureAI's script"
    assert b"ZP_" not in raw, "already forked"

    shipped = None
    for b in BSAS:
        p = os.path.join(DATA, b)
        if os.path.isfile(p):
            shipped = bsa_file(p, "scripts\\" + SCRIPT.lower() + ".pex")
            if shipped:
                print(f"  shipped .pex from {b}")
                break
    assert shipped, "not found in Enderal's BSAs"
    a = normal(pex_strings(shipped))

    with tempfile.TemporaryDirectory() as tmp:
        orig = os.path.join(tmp, SCRIPT + ".psc")
        open(orig, "wb").write(raw)
        rebuilt = normal(pex_strings(compile_one(orig, tmp, imports)))
    drift = (a - rebuilt) - TYPE_NAMES
    assert not drift and not (rebuilt - a), ("SureAI's source differs from the shipped .pex", sorted(drift)[:8], sorted(rebuilt - a)[:8])
    print(f"  SureAI's source rebuilds to the shipped .pex ({len(a)} strings)")

    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    new = raw
    for old, add in ((OLD_IDLE, NEW_IDLE), (OLD_SOUND, NEW_SOUND)):
        old, add = old.replace(b"\n", nl), add.replace(b"\n", nl)
        assert new.count(old) == 1, ("hook not found exactly once", old)
        new = new.replace(old, add)
    new = new.rstrip(b"\r\n") + nl + FIX.replace("\r\n", "\n").replace("\n", nl.decode()).encode("ascii")
    props_old, props_new = PROPERTY.findall(raw), PROPERTY.findall(new)
    assert props_old == props_new, "the fork must declare exactly SureAI's properties"
    dst = os.path.join(OUT_SRC, SCRIPT + ".psc")
    open(dst, "wb").write(new)
    ours = normal(pex_strings(compile_one(dst, OUT_PEX, imports)))
    lost = (a - ours) - TYPE_NAMES
    assert not lost, ("the fork lost shipped strings", sorted(lost)[:8])
    added = ours - a
    assert {"zp_killletho", "zp_ensurelethodead", "zp_log"} <= added, "the fix is not in the .pex"
    assert any("[zp tharael kill move]" in s for s in added), "the log lines are not in the .pex"
    print(f"  fork compiled: all shipped strings kept, {len(props_new)} properties as SureAI's, +{len(ours - a)} strings")
    print(f"  -> {os.path.relpath(dst, REPO)}")
    print(f"  -> {os.path.relpath(os.path.join(OUT_PEX, SCRIPT + '.pex'), REPO)}")


if __name__ == "__main__":
    sys.exit(main())
