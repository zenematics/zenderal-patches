"""Zen's hall: Zenderal - Necromancers Hall.esp, a dark copy of Ark's Sun Temple, Sanctum, where Zen, First of the
Unsent, waits for the player (curator 2026-12-04: "A copied Enderal hall, but have this be a portal that opens once
you've finally killed the Second Unsent for the last time"; 2026-12-05: "can you make a Cathedrals / church main hall
but make it dark a grim ?", picked from rendered views: "A, the Sanctum"). Two earlier builds are retired: Old
Askamahn's Throne Room (too tight) and Old Hatolis' Ice King's Hall (the curator did not like it).

The hall is a NEW interior cell, ZNC_ZenHall "Hall of the First", holding a copy of the placed objects of
SuntempleSanctum 0BCB8C (base Enderal 2.1; Forgotten Stories only adds five chairs, left out with the furniture) and of
its floor navmesh 0D8F2B, the way the Pathless Hand's Honest Penny copies The False Dog (src/PathlessHand/tools/
penny.py). A plugin of its own (ESL): the copy needs ~1,100 FormIDs. The rift (ZNC_ZenRift, ZNC_RiftScript) finds the
hall's entry marker by file and FormID (HALL_ENTRY, = build_ritual.HALL_ENTRY = ZNC_RiftScript.HALL_ENTRY), so
Zenderal - Necromancers.esp does not master this one; this one masters it (Zen, his hub keyword, the rift, its light).

Dark and grim: the cell's own light is the Sanctum's, darkened to a faintly red murk (LIGHTING), no sky, no daylight
(its window, sun and fill lights left out), its fires burn as dim embers (ZNC_HallEmber), the Order's banners hang
withered (Enderal's own _00E_Ark_BannerOrderWithered), crypt music. Not copied: the priests and guards, their idle
markers, books, loot, containers, the pews and every other furniture, the wooden scaffold, the light-shaft dust,
clutter but the candles and sconces, the potted plants, the main quest's two failsafe triggers, editor markers, the
upper gallery's scrap of navmesh 0D8F2C. All six load doors stay, sealed: no teleport, no navmesh door link, a
key-only lock (the way out is a rift: back to the rite, or once Zen is dead the exit to the real Sun Temple). Every
copy loses its EditorID; links between copies are remapped.

Added (persistent where a script looks them up), all IDs new (saves keep a placed ref where an earlier build had it):
  entry  the entry marker at ENTRY, at the nave's west end facing east (COCMarkerHeading: coc ZNC_ZenHall lands here)
  rift   the rift back out at RIFT_AT, at the head of the stairs down to the west door (walk into it: ZNC_RiftScript)
  exit   the way out once Zen is dead (curator 2026-12-06: "there's no way out"): the rift EXIT_OUT in front of his
         circle on the nave floor, facing it, INITIALLY DISABLED, with a gold light (ZNC_HallExitLight) whose enable
         parent it is. ZNC_RitesQuestScript.OpenExit enables it as he dies (CheckExit on a save from before it), and
         ZNC_RiftScript sends the player through it to the real Sanctum's west door, where Ark's door lands them. Its
         FormID is ZNC_RiftScript.HALL_EXIT = ZNC_RitesQuestScript.HALL_EXIT (asserted)
  zen    Zen, linked (ZNC_ZenHubLink 0xE22) to his hub at HUB, on the crossing in front of Malphas' statue, facing the
         nave; the blood pentagram decal, candles round it, skulls and ribcages, two crucified dead flanking the statue
  lights ZNC_HallEmber (the Sanctum's fireplace light, dimmer and redder) on every copied fire and over six candle
         clusters along the nave; ZNC_HallCircleLight, red, over the circle; the rite's light at the rift
Retired, never reuse: the Askamahn build's Zen 0x805, props 0x810-0x827, copies 0x900-0xA93; the Ice King's build's
0x800-0x80A (entry, cell, navmesh, rift, Zen...), props 0x830-0x847, copies 0xB00-0xCB6.

    python -I src/Necromancers/tools/08-build-hall.py      # -> src/Necromancers/HallESP
"""
import glob
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.normpath(os.path.join(HERE, '..', 'HallESP'))
BASE = os.path.join(REPO, 'reference', 'base-2.1.4.4')
HALL = 'Zenderal - Necromancers Hall.esp'
NECRO = 'Zenderal - Necromancers.esp'
FS = 'Enderal - Forgotten Stories.esm'
SK = ':Skyrim.esm'
sys.path.insert(0, os.path.join(REPO, 'src', 'PathlessHand', 'tools'))
import navedit                          # noqa: E402  (the Pathless Hand's navmesh editor: drop, re-link, grid)

SRC = 'SuntempleSanctum'
SRC_FK = '0BCB8C' + SK
SRC_NAVM = '0D8F2B' + SK                # the floor: nave, crossing, aisles, the stairs and the undercroft
OTHER_NAVM = {'0D8F2C' + SK}            # a scrap of the upper gallery (14 vertices, one door): left out
LOAD_DOORS = {k + SK: 'SHouseDoor01' for k in ('0BE5D8', '0BE5DC', '0BE5DD', '0BE5DE', '0BE5DF', '0BE5F6')}
DOOR_TRIANGLES = 5                      # 0D8F2B's door triangles (0BE5D8's is on the gallery scrap)
SEALED = 3                              # load doors copied (sealed); the other three are the crypt's, left out with it
EMBERS = 7                              # fires copied as embers (three more burned in the crypt)
FS_ADDED = 5                            # Forgotten Stories' NobleChair01s: left out with the furniture

DROP_FOLDERS = {'Npcs': 'priests and guards', 'IdleMarkers': 'idle markers', 'Books': 'books', 'MiscItems': 'loot',
                'Ingestibles': 'loot', 'Weapons': 'loot', 'Containers': 'containers',
                'Furniture': 'pews, chairs and workbenches', 'Trees': 'potted plants'}
DROP_MODELS = [                         # (regex on the base's model, case-insensitive; why)
    (r'PartitionBeamTall01|WRIntCHLoftRail', 'the wooden scaffold and railings'),
    (r'^Effects\\Ambient\\', 'light-shaft dust'),
    (r'(^|\\)(markerxheading|markercocheading|Marker_North|NPCMarker\w*|MarkerXHeading\w*)\.nif$', 'editor markers'),
    (r'SBigPlanter', 'potted plants'),
    (r'WRIntCastleWallStrWin01Drapery', "the undercroft's drapery"),
    (r'^(Clutter|LilaMue|Dungeons\\Ship|Enderal\\(Alchemy|Planters|AARS)|Furniture)\\', 'clutter'),
]
KEEP_MODELS = r'RuinWallSconce01|ImpWallSconce02CandleOn01|ImpCandle01|GlazedCandles|ImpCandelabraCandle|CandleLantern'
UNDERCROFT_Z = 1330                     # candles below this are the undercroft's: left out with its clutter
DROP_EDIDS = [(r'TGBX$', "the main quest's failsafe triggers"),
              (r'^(SolitudeInnWindow|FarmInteriorSunLight|_00E_Suntemple_Sanctum_L01)', 'daylight')]
BANNER, BANNER_WITHERED = '0706DA' + SK, '0970E5' + SK      # _00E_Ark_BannerOrder -> ..Withered (as in ArkTomb)
FIRE_LIGHT = '0CD065' + SK              # SolitudeInnFirePlacesDefault: becomes ZNC_HallEmber
NAVE_CANDLES = ['0C39C2', '0C39C3', '0BDA20', '0E8072', '0BDA23', '0C39BD']     # candle clusters at the nave's piers
NAVE_CANDLE_Z, NAVE_CANDLE_R = 30, 190
# The crypt is sealed (curator 2026-12-05, first look in game: "missing floor meshes where the benches used to be ...
# these need filling"). The nave's west end has a stairwell on each side of its central floor, running down from the
# apse (100 under the nave) to the undercroft; a railing guarded them and a pew stood over each one's east end, so with
# both left out the aisles ended in a drop. Now: the stairwells are floored at nave level with copies of the aisle's own
# tiles (FILL_*), a wall closes the space under that floor from the apse (WALL_*), and everything wholly under the
# nave floor (CRYPT_Z, the undercroft and the stairs' lower half) is left out with the navmesh over it. The fire bowls
# (WinterholdPit01) that stood round the scaffold's posts come back: they close the floor's openings there and hold the
# candles that stood on them (without them the candles floated).
CRYPT_Z = 1330                          # a ref whose top (base bounds, scale, rotation) is below this is the crypt's
NAV_CRYPT_Z = 1330                      # navmesh triangles whose centre is below this go too
STAIRWELLS = [(300, 900, -6452, -6100), (300, 900, -7060, -6708)]     # x0, x1, y0, y1 at nave level (the two openings)
NAV_STAIR_Z = 1430                      # navmesh triangles inside a stairwell below this: the stairs' upper half
FILL_FROM_X = (864, 1152)               # the aisle's floor column copied west (tiles on a 288 grid, 32-unit joints)
FILL_SHIFTS = (-288, -576)
FILL_MIN_X = 300                        # copies whose origin falls west of this are left out (the apse)
FILL_BASES = ('SMDAFloSol02', 'SMDAFloCon03', 'SMDAFloCon04')
FILL_DZ = -1.0                          # 1 under the nave floor: where a copy overlaps SureAI's floor, theirs shows
WALL_BASE = 'SMdFWInSol02'              # a 256 x 32 x 256 interior wall (bounds -128..127, -160..-127, 0..256)
WALL_X, WALL_TOP, WALL_SCALE = 304.0, 1442.0, 1.4       # its west face on the fill's west edge, under the fill
WALLS = [-6280.0, -6880.0]              # centre y of the north and the south stairwell's wall
IDS_LEDGER = os.path.join(HERE, 'hall-ids.json')       # source/prop key -> local FormID, so rebuilds keep them

CELL_EDID, CELL_NAME = 'ZNC_ZenHall', 'Hall of the First'
ID = dict(entry=0x80B, cell=0x80C, navm=0x80D, rift=0x80E, rift_light=0x80F, hub=0x828, decal_txst=0x829,
          decal=0x82A, circle_light=0x82B, zen=0x82C, ember=0x82D, circle_base=0x82E)
FREE = [(0x82F, 0x82F), (0x848, 0x8FF), (0xA94, 0xAFF), (0xCB7, 0xFFF)]   # the props, then the copies
RETIRED = [(0x800, 0x80A), (0x805, 0x805), (0x810, 0x827), (0x830, 0x847), (0x900, 0xA93), (0xB00, 0xCB6)]
LAST_ID = 0xFFF                         # ESL

# Necromancers records (build_ritual.py / zen.py)
ZEN_NPC = f'000E10:{NECRO}'
HUB_LINK = f'000E22:{NECRO}'
RIFT = f'000E8A:{NECRO}'
LIGHT_LIT = f'000E85:{NECRO}'           # ZNC_RitualLightLit: the rite running (violet, r 640)
RIFT_SCALE = 1.6                        # as ZNC_RitesQuestScript.RIFT_SCALE
DECAL_TEX = (r'Zenderal\Necromancers\RitualPentagram.dds', r'Zenderal\Necromancers\RitualPentagram_n.dds')

# The cell's light: the Sanctum's block (grey-gold daylight) darkened to a faintly red murk
LIGHTING = {'AmbientColor': '#00110C0C', 'DirectionalColor': '#00180A08', 'FogNearColor': '#000B0808',
            'FogFar': '4500', 'FogPower': '1', 'FogMax': '0.7', 'FogFarColor': '#000E0A0A',
            'DirectionalXPlus': '#00140E0D', 'DirectionalXMinus': '#00120D0C', 'DirectionalYPlus': '#00140E0D',
            'DirectionalYMinus': '#00120D0C', 'DirectionalZPlus': '#000B0909', 'DirectionalZMinus': '#001C0F0D'}
MUSIC = '0B366F' + SK                   # _00E_Music_Dungeon_Crypts
EMBER = dict(Radius='300', Color="'#00A8341C'", FadeValue='1.6')            # SolitudeInnFirePlacesDefault: 256, B4631C, 2.5
CIRCLE = dict(Radius='560', Color="'#00C02010'", FadeValue='2.2', FlickerPeriod='1.2')

# Zen's circle (picked 2026-12-05 from the navmesh on a 15-unit grid, sanctum_site.py): the crossing in front of
# Malphas' statue (2614, -6587) rises 38 over the nave in a step 180-200 west of HUB, so the decal (r 180) lies
# within 16 of flat; every point within ARENA (240 clear of the navmesh's edge) is floor. Overhead, the crossing's arch
# pieces (SMDAFloCon03) come down to 222 above the circle within 225 of it (measured from the meshes), so his ground
# probe starts HALL_PROBE above the circle there (ZNC_ZenScript.GroundZ). 1,470 from the entry: his intro line
# (INTRO_RANGE 1500) comes as the player arrives and looks down the nave.
HUB = (2170.0, -6580.0)
ARENA = 225
HALL_PROBE = 180                        # = ZNC_ZenScript.HALL_PROBE
ARENA_DZ = HALL_PROBE - 60
SCRIPT = os.path.join(HERE, '..', 'Scripts', 'source', 'ZNC_ZenScript.psc')
SPOT_ROOM = 25                          # a spawn spot (ZNC_ZenScript.SpawnSpot) this far at least from the navmesh's edge
SPOT_DZ = 50                            # ... and on his floor: GroundZ probes 120 over the circle's height out there
DECAL_WIDTH = 360
DECAL_DEPTH = 112                       # +-56: the ground under the whole decal must lie inside (asserted)
CANDLES, CANDLE_R = 12, 200
BONES = [('skull', 20, 215), ('skull', 75, 230), ('ribcage', 130, 220), ('skull', 165, 212), ('skull', 230, 228),
         ('ribcage', 255, 218), ('skull', 300, 214), ('skull', 335, 226)]       # (kind, degrees from his facing, radius)
DEAD = [(150, 300), (210, 300)]         # the crucified dead, flanking the statue behind him
BASES = {'candle': '0368B8' + SK, 'skull': '0C49EF' + SK, 'ribcage': '0C49ED' + SK, 'corpse': '14DA95' + SK,
         'xmarker_heading': '000034' + SK, 'coc_heading': '000032' + SK}
LIGHT_Z = 140
ENTRY = (700.0, -6580.0)                # the nave's west end; the rift behind, at the head of the stairs
RIFT_AT = (330.0, -6580.0)
EXIT_OUT = 300.0                        # the exit: this far from HUB toward the entry, past the crossing's step
EXIT_LIGHT = dict(Radius='520', Color="'#00FFD27A'", FadeValue='2.0', FlickerPeriod='3',
                  FlickerIntensityAmplitude='0.08', FlickerMovementAmplitude='0')   # the Sun Temple's gold
SCRIPTS = os.path.join(HERE, '..', 'Scripts', 'source')
FACE_EAST = math.pi / 2
NAVI_UNKNOWN2 = -1511415748             # constant on every Enderal NAVI entry (src/FogWood/tools/01)

FILE_RE = re.compile(r'^(.*) - ([0-9A-F]{6})_(.+)\.yaml$')
ITEM_RE = re.compile(r'^- MutagenObjectType: (\w+)\n((?:  .*\n)*)', re.M)
FK_RE = re.compile(r'\b([0-9A-F]{6}:(?:Skyrim\.esm|Enderal - Forgotten Stories\.esm|Update\.esm))\b')


def fk(local):
    return f'{local:06X}:{HALL}'


def read(p):
    with open(p, encoding='utf-8') as fh:
        return fh.read().replace('\r\n', '\n')


def spawn_spots():
    """ZNC_ZenScript.SpawnSpot's table, (dx, dy) from his hub in index order: where the dead, his Echoes and the
    Seconds appear (a random spot clear of the player, never a place picked at random round anyone)."""
    src = read(SCRIPT)
    body = re.search(r'^Function SpawnSpot\(.*?^EndFunction', src, re.M | re.S).group(0)
    spots = [(float(a), float(b)) for a, b in re.findall(r'Spot\[0\] = (-?[\d.]+)\s+Spot\[1\] = (-?[\d.]+)', body)]
    n = int(re.search(r'^Int Property SPOTS = (\d+) AutoReadOnly', src, re.M).group(1))
    assert len(spots) == n, ('SpawnSpot rows', len(spots), 'SPOTS', n)
    return spots


def seg_dist(px, py, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    l2 = (bx - ax) ** 2 + (by - ay) ** 2
    u = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / l2))
    return math.hypot(px - ax - u * (bx - ax), py - ay - u * (by - ay))


def nav_z(nm, x, y, near):
    """The navmesh's height at (x, y) nearest `near` (navedit.Nav), None off it."""
    best = None
    for t in nm.tris:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (nm.verts[i] for i in t['v'])
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9:
            continue
        l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
        l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
        if min(l1, l2, 1 - l1 - l2) < -1e-6:
            continue
        z = l1 * az + l2 * bz + (1 - l1 - l2) * cz
        if best is None or abs(z - near) < abs(best - near):
            best = z
    return best


def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text.rstrip('\n') + '\n')


def cell_file(tree, edid):
    hits = glob.glob(os.path.join(BASE, tree, 'Cells', '*', '*', f'{edid} - *', 'RecordData.yaml'))
    assert len(hits) <= 1, hits
    return hits[0] if hits else None


def bases():
    """FormKey -> (folder, EditorID, path) of every base record of base Enderal and Forgotten Stories (FS wins)."""
    out = {}
    for tree in ('Skyrim', 'EnderalFS'):
        for p in glob.glob(os.path.join(BASE, tree, '*', '*.yaml')):
            m = FILE_RE.match(os.path.basename(p))
            if m:
                out[f'{m.group(2)}:{m.group(3)}'] = (os.path.basename(os.path.dirname(p)), m.group(1), p)
    return out


def key_block(block, key):
    m = re.search(rf'^  {key}:.*\n(?:(?:    |  - ).*\n)*', block, re.M)
    return m.group(0) if m else ''


def items_of(text):
    out = []
    for name in ('Persistent', 'Temporary'):
        m = re.search(rf'^{name}:\n((?:(?:- |  ).*\n)*)', text + '\n', re.M)
        if m:
            for it in ITEM_RE.finditer(m.group(1)):
                block = it.group(0)
                out.append((name, it.group(1), re.search(r'^  FormKey: (.+?)$', block, re.M).group(1), block))
    return out


def navmesh_of(text):
    m = re.search(r'^NavigationMeshes:\n((?:(?:- |  ).*\n)*)', text + '\n', re.M)
    blocks = {re.match(r'- FormKey: (\S+)', b).group(1): b
              for b in re.findall(r'^- FormKey: .*\n(?:  .*\n)*', m.group(1), re.M)}
    assert set(blocks) == {SRC_NAVM} | OTHER_NAVM, sorted(blocks)
    return blocks[SRC_NAVM]


class Nav:
    def __init__(self, text):
        self.v = [[float(c) for c in s.split(',')] for s in
                  re.findall(r'^    - (-?[\d.E+-]+, -?[\d.E+-]+, -?[\d.E+-]+)$', text, re.M)]
        self.t = [tuple(int(c) for c in s.split(',')) for s in re.findall(r'^    - Vertices: (.*)$', text, re.M)]

    def height(self, x, y, near=None, dz=80):
        best = None
        for t in self.t:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (self.v[i] for i in t)
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9:
                continue
            l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            l3 = 1 - l1 - l2
            if min(l1, l2, l3) >= -1e-6:
                h = l1 * az + l2 * bz + l3 * cz
                if near is not None and abs(h - near) > dz:
                    continue
                if best is None or (near is not None and abs(h - near) < abs(best - near)):
                    best = h
        return best

    def centre(self):
        return [sum(v[i] for v in self.v) / len(self.v) for i in range(3)]


def placed(local, base, x, y, z, rz, persistent=False, extra='', scale=None, disabled=False):
    assert persistent or not disabled
    flags = '  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n' if persistent else ''
    if disabled:
        flags = '  MajorRecordFlagsRaw: 3072\n  SkyrimMajorRecordFlags:\n  - 0x400\n  - InitiallyDisabled\n'
    sc = f'  Scale: {scale}\n' if scale else ''
    return (f'- MutagenObjectType: PlacedObject\n  FormKey: {fk(local)}\n{flags}  Base: {base}\n{extra}{sc}'
            f'  Placement:\n    Position: {x:.4f}, {y:.4f}, {z:.4f}\n    Rotation: 0, 0, {rz % (2 * math.pi):.6f}\n')


def position(block):
    m = re.search(r'^  Placement:\n    Position: (.*)$', block, re.M)      # not a TeleportDestination's
    return [float(c) for c in m.group(1).split(',')]


def rotation(block):
    m = re.search(r'^  Placement:\n    Position: .*\n    Rotation: (.*)$', block, re.M)
    return [float(c) for c in m.group(1).split(',')] if m else [0.0, 0.0, 0.0]


def rot_matrix(rx, ry, rz):
    """local -> world for a placed ref's rotation (Mutagen radians): Rz(-rz) Ry(-ry) Rx(-rx), as the game draws it."""
    def R(axis, a):
        c, s = math.cos(a), math.sin(a)
        if axis == 'x':
            return [[1, 0, 0], [0, c, -s], [0, s, c]]
        if axis == 'y':
            return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(R('z', -rz), R('y', -ry)), R('x', -rx))


def built_base(block):
    """The base a copy is placed with: the fires burn as embers, the banners hang withered."""
    base = re.search(r'^  Base: (.+?)$', block, re.M).group(1)
    return {FIRE_LIGHT: fk(ID['ember']), BANNER: BANNER_WITHERED}.get(base, base)


def placement_key(base, block):
    m = re.search(r'^  Placement:\n    Position: (.*)\n(?:    Rotation: (.*)\n)?', block, re.M)
    return base, m.group(1).strip(), (m.group(2) or '').strip()


def load_ledger(items, base_of):
    """hall-ids.json, or (first run after the 2026-12-05 Sanctum build) seeded from the build in HallESP: every copy
    there is matched to its source ref by base and placement, so it keeps its FormID."""
    if os.path.exists(IDS_LEDGER):
        with open(IDS_LEDGER, encoding='utf-8') as fh:
            return json.load(fh)
    old = glob.glob(os.path.join(OUT, 'Cells', '*', '*', f'{CELL_EDID} - *', 'RecordData.yaml'))
    assert len(old) == 1, 'no ID ledger and no earlier build to seed it from'
    prev = {}
    for lst, typ, k, b in items_of(read(old[0])):
        if not k.endswith(':' + HALL) or typ != 'PlacedObject':
            continue
        key = placement_key(re.search(r'^  Base: (.+?)$', b, re.M).group(1), b)
        prev.setdefault(key, []).append(k.split(':')[0])
    copies = {}
    for lst, typ, k, b in items:
        if typ != 'PlacedObject':
            continue
        hit = prev.get(placement_key(base_of(b), b))
        if hit:
            assert len(hit) == 1, ('two earlier copies share a base and a placement', k, hit)
            copies[k] = hit[0]
    assert len(set(copies.values())) == len(copies)
    return {'copies': copies, 'added': {}, 'released': []}


def rotation_z(block):
    m = re.search(r'^  Placement:\n    Position: .*\n    Rotation: (.*)$', block, re.M)
    return float(m.group(1).split(',')[2]) if m else 0.0


def light_record(path, local, edid, changes):
    """A copy of a light base record (verbatim but for the fields named)."""
    t = read(path)
    t = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(local), t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ' + edid, t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    for k, v in changes.items():
        t, c = re.subn(rf'^{k}: .*$', f'{k}: {v}', t, count=1, flags=re.M)
        assert c == 1, (edid, k)
    return t


def quoted(v):
    return f"'{v}'" if v.startswith('#') else v


FLOOR_HINT, FLOOR_DZ = 1460, 80         # the nave (1445) and the crossing (1482), not the undercroft or the gallery


def main():
    bs = bases()
    models = {}

    def info(block):
        """(folder, EditorID, model) of a placed ref's base."""
        m = re.search(r'^  Base: (.+?)$', block, re.M)
        if not m:
            return '-', '-', ''
        b = bs.get(m.group(1))
        if not b:
            return '?', '?', ''
        if m.group(1) not in models:
            mm = re.search(r'^Model:\n  File: (.*)$', read(b[2]), re.M)
            models[m.group(1)] = mm.group(1).strip().strip("'") if mm else ''
        return b[0], b[1], models[m.group(1)]

    src = cell_file('Skyrim', SRC)
    text = read(src)
    items = items_of(text)
    fs = cell_file('EnderalFS', SRC)
    if fs:
        fs_items = items_of(read(fs))
        assert len(fs_items) == FS_ADDED and all(k.endswith(':' + FS) and info(b)[0] == 'Furniture'
                                                 for _, _, k, b in fs_items), \
            'Forgotten Stories now changes more of the Sanctum than its five chairs: merge it (penny.py)'
    nav_text = navmesh_of(text)
    nav = Nav(nav_text)

    def why(typ, block):
        m = re.search(r'^  MajorRecordFlagsRaw: (\d+)$', block, re.M)
        if m and int(m.group(1)) & 0x820:
            return 'initially disabled'
        folder, edid, model = info(block)
        if typ == 'PlacedNpc' or folder in DROP_FOLDERS:
            return DROP_FOLDERS.get(folder, 'priests and guards')
        for rx, reason in DROP_EDIDS:
            if re.search(rx, edid):
                return reason
        if re.search(KEEP_MODELS, model, re.I):
            return "the undercroft's candles" if position(block)[2] < UNDERCROFT_Z else None
        for rx, reason in DROP_MODELS:
            if re.search(rx, model, re.I):
                return reason
        if top_z(block) < CRYPT_Z:
            return 'the sealed crypt'
        return None

    bounds = {}

    def base_bounds(block):
        m = re.search(r'^  Base: (.+?)$', block, re.M)
        b = bs.get(m.group(1)) if m else None
        if not b:
            return None
        if m.group(1) not in bounds:
            mm = re.search(r'^ObjectBounds:\n  First: (.*)\n  Second: (.*)$', read(b[2]), re.M)
            bounds[m.group(1)] = ([float(c) for c in mm.group(1).split(',')],
                                  [float(c) for c in mm.group(2).split(',')]) if mm else None
        return bounds[m.group(1)]

    def footprint(block):
        """x, y of the middle of a placed ref's base bounds, rotated (its position if it has none)."""
        x, y, z = position(block)
        bb = base_bounds(block)
        if not bb:
            return x, y
        c = [(bb[0][i] + bb[1][i]) / 2 for i in range(3)]
        R = rot_matrix(*rotation(block))
        return x + sum(R[0][i] * c[i] for i in range(3)), y + sum(R[1][i] * c[i] for i in range(3))

    def top_z(block):
        """World height of a placed ref's top: its base's object bounds, scaled and rotated (its position if none)."""
        z = position(block)[2]
        bb = base_bounds(block)
        if not bb or bb[0] == bb[1]:
            return z
        sc = re.search(r'^  Scale: (.*)$', block, re.M)
        s = float(sc.group(1)) if sc else 1.0
        row = rot_matrix(*rotation(block))[2]
        return z + s * max(row[0] * cx + row[1] * cy + row[2] * cz
                           for cx in (bb[0][0], bb[1][0]) for cy in (bb[0][1], bb[1][1]) for cz in (bb[0][2], bb[1][2]))

    dropped = {}
    for lst, typ, k, b in items:
        r = why(typ, b)
        if r:
            dropped[k] = r
    all_src = {k for _, _, k, _ in items}

    # FormIDs: the props first (fixed order from FREE), then every copy keeps the ID the ledger gives it; new copies
    # and added pieces take never-used IDs first, then IDs the ledger released (refs since left out: static refs carry
    # nothing in a save, so a released ID can serve again)
    fixed = set(ID.values())
    free_all = [i for lo, hi in FREE for i in range(lo, hi + 1)]
    assert not fixed & set(free_all) and len(set(free_all)) == len(free_all)
    n_props = CANDLES + len(BONES) + len(DEAD) + len(NAVE_CANDLES)
    prop_ids = free_all[:n_props]
    ledger = load_ledger(items, built_base)
    ever = {int(v, 16) for part in ('copies', 'added') for v in ledger[part].values()} | \
           {int(v, 16) for v in ledger['released']}
    assert not ever & set(prop_ids), 'a ledger ID collides with the props: FREE or the props changed'
    assert ever <= set(free_all), ('a ledger ID outside FREE', sorted(hex(i) for i in ever - set(free_all)))
    never = [i for i in free_all[n_props:] if i not in ever]
    released = sorted(int(v, 16) for v in ledger['released'])
    for k in sorted(ledger['copies']):
        if k in dropped or k not in all_src:
            released.append(int(ledger['copies'].pop(k), 16))

    def alloc():
        if never:
            return never.pop(0)
        assert released, 'the hall runs out of FormIDs: leave more out'
        return released.pop(0)

    mapping = {}
    for lst, typ, k, b in items:
        if k not in dropped:
            if k not in ledger['copies']:
                ledger['copies'][k] = f'{alloc():03X}'
            mapping[k] = fk(int(ledger['copies'][k], 16))
    added_used = set()

    def added_id(key):
        added_used.add(key)
        if key not in ledger['added']:
            ledger['added'][key] = f'{alloc():03X}'
        return int(ledger['added'][key], 16)

    copy_ids = sorted(int(v.split(':')[0], 16) for v in mapping.values())
    assert len(set(copy_ids)) == len(copy_ids)
    mapping[SRC_NAVM] = fk(ID['navm'])
    mapping[SRC_FK] = fk(ID['cell'])

    def remap(t):
        return FK_RE.sub(lambda m: mapping.get(m.group(1), m.group(1)), t)

    pers, temp = [], []
    sealed = embers = banners = 0
    positions = {}
    for lst, typ, k, b in items:
        if k in dropped:
            continue
        positions[k] = position(b)
        for key in ('EditorID', 'Version2', 'LocationReference', 'PersistentLocation', 'Owner', 'FactionRank'):
            b = re.sub(rf'^  {key}: .*\n', '', b, flags=re.M)
        for key in ('LocationRefTypes', 'TeleportDestination', 'NavigationDoorLink'):
            blk = key_block(b, key)
            if blk:
                assert key != 'TeleportDestination' or LOAD_DOORS.get(k) == info(b)[1], (k, info(b)[1])
                b = b.replace(blk, '', 1)
                sealed += key == 'TeleportDestination'
        if k in LOAD_DOORS:
            assert 'Lock:' not in b
            # 255 = needs a key (no key exists): Enderal's own YAML spells it so; 'RequiresKey' reads back as 255
            b = b.replace('  Placement:\n', '  Lock:\n    Level: 255\n    Unused: 0x000000\n'
                                            '    Unused2: 0x0000000000000000000000\n  Placement:\n', 1)
        for key in ('LinkedReferences', 'ActivateParents'):
            blk = key_block(b, key)
            if blk and any(f'Reference: {d}' in blk for d in dropped):
                entries = re.findall(r'^(?:  - |    - ).*\n(?:(?:      |    ).*\n)*', blk, re.M)
                keep = [e for e in entries if not any(f'Reference: {d}' in e for d in dropped)]
                assert not keep, (k, key, 'mixed links to dropped and kept refs: handle it')
                b = b.replace(blk, '', 1)
        if f'  Base: {FIRE_LIGHT}\n' in b:                  # the fires burn low
            b = b.replace(f'  Base: {FIRE_LIGHT}\n', f'  Base: {fk(ID["ember"])}\n', 1)
            embers += 1
        if f'  Base: {BANNER}\n' in b:                      # the Order's banners hang withered
            b = b.replace(f'  Base: {BANNER}\n', f'  Base: {BANNER_WITHERED}\n', 1)
            banners += 1
        b = re.sub(r'^  FormKey: \S+$', '  FormKey: ' + mapping[k], b, count=1, flags=re.M)
        b = remap(b)
        left = [x for x in FK_RE.findall(b) if x in all_src or x in (SRC_NAVM, SRC_FK) or x in OTHER_NAVM]
        assert not left, ('a copy still names a source ref', k, left)
        (pers if lst == 'Persistent' else temp).append(b)
    assert sealed == len([d for d in LOAD_DOORS if d not in dropped]) == SEALED, sealed
    assert embers == EMBERS and banners == 12, ('the Sanctum changed: recheck the swaps', embers, banners)
    assert bs[BANNER][1] == '_00E_Ark_BannerOrder' and bs[BANNER_WITHERED][1] == '_00E_Ark_BannerOrderWithered'
    assert bs[FIRE_LIGHT][1] == 'SolitudeInnFirePlacesDefault'

    # the navmesh: ours, in our cell, no door triangles (the doors lead nowhere now)
    nv = re.sub(r'^- FormKey: \S+$', f'- FormKey: {fk(ID["navm"])}', nav_text, count=1, flags=re.M)
    nv, c = re.subn(r'^(      Parent: )\S+$', rf'\g<1>{fk(ID["cell"])}', nv, count=1, flags=re.M)
    assert c == 1
    nv, c = re.subn(r'^    DoorTriangles:\n(?:    - .*\n(?:      .*\n)*)+', '', nv, count=1, flags=re.M)
    assert c == 1
    nv, c = re.subn(r'^      - Door\n', '', nv, flags=re.M)
    assert c == DOOR_TRIANGLES, c
    nv = remap(nv)
    assert not [x for x in FK_RE.findall(nv) if x in all_src or x in (SRC_FK, SRC_NAVM) or x in OTHER_NAVM], \
        'navmesh names a source ref'
    # ... and none over the sealed crypt: the undercroft and the stairs down into it (navedit re-links the edges)
    navedit.self_check(nv)
    nm = navedit.Nav(nv)

    def centre(t):
        return [sum(nm.verts[i][c] for i in t['v']) / 3 for c in range(3)]
    doomed = [ti for ti, t in enumerate(nm.tris)
              if centre(t)[2] < NAV_CRYPT_Z or (centre(t)[2] < NAV_STAIR_Z and any(
                  x0 <= centre(t)[0] <= x1 and y0 <= centre(t)[1] <= y1 for x0, x1, y0, y1 in STAIRWELLS))]
    n_tris = len(nm.tris)
    nm.drop(doomed)
    nm.compact()
    nm.relink()
    assert all(centre(t)[2] >= NAV_CRYPT_Z for t in nm.tris)
    nav_cut = (n_tris, len(doomed))
    nv = nm.text()

    # the entry, at the nave's west end, facing down it
    ex, ey = ENTRY
    ez = nav.height(ex, ey, FLOOR_HINT, FLOOR_DZ)
    assert ez is not None, 'the entry is off the navmesh'
    for i in range(8):
        a = i * math.pi / 4
        assert nav.height(ex + 60 * math.cos(a), ey + 60 * math.sin(a), ez) is not None, 'the entry at the navmesh edge'
    pers.append(placed(ID['entry'], BASES['coc_heading'], ex, ey, ez, FACE_EAST, True))

    # the rift back out, behind the entry at the head of the stairs, facing the nave
    rx, ry = RIFT_AT
    rz = nav.height(rx, ry, ez, 40)
    assert rz is not None, 'the rift is off the navmesh'
    assert math.dist((rx, ry), (ex, ey)) > 220 + 30, 'the entry inside the rift\'s arming range (ZNC_RiftScript.ARM)'
    pers.append(placed(ID['rift'], RIFT, rx, ry, rz, FACE_EAST, True, scale=RIFT_SCALE))
    temp.append(placed(ID['rift_light'], LIGHT_LIT, rx, ry, rz + 120, 0.0))

    # Zen's circle
    hx, hy = HUB
    hz = nav.height(hx, hy, FLOOR_HINT, FLOOR_DZ)
    assert hz is not None
    for r in range(0, DECAL_WIDTH // 2 + 1, 20):
        for i in range(max(1, int(2 * math.pi * r / 20))):
            a = 2 * math.pi * i / max(1, int(2 * math.pi * r / 20))
            z = nav.height(hx + r * math.cos(a), hy + r * math.sin(a), hz)
            assert z is not None and abs(z - hz) < DECAL_DEPTH / 2 - 16, ('the decal\'s ground', r, a, z, hz)
    arena_dz = 0.0
    for r in range(0, ARENA + 1, 20):                       # his flee lands anywhere in here: floor, under the probe
        for i in range(max(1, int(2 * math.pi * r / 20))):
            a = 2 * math.pi * i / max(1, int(2 * math.pi * r / 20))
            z = nav.height(hx + r * math.cos(a), hy + r * math.sin(a), hz, dz=200)
            assert z is not None and abs(z - hz) < ARENA_DZ, ('the arena\'s floor', r, round(math.degrees(a)), z, hz)
            arena_dz = max(arena_dz, abs(z - hz))
    # his spawn spots: on the built navmesh, on his floor, SPOT_ROOM clear of its edge (a pillar, a wall, the stairs)
    edge_of = nm.shared_vertex_links()
    rim = [(nm.verts[t['v'][e]], nm.verts[t['v'][(e + 1) % 3]]) for ti, t in enumerate(nm.tris) for e in range(3)
           if edge_of[ti][e] < 0]
    spot_room = []
    for i, (dx, dy) in enumerate(spawn_spots()):
        z = nav_z(nm, hx + dx, hy + dy, hz)
        assert z is not None and abs(z - hz) < SPOT_DZ, ('a spawn spot off his floor', i, dx, dy, z, hz)
        room = min(seg_dist(hx + dx, hy + dy, a, b) for a, b in rim if abs((a[2] + b[2]) / 2 - z) < 100)
        assert room >= SPOT_ROOM, ('a spawn spot at the navmesh\'s edge', i, dx, dy, round(room))
        spot_room.append(room)
    face = math.atan2(ex - hx, ey - hy)                     # Zen and his circle face the nave
    pers.append(placed(ID['hub'], BASES['xmarker_heading'], hx, hy, hz, face, True))
    pers.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(ID["zen"])}\n  MajorRecordFlagsRaw: 1024\n'
                f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {ZEN_NPC}\n  LinkedReferences:\n'
                f'  - KeywordOrReference: {HUB_LINK}\n    Reference: {fk(ID["hub"])}\n'
                f'  Placement:\n    Position: {hx:.4f}, {hy:.4f}, {hz:.4f}\n    Rotation: 0, 0, {face % (2 * math.pi):.6f}\n')
    temp.append(f'- MutagenObjectType: PlacedObject\n  FormKey: {fk(ID["decal"])}\n  Base: {fk(ID["decal_txst"])}\n'
                f'  Placement:\n    Position: {hx:.4f}, {hy:.4f}, {hz:.4f}\n'
                f'    Rotation: {math.pi / 2:.6f}, 0, {face % (2 * math.pi):.6f}\n')
    temp.append(placed(ID['circle_light'], fk(ID['circle_base']), hx, hy, hz + LIGHT_Z, 0.0))
    # the way out once he is dead: toward the entry past the crossing's step, on the nave floor, facing his circle
    xx, xy = hx + EXIT_OUT * math.sin(face), hy + EXIT_OUT * math.cos(face)
    xz = nav.height(xx, xy, hz, 120)
    assert xz is not None, 'the exit is off the navmesh'
    for i in range(8):
        a = i * math.pi / 4
        assert nav.height(xx + 90 * math.cos(a), xy + 90 * math.sin(a), xz) is not None, 'the exit at the navmesh edge'
    exit_id, exit_light, exit_light_base = (added_id('exit:portal'), added_id('exit:light'),
                                            added_id('exit:light_base'))
    for script in ('ZNC_RiftScript.psc', 'ZNC_RitesQuestScript.psc'):
        m = re.search(r'^Int Property HALL_EXIT = 0x([0-9A-F]+) AutoReadOnly', read(os.path.join(SCRIPTS, script)), re.M)
        assert m and int(m.group(1), 16) == exit_id, (script, 'HALL_EXIT must be 0x%X' % exit_id)
    pers.append(placed(exit_id, RIFT, xx, xy, xz, face + math.pi, True, scale=RIFT_SCALE, disabled=True))
    temp.append(placed(exit_light, fk(exit_light_base), xx, xy, xz + 120, 0.0,
                       extra=f'  EnableParent:\n    Reference: {fk(exit_id)}\n    Unknown: 0x000000\n'))
    props = []
    for i in range(CANDLES):
        a = face + 2 * math.pi * i / CANDLES
        props.append(('candle', a, CANDLE_R, a + math.pi))
    for kind, deg, r in BONES:
        a = face + math.radians(deg)
        props.append((kind, a, r, a + math.radians(37 * len(props))))
    for deg, r in DEAD:
        a = face + math.radians(deg)
        props.append(('corpse', a, r, a + math.pi))               # facing the circle
    pid = iter(prop_ids)
    placed_n = 0
    for kind, a, r, rot in props:
        spot = None                     # candles exactly on their ring; bones and the dead slide to walkable ground
        tries = [(0, 0)] if kind == 'candle' else [(dr, da) for dr in (0, -30, 30, -60, 60) for da in (0, -6, 6, -12, 12)]
        for dr, da in tries:
            aa = a + math.radians(da)
            x, y = hx + (r + dr) * math.sin(aa), hy + (r + dr) * math.cos(aa)
            z = nav.height(x, y, hz)
            if z is not None:
                spot = (x, y, z)
                break
        assert spot, (kind, round(math.degrees(a - face)), r, 'off the navmesh')
        x, y, z = spot
        temp.append(placed(next(pid), BASES[kind], x, y, z, rot))
        placed_n += 1
    for c in NAVE_CANDLES:                                  # a dim ember over each candle cluster along the nave
        x, y, z = positions[c + SK]
        temp.append(placed(next(pid), fk(ID['ember']), x, y, z + NAVE_CANDLE_Z, 0.0, extra=f'  Radius: {NAVE_CANDLE_R}\n'))
        placed_n += 1
    assert next(pid, None) is None

    # the stairwells floored: the aisle's own floor pieces, one and two grid steps west, 1 under the nave floor
    fill_bases = {b_fk: edid for b_fk, (folder, edid, path) in bs.items() if edid in FILL_BASES and b_fk.endswith(SK)}
    assert sorted(fill_bases.values()) == sorted(FILL_BASES), fill_bases
    def spot(base, x, y, z, rz):
        return base, round(x), round(y), round(z), round(rz % (2 * math.pi), 2) % round(2 * math.pi, 2)
    kept_floor = {spot(re.search(r'^  Base: (.+?)$', b, re.M).group(1), *position(b), rotation(b)[2])
                  for lst, typ, k, b in items if k not in dropped and typ == 'PlacedObject'}
    fills = skipped = 0
    for lst, typ, k, b in items:
        base = re.search(r'^  Base: (.+?)$', b, re.M)
        if typ != 'PlacedObject' or not base or base.group(1) not in fill_bases:
            continue
        x, y, z = position(b)
        rx_, ry_, rz_ = rotation(b)
        fx, fy = (round(c, 1) for c in footprint(b))    # where the piece lies (a joint strip's origin is its
        # tile's centre); rounded: a quarter-turn's float error put one strip at 863.99999, just outside the column
        if not (FILL_FROM_X[0] <= fx < FILL_FROM_X[1] and abs(z - 1444) < 2) or \
                not any(y0 <= fy <= y1 for x0, x1, y0, y1 in STAIRWELLS):
            continue
        assert k not in dropped and rx_ == 0 and ry_ == 0, (k, 'a tilted or left-out aisle floor piece')
        for dx in FILL_SHIFTS:
            nx = x + dx
            if fx + dx < FILL_MIN_X:
                continue
            if spot(base.group(1), nx, y, z, rz_) in kept_floor:          # SureAI's own piece is there already
                skipped += 1
                continue
            temp.append(placed(added_id(f'fill:{k}:{dx}'), base.group(1), nx, y, z + FILL_DZ, rz_))
            fills += 1
    assert fills >= 8, fills
    # ... and walled off from the apse: the space under the new floor would show from there
    wall = [b_fk for b_fk, (folder, edid, path) in bs.items() if edid == WALL_BASE]
    assert len(wall) == 1, wall
    for i, wy in enumerate(WALLS):
        # rotated -90 degrees, the wall's 32-unit body (local y -160..-127) lies east of its origin, its face at x +128
        temp.append(placed(added_id(f'wall:{i}'), wall[0], WALL_X - 128 * WALL_SCALE, wy,
                           WALL_TOP - 256 * WALL_SCALE, -math.pi / 2, scale=WALL_SCALE))
    for key in sorted(ledger['added']):
        if key not in added_used:
            released.append(int(ledger['added'].pop(key), 16))
    in_use = {int(v, 16) for part in ('copies', 'added') for v in ledger[part].values()}
    ledger['released'] = [f'{i:03X}' for i in sorted(set(released) - in_use)]
    spare = len(never) + len(ledger['released'])

    # the cell: no sky, no water, darkened light, crypt music
    hdr = re.split(r'^(?:NavigationMeshes|Persistent|Temporary):', text, maxsplit=1, flags=re.M)[0]
    lit = re.search(r'^Lighting:\n(?:  .*\n)*', hdr, re.M).group(0)
    for key, val in LIGHTING.items():
        lit, c = re.subn(rf'^(\s+{key}): .*$', lambda m: f'{m.group(1)}: {quoted(val)}', lit, count=1, flags=re.M)
        assert c == 1, key
    keep = [lit]
    for key in ('AcousticSpace', 'ImageSpace'):
        m = re.search(rf'^{key}:.*\n(?:  .*\n)*', hdr, re.M)
        assert m, key
        keep.append(m.group(0))
    keep.insert(2, f'Music: {MUSIC}\n')
    assert '- IsInteriorCell' in hdr
    header = (f'FormKey: {fk(ID["cell"])}\nEditorID: {CELL_EDID}\nName:\n  TargetLanguage: English\n'
              f'  Value: {json.dumps(CELL_NAME)}\nFlags:\n- IsInteriorCell\n' + ''.join(keep))
    blk, sub = str(ID['cell'] % 10), str((ID['cell'] // 10) % 10)
    shutil.rmtree(OUT, ignore_errors=True)
    write('Cells/GroupRecordData.yaml', '{}')
    write(f'Cells/{blk}/GroupRecordData.yaml', f'BlockNumber: {blk}\nGroupType: InteriorCellBlock\nUnknown: 16843009')
    write(f'Cells/{blk}/{sub}/GroupRecordData.yaml', f'BlockNumber: {sub}\nGroupType: InteriorCellSubBlock\nUnknown: 16843009')
    write(f'Cells/{blk}/{sub}/{CELL_EDID} - {ID["cell"]:06X}_{HALL}/RecordData.yaml',
          header + 'NavigationMeshes:\n' + nv + 'Persistent:\n' + ''.join(pers) + 'Temporary:\n' + ''.join(temp))

    # the lights: the Sanctum's fireplace light, dimmer and redder; a red one over the circle
    fire = bs[FIRE_LIGHT][2]
    write(f'Lights/ZNC_HallEmber - {ID["ember"]:06X}_{HALL}.yaml', light_record(fire, ID['ember'], 'ZNC_HallEmber', EMBER))
    write(f'Lights/ZNC_HallCircleLight - {ID["circle_base"]:06X}_{HALL}.yaml',
          light_record(fire, ID['circle_base'], 'ZNC_HallCircleLight', CIRCLE))
    write(f'Lights/ZNC_HallExitLight - {exit_light_base:06X}_{HALL}.yaml',
          light_record(fire, exit_light_base, 'ZNC_HallExitLight', EXIT_LIGHT))

    # the decal's texture set (build_ritual.decal's shape, our width)
    w = DECAL_WIDTH
    write(f'TextureSets/ZNC_ZenHallDecal - {ID["decal_txst"]:06X}_{HALL}.yaml', '\n'.join([
        'FormKey: ' + fk(ID['decal_txst']), 'EditorID: ZNC_ZenHallDecal', 'Diffuse: ' + DECAL_TEX[0],
        'NormalOrGloss: ' + DECAL_TEX[1], 'Decal:', f'  MinWidth: {w}', f'  MaxWidth: {w}', f'  MinHeight: {w}',
        f'  MaxHeight: {w}', f'  Depth: {DECAL_DEPTH}', '  Shininess: 400', '  ParallaxScale: 1', '  ParallaxPasses: 4',
        '  Flags:', '  - AlphaBlending', '  - NoSubtextures', '  - 0x10', '  - 0x20', '  - 0x40', '  Unknown: 127',
        "  Color: '#00FFFFFF'", 'Flags:', '- NoSpecularMap']))

    # the navmesh info map: FS's NAVI with the hall's entry alone (no load doors)
    point = ', '.join(f'{v:.4f}' for v in Nav(nv).centre())
    write(f'NavigationMeshInfoMaps/000802_{FS}.yaml', '\n'.join([
        f'FormKey: 000802:{FS}', 'Version2: 1', 'NavMeshVersion: 12', 'MapInfos:', f'- NavigationMesh: {fk(ID["navm"])}',
        f'  Point: {point}', f'  Unknown2: {NAVI_UNKNOWN2}', '  Parent:',
        '    MutagenObjectType: NavigationMapInfoCellParent', f'    ParentCell: {fk(ID["cell"])}']))

    # the plugin header: masters from every FormKey written
    used = set()
    for dirpath, _, files in os.walk(OUT):
        for f in files:
            used |= set(re.findall(r'[0-9A-F]{6}:([^\r\n:]+?\.(?:esm|esp|esl))', read(os.path.join(dirpath, f))))
    used.discard(HALL)
    masters = ['Skyrim.esm', 'Update.esm', FS, NECRO]
    assert used <= set(masters), ('unexpected masters', used - set(masters))
    lines = ['SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', f'ModKey: {HALL}',
             'GameRelease: EnderalSE', 'ModHeader:', '  Flags:', '  - Small', '  Stats:', '    Version: 1.7',
             '  Author: Zenderal',
             '  Description: Hall of the First, where Zen, First of the Unsent, waits behind the rift the Unsent\'s '
             'broken rites open.', '  MasterReferences:']
    for m in masters:
        lines += [f'  - Master: {m}', '    FileSize: 0']
    lines += ['  INTV: 1']
    write('RecordData.yaml', '\n'.join(lines))
    with open(os.path.join(OUT, 'spriggit-meta.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE',
                   'ModKey': HALL}, fh, indent=2)
        fh.write('\n')

    ids = [int(x, 16) for x in re.findall(r'FormKey: ([0-9A-F]{6}):' + re.escape(HALL),
                                         '\n'.join(read(os.path.join(d, f)) for d, _, fs in os.walk(OUT)
                                                   for f in fs if f.endswith('.yaml')))]
    assert len(ids) == len(set(ids)), 'duplicate FormIDs'
    assert max(ids) <= LAST_ID
    reused = [f'{i:X}' for i in ids if any(lo <= i <= hi for lo, hi in RETIRED)]
    assert not reused, ('a retired FormID is back', reused)
    why_n = {}
    for r in dropped.values():
        why_n[r] = why_n.get(r, 0) + 1
    with open(IDS_LEDGER, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(ledger, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print(f'{CELL_NAME}: {len(copy_ids)} objects copied from {SRC} (copies {copy_ids[0]:X}-{copy_ids[-1]:X}, '
          f'{spare} FormIDs left), {fills} floor pieces over the stairwells ({skipped} already there), '
          f'{len(WALLS)} walls, navmesh {nav_cut[0]} -> {nav_cut[0] - nav_cut[1]} triangles; {len(dropped)} left out ('
          + '; '.join(f'{n} {r}' for r, n in sorted(why_n.items(), key=lambda t: -t[1])) + '), '
          f'{sealed} doors sealed, {embers} fires as embers, {banners} banners withered; entry {ex:.0f}, {ey:.0f}, '
          f'{ez:.0f}; rift {rx:.0f}, {ry:.0f}; exit 0x{exit_id:X} at {xx:.0f}, {xy:.0f}, {xz:.0f}; Zen at {hx:.0f}, {hy:.0f}, {hz:.0f} ({math.dist((hx, hy), (ex, ey)):.0f} '
          f'from the entry; arena floor within {arena_dz:.0f} of his circle out to {ARENA}; {len(spot_room)} spawn '
          f'spots, {min(spot_room):.0f}+ from the navmesh edge); {placed_n} props; '
          f'{len(ids)} own FormIDs; masters: {", ".join(masters)}')


if __name__ == '__main__':
    main()
