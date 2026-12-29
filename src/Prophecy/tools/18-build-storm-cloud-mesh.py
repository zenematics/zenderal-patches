"""Storm Cloud's cloud (Prophecy Druidic dru18). Curator 2026-12-27: "a storm cloud in the air above the player", then
"Storm cloud doesn't put a cloud above the players head spanning outward", "still does not have any visuals above the
players head", "the storm cloud should be right above the players head, not in the sky", "make the cloud look more cloud
like rather than a sheet of mist", "just blocks / square of clouds", and finally "can we not have a real cloud instead
of a layer of mist?".

Builds 1-2 placed Storm Call's hazard mesh (invisible: the shout's storm is its WEATHER). Build 3 drew three tiled cloud
DISCS; build 4 added camera-facing puff quads (hard squares: the sprite was a tile); build 5 soft-edged fans. All of them
were sheets. Build 6 is a particle cloud: the game's own volume-mist particle system (meshes\\effects\\fxvolumemist01.nif,
the simplest world-space smoke emitter: box emitter, spawn-on-death, colour fade, rotation, scale, no controller manager)
rebuilt as a LOCAL-space system so it rides the HitEffectArt, its emitter box widened to a CLOUD_W slab CLOUD_Z over the
actor's origin, its sprite swapped for the 8x8 cumulus-puff sheet textures\\effects\\fxsmokepuffanim04.dds (each
particle picks a random frame through a BSPSysSubTexModifier + the 64-rect sub-texture table copied from the camera fog
fxcameraattachturbulentfog.nif), standard alpha blending instead of the mist's additive glow, dark emissive with
Effect_Lighting so the cloud darkens with the sky, and PARTICLES slow-drifting puffs of PUFF_RADIUS.

Writes meshes\\Zenderal\\Prophecy\\StormCloud.nif into Patch Collection (not committed). The ARTO in tools/01 names it;
ZP_StormCloudEffect drops bolts from BoltHeight = CLOUD_Z, the bottom of the puff band.

Usage: python 18-build-storm-cloud-mesh.py"""
import math, os, struct, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools')); import nifse
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture')); import bsa

BS = chr(92)
SCRATCH = os.path.join(os.environ.get('TEMP', '.'), 'zp_storm_cloud')
OUT = os.path.join('E:' + BS + 'Zenderal', 'mods', 'Zenderal - Patch Collection', 'meshes', 'Zenderal', 'Prophecy', 'StormCloud.nif')
TEMPLATE, SUBTEX_DONOR = 'fxvolumemist01.nif', 'fxcameraattachturbulentfog.nif'
TEX = BS.join(('textures', 'effects', 'fxsmokepuffanim04.dds'))   # 8x8 sheet: rows 0-3 full cumulus puffs, 4-7 dissipating
FRAMES = 32                      # random frame per particle from the first FRAMES of the sheet (the dense puffs)
CLOUD_Z = 330.0                  # bottom of the puff band over the actor's feet (a head is ~120): BoltHeight in the script
CLOUD_W, CLOUD_D = 1100.0, 150.0  # emitter slab: width (x and y) and depth; particle centres sit CLOUD_Z + radius .. + radius + CLOUD_D
PUFF_RADIUS, PUFF_RADIUS_VAR = 170.0, 50.0
PARTICLES = 160                  # NiPSysData capacity
LIFE, LIFE_VAR = 6.0, 2.0        # seconds a puff lives before it is respawned
BIRTH = 20.0                     # puffs per second: ~BIRTH * LIFE live once settled (then spawn-on-death holds the count)
DRIFT, DRIFT_VAR = 10.0, 6.0     # units/s, sideways (declination pi/2) in a random planar direction
EMISSIVE = (0.30, 0.31, 0.36)    # with Effect_Lighting the sky darkens this further
ALPHA = 0.9                      # peak particle alpha (colour 2 of the colour modifier)
FADE_IN, FADE_OUT = 0.3, 0.7     # fractions of the life
ROT, ROT_VAR, SPIN, SPIN_VAR = 0.0, 0.35, 0.02, 0.01   # initial sprite rotation and spin (the puffs have a top: keep them upright-ish)
HIDDEN = 1


def extract(name):
    for b in glob.glob('E:/Zenderal/Stock Game/Data/Skyrim - Meshes*.bsa'):
        bsa.extract(b, name, SCRATCH)
    p = os.path.join(SCRATCH, name)
    assert os.path.exists(p), name + ' not found in the stock meshes BSAs'
    return nifse.Nif(open(p, 'rb').read())


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    n, donor = extract(TEMPLATE), extract(SUBTEX_DONOR)
    root = n.roots[0]
    (psys,), (data,), (box,), (spawn,), (color,), (rot,) = (n.find(t) for t in ('NiParticleSystem', 'NiPSysData', 'NiPSysBoxEmitter', 'NiPSysSpawnModifier',
                                                                               'BSPSysSimpleColorModifier', 'NiPSysRotationModifier'))
    pf = nifse.particle_system_fields(n.blocks[psys])
    assert pf['data'] == data and pf['world'] == 1 and len(pf['mods']) == 9, pf
    # names
    n.blocks[root][:4] = struct.pack('<i', n.add_string('ZP_StormCloud'))
    n.blocks[psys][:4] = struct.pack('<i', n.add_string('ZP_StormCloudPuffs'))
    # particle data: the donor's block carries the 64-rect sub-texture table for an 8x8 sheet (the mist's has 4, for 2x2)
    d = bytearray(donor.blocks[donor.find('NiPSysData')[0]])
    assert struct.unpack_from('<I', d, 47)[0] == 64 and len(d) == 51 + 64 * 16 + 19, len(d)   # count at 47, 64 (u,v,w,h) rects, 19-byte tail
    struct.pack_into('<H', d, 4, PARTICLES)
    n.blocks[data] = d
    # the system: local space, a generous static bound (the bound-update modifier refines it each frame)
    b = n.blocks[psys]; o = nifse.av_fields(b)['end']
    struct.pack_into('<4f', b, o, 0.0, 0.0, 0.0, CLOUD_W * 0.8)   # the system sits under the emitter node, so its own origin is the slab's centre
    b[o + 48] = 0
    # emitter: the slab, sideways drift, puff size and life
    e = nifse.box_emitter(n.blocks[box])
    e.update(speed=DRIFT, speedvar=DRIFT_VAR, decl=math.pi / 2, declvar=0.2, planar=0.0, planarvar=2 * math.pi,
             radius=PUFF_RADIUS, radiusvar=PUFF_RADIUS_VAR, life=LIFE, lifevar=LIFE_VAR, whd=(CLOUD_W, CLOUD_W, CLOUD_D))
    n.blocks[box] = nifse.set_box_emitter(n.blocks[box], e)
    emitter_node = e['obj']
    assert n.btype(emitter_node) == 'NiNode'
    n.blocks[emitter_node] = nifse.set_transform(n.blocks[emitter_node], (0.0, 0.0, CLOUD_Z + PUFF_RADIUS + CLOUD_D / 2), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    n.blocks[spawn] = nifse.set_spawn_life(n.blocks[spawn], LIFE, LIFE_VAR)
    # birth rate: the emitter controller's float interpolator
    (ectl,) = n.find('NiPSysEmitterCtlr')
    interp = struct.unpack_from('<i', n.blocks[ectl], 26)[0]
    assert n.btype(interp) == 'NiFloatInterpolator' and abs(struct.unpack_from('<f', n.blocks[interp], 0)[0] - 2.4) < 0.01
    struct.pack_into('<f', n.blocks[interp], 0, BIRTH)
    # colour over life: in, hold, out (the mist faded in to 0.35 then straight out)
    struct.pack_into('<18f', n.blocks[color], nifse.MOD_BASE, FADE_IN, FADE_OUT, 0.0, 0.02, 0.03, 1.0,
                     1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0, ALPHA, 1.0, 1.0, 1.0, 0.0)
    struct.pack_into('<4f', n.blocks[rot], nifse.MOD_BASE, SPIN, SPIN_VAR, ROT, ROT_VAR)
    # a sub-texture modifier (name, order, target, active, start, start fudge, end, loop start, loop fudge, frame count, fudge),
    # the camera fog's values narrowed to the first FRAMES frames; inserted after the rotation modifier
    sub = n.add_block('BSPSysSubTexModifier', struct.pack('<iIiB', n.add_string('ZP_StormCloudSubTex'), 3000, psys, 1) +
                      struct.pack('<7f', 0.0, float(FRAMES), float(FRAMES - 1), 0.0, 0.0, 128.0, 0.0))
    mods = pf['mods']; mods.insert(mods.index(rot) + 1, sub)
    n.blocks[psys] = bytearray(b[:o + 49]) + struct.pack('<I', len(mods)) + struct.pack('<%di' % len(mods), *mods)
    # shader: the puff sheet, standard alpha blend, dark emissive lit by the scene
    sh = n.blocks[pf['shader']]; L = struct.unpack_from('<I', sh, 36)[0]
    assert sh[40:40 + L].lower() == b'textures' + BS.encode() + b'effects' + BS.encode() + b'smokespiralstatic01.dds', sh[40:40 + L]
    tail = sh[40 + L:]
    struct.pack_into('<4f', tail, 4 + 16, *EMISSIVE, 1.0)
    sh = bytearray(sh[:12]) + struct.pack('<2I', 0xE0000000, 0x40000020) + sh[20:36] + struct.pack('<I', len(TEX)) + TEX.encode() + tail
    n.blocks[pf['shader']] = sh
    al = n.blocks[pf['alpha']]
    assert struct.unpack_from('<H', al, 12)[0] == 0x100D, al.hex()   # the mist was additive
    struct.pack_into('<HB', al, 12, 0x10ED, 128)
    # the editor marker stays in the file, hidden
    hidden = 0
    for i in n.find('BSTriShape'):
        f = nifse.av_fields(n.blocks[i]); struct.pack_into('<I', n.blocks[i], f['flags'], struct.unpack_from('<I', n.blocks[i], f['flags'])[0] | HIDDEN); hidden += 1
    assert hidden == 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out = n.tobytes()
    open(OUT, 'wb').write(out)
    back = nifse.Nif(out)
    pb = back.particle_system_fields(back.blocks[psys]) if hasattr(back, 'particle_system_fields') else nifse.particle_system_fields(back.blocks[psys])
    assert pb['world'] == 0 and len(pb['mods']) == 10 and back.btype(sub) == 'BSPSysSubTexModifier' and struct.unpack_from('<H', back.blocks[data], 4)[0] == PARTICLES
    eb = nifse.box_emitter(back.blocks[box]); assert eb['whd'] == (CLOUD_W, CLOUD_W, CLOUD_D) and abs(eb['radius'] - PUFF_RADIUS) < 1e-3
    L = struct.unpack_from('<I', back.blocks[pf['shader']], 36)[0]; assert back.blocks[pf['shader']][40:40 + L] == TEX.encode()
    print(f'wrote {OUT} ({len(out)} bytes): {len(back.blocks)} blocks, local-space puff cloud {CLOUD_W}x{CLOUD_W}x{CLOUD_D} from z {CLOUD_Z + PUFF_RADIUS:.0f}, '
          f'{PARTICLES} particles, radius {PUFF_RADIUS}+-{PUFF_RADIUS_VAR}, life {LIFE}+-{LIFE_VAR}, birth {BIRTH}/s, {FRAMES} frames of {TEX}')


if __name__ == '__main__':
    main()
