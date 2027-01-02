"""Compile-test the patched landscape pixel shaders outside the game.

Builds tools/01's output into <work>, overlays it on a copy of Bottled Shaders' Shaders folder, and compiles
Lighting.hlsl's landscape permutations with fxc (ps_5_0), stock and patched. A permutation only counts when the STOCK
file compiles too. The defines are an approximation of the game's (read from CommunityShaders.dll's strings).

Usage: python 02-compile-test.py <empty work folder> [<MO2 root> [<only names holding this text>]]
"""
import glob
import itertools
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

WORK = os.path.abspath(sys.argv[1])
MO2 = sys.argv[2] if len(sys.argv) > 2 else "E:/Zenderal"
FXC = sorted(glob.glob("C:/Program Files (x86)/Windows Kits/10/bin/*/x64/fxc.exe"))[-1]
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = ["PSHADER", "D3DCOMPILE_DEBUG_INFO=0", "VC", "MULTI_TEXTURE", "LANDSCAPE", "NORMALS", "EXTENDED_MATERIALS",
        "EM_TERRAIN_VT", "LIGHT_LIMIT_FIX", "SCREEN_SPACE_SHADOWS", "WETNESS_EFFECTS", "TERRAIN_VARIATION",
        "DYNAMIC_CUBEMAPS", "SKYLIGHTING", "CLOUD_SHADOWS", "TERRAIN_SHADOWS", "IBL"]
SAME = " (unchanged)"
FLAGS = [["DEFERRED"], ["TRUE_PBR"], ["SNOW"], ["SHADOW_DIR", "DEFSHADOW"]]

stock, patched = os.path.join(WORK, "stock"), os.path.join(WORK, "patched")
for d in (stock, patched):
    shutil.copytree(os.path.join(MO2, "mods", "Bottled Shaders", "Shaders"), os.path.join(d, "Shaders"))
subprocess.check_call([sys.executable, os.path.join(HERE, "01-build-parallax-distance.py"), "2", MO2, patched])



def compile_one(job):
    """(instruction count or None, messages) of one tree + permutation; each job has its own output files."""
    i, root, defs, src, target, entry = job
    obj, asm = (os.path.join(WORK, "o%d.%s" % (i, e)) for e in ("pso", "asm"))
    cmd = [FXC, "/nologo", "/T", target, "/E", entry, "/O3", "/I", root, "/Fo", obj, "/Fc", asm]
    for x in defs:
        cmd += ["/D", x if "=" in x else x + "=1"]  # fxc reads "X=" as a missing value
    r = subprocess.run(cmd + [os.path.join(root, src)], capture_output=True, text=True)
    n = None
    if r.returncode == 0:
        with open(asm) as fh:
            n = re.search(r"Approximately (\d+) instruction", fh.read()).group(1)
    return n, [l for l in (r.stdout + r.stderr).splitlines() if "error" in l or "warning" in l or r.returncode][:3]


jobs, names = [], []
for on in itertools.product((0, 1), repeat=len(FLAGS)):
    names.append("+".join(f[0] for use, f in zip(on, FLAGS) if use) or "plain")
    defs = BASE + [d for use, f in zip(on, FLAGS) if use for d in f]
    for d in (stock, patched):
        jobs.append((len(jobs), os.path.join(d, "Shaders"), defs, "Lighting.hlsl", "ps_5_0", "main"))
# The other users of the terrain page files: request pass, LOD land, LOD page bake. The page bake itself must NOT change.
LOD = [x for x in BASE if x not in ("LANDSCAPE", "MULTI_TEXTURE")]
for name, defs, src, target, entry in (
        ("page requests (cs)", [], "ExtendedMaterials/TerrainVTFeedback.cs.hlsl", "cs_5_0", "main"),
        ("LOD land", LOD + ["LODLANDSCAPE", "DEFERRED"], "Lighting.hlsl", "ps_5_0", "main"),
        ("page bake" + SAME, BASE + ["EM_VT_BAKE"], "Lighting.hlsl", "ps_5_0", "TerrainVTBakePS"),
        ("page bake PBR" + SAME, BASE + ["EM_VT_BAKE", "TRUE_PBR"], "Lighting.hlsl", "ps_5_0", "TerrainVTBakePS"),
        ("LOD page bake" + SAME, [], "ExtendedMaterials/TerrainVTLodBake.ps.hlsl", "ps_5_0", "TerrainVTLodBakePS")):
    names.append(name)
    for d in (stock, patched):
        jobs.append((len(jobs), os.path.join(d, "Shaders"), defs, src, target, entry))
if len(sys.argv) > 3:  # only the permutations whose name holds this text
    keep = [k for k, n in enumerate(names) if sys.argv[3] in n]
    names, jobs = [names[k] for k in keep], [j for k in keep for j in jobs[2 * k:2 * k + 2]]
with ThreadPoolExecutor(4) as pool:  # 4: leaves the PC usable while the game runs
    res = list(pool.map(compile_one, jobs))

bad = tested = 0
for name, a, b in zip(names, res[::2], res[1::2]):
    print("%-40s instructions: stock %s %s  patched %s %s" % ((name,) + a + b))
    if a[0]:
        tested += 1
        bad += b[0] is None or (b[0] == a[0]) != name.endswith(SAME)  # the same count = the patched path is not compiled in
print("%d permutations comparable, %d broken by the patch" % (tested, bad))
sys.exit(bool(bad) or not tested)
