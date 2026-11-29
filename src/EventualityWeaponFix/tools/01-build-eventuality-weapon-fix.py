"""Zenderal - Eventuality Weapon Fix: no free weapon from A Drop in an Ocean's death vision.

Forgotten Stories' A Drop in an Ocean (FS_NQ01 0438AB), second eventuality (scene FS_NQ01_SC04_Cloister_03):
SureAI's _00E_FS_NQ01_Functions.StartSC04 places a copy of the player and gives it a copy of every worn armour
piece and both equipped weapons; SpawnArcherAndKillPlayer kills it with arrows. A dying actor drops the weapons in
its hands as new (FF) references, and StopSC04 deletes only the copy, so the player could pick up a duplicate of
whatever they had equipped (player reports 2026-11-28).

This copies SureAI's _00E_FS_NQ01_Functions (ScriptsEnderal.zip 2.1.4.4) and adds three calls (StartSC04 remembers
the given weapons/shield, SpawnArcherAndKillPlayer blocks activation of their dropped references for 3 s after the
kill, StopSC04 deletes them before the copy) plus the code in fix_body.psc.txt (non-property variables only), then:
- compiles SureAI's unmodified source and checks its strings against the game's shipped .pex (no source drift);
- compiles the fork and checks it keeps every shipped string and declares the same properties.
Needs powerofthree's Papyrus Extender (FindAllReferencesOfFormType).

Usage (repo root): python src/EventualityWeaponFix/tools/01-build-eventuality-weapon-fix.py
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
SCRIPT = "_00E_FS_NQ01_Functions"
BSAS = ("E - Misc.bsa", "E - Update.bsa", "Enderal - Forgotten Stories.bsa", "Skyrim - Misc.bsa")

HOOKS = [
    (b"\tWeapon Right = PlayerREF.GetEquippedWeapon(false) as Weapon\r\n",
     b"\t; ZP: remember what the copy gets (Eventuality Weapon Fix)\r\n\tZP_Remember(Left, Right, Shield)\r\n"),
    (b"\tSC04_PlayerCopy.KillEssential(SC04_PlayerCopy)\r\n",
     b"\t; ZP: the dead copy drops its weapons; nobody may pick them up (Eventuality Weapon Fix)\r\n\tZP_LockDropped()\r\n"),
]
STOP_OLD = b"\tSC04_PlayerCopy.Delete()\r\n"
STOP_NEW = b"\t; ZP: delete the weapons the dead copy dropped (Eventuality Weapon Fix)\r\n\tZP_DeleteDropped()\r\n"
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

    new = raw
    for old, add in HOOKS:
        assert new.count(old) == 1, ("hook not found exactly once", old)
        new = new.replace(old, old + add)
    assert new.count(STOP_OLD) == 1, "StopSC04 is not as expected"
    new = new.replace(STOP_OLD, STOP_NEW + STOP_OLD)
    new = new.rstrip(b"\r\n") + b"\r\n" + FIX.replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii")
    props_old, props_new = PROPERTY.findall(raw), PROPERTY.findall(new)
    assert props_old == props_new, "the fork must declare exactly SureAI's properties"
    dst = os.path.join(OUT_SRC, SCRIPT + ".psc")
    open(dst, "wb").write(new)
    ours = normal(pex_strings(compile_one(dst, OUT_PEX, imports)))
    lost = (a - ours) - TYPE_NAMES
    assert not lost, ("the fork lost shipped strings", sorted(lost)[:8])
    added = ours - a
    assert {"zp_remember", "zp_lockdropped", "zp_deletedropped"} <= added, "the fix is not in the .pex"
    assert any("[zp eventuality weapons]" in s for s in added), "the log lines are not in the .pex"
    print(f"  fork compiled: all shipped strings kept, {len(props_new)} properties as SureAI's, +{len(ours - a)} strings")
    print(f"  -> {os.path.relpath(dst, REPO)}")
    print(f"  -> {os.path.relpath(os.path.join(OUT_PEX, SCRIPT + '.pex'), REPO)}")


if __name__ == "__main__":
    sys.exit(main())
