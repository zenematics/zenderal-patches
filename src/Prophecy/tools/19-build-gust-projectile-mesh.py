"""Gust's stream (Prophecy Druidic dru19, curator 2026-12-27 18:45: "a Channel spell called Gust that channel streams of wind
and rocks ... use a similar wind effect to that used on the Druid spell hand art"; 19:20: "theres no swirling gust of wind on
the Gust ability"). Built from the game's own leaf stream, the spriggan's concentration spray
(meshes\\magic\\magsprigganbugsprayprojectile.nif in Skyrim - Meshes1.bsa): a grey vapour tube (the wind), a stream of
leaf-shaped particles (the hand art's leaves, FXLeafBug.dds coloured by a gradient) and three master-particle add-on nodes
that spawn along the stream. Changes:
  - the gradients (all three shaders use GradSprigganGreen): the leaves -> gradsprigganorange (autumn leaves), the vapour
    tube and the glow -> graddirt (a dust-brown wind), not spriggan green;
  - the add-on nodes 77 (MPSDrainGreenImpact, the spriggan's green mist) -> 19 MPSPushDirtDebris01 (Unrelenting Force's flying
    dirt and rocks: the ROCKS) x2 and 21 MPSPushDust01 (its dust) - the game's own add-on indices, read from
    reference/base/Skyrim/AddonNodes;
  - build 2 (19:20): RIBBONS of wind (the hand art's streak texture, _windfx.helix) wound round the tube's axis (+Y, the
    projectile's flight), their texture racing toward the tip under lone U-offset controllers: the swirl the curator missed.
Writes meshes\\Zenderal\\Prophecy\\GustProjectile.nif into Patch Collection (not committed). The PROJ in tools/01 names it.

Usage: python 19-build-gust-projectile-mesh.py"""
import math, os, struct, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _windfx as fx  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture')); import bsa  # noqa: E402
nifse = fx.nifse

SCRATCH = os.path.join(os.environ.get('TEMP', '.'), 'zp_gust')
OUT = r'E:\Zenderal\mods\Zenderal - Patch Collection\meshes\Zenderal\Prophecy\GustProjectile.nif'
OLD_GRADIENT = b'textures\\effects\\gradients\\GradSprigganGreen.dds'
NEW_GRADIENT = b'textures\\effects\\gradients\\gradsprigganorange.dds'   # the leaves
DIRT_GRADIENT = b'textures\\effects\\gradients\\graddirt.dds'            # the vapour tube and the glow: a dust-brown wind
ADDONS = {'Mover03': 19, 'Mover04': 21, 'Mover05': 19}   # MPSPushDirtDebris01, MPSPushDust01, MPSPushDirtDebris01
OLD_ADDON = 77
# the tube (Cylinder09) runs y 0.5 -> 132 at radius 13.8
RIBBONS = (3, 17.0, 22.0, 4.0, 124.0, 1.3, 6.0, 0.5, (0.86, 0.88, 0.84), 0.75, 1.5)   # count, r0, r1, start, length, turns, width, period, rgb, alpha, mult


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    for b in glob.glob('E:/Zenderal/Stock Game/Data/Skyrim - Meshes*.bsa'):
        bsa.extract(b, 'magsprigganbugsprayprojectile.nif', SCRATCH)
    src = os.path.join(SCRATCH, 'magsprigganbugsprayprojectile.nif')
    assert os.path.exists(src), 'magsprigganbugsprayprojectile.nif not found in the stock meshes BSAs'
    n = nifse.Nif(open(src, 'rb').read())
    # 1. the gradients
    swapped = 0
    for i, b in enumerate(n.blocks):
        if n.btype(i) == 'BSEffectShaderProperty' and OLD_GRADIENT in b:
            at = b.index(OLD_GRADIENT)
            assert struct.unpack_from('<I', b, at - 4)[0] == len(OLD_GRADIENT)
            new = NEW_GRADIENT if b'FXLeafBug' in b else DIRT_GRADIENT
            n.blocks[i] = b[:at - 4] + struct.pack('<I', len(new)) + new + b[at + len(OLD_GRADIENT):]
            swapped += 1
    assert swapped == 3, swapped
    # 2. the add-on nodes: BSValueNode = NiNode (80 bytes with no children/effects) + value (uint) + flags (byte)
    done = {}
    for i, b in enumerate(n.blocks):
        if n.btype(i) != 'BSValueNode':
            continue
        assert len(b) == 85 and struct.unpack_from('<I', b, 80)[0] == OLD_ADDON, (len(b), b[80:84].hex())
        parent = next(j for j in range(len(n.blocks)) if n.btype(j) == 'NiNode' and i in nifse.node_children(n.blocks[j])[1])
        pname = n.string(struct.unpack_from('<i', n.blocks[parent], 0)[0])
        nb = bytearray(b); struct.pack_into('<I', nb, 80, ADDONS[pname]); n.blocks[i] = nb
        done[pname] = ADDONS[pname]
    assert done == ADDONS, done
    # 3. the wind ribbons round the tube
    tube = next(i for i in range(len(n.blocks)) if n.btype(i) == 'BSTriShape' and n.string(struct.unpack_from('<i', n.blocks[i], 0)[0]) == 'Cylinder09')
    assert nifse.read_trishape(n.blocks[tube])['desc'] == fx.DESC, hex(nifse.read_trishape(n.blocks[tube])['desc'])
    count, r0, r1, start, length, turns, width, period, rgb, alpha, mult = RIBBONS
    shapes = [fx.add_fx_shape(n, f'ZP_GustRibbon{k}', fx.helix('y', r0, r1, start, length, turns, width, phase=2 * math.pi * k / count, row=k % 4, urep=2.0),
                              fx.WIND_TEX, rgb, alpha, mult, scroll=(fx.U_OFFSET, -period)) for k in range(count)]
    fx.attach(n, n.roots[0], shapes)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = n.tobytes()
    open(OUT, 'wb').write(data)
    back = nifse.Nif(data)
    assert sum(NEW_GRADIENT in b for b in back.blocks) == 1 and sum(DIRT_GRADIENT in b for b in back.blocks) == 2 and not any(OLD_GRADIENT in b for b in back.blocks)
    assert sorted(struct.unpack_from('<I', b, 80)[0] for i, b in enumerate(back.blocks) if back.btype(i) == 'BSValueNode') == sorted(ADDONS.values())
    assert set(shapes) <= set(nifse.node_children(back.blocks[back.roots[0]])[1])
    print(f'wrote {OUT} ({len(data)} bytes): gradient -> {NEW_GRADIENT.decode().split(chr(92))[-1]}, add-ons {done}, {count} wind ribbons')


if __name__ == '__main__':
    main()
