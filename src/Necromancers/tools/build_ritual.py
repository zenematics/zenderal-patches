"""The Unsent's ritual circles (curator 2026-12-04: "pentagrams on the ground where the Unsent are trying to raise an
undead"; second round the same day: "make sure they are attached to the ground and have candles placed around them
and a Skeleton levitating in the middle of them with magical effects, it needs to look like we are interrupting a
ritual of raising the dead").

Every camp's circle, as 02-plan-camps.py lays it out after planning (relay_ritual) and 03-build-camps.py places it:

  * the pentagram is a placed DECAL (TextureSet with decal data, SureAI's own ground decals' shape: Rotation
    (pi/2, 0, yaw) projects it straight down onto whatever lies under it, so it hugs the terrain; the first build's
    flat quad lay on the ring's plane and sank into every bump). One TextureSet per circle size (a placed decal
    ignores the ref's Scale: none of SureAI's 1,000+ decal refs carries one);
  * ten candles round it, 36 degrees apart (the five star points and the five between, so the decal's turn needs
    no care), a violet light, the coffin the dead was taken from just outside the circle;
  * the dead itself, a skeleton floating in the middle with its arms spread (SureAI's crucified skeleton,
    Enderal\\Clutter\\Bodies\\crucified_skeleton_normal.nif, on our own activators ZNC_RitualSkeletonT1-T4 that carry
    ZNC_RitualScript; these keep the first build's FormIDs 0xE01-0xE04, so placed refs and their scripts carry over).

The casters (RITUALISTS) link to their circle's skeleton with keyword ZNC_RitualLink. ZNC_RitualScript: the skeleton
hangs in the reanimation shader and slowly turns; while a caster lives and fights the rite runs (the reanimation
art, the tendril ring, a brighter light, the body rising), and after RITE_TICKS seconds the tier's dead rise in its
place ("Risen Predecessor"). Kill every caster and the rite is broken: the body drops, the light goes out, and the
quest ZNC_Rites counts it. When every circle is broken, a rift to Zen opens where the last Second of the Unsent fell
(curator: "a portal that opens once you've finally killed the Second Unsent for the last time. this is if you
interrupt all Rituals"); ZNC_RiftScript sends the player through to Zen's hall (HALL_PLUGIN, 08-build-hall.py; without
it the rift says so).

The Second of the Unsent (curator 2026-12-06: "when the player has only 5 left have the 2nd of the unsent teleport in
(use a summon effect) and when you "kill" him he teleports away. on the last Ritual in the quest to complete have the
2nd of the Unsent die and it Opens a portal to the First of the unsent boss room"). ZNC_RitesQuestScript summons him
(ZNC_LordT4_1) through the conjuration portal when one of the last SECOND_FROM rites kindles; alias 1 (Second) makes
him essential, so a "kill" leaves him bleeding out and he goes the way he came. At the last rite he is put in alias 2
(LastSecond) instead: mortal, marked by objective 15; the rift opens behind his body once he and the rite are both
down (whichever falls last).

The sigil (curator 2026-12-05: "the pentagram needs to be reworked maybe it should be Purple and have purple flames /
glow instead of just a decal on the floor"). Second round the same night (curator's screenshot: "the pentagrams
don't sit well on the ground texture / mesh": a flat quad tilted to a fitted plane hung over the low side of every
curved circle): the glowing pentagram is a DECAL again, a second one over the scorch, with a glow map like SureAI's
rune decals (DecalRuneFire 06051D, _00E_A2_ChaosruneDecal 0EEE69): TXST ZNC_RitualGlyph<size> (0xE0A-0xE0D, one
per circle size like the scorch), so the engine paints it onto the ground that is really there (terrain, rock,
floor, whatever a landscape mod made of it). MSTT ZNC_RitualSigil (SIGIL_MODEL, 11-build-ritual-sigil.py) is only
the flames now, violet, burning on the circle's double ring: a ring needs no alignment with the decal's star, whose
turn in game no record fixes. One sigil ref per circle (sigil_prop: the decal's centre and turn, tilted to the
ground's fitted plane, no lift: the flames rise out of the ground), one glyph ref (glyph_prop: the scorch decal's
own placement). The skeleton links to both (ZNC_RitualSigilLink, ZNC_RitualGlyphLink): ZNC_RitualScript.Lie puts
the flames out with the light when the rite is broken, and disables the glyph, which a placed decal only shows from
the cell's next load on. The scorch under it (RitualScorch.dds) leaves the pentagram's lines unburnt.

Meshes and textures: 05-build-ritual-assets.py (the flat normal; the two blood pentagram meshes are the first
build's and stay for Zen's floor), 11-build-ritual-sigil.py (the sigil and the scorch).
"""
import json
import math
import os
import re

import numpy as np

import zen
from common import PLUGIN, write

HERE = os.path.dirname(os.path.abspath(__file__))
ID_LINK = 0xE00                    # KYWD ZNC_RitualLink: a caster's linked ref to its circle's skeleton
ID_PENT0 = 0xE01                   # ACTI ZNC_RitualSkeletonT1-T4 (0xE01-0xE04): ZNC_RitualScript, Tier 1-4
ID_LIT = 0xE05                     # ACTI ZNC_RitualPentagramLit: the lit quad. Unused in game since 2026-12-05 (Zen's
                                   # pentagram ruptures replaced by Retribution); the retired outdoor arena plan names it
ID_RISEN0 = 0xE06                  # FLST ZNC_RisenT1-T4 (0xE06-0xE09): what each tier's rite raises
ID_DECAL0 = 0xE80                  # TXST ZNC_RitualDecal<size> (0xE80-0xE83): one per circle size (DECALS)
ID_LIGHT = 0xE84                   # LIGH ZNC_RitualLight: the circle's violet light (a placed prop)
ID_LIGHT_LIT = 0xE85               # LIGH ZNC_RitualLightLit: the rite running (ZNC_RitualScript places it)
ID_LIGHT_LINK = 0xE86              # KYWD ZNC_RitualLightLink: the skeleton's linked ref to its circle's light
ID_QUEST = 0xE87                   # QUST ZNC_Rites: counts the broken rites, opens the rift
ID_BROKEN = 0xE88                  # GLOB ZNC_RitesBroken
ID_TOTAL = 0xE89                   # GLOB ZNC_RitesTotal (the number of camps)
ID_RIFT = 0xE8A                    # ACTI ZNC_ZenRift: the way into Zen's hall (and out again)
ID_SIGIL = 0xE8B                   # MSTT ZNC_RitualSigil: the violet pentagram and its flames (a placed prop)
ID_SIGIL_LINK = 0xE8C              # KYWD ZNC_RitualSigilLink: the skeleton's linked ref to its circle's sigil
ID_GLYPH0 = 0xE0A                  # TXST ZNC_RitualGlyph<size> (0xE0A-0xE0D): the glowing pentagram decal (DECALS)
ID_GLYPH_LINK = 0xE8D              # KYWD ZNC_RitualGlyphLink: the skeleton's linked ref to its circle's glyph decal
ID_POST = 0xE0E                    # ACTI ZNC_RitualPost: the camp's crucified corpse, examined to break the rite
POST_SRC = '14DA95:Skyrim.esm'     # _00E_Crucified_BurntCorpse_01 (STAT; no list plugin overrides it): model, bounds
POST_MODEL = r'Enderal\Miscellaneous\crucified_corpse01_burnt.nif'
POST_BOUNDS = ('-64, -9, -63', '71, 31, 205')
RITUALISTS = ('Acolyte', 'Necromancer', 'Soulbinder', 'Lord')    # the casters (roster roles) that hold the rite
MODEL_LIT = r'Zenderal\Necromancers\RitualPentagramLit.nif'
LIT_BOUNDS = ('-145, -145, 0', '145, 145, 2')     # 05's quad: PENTA_HALF 145
SKELETON = r'Enderal\Clutter\Bodies\crucified_skeleton_normal.nif'
SKELETON_BOUNDS = ('-73, -10, -12', '70, 15, 142')   # _00E_Crucified_Skeleton_Normal 043F6A's
RIFT_MODEL = r'Effects\FXDA14PortalDoor.nif'         # FXDA14PortalDoor 02362E (a moveable static: our own activator)
RIFT_BOUNDS = ('-75, -50, -9', '75, 71, 136')
DECAL_TEX = (r'Zenderal\Necromancers\RitualScorch.dds', r'Zenderal\Necromancers\RitualPentagram_n.dds')
# the glyph: 11's violet painting, its flat normal, its coloured glow map (a decal has no emissive colour of its own)
GLYPH_TEX = (r'Zenderal\Necromancers\RitualSigil.dds', r'Zenderal\Necromancers\RitualPentagram_n.dds',
             r'Zenderal\Necromancers\RitualSigil_g.dds')
SIGIL_MODEL = r'Zenderal\Necromancers\RitualSigil.nif'   # 11-build-ritual-sigil.py
SIGIL_BOUNDS = ('-145, -145, -12', '145, 145, 60')          # the ring's flames (r 136) and their rise
SIGIL_SOUND = '0DDE3B:Skyrim.esm'                           # FXFireMedium01LPSD (Enderal's fire volume: Large)
SIGIL_PAINTED = 138                # the painting's outer ring (r 136) and its edge: the ground under it is sampled
SIGIL_STEP = 12                    # units between those samples
PENTA_HALF = 145                   # 05's PENTA_HALF: the painted circle's half-size at ring scale 1
DECAL_DEPTH = 112                  # the projection box's depth (centred on the ref): ground within +-56 is painted
# ring scale (02's RING_SCALES; None = the camp without room for a ring, roster.RING_NONE_CANDLES) -> (name, width)
DECALS = {1.0: '100', 0.75: '75', 0.55: '55', None: '60'}
HALL_PLUGIN = 'Zenderal - Necromancers Hall.esp'   # Zen's copied hall (08-build-hall.py)
HALL_ENTRY = 0x80B                                   # its entry marker (= 08-build-hall.py ID['entry'])


def fk(local):
    return f'{local:06X}:{PLUGIN}'


def decal_id(ring):
    return ID_DECAL0 + list(DECALS).index(ring)


def glyph_id(ring):
    return ID_GLYPH0 + list(DECALS).index(ring)


def decal_width(ring):
    from roster import RING_NONE_CANDLES
    return round(2 * PENTA_HALF * (ring if ring is not None else RING_NONE_CANDLES))


def _rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    if axis == 'x':
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def ref_matrix(rot):
    """02-plan-camps.py's: a ref's Rotation as a matrix, R = Rz(-rz) Ry(-ry) Rx(-rx)."""
    rx, ry, rz = rot
    return _rot('z', -rz) @ _rot('y', -ry) @ _rot('x', -rx)


def euler(R):
    """02-plan-camps.py's: Bethesda's (rx, ry, rz) of a rotation matrix (asserted)."""
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    rot = (-math.atan2(R[2, 1], R[2, 2]), -b, -math.atan2(R[1, 0], R[0, 0]))
    assert np.allclose(ref_matrix(rot), R, atol=1e-6), 'euler decomposition'
    return rot


def tilt_to(nrm):
    """02-plan-camps.py's: the rotation turning +Z onto the unit normal nrm (Rodrigues)."""
    z = np.array([0.0, 0.0, 1.0])
    axis = np.cross(z, nrm)
    s, c = np.linalg.norm(axis), float(nrm @ z)
    if s < 1e-9:
        return np.eye(3)
    k = axis / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


_TERRAIN = []


def sigil_prop(s):
    """The sigil over a relaid camp's circle (02's relay_ritual: the decal, then the candles): the decal's centre and
    turn, scaled to the circle, tilted to the plane fitted to the ground under the painting, NOT lifted
    (second round, 2026-12-05: the glow is a decal now, the flames rise out of the ground). The ground at a point = the higher of the navmesh plane (fitted to the decal's and the candles' heights,
    all on the navmesh) and base Enderal's terrain (vyn_terrain): a big flat navmesh triangle cuts under the
    terrain's bulges, and a navmesh far above the terrain stands on rock. Returns (prop, worst gap between the
    plane and the ground on either side, ground samples)."""
    from roster import RING_NONE_CANDLES
    import vyn_terrain
    if not _TERRAIN:
        _TERRAIN.append(vyn_terrain.Terrain())
    terrain = _TERRAIN[0]
    decal = next(p for p in s['props'] if p[0] == 'decal')
    ring = next(r for r in DECALS if f'{decal_id(r):06X}:{PLUGIN}' == decal[1])
    k = ring if ring is not None else RING_NONE_CANDLES
    cx, cy, yaw = decal[2], decal[3], decal[7]
    pts = [p for p in s['props'] if p[0] in ('decal', 'candle')]
    assert len(pts) >= 8, ('not a relaid circle', s['center'])
    nav = np.linalg.lstsq(np.array([[p[2] - cx, p[3] - cy, 1.0] for p in pts]), np.array([p[4] for p in pts]),
                          rcond=None)[0]
    reach = SIGIL_PAINTED * k
    samples = []
    for dx in np.arange(-reach, reach + 0.1, SIGIL_STEP):
        for dy in np.arange(-reach, reach + 0.1, SIGIL_STEP):
            if dx * dx + dy * dy <= reach * reach:
                z = nav @ (dx, dy, 1.0)
                t = terrain.z(cx + dx, cy + dy)
                samples.append((dx, dy, z if t is None else max(z, t)))
    S = np.array(samples)
    fit = np.linalg.lstsq(np.c_[S[:, :2], np.ones(len(S))], S[:, 2], rcond=None)[0]
    over = S[:, 2] - np.c_[S[:, :2], np.ones(len(S))] @ fit
    hover = float(np.abs(over).max())
    nrm = np.array([-fit[0], -fit[1], 1.0])
    nrm /= np.linalg.norm(nrm)
    rx, ry, rz = euler(tilt_to(nrm) @ ref_matrix((0.0, 0.0, yaw)))
    prop = ['sigil', f'{ID_SIGIL:06X}:{PLUGIN}', round(cx, 1), round(cy, 1), round(float(fit[2]), 1),
            round(rx, 4), round(ry, 4), round(rz % (2 * math.pi), 4), k]
    return prop, hover, len(S)


def glyph_prop(s):
    """The glowing pentagram decal over a relaid camp's circle: the scorch decal's own placement (a decal projects
    straight down from its box, Rotation (pi/2, 0, yaw)), the TextureSet of its circle size."""
    decal = next(p for p in s['props'] if p[0] == 'decal')
    ring = next(r for r in DECALS if f'{decal_id(r):06X}:{PLUGIN}' == decal[1])
    return ['glyph', f'{glyph_id(ring):06X}:{PLUGIN}'] + list(decal[2:])


def sigil_links(light, sigil, glyph):
    """The floating skeleton's linked refs (prop ref hex ids): its circle's light, its sigil (the flames) and its
    glyph decal, which ZNC_RitualScript.Lie puts out (03-build-camps.py and 12-place-sigils.py write them)."""
    return ['  LinkedReferences:',
            f'  - KeywordOrReference: {ID_LIGHT_LINK:06X}:{PLUGIN}', f'    Reference: {light}:{PLUGIN}',
            f'  - KeywordOrReference: {ID_SIGIL_LINK:06X}:{PLUGIN}', f'    Reference: {sigil}:{PLUGIN}',
            f'  - KeywordOrReference: {ID_GLYPH_LINK:06X}:{PLUGIN}', f'    Reference: {glyph}:{PLUGIN}']


def sigil_records():
    """The circle's look (2026-12-05): the sigil (flames), the four scorch decals, the four glowing pentagram
    decals and their two link keywords. Also run alone
    (python -c "import build_ritual; build_ritual.sigil_records()") when 01 cannot run."""
    write('Keywords', 'ZNC_RitualSigilLink', ID_SIGIL_LINK,
          f"FormKey: {fk(ID_SIGIL_LINK)}\nEditorID: ZNC_RitualSigilLink\nColor: '#00000000'")
    write('Keywords', 'ZNC_RitualGlyphLink', ID_GLYPH_LINK,
          f"FormKey: {fk(ID_GLYPH_LINK)}\nEditorID: ZNC_RitualGlyphLink\nColor: '#00000000'")
    write('MoveableStatics', 'ZNC_RitualSigil', ID_SIGIL,
          moveable_static(ID_SIGIL, 'ZNC_RitualSigil', SIGIL_MODEL, SIGIL_BOUNDS, SIGIL_SOUND))
    for ring, label in DECALS.items():
        write('TextureSets', f'ZNC_RitualDecal{label}', decal_id(ring),
              decal(decal_id(ring), f'ZNC_RitualDecal{label}', decal_width(ring)))
        write('TextureSets', f'ZNC_RitualGlyph{label}', glyph_id(ring),
              decal(glyph_id(ring), f'ZNC_RitualGlyph{label}', decal_width(ring), GLYPH_TEX))
    zen.check_script(os.path.join(HERE, '..', 'Scripts', 'source', 'ZNC_RitualScript.psc'),
                     {'ID_SIGIL_LINK': ID_SIGIL_LINK, 'ID_LIGHT_LINK': ID_LIGHT_LINK,
                      'ID_GLYPH_LINK': ID_GLYPH_LINK})


def moveable_static(local, edid, model, bounds, sound=None):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'ObjectBounds:', '  First: ' + bounds[0],
             '  Second: ' + bounds[1], 'Model:', '  File: ' + model]
    if sound:
        lines.append('LoopingSound: ' + sound)
    return '\n'.join(lines)


def name(text, key='Name'):
    return [f'{key}:', '  TargetLanguage: English', f'  Value: {json.dumps(text)}']


def activator(local, edid, model, bounds, tier=None):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid]
    if tier is not None:
        lines += ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZNC_RitualScript', '    Properties:',
                  '    - MutagenObjectType: ScriptIntProperty', '      Name: Tier', f'      Data: {tier}']
    lines += ['ObjectBounds:', '  First: ' + bounds[0], '  Second: ' + bounds[1], 'Model:', '  File: ' + model,
              'Flags: []']
    return '\n'.join(lines)


def decal(local, edid, width, tex=DECAL_TEX):
    # _00E_DecalMossCover_LargeFall 0F64AE's decal block (SureAI's ground decal on Vyn), our texture and size; a third
    # texture is a glow map, as on DecalFalmerGlow01 0B9E1F (alpha blended, glowing)
    return '\n'.join(['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Diffuse: ' + tex[0],
                      'NormalOrGloss: ' + tex[1]] + (['GlowOrDetailMap: ' + tex[2]] if len(tex) > 2 else []) + ['Decal:', f'  MinWidth: {width}', f'  MaxWidth: {width}',
                      f'  MinHeight: {width}', f'  MaxHeight: {width}', f'  Depth: {DECAL_DEPTH}', '  Shininess: 400',
                      '  ParallaxScale: 1', '  ParallaxPasses: 4', '  Flags:', '  - AlphaBlending',
                      '  - NoSubtextures', '  - 0x10', '  - 0x20', '  - 0x40', '  Unknown: 127',
                      "  Color: '#00FFFFFF'", 'Flags:', '- NoSpecularMap'])


def light(local, edid, radius, color, flicker):
    # DefaultCandleLight01NS 088238's record (the camps' candle light), our colour and reach
    return '\n'.join(['FormKey: ' + fk(local), 'EditorID: ' + edid, 'ObjectBounds:', '  First: -38, -40, -74',
                      '  Second: 38, 40, 48', 'Time: -1', f'Radius: {radius}', f"Color: '{color}'", 'Flags:',
                      '- Dynamic', '- Flicker', '- PortalStrict', 'FalloffExponent: 1', 'FOV: 90',
                      'NearClip: 2.7052', f'FlickerPeriod: {flicker}', 'FlickerIntensityAmplitude: 0.35',
                      'FlickerMovementAmplitude: 4', 'FadeValue: 1', 'MajorFlags:', '- PortalStrict'])


def objective(index, text, alias=None):
    out = [f'- Index: {index}', '  Flags: []', '  DisplayText:', '    TargetLanguage: English', f'    Value: {json.dumps(text)}']
    out += ['  Targets:', f'  - AliasID: {alias}', '    Flags: []'] if alias is not None else ['  Targets: []']
    return out


def log(index, text, flags=()):
    """A stage with one log entry; flags are the ENTRY's (CompleteQuest / FailQuest: a stage has no such flag)."""
    entry_flags = ['  - Flags:'] + [f'    - {f}' for f in flags] if flags else ['  - Flags: []']
    return [f'- Index: {index}', '  LogEntries:'] + entry_flags + [
        '    Entry:', '      TargetLanguage: English', f'      Value: {json.dumps(text)}']


def rites_quest(total):
    q = PLUGIN
    lines = ['FormKey: ' + fk(ID_QUEST), 'EditorID: ZNC_Rites', 'VirtualMachineAdapter:', '  Scripts:',
             '  - Name: ZNC_RitesQuestScript',
             'Flags:', '- StartGameEnabled', 'Priority: 70', 'Type: SideQuest'] + name('The Unsent') + [
             'TextDisplayGlobals:', '- ' + fk(ID_BROKEN), '- ' + fk(ID_TOTAL), 'Stages:', '- Index: 0',
             '  Flags:', '  - StartUpStage']
    lines += log(10, 'Across Vyn, the Unsent draw their pentagrams and raise the dead of earlier Cycles. Every rite '
                     'I break is one less of them.')
    lines += log(20, "The last of the Unsent's rites is broken. Where the last Second of the Unsent fell, a rift has "
                     "opened: the way to Zen, First of the Unsent.")
    lines += log(30, 'Zen, First of the Unsent, is dead. The Unsent will raise no one else.', ('CompleteQuest',))
    lines += ['NextAliasID: 3', 'Objectives:']
    lines += objective(10, "Break the Unsent's rites: <Global=ZNC_RitesBroken>/<Global=ZNC_RitesTotal>")
    lines += objective(15, 'Kill the Second of the Unsent', alias=2)
    lines += objective(20, 'Step through the rift where the last Second fell', alias=0)
    lines += objective(30, 'Kill Zen, First of the Unsent')
    lines += ['Aliases:', '- ID: 0', '  Name: Rift', '  Flags:', '  - Optional', '  VoiceTypes: Null',
              # the Second at one of the last rites: essential, so a "kill" is a bleedout and he leaves (the script)
              '- ID: 1', '  Name: Second', '  Flags:', '  - Optional', '  - Essential', '  VoiceTypes: Null',
              # the Second at the last rite: mortal, objective 15's target
              '- ID: 2', '  Name: LastSecond', '  Flags:', '  - Optional', '  VoiceTypes: Null']
    return '\n'.join(lines)


def post_record():
    """The camp's crucified corpse as an activator (03 places it for the STAT, linked to the circle): examined, it
    breaks and counts the rite once no caster keeps it (ZNC_RitualPostScript; curator 2026-12-08)."""
    post = activator(ID_POST, 'ZNC_RitualPost', POST_MODEL, POST_BOUNDS).replace(
        'ObjectBounds:', '\n'.join(['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZNC_RitualPostScript'] +
                                   name('Crucified Corpse') + name('Examine', 'ActivateTextOverride') +
                                   ['ObjectBounds:']), 1)
    return write('Activators', 'ZNC_RitualPost', ID_POST, post)


def build(undead_by_tier, counts):
    """undead_by_tier: {tier: [NPC FormKeys]} (records.json's undead, roster.UNDEAD's order)."""
    camps = json.load(open(os.path.join(HERE, 'camps.json'), encoding='utf-8'))
    write('Keywords', 'ZNC_RitualLink', ID_LINK, f"FormKey: {fk(ID_LINK)}\nEditorID: ZNC_RitualLink\nColor: '#00000000'")
    write('Keywords', 'ZNC_RitualLightLink', ID_LIGHT_LINK,
          f"FormKey: {fk(ID_LIGHT_LINK)}\nEditorID: ZNC_RitualLightLink\nColor: '#00000000'")
    sigil_records()
    for tier in (1, 2, 3, 4):
        write('Activators', f'ZNC_RitualSkeletonT{tier}', ID_PENT0 + tier - 1,
              activator(ID_PENT0 + tier - 1, f'ZNC_RitualSkeletonT{tier}', SKELETON, SKELETON_BOUNDS, tier))
        items = undead_by_tier[tier]
        assert items, tier
        write('FormLists', f'ZNC_RisenT{tier}', ID_RISEN0 + tier - 1,
              '\n'.join([f'FormKey: {fk(ID_RISEN0 + tier - 1)}', f'EditorID: ZNC_RisenT{tier}', 'Items:'] +
                        ['- ' + u for u in items]))
    write('Activators', 'ZNC_RitualPentagramLit', ID_LIT,
          activator(ID_LIT, 'ZNC_RitualPentagramLit', MODEL_LIT, LIT_BOUNDS))
    write('Lights', 'ZNC_RitualLight', ID_LIGHT, light(ID_LIGHT, 'ZNC_RitualLight', 320, '#008A3CFF', 0.9))
    write('Lights', 'ZNC_RitualLightLit', ID_LIGHT_LIT, light(ID_LIGHT_LIT, 'ZNC_RitualLightLit', 640, '#00B04CFF', 0.35))
    write('Globals', 'ZNC_RitesBroken', ID_BROKEN,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_BROKEN)}\nEditorID: ZNC_RitesBroken\nData: 0')
    write('Globals', 'ZNC_RitesTotal', ID_TOTAL,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_TOTAL)}\nEditorID: ZNC_RitesTotal\nData: {len(camps)}')
    write('Quests', 'ZNC_Rites', ID_QUEST, rites_quest(len(camps)))
    rift = activator(ID_RIFT, 'ZNC_ZenRift', RIFT_MODEL, RIFT_BOUNDS).replace(
        'ObjectBounds:', '\n'.join(['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZNC_RiftScript'] + name('Rift to the First') +
                                   name('Step through', 'ActivateTextOverride') + ['ObjectBounds:']), 1)
    write('Activators', 'ZNC_ZenRift', ID_RIFT, rift)
    post_record()
    src = os.path.join(HERE, '..', 'Scripts', 'source')
    zen.check_script(os.path.join(src, 'ZNC_ZenScript.psc'), {'ID_RITES': ID_QUEST})
    zen.check_script(os.path.join(src, 'ZNC_RitualScript.psc'),
                     {'ID_LINK': ID_LINK, 'ID_RISEN0': ID_RISEN0, 'ID_LIGHT_LIT': ID_LIGHT_LIT,
                      'ID_LIGHT_LINK': ID_LIGHT_LINK, 'ID_QUEST': ID_QUEST, 'ID_SIGIL_LINK': ID_SIGIL_LINK})
    zen.check_script(os.path.join(src, 'ZNC_RitesQuestScript.psc'),
                     {'ID_BROKEN': ID_BROKEN, 'ID_TOTAL': ID_TOTAL, 'ID_RIFT': ID_RIFT, 'ID_LIGHT_LIT': ID_LIGHT_LIT})
    rites = re.search(r'^Int Property RITES = (\d+) AutoReadOnly', open(os.path.join(src, 'ZNC_RitesQuestScript.psc'),
                                                                     encoding='utf-8').read(), re.M)
    assert rites and int(rites.group(1)) == len(camps), ('ZNC_RitesQuestScript RITES', rites and rites.group(1), len(camps))
    zen.check_script(os.path.join(src, 'ZNC_RiftScript.psc'),
                     {'ID_QUEST': ID_QUEST, 'HALL_ENTRY': HALL_ENTRY})
    counts['ritual records'] += 23
