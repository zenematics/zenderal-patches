r"""Generate the Night Eye Shader Fix plugin YAML -- never hand-edit its Spells/ or MagicEffects/.

Report (evLRise, 2026-12-07): "Night eye doesn't really have any effect after the update. I see it in the active
effects but the brightness doesn't change."

Cause: Bottled Shaders 2.0.9 (installed 2026-12-06) brought a Night Eye feature (a port of Truly Night Eye) that
draws Night Eye itself while the player has an active effect whose base MGEF is on a list HARDCODED in
CommunityShaders.dll (NightEye::DataLoaded): 06B10C:Skyrim.esm (NightEyeEffect), one ccBGSSSE037-curios.esl effect
and Ordinator's 0BC4F8; it also resolves the vanilla Night Eye IMADs 06B108/06B10A/06B10B. Its log line:
"[NightEye] Resolved 1 listed Night Eye magic effects and 3 imagespace modifiers". The only Night Eye a player can
learn in the list is EGO's spell XionSpellNightEye 000875, whose effect is EGO's own copy XionNightEyeEffect
000876 (same magicNightEyeScript, same IMADs), not 06B10C, so the feature never switches on.

Fix: EGO's spell verbatim with its effect pointing at 06B10C, and 06B10C overridden with EGO's 000876 record
(only FormKey and EditorID kept from vanilla), so the spell keeps EGO's cost, skill, duration and text. The only
other user of 06B10C is Skyrim's unused VampireHuntersSight 0C4DE1. Asserted against the live load order: EGO is
still the last plugin defining 000875/000876 and nothing but Skyrim.esm defines 06B10C, and the installed EGO
spell still names 000876 with the YAML's cost and duration. Rerun after an EGO or Bottled Shaders update.

Usage (repo root):  python -I src/NightEyeShaderFix/tools/01-build-night-eye-fix.py
"""
import os
import re
import struct
import zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(ROOT, ".."))
EGO_REF = os.path.join(ROOT, "reference", "mods", "EGO")
ESP = os.path.join(ROOT, "src", "NightEyeShaderFix", "NightEyeShaderFixESP")
EGO = "Enderal SE - Gameplay Overhaul.esp"
SPELL = f"XionSpellNightEye - 000875_{EGO}.yaml"
EFFECT = f"XionNightEyeEffect - 000876_{EGO}.yaml"
VANILLA_FK = "06B10C:Skyrim.esm"
VANILLA_OUT = "NightEyeEffect - 06B10C_Skyrim.esm.yaml"
PROFILE = r"E:/Zenderal/profiles/Ultra"
MODS = r"E:/Zenderal/mods"
GAME_DATA = r"E:/Zenderal/Stock Game/Data"
WATCH = {f"000875:{EGO}", f"000876:{EGO}", VANILLA_FK}


def read(path):
    return open(path, encoding="utf-8", newline="").read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="").write(text)


def plugin_paths():
    mods = [l[1:].strip() for l in open(os.path.join(PROFILE, "modlist.txt"), encoding="utf-8") if l.startswith("+")]
    loc = {f.lower(): os.path.join(GAME_DATA, f) for f in os.listdir(GAME_DATA)
           if f.lower().endswith((".esm", ".esp", ".esl"))}
    for m in reversed(mods):
        d = os.path.join(MODS, m)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith((".esm", ".esp", ".esl")):
                    loc[f.lower()] = os.path.join(d, f)
    order = ["Skyrim.esm", "Update.esm", "Enderal - Forgotten Stories.esm"]
    for l in open(os.path.join(PROFILE, "plugins.txt"), encoding="utf-8"):
        l = l.strip()
        if l.startswith("*") and l[1:] not in order:
            order.append(l[1:])
    return [(p, loc[p.lower()]) for p in order if p.lower() in loc]


def records(path):
    data = open(path, "rb").read()
    hs = struct.unpack_from("<I", data, 4)[0]
    flags = struct.unpack_from("<I", data, 8)[0]
    masters = [m.decode("utf-8", "replace") for m in re.findall(rb"MAST..([^\x00]*)\x00", data[24:24 + hs])]
    me = os.path.basename(path)
    pos = 24 + hs
    while pos < len(data):
        typ = data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if typ == b"GRUP":
            if struct.unpack_from("<i", data, pos + 12)[0] == 0 and data[pos + 8:pos + 12] not in (b"SPEL", b"MGEF"):
                pos += size
                continue
            pos += 24
            continue
        rflags, fid = struct.unpack_from("<II", data, pos + 8)
        body = data[pos + 24:pos + 24 + size]
        if rflags & 0x40000:
            body = zlib.decompress(body[4:])
        idx = fid >> 24
        local = fid & (0xFFF if idx >= len(masters) and flags & 0x200 else 0xFFFFFF)
        yield "%06X:%s" % (local, masters[idx] if idx < len(masters) else me), body, masters, me
        pos += 24 + size


def subrecords(body):
    o = 0
    while o < len(body):
        t, s = body[o:o + 4], struct.unpack_from("<H", body, o + 4)[0]
        yield t, body[o + 6:o + 6 + s]
        o += 6 + s


def check_live():
    chain = {fk: [] for fk in WATCH}
    spell = None
    for name, path in plugin_paths():
        for fk, body, masters, me in records(path):
            if fk in chain:
                chain[fk].append(name)
                if fk == f"000875:{EGO}":
                    spell = (body, masters, me)
    for fk in (f"000875:{EGO}", f"000876:{EGO}"):
        assert chain[fk] and chain[fk][-1] == EGO, (fk, chain[fk])
    assert chain[VANILLA_FK] == ["Skyrim.esm"], chain[VANILLA_FK]
    body, masters, me = spell
    subs = list(subrecords(body))
    efids = [struct.unpack("<I", v)[0] for t, v in subs if t == b"EFID"]
    assert len(efids) == 1 and efids[0] & 0xFFFFFF == 0x876, efids
    cost = struct.unpack_from("<I", dict(subs)[b"SPIT"], 0)[0]
    duration = struct.unpack_from("<I", dict(subs)[b"EFIT"], 8)[0]
    return cost, duration, chain


def main():
    cost, duration, chain = check_live()
    spell = read(os.path.join(EGO_REF, "Spells", SPELL))
    assert f"BaseCost: {cost}\r\n" in spell or f"BaseCost: {cost}\n" in spell, ("EGO spell cost changed", cost)
    assert f"Duration: {duration}" in spell, ("EGO spell duration changed", duration)
    old = f"BaseEffect: 000876:{EGO}"
    assert spell.count(old) == 1, old
    write(os.path.join(ESP, "Spells", SPELL), spell.replace(old, f"BaseEffect: {VANILLA_FK}"))

    effect = read(os.path.join(EGO_REF, "MagicEffects", EFFECT))
    nl = "\r\n" if "\r\n" in effect else "\n"
    lines = effect.split(nl)
    assert lines[0] == f"FormKey: 000876:{EGO}" and lines[1] == "EditorID: XionNightEyeEffect", lines[:2]
    lines[0], lines[1] = f"FormKey: {VANILLA_FK}", "EditorID: NightEyeEffect"
    write(os.path.join(ESP, "MagicEffects", VANILLA_OUT), nl.join(lines))
    print("live chains:", chain)
    print(f"wrote spell 000875 -> {VANILLA_FK} (cost {cost}, {duration} s) and {VANILLA_FK} = EGO's 000876")


if __name__ == "__main__":
    main()
