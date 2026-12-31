"""Plan the Unsent's camps across Vyn. Writes `camps.json` (committed; 03-build-camps.py turns it into
placed refs). Deterministic: the same inputs give the same plan.

Curator's brief (2026-11-29): a new enemy faction of renegade Phasmalists, from death knights in full armor to
necromancers in robes summoning undead, allied with the undead; overworld camps; tiers across the whole game.

Enderal has no leveled NPC lists: every enemy has a fixed level (its EditorID's `_NNE_` prefix) and the map is
banded by region. So each camp takes the tier of its surroundings: the median level of the hostile NPCs Enderal
(and the list) places within LEVEL_RADIUS of it. Tier thresholds and camp line-ups are roster.py's.

Reading, navmesh and clearance rules are Zenderal - Goblins' (src/Goblins/tools/02-plan-packs.py, imported) with
its sources replaced: Enderal 2.1's masters (reference/base-2.1.4.4) and every enabled Ultra plugin from the
00a-serialize-all dump, up to where this plugin loads (before PG_1.esp / DynDOLOD.esp). What differs from Goblins:
  * a site is any flat walkable navmesh triangle outside the excluded regions (no wild-animal anchor);
  * quest spots: Enemy Density's rule (QUEST_CLEAR of any ref whose base EditorID names a quest, a trigger box or a
    scene trigger, or of any persistent placed NPC);
  * no site within PACK_CLEAR of a Zenderal - Goblins pack or an Enemy Density group, CLEAR_NPC of any creature;
  * the camp's props need a flat patch: every prop spot is on a navmesh triangle within PROP_FLAT of level.

Usage:  python 02-plan-camps.py <all dir> [<cache.pickle>] [--revise]      (numpy: no -I)

2026-12-08, even ground (evLRise: a rite's circle and candles on a lake by the Vatyr Encampment, the Unsent swimming;
the curator: every rite on even enough ground and space): every camp is judged AS BUILT - its circle relaid
(relay_ritual) and its props settled onto Enderal's LAND (vyn_terrain; the navmesh the camps were laid on floats on
lakes and cuts under bumps) - and re-sited on the nearest even open candidate when it stands over water (LAND under the
water level and the navmesh STATIC_GAP above it), has a tree trunk within TRUNK_CLEAR of its centre, its circle does
not fit, or its ground is uneven: the ring's props spanning more than RING_SPREAD of height, the whole camp more than
CAMP_SPREAD, or (a terrain camp) its props/members off the LAND past UNEVEN_TOL by the rules in site_fault. A
candidate must do better (CAND_SPREAD, every prop within GROUND_TOL of the LAND, none in a trunk / fence / road piece
/ rock, the circle fitting), from its own tier's band first, then the neighbouring bands, then at 3/4 of SITE_SPACING;
camps that must move (water, trunk, circle) pick first. Every other camp is settled in place: props set down on the
LAND's plane (flat ones re-tilted), props in objects or on rough ground dropped, buried members lifted; a ref moved
more than REID_TOL gets a new FormID and its old one retires (camps.json `retired_refs`, read by 03: a save keeps a
placed ref where an earlier build had it, so a retired ID is never reused).

`--revise` keeps the LIVE plan (camps.json) as it stands and only re-sites and settles: a fresh plan no longer
reproduces the shipped one (a rerun of the committed code on the same dump gives 30 camps, 21 of 31 centres: the
plan was built from other inputs), so revising is the only save-safe way to change it. Survivors keep every ref, a
moved camp's chest keeps its predecessor's document (no assign_chests), zen.json (the retired outdoor arena) is left
alone. Without --revise the plan is made afresh (new camps; only matching centres keep refs).
"""
import collections
import glob
import copy
import importlib.util
import json
import math
import os
import pickle
import random
import re
import statistics
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
_spec = importlib.util.spec_from_file_location('goblins_plan', os.path.join(REPO, 'src', 'Goblins', 'tools', '02-plan-packs.py'))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)                      # reads sys.argv[1] (<all dir>) like this script
import build_lore                                # noqa: E402
import build_ritual                              # noqa: E402
import roster                                    # noqa: E402
import vyn_terrain                               # noqa: E402

CACHE = sys.argv[2] if len(sys.argv) > 2 else None
OUT = os.path.join(HERE, 'camps.json')
REVISE = len(sys.argv) > 3 and sys.argv[3] == '--revise'   # keep the live plan, re-site only the camps off even ground
ZEN_OUT = os.path.join(HERE, 'zen.json')
OWN = 'Zenderal - Necromancers.esp'
LOAD_BEFORE = 'PG_1.esp'                         # this plugin sorts right before PG Patcher's / DynDOLOD's plugins
SEED = 20261129
FAIL = collections.Counter()
BASE21 = [('Skyrim.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'Skyrim')),
          ('Update.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'Update')),
          ('Enderal - Forgotten Stories.esm', os.path.join(REPO, 'reference', 'base-2.1.4.4', 'EnderalFS'))]
OTHER_PLANS = [os.path.join(REPO, 'src', 'Goblins', 'tools', 'goblin-packs.json'),
               os.path.join(REPO, 'src', 'EnemyDensity', 'tools', 'enemy-groups.json')]

QUEST_CLEAR = 3000
PACK_CLEAR = 3500                # a Goblins pack or an Enemy Density group
CLEAR_NPC = 1500                 # any existing creature: a camp is its own encounter
SITE_SPACING = 9000
LEVEL_RADIUS = 9000
LEVEL_MIN_SAMPLES = 4
# 2026-12-07 (curator, after a rite laid on a lake's swimming navmesh: "this ritual site needs completely moving to
# somewhere on solid ground", "make sure all ritual sites are on even enough ground and space"): Enderal's LAND under
# every prop and member (vyn_terrain), not only the navmesh, which floats on water and cuts under bumps. A camp whose
# centre stands on a static (a mountain mesh, a ruin: the navmesh far above the LAND all over) keeps the navmesh's word.
GROUND_TOL = 24                  # a prop or member this far off the LAND under it floats or sinks: uneven ground
UNEVEN_TOL = 40                  # an EXISTING camp is re-sited only past this (its circle, a quarter of its points, or any
#                                  point past 2.5x); smaller errors are settled in place (saves keep most of its refs)
CIRCLE_R = 230                   # the ritual circle, its candles and bones: the ground that must be even
RING_SPREAD = 80                 # the ring's props may stand on ground spanning this much height (static or LAND;
#                                  ~10 degrees across the ring; the LAND under a settled camp is bumpier than its navmesh)
CAMP_SPREAD = 160                # the whole camp's
CAND_SPREAD = (48, 120)          # a NEW site must do better: clearly even ground
STATIC_GAP = 40                  # the navmesh this far above the LAND at the centre = a static surface, no LAND test
WATER_UNDER = 20                 # LAND under the centre below the cell's water (Vyn's seas are 0) + this: a lake's navmesh
WATER_MARGIN = 96                # 2026-12-08 (curator: "no Ritual sites should be in bodies of water"; the Thur rite stood
#                                  in a pond 96 deep): no point of a camp within this of a PLACED water plane (a water
#                                  activator: Enderal's ponds and lakes above sea level; the cell's water is only the sea)
#                                  whose surface lies above the LAND there
TRUNK_CLEAR = (120, 45)          # no tree trunk this close to the centre / to a prop (shrubs, ferns, bushes don't count)
BLOCKER_CLEAR = 45               # no fence, wall, road piece, ruin, pillar... and no protruding rock this close to a prop
RELAY_TOL = 10                   # a terrain camp's prop more than this off the LAND is set down on it
REID_TOL = 24                    # a ref moved further than this since the last build gets a new FormID (a save keeps a
#                                  placed ref where it was: CLAUDE.md); its old one retires (camps.json retired_refs, 03)
SMALL_TREE = re.compile(r'Shrub|Fern|Bush|Thicket|Clover|Lupin|Rhodo|Calluna|Vurt|Flower|Grass|Mushroom|Ivy|Vine|Reed|'
                        r'Sapling|Stump|Field|Cluster|Heath|Moss|Weed|Lily|Cattail|Seaweed|Kelp|Log', re.I)
BLOCKER = re.compile(r'Fence|Wall|Road|Ruin|Pillar|Post|Gate|Bridge|Dock|Pier|Platform|Tower|House|Hut|Tent|Cart|Wagon|'
                     r'Scaffold|Stair|Arch|Column|Statue|Well|Shrine|Altar|Pole|Barrel|Crate', re.I)
ROCK = re.compile(r'^(Rock|Boulder)', re.I)
EDGE_R = 448                     # 2026-12-09 (tester: an Unsent rite by the Crossroads stood so near the mountain's edge
#                                  that its members fell off): no cliff edge within this of the centre or of a quarter of
#                                  the members, walked out along the navmesh (cliff_at)
EDGE_RUN = 512                   # past the gap the walkable surface must not come back within this (else: a rock, a trunk)
EDGE_DROP = 400                  # and the navmesh / LAND at the gap lies more than this below the walked height
EDGE_STEP = 32
# Zen, First of the Unsent's arena (zen.py, curator 2026-12-04): the clearest open ground among the tier-4 sites
ZEN_SPACING = 6000               # from every camp
ZEN_RINGS = (0, 100, 200, 300, 400, 500, 600)   # samples out to the arena's edge (ZNC_ZenScript ARENA 600)
ZEN_ANGLES = 24
ZEN_INNER = 200                  # every sample this close is walkable (the floor, his footwork)
ZEN_COVER = 0.85                 # of all samples walkable (2026-12-04: no Vyn site had all of them out to 700)
ZEN_FLAT = 0.6                   # navmesh flatness a sample needs
ZEN_HEIGHT = 120                 # every walkable sample within this of the centre's height (spot_ok's own limit)
ZEN_GRID = 512                   # one candidate per ZEN_GRID square (the pool is every navmesh triangle)
ZEN_SHORTLIST = 30               # sites passing the test before one is picked (highest level, then the flattest)
ZEN_FLOOR = 2.4                  # the lit pentagram's scale (quad half 145: radius ~350); the ritual ring the same
ZEN_PLANE_R = 300                # the floor lies on the plane through the samples this close
ZEN_TILT = 8                     # degrees: the floor's plane no steeper
ZEN_PROP_NUDGE = [(0, 0.0)] + [(dr, da) for dr in (0, -40, -80, 40) for da in (0.08, -0.08, 0.16, -0.16, 0.0)
                               if (dr, da) != (0, 0.0)]   # a prop slot without walkable ground slides to one of these
OWN_LIT = '000E05:' + OWN        # build_ritual.ID_LIT (ZNC_RitualPentagramLit)
XMARKER = '000034:Skyrim.esm'    # XMarkerHeading: Zen's hub (his linked ref: the centre he returns to)
PROP_FLAT = 0.94                 # prop triangles: normal z (about 20 degrees)
QUEST_EDID = re.compile(r'(^|_)(MQ|NQ|FS_?NQ|FS_?MQ|FSNQ|SQ|CQ)\d|Trigger|TGBX|TravelBox|Scene|Quest', re.I)
LEVEL_EDID = re.compile(r'^_(\d\d)E_')
HOSTILE_EDID = re.compile(r'Bandit|LostOne|Skelett|Arp|Wolf|Bear|Baer|Troll|Spider|Spinne|Krabbler|Vatyr|Sunborn|'
                          r'Geist|Ghost|Elemental|Lion|Panther|Pusbug|Hund|Golem|Minotaur|Goblin|Rauber|Raeuber|'
                          r'Mercenar|Soeldner|Wildmage|Wilder|Morgr|Kristall|Anomal', re.I)
EXCLUDED = dict(G.EXCLUDED_REGIONS)
for k in ('139C4D:Skyrim.esm', '09A9BF:Skyrim.esm', '043C5D:Skyrim.esm', '10A875:Skyrim.esm', G.CRYSTAL):
    EXCLUDED.pop(k, None)        # deserts, Fogville and the Crystal Forest are open to the Unsent
EXCLUDED.update({'0AEB92:Skyrim.esm': 'tropical idyll'})


def sources():
    plugins = [ln[1:].strip() for ln in open(G.PLUGINS, encoding='utf-8') if ln.startswith('*')]
    out = list(BASE21)
    for p in plugins:
        if p in (OWN, LOAD_BEFORE):
            if p == LOAD_BEFORE:
                break
            continue
        d = os.path.join(G.ALL, re.sub(r'[^A-Za-z0-9]', '', p))
        if os.path.isdir(d):
            out.append((p, d))
    return out


G.sources = sources                              # read_all() looks it up at call time


def placed_water():
    """Vyn's placed water planes (refs of activators with a WaterType), the winning ref per FormKey in load order,
    deleted / initially disabled ones dropped: (fk, plugin, (x, y, z), yaw, scale, bounds)."""
    bases = {}
    for _, root in sources():
        for f in glob.glob(os.path.join(root, 'Activators', '*.yaml')):
            t = open(f, encoding='utf-8').read()
            if not re.search(r'^WaterType: ', t, re.M):
                continue
            b = re.search(r'^ObjectBounds:\s*\n\s+First: ([-\d]+), ([-\d]+), ([-\d]+)\s*\n'
                          r'\s+Second: ([-\d]+), ([-\d]+), ([-\d]+)', t, re.M)
            bases[re.search(r'^FormKey: (\S+)', t, re.M).group(1)] = tuple(int(v) for v in b.groups()) if b else None
    refs = {}
    for plugin, root in sources():
        wsd = os.path.join(root, 'Worldspaces', G.WS)
        if not os.path.isdir(wsd):
            continue
        for dirpath, _, files in os.walk(wsd):
            if 'RecordData.yaml' not in files:
                continue
            t = open(os.path.join(dirpath, 'RecordData.yaml'), encoding='utf-8').read()
            if not any(k in t for k in bases):
                continue
            for m in re.finditer(r'^(\s*)- MutagenObjectType: PlacedObject\n((?:\1  .*\n|\s*\n)*)', t, re.M):
                body = m.group(2)
                b = re.search(r'^\s+Base: (\S+)', body, re.M)
                if not b or b.group(1) not in bases:
                    continue
                fk = re.search(r'^\s+FormKey: (\S+)', body, re.M).group(1)
                ps = re.search(r'^\s+Position: ([-\d.Ee+]+), ([-\d.Ee+]+), ([-\d.Ee+]+)', body, re.M)
                rt = re.search(r'^\s+Rotation: ([-\d.Ee+]+), ([-\d.Ee+]+), ([-\d.Ee+]+)', body, re.M)
                sc = re.search(r'^\s+Scale: ([-\d.Ee+]+)', body, re.M)
                fl = re.search(r'^\s+MajorRecordFlagsRaw: (\d+)', body, re.M)
                flags = int(fl.group(1)) if fl else 0
                if not ps:
                    if flags & 0x20:
                        refs[fk] = None
                    continue
                refs[fk] = None if flags & 0x820 or not bases[b.group(1)] else (
                    fk, plugin, tuple(float(v) for v in ps.groups()), float(rt.group(3)) if rt else 0.0,
                    float(sc.group(1)) if sc else 1.0, bases[b.group(1)])
    return [w for w in refs.values() if w]


def water_over(planes, x, y, ground, margin):
    """The placed water plane over (x, y) (its bounds + margin) whose surface lies above the ground there, or None."""
    for w in planes:
        (px, py, pz), a, s, (x0, y0, _, x1, y1, _) = w[2], w[3], w[4], w[5]
        if pz <= ground:
            continue
        dx, dy = x - px, y - py
        lx = dx * math.cos(a) - dy * math.sin(a)          # world -> local (Bethesda yaw turns clockwise)
        ly = dx * math.sin(a) + dy * math.cos(a)
        if x0 * s - margin <= lx <= x1 * s + margin and y0 * s - margin <= ly <= y1 * s + margin:
            return w
    return None


def _rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    if axis == 'x':
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def ref_matrix(rot):
    """A ref's Placement.Rotation as a matrix on local columns: R = Rz(-rz) Ry(-ry) Rx(-rx) (src/StingAndRise/tools/
    surface.py, verified in game by Prophecy Armor Sets' tilted pieces)."""
    rx, ry, rz = rot
    return _rot('z', -rz) @ _rot('y', -ry) @ _rot('x', -rx)


def euler(R):
    """Bethesda's (rx, ry, rz) of a rotation matrix (ProphecySets tools/02's decomposition, asserted)."""
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    c = math.atan2(R[2, 1], R[2, 2])
    a = math.atan2(R[1, 0], R[0, 0])
    rot = (-c, -b, -a)
    assert np.allclose(ref_matrix(rot), R, atol=1e-6), 'euler decomposition'
    return rot


def tilt_to(nrm):
    """The rotation turning +Z onto the unit normal nrm (Rodrigues)."""
    z = np.array([0.0, 0.0, 1.0])
    axis = np.cross(z, nrm)
    s, c = np.linalg.norm(axis), float(nrm @ z)
    if s < 1e-9:
        return np.eye(3)
    k = axis / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def plane_z(verts, idx, x, y):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (verts[i] for i in idx)
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    if abs(nz) < 1e-6:
        return None
    return az - (nx * (x - ax) + ny * (y - ay)) / nz


def inside(verts, idx, x, y):
    (ax, ay, _), (bx, by, _), (cx, cy, _) = (verts[i] for i in idx)
    d1 = (x - bx) * (ay - by) - (ax - bx) * (y - by)
    d2 = (x - cx) * (by - cy) - (bx - cx) * (y - cy)
    d3 = (x - ax) * (cy - ay) - (cx - ax) * (y - ay)
    neg = d1 < 0 or d2 < 0 or d3 < 0
    pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (neg and pos)


def main():
    if CACHE and os.path.isfile(CACHE):
        cells, refs, navs, npc_race, races, edids = pickle.load(open(CACHE, 'rb'))
    else:
        cells, refs, navs, npc_race, races, edids = G.read_all()
        if CACHE:
            pickle.dump((cells, refs, navs, npc_race, races, edids), open(CACHE, 'wb'))
    live = [r for r in refs.values() if not r.get('deleted') and 'pos' in r and not r['fk'].endswith(OWN)]
    by_grid = {c['grid']: c for c in cells.values() if c.get('grid') is not None}
    print(f'{len(cells)} cells, {len(live)} live refs, {len(navs)} navmeshes')

    base_edid = dict(edids)
    for _, root in sources():
        for d in ('Npcs', 'Activators', 'Statics', 'MoveableStatics', 'Furniture', 'Containers', 'Lights'):
            p = os.path.join(root, d)
            if os.path.isdir(p):
                for f in os.listdir(p):
                    m = G.NAME.match(f)
                    if m:
                        base_edid[f'{m.group(2)}:{m.group(3)}'] = m.group(1)

    def race_of(r):
        return races.get(npc_race.get(r.get('base')), '')

    npcs = [r for r in live if r['kind'] == 'PlacedNpc']
    humans = G.Grid([r['pos'] for r in npcs if race_of(r) in G.HUMAN])
    farm = G.Grid([r['pos'] for r in npcs if race_of(r) in G.FARM])
    any_npc = G.Grid([r['pos'] for r in npcs if 'Dead' not in base_edid.get(r.get('base'), '')])
    base_plugins = {p for p, _ in BASE21}
    mod_objs = G.Grid([r['pos'] for r in live if r['kind'] == 'PlacedObject' and r['plugin'] not in base_plugins])
    markers = [r for r in live if r.get('base') == '000010:Skyrim.esm' and r.get('marker_name')]
    falls = G.Grid([r['pos'] for r in live if G.FALLS.search(edids.get(r.get('base'), ''))])
    quest = [r for r in live if QUEST_EDID.search(base_edid.get(r.get('base'), ''))
             or (r['kind'] == 'PlacedNpc' and r['cell'] == 'TopCell')]
    quest_grid = G.Grid([r['pos'] for r in quest])
    packs = []
    for p in OTHER_PLANS:
        packs += [m[:3] for s in json.load(open(p, encoding='utf-8')) for m in s['members']]
    pack_grid = G.Grid(packs)
    pos = {r['fk']: r['pos'] for r in live}
    mq01 = [(pos[fk], radius) for fk, (_, radius) in G.QUEST_CLEAR.items()]
    levelled = []
    for r in npcs:
        e = base_edid.get(r.get('base'), '')
        m = LEVEL_EDID.match(e)
        if m and HOSTILE_EDID.search(e):
            levelled.append((r['pos'], int(m.group(1))))
    level_grid = collections.defaultdict(list)
    for p, lv in levelled:
        level_grid[(int(p[0] // 4096), int(p[1] // 4096))].append((p, lv))
    print(f'{len(quest)} quest/trigger/persistent-NPC refs kept clear, {len(packs)} Goblins/Enemy Density enemies, '
          f'{len(levelled)} levelled hostiles')

    def local_level(x, y):
        k = int(math.ceil(LEVEL_RADIUS / 4096))
        lv = [l for i in range(int(x // 4096) - k, int(x // 4096) + k + 1)
              for j in range(int(y // 4096) - k, int(y // 4096) + k + 1)
              for p, l in level_grid.get((i, j), ()) if math.dist(p[:2], (x, y)) < LEVEL_RADIUS]
        return (statistics.median(lv), len(lv)) if len(lv) >= LEVEL_MIN_SAMPLES else (None, len(lv))

    def water_z(g):
        c = by_grid.get(g)
        w = c.get('water') if c else None
        return 0.0 if w is None or w > 1e30 else w

    def cell_ok(g):
        c = by_grid.get(g)
        return c is not None and not any(r in EXCLUDED for r in c['regions'])

    tris, roads, water = [], [], []
    for nv in navs.values():
        if nv['deleted'] or not nv['verts']:
            continue
        for idx, flags in nv['tris']:
            cen, flat, _ = G.tri_info(nv['verts'], idx)
            if 'Preferred' in flags:
                roads.append(cen)
            elif 'Water' in flags:
                water.append(cen)
            elif 'Door' not in flags:
                tris.append((cen, flat, nv['verts'], idx))
    roads, water = G.Grid(roads), G.Grid(water)
    tri_grid = collections.defaultdict(list)      # site candidates: by centroid
    for t in tris:
        tri_grid[(int(t[0][0] // 256), int(t[0][1] // 256))].append(t)
    cover = collections.defaultdict(list)          # ground lookups: every 256 bucket a triangle's bounds touch
    for t in tris:
        xs = [t[2][i][0] for i in t[3]]
        ys = [t[2][i][1] for i in t[3]]
        for i in range(int(min(xs) // 256), int(max(xs) // 256) + 1):
            for j in range(int(min(ys) // 256), int(max(ys) // 256) + 1):
                cover[(i, j)].append(t)
    print(f'{len(tris)} walkable navmesh triangles')

    def ground(x, y, min_flat):
        """(z, flatness) of the walkable triangle under (x, y), or None (a big open-terrain triangle's centroid can
        be far from the point: look triangles up by the buckets their bounds touch)."""
        for cen, flat, verts, idx in cover.get((int(x // 256), int(y // 256)), ()):
            if flat >= min_flat and inside(verts, idx, x, y):
                z = plane_z(verts, idx, x, y)
                if z is not None:
                    return z, flat
        return None

    def spot_why(x, y, z, c):
        if z < water_z(G.cell_of(x, y)) + 40:
            return 'water level'
        if abs(z - c[2]) > 120:
            return 'height'
        if roads.near(x, y, 250):
            return 'road'
        if water.near(x, y, G.CLEAR_WATER[1]) or falls.near(x, y, G.CLEAR_FALLS[1]):
            return 'water'
        if mod_objs.near(x, y, 200):
            return 'mod object'
        return None

    def spot_ok(x, y, z, c):
        if z < water_z(G.cell_of(x, y)) + 40 or abs(z - c[2]) > 120 or roads.near(x, y, 250):
            return False
        if water.near(x, y, G.CLEAR_WATER[1]) or falls.near(x, y, G.CLEAR_FALLS[1]) or mod_objs.near(x, y, 200):
            return False
        return True

    def yaw_to(qx, qy, px, py):
        """Bethesda yaw (clockwise from +Y) that turns an object at q to face p."""
        return math.atan2(px - qx, py - qy) % (2 * math.pi)

    # --- the LAND under a camp (2026-12-07, GROUND_TOL and friends above) ---------------------------------------
    T = vyn_terrain.Terrain()
    planes = placed_water()
    print(f'{len(planes)} placed water planes in Vyn')
    tree_edid = {}
    for _, root in sources():
        p = os.path.join(root, 'Trees')
        if os.path.isdir(p):
            for f in os.listdir(p):
                m = G.NAME.match(f)
                if m:
                    tree_edid[f'{m.group(2)}:{m.group(3)}'] = m.group(1)
    objs = [r for r in live if r['kind'] == 'PlacedObject']
    trunks = G.Grid([r['pos'] for r in objs if r.get('base') in tree_edid and not SMALL_TREE.search(tree_edid[r['base']])])
    blockers = G.Grid([r['pos'] for r in objs if BLOCKER.search(base_edid.get(r.get('base'), ''))])
    rocks = G.Grid([r['pos'] for r in objs if ROCK.match(base_edid.get(r.get('base'), ''))])
    print(f'{sum(len(v) for v in trunks.b.values())} tree trunks, {sum(len(v) for v in blockers.b.values())} fences/walls/'
          f'road pieces..., {sum(len(v) for v in rocks.b.values())} rocks')
    FOOT = {k: foot for k, _, _, _, _, _, foot, _, _ in roster.PROPS}
    DZ = {k: dz for k, _, _, _, dz, _, _, _, _ in roster.PROPS}
    LAID = ('decal', 'glyph', 'sigil', 'circle')            # build_ritual lays these on the LAND's plane itself

    def land_gap(x, y, z):
        tz = T.z(x, y)
        return None if tz is None else z - tz

    edge_cover = collections.defaultdict(list)     # cliff test: every navmesh triangle but swimming ones, roads included
    for nv in navs.values():
        if nv['deleted'] or not nv['verts']:
            continue
        for idx, flags in nv['tris']:
            if 'Water' in flags:
                continue
            xs = [nv['verts'][i][0] for i in idx]
            ys = [nv['verts'][i][1] for i in idx]
            for i in range(int(min(xs) // 256), int(max(xs) // 256) + 1):
                for j in range(int(min(ys) // 256), int(max(ys) // 256) + 1):
                    edge_cover[(i, j)].append((nv['verts'], idx))

    def surfaces(x, y):
        out = []
        for verts, idx in edge_cover.get((int(x // 256), int(y // 256)), ()):
            if inside(verts, idx, x, y):
                z = plane_z(verts, idx, x, y)
                if z is not None:
                    out.append(z)
        return out

    def cliff_at(x, y, z0):
        """(distance, bearing in degrees from +X, drop) of the nearest cliff edge within EDGE_R, walking the navmesh
        out in 24 directions: the walkable surface (within -250 / +300 of the walked height) ends, does not come back
        within EDGE_RUN, and the navmesh and the LAND at the gap lie more than EDGE_DROP below. None when there is
        none. (A camp on a mountain static has the LAND far below everywhere: only the navmesh's end counts.)"""
        best = None
        for k in range(24):
            a = 2 * math.pi * k / 24
            ca, sa = math.cos(a), math.sin(a)
            z, r = z0, EDGE_STEP
            while r <= EDGE_R and (best is None or r < best[0]):
                h = surfaces(x + r * ca, y + r * sa)
                c = [t for t in h if z - 250 < t < z + 300]
                if c:
                    z = min(c, key=lambda t: abs(t - z))
                    r += EDGE_STEP
                    continue
                if not any(any(z - 250 < t < z + 300 for t in surfaces(x + r2 * ca, y + r2 * sa))
                           for r2 in range(r + EDGE_STEP, r + EDGE_RUN + 1, EDGE_STEP)):
                    tz = T.z(x + r * ca, y + r * sa)
                    below = [z - t for t in h] + ([z - tz] if tz is not None else [])
                    if below and min(below) > EDGE_DROP:
                        best = (r, round(math.degrees(a)), round(min(below)))
                    break
                r += EDGE_STEP
        return best

    def cliff_fault(c, members):
        """A camp whose centre, or more than a quarter of whose members, stand within EDGE_R of a cliff edge."""
        hits = [(k, cliff_at(*p[:3])) for k, p in enumerate([c] + [m[:3] for m in members])]
        hits = [(k, h) for k, h in hits if h]
        if hits and (hits[0][0] == 0 or len(hits) > len(members) / 4):
            k, (d, b, dz) = min(hits, key=lambda t: t[1][0])
            return (f'at a cliff edge: {len(hits)} of {len(members) + 1} points within {EDGE_R} of a drop, nearest '
                    f'{d} from the {"centre" if k == 0 else "member " + str(k)} (bearing {b}), {dz} deep')
        return None

    def on_static(c):
        g = land_gap(*c)
        return g is None or g > STATIC_GAP

    def rock_at(px, py, pz):
        """A rock whose origin is this close and not buried under the prop."""
        k = int(math.ceil(BLOCKER_CLEAR / 4096))
        cx, cy = int(px // 4096), int(py // 4096)
        for i in range(cx - k, cx + k + 1):
            for j in range(cy - k, cy + k + 1):
                for r in rocks.b.get((i, j), ()):
                    if (r[0] - px) ** 2 + (r[1] - py) ** 2 < BLOCKER_CLEAR ** 2 and r[2] > pz - 15:
                        return True
        return False

    def ground_props(props):
        return [(k, p) for k, p in enumerate(props) if not p[0].endswith('light') and p[0] not in LAID]

    def space_faults(props):
        """Props standing in a tree trunk, a fence/wall/road piece or a protruding rock: (index, what)."""
        out = []
        for k, p in ground_props(props):
            if trunks.near(p[2], p[3], TRUNK_CLEAR[1]):
                out.append((k, 'a tree trunk'))
            elif blockers.near(p[2], p[3], BLOCKER_CLEAR):
                out.append((k, 'a fence/wall/road piece'))
            elif rock_at(p[2], p[3], p[4]):
                out.append((k, 'a rock'))
        return out

    def site_fault(c, props, members, tol=GROUND_TOL, final=False, spread=(RING_SPREAD, CAMP_SPREAD)):
        """Why this camp is not on even, open ground (None when it is): over water, props/members off the LAND
        (unless the centre stands on a static), a trunk at the centre. A candidate (tol GROUND_TOL) fails on any
        point off; an existing camp (UNEVEN_TOL) only when the circle's ground is off, a quarter of its points are,
        or any point is far off: the rest is settled in place."""
        x, y, z = c
        tz = T.z(x, y)
        if tz is not None and tz < max(water_z(G.cell_of(x, y)), 0.0) + WATER_UNDER and z - tz > STATIC_GAP:
            return f'over water (LAND {tz:.0f} under a navmesh at {z:.0f})'
        pts = [(p[2], p[3], p[4], p[0]) for _, p in ground_props(props)] + [(m[0], m[1], m[2], 'member') for m in members]
        for px, py, pz, k in [(x, y, z, 'centre')] + pts:
            g = T.z(px, py)
            w = water_over(planes, px, py, pz if g is None else g, WATER_MARGIN)
            if w:
                return (f'in water: {k} under the placed water {w[0]} ({w[1]}) at {w[2][2]:.0f}, '
                        f'LAND {pz if g is None else g:.0f}')
        cf = cliff_fault(c, members)
        if cf:
            return cf
        ringz = [pz for px, py, pz, k in pts if math.dist((px, py), (x, y)) <= CIRCLE_R]
        allz = [pz for px, py, pz, k in pts]
        if ringz and max(ringz) - min(ringz) > spread[0]:
            return f'uneven: the ring stands on ground spanning {max(ringz) - min(ringz):.0f} units of height'
        if allz and max(allz) - min(allz) > spread[1]:
            return f'uneven: the camp stands on ground spanning {max(allz) - min(allz):.0f} units of height'
        if not on_static(c):
            gaps = [(k, land_gap(px, py, pz), math.dist((px, py), (x, y))) for px, py, pz, k in pts]

            def is_off(k, g):                       # a settled camp's member only counts when buried (actors drop)
                return g is None or (-g if final and k == 'member' else abs(g)) > tol
            off = [(k, round(g)) for k, g, d in gaps if is_off(k, g)]
            if off and (tol == GROUND_TOL or any(g is None or abs(g) > 2.5 * tol for k, g, d in gaps)
                        or any(is_off(k, g) and d <= CIRCLE_R for k, g, d in gaps)
                        or len(off) > len(pts) / 4):
                return f'uneven: {len(off)} of {len(pts)} off the LAND, worst {max(off, key=lambda o: abs(o[1]))}'
        if trunks.near(x, y, TRUNK_CLEAR[0]):
            return 'a tree trunk at the centre'
        return None

    def land_fit(wx, wy, foot):
        """(z, unit normal, residual) of the LAND's plane through a prop's footprint (place_props' samples), or None."""
        pts = [(wx, wy)] + ([(wx + foot * math.cos(k * math.pi / 3), wy + foot * math.sin(k * math.pi / 3)) for k in range(6)]
                            if foot else [])
        got = [(px, py, T.z(px, py)) for px, py in pts]
        if any(g[2] is None for g in got):
            return None
        if len(got) < 3:
            return got[0][2], np.array([0.0, 0.0, 1.0]), 0.0
        P = np.array(got)
        A = np.c_[P[:, 0] - wx, P[:, 1] - wy, np.ones(len(P))]
        (gx, gy, z0), *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
        nrm = np.array([-gx, -gy, 1.0])
        nrm /= np.linalg.norm(nrm)
        return z0, nrm, float(np.abs(A @ np.array([gx, gy, z0]) - P[:, 2]).max())

    def settle(s, old_pos, log):
        """A terrain camp's props set down on the LAND (the navmesh plane they were laid on cuts under bumps): z
        from the LAND's plane under the footprint, flat props re-tilted onto it (their yaw recovered from the stored
        rotation); a prop on rough ground (the plane's tilt/residual rules), in a trunk, a fence/road piece or a rock
        is dropped. Then every ref that moved > REID_TOL since the last build (old_pos) retires and gets a new ID."""
        static = on_static(s['center'])
        drop = {k: why for k, why in space_faults(s['props'])}
        for k, p in ground_props(s['props']):
            if k in drop or static:
                continue
            fit = land_fit(p[2], p[3], FOOT.get(p[0], 0))
            if fit is None:
                continue
            z0, nrm, resid = fit
            flat = p[0] in roster.TILT and FOOT.get(p[0], 0) > 0
            if flat and (nrm[2] < math.cos(math.radians(roster.MAX_TILT)) or resid > roster.TILT_RESIDUAL):
                drop[k] = 'rough ground'
                continue
            z = z0 + DZ.get(p[0], 0)
            if abs(z - p[4]) <= RELAY_TOL:
                continue
            if flat:
                R = ref_matrix((p[5], p[6], p[7]))
                Rz = tilt_to(R[:, 2]).T @ R                  # the stored rotation minus its tilt = the plain yaw
                yaw = math.atan2(Rz[0, 1], Rz[0, 0])
                rx, ry, yaw = euler(tilt_to(nrm) @ ref_matrix((0.0, 0.0, yaw)))
                p[5], p[6], p[7] = round(rx, 4), round(ry, 4), round(yaw % (2 * math.pi), 4)
            log['set down'] += 1
            p[4] = round(z, 1)
        if drop:
            for k in sorted(drop, reverse=True):
                log['dropped ' + drop[k]] += 1
                if s['props'][k][0] == 'fire':             # its light goes with it
                    kl = next((j for j, q in enumerate(s['props']) if q[0] == 'firelight'), None)
                    if kl is not None and kl != k:
                        for j in sorted((k, kl), reverse=True):
                            if s.get('prop_refs') and s['prop_refs'][j]:
                                s.setdefault('retired_refs', []).append(s['prop_refs'][j])
                            del s['props'][j]
                            if s.get('prop_refs'):
                                del s['prop_refs'][j]
                        continue
                if s.get('prop_refs') and s['prop_refs'][k]:
                    s.setdefault('retired_refs', []).append(s['prop_refs'][k])
                del s['props'][k]
                if s.get('prop_refs'):
                    del s['prop_refs'][k]
        for m in s['members'] if not static else ():
            g = land_gap(m[0], m[1], m[2])
            if g is not None and g < -RELAY_TOL:
                m[2] = round(m[2] - g + 1.0, 1)
                log['member set down'] += 1
        for k, r in enumerate(s.get('prop_refs', [])):
            p = s['props'][k]
            if r and r in old_pos and math.dist(old_pos[r], (p[2], p[3], p[4])) > REID_TOL:
                s.setdefault('retired_refs', []).append(r)
                s['prop_refs'][k] = ''
                log['new FormID'] += 1
        for k, r in enumerate(s.get('refs', [])):
            m = s['members'][k]
            if r and r in old_pos and math.dist(old_pos[r], (m[0], m[1], m[2])) > REID_TOL:
                s.setdefault('retired_refs', []).append(r)
                s['refs'][k] = ''
                log['new FormID'] += 1
        if s.get('retired_refs'):
            s['retired_refs'] = sorted(set(s['retired_refs']))

    def place_props(c, theta, tier, ring):
        """The layout turned to heading theta, the ritual ring at scale `ring` (None: no ring, the candles in close
        round the coffin); None if any prop lacks flat walkable ground."""
        ct, st = math.cos(theta), math.sin(theta)

        def world(dx, dy):
            return c[0] + dx * ct - dy * st, c[1] + dx * st + dy * ct
        fire = world(*roster.FIRE)
        out = []
        for kind, base, dx, dy, dz, scale, foot, tol, face in roster.PROPS:
            if kind == 'circle':
                if ring is None:
                    continue
                scale, foot = round(scale * ring, 3), foot * ring
            elif kind == 'candle':
                k = ring if ring is not None else roster.RING_NONE_CANDLES
                dx, dy = dx * k, dy * k
            wx, wy = world(dx, dy)
            pts = [(wx, wy)] + [(wx + foot * math.cos(k * math.pi / 3), wy + foot * math.sin(k * math.pi / 3))
                                for k in range(6)] if foot else [(wx, wy)]
            zs, missed, foot_pts = [], 0, []
            for n_pt, (sx, sy) in enumerate(pts):
                g = ground(sx, sy, 0.7)
                if not g:
                    missed += 1
                    if n_pt == 0 or foot < 60 or missed > roster.FOOT_MISS:
                        FAIL[(kind, 'no ground')] += 1
                        return None
                    continue
                zs.append(g[0])
                foot_pts.append((sx, sy, g[0]))
            if face == 'circle':
                yaw = yaw_to(wx, wy, c[0], c[1])
            elif face == 'fire':
                yaw = yaw_to(wx, wy, *fire)
            else:
                a = theta + math.radians(face)
                yaw = math.atan2(math.cos(a), math.sin(a)) % (2 * math.pi)
            r = spot_why(wx, wy, zs[0], c)
            if r:
                FAIL[(kind, r)] += 1
                return None
            rx = ry = 0.0
            if kind in roster.TILT and foot and len(zs) >= 3:
                # lie on the ground's plane (least squares through the footprint samples), up to MAX_TILT
                P = np.array(foot_pts)
                A = np.c_[P[:, 0] - wx, P[:, 1] - wy, np.ones(len(P))]
                (gx, gy, z0), *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
                nrm = np.array([-gx, -gy, 1.0])
                nrm /= np.linalg.norm(nrm)
                resid = np.abs(A @ np.array([gx, gy, z0]) - P[:, 2]).max()
                if nrm[2] < math.cos(math.radians(roster.MAX_TILT)) or resid > roster.TILT_RESIDUAL:
                    FAIL[(kind, 'slope')] += 1
                    return None
                rx, ry, yaw = euler(tilt_to(nrm) @ ref_matrix((0.0, 0.0, yaw)))
                z = z0 + dz
            else:
                if max(zs) - min(zs) > tol:
                    FAIL[(kind, 'slope')] += 1
                    return None
                z = (min(zs) if foot >= 60 else zs[0]) + dz
            out.append([kind, base or roster.CHEST[tier], round(wx, 1), round(wy, 1), round(z, 1),
                        round(rx, 4), round(ry, 4), round(yaw % (2 * math.pi), 4), scale])
        return out

    def place_members(c, rng, lineup, props):
        out = []
        n = len(lineup)
        for i, role in enumerate(lineup):
            ring = roster.UNDEAD_RING if role == 'undead' else roster.MEMBER_RING
            for tryi in range(16):
                a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n + (tryi * 0.41)
                r = ring * rng.uniform(0.8, 1.2)
                x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
                g = ground(x, y, G.MEMBER_FLAT)
                if not g or not spot_ok(x, y, g[0], c):
                    continue
                if any(math.dist((x, y), (p[2], p[3])) < roster.MIN_SPACING for p in props) or \
                        any(math.dist((x, y), m[:2]) < roster.MIN_SPACING for m in out):
                    continue
                out.append([round(x, 1), round(y, 1), round(g[0], 1), round(yaw_to(x, y, c[0], c[1]), 4)])
                break
            else:
                return None
        return out

    def lay_out(c, rng, tier, lineup):
        base = rng.uniform(0, 2 * math.pi)
        for ring in roster.RING_SCALES:
            for h in range(roster.HEADINGS):
                props = place_props(c, base + h * 2 * math.pi / roster.HEADINGS, tier, ring)
                if props:
                    members = place_members(c, rng, lineup, props)
                    if members:
                        return props, members, ring
        return None

    def marker_clear(x, y):
        for m in markers:
            r = G.MARKER_CLEAR.get(m.get('marker_type'))
            if r and (m['pos'][0] - x) ** 2 + (m['pos'][1] - y) ** 2 < r * r:
                return False
        return True

    def fit(wx, wy, foot):
        """(z, rx, ry) of a prop lying on the ground's plane through its footprint (place_props' tilt rule), or None."""
        pts = [(wx, wy)] + [(wx + foot * math.cos(k * math.pi / 3), wy + foot * math.sin(k * math.pi / 3)) for k in range(6)]
        got = [(px, py, g[0]) for px, py in pts for g in [ground(px, py, 0.7)] if g]
        if len(got) < len(pts) - roster.FOOT_MISS or not ground(wx, wy, 0.7):
            return None
        P = np.array(got)
        A = np.c_[P[:, 0] - wx, P[:, 1] - wy, np.ones(len(P))]
        (gx, gy, z0), *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
        nrm = np.array([-gx, -gy, 1.0])
        nrm /= np.linalg.norm(nrm)
        if nrm[2] < math.cos(math.radians(roster.MAX_TILT)) or \
                np.abs(A @ np.array([gx, gy, z0]) - P[:, 2]).max() > roster.TILT_RESIDUAL:
            return None
        return z0, nrm

    def relay_ritual(s):
        """The circle as built (roster RITE_*, build_ritual.py): the planned ring (or the coffin, when the camp had no
        room for one) marks the centre and its scale; the decal, ten candles, the violet light, the coffin outside the
        circle, the bones and the floating skeleton (s['ritual']) replace the planned ritual props. No randomness: the
        same plan gives the same circle."""
        c = s['center']
        props = s['props']
        ring = next((p[8] for p in props if p[0] == 'circle'), None)
        if ring is None and any(p[0] == 'decal' for p in props):
            kinds = [p[0] for p in props]               # relaid before the sigil / the glyph (2026-12-05): add them
            if 'sigil' in kinds:                         # (03 gives a new prop a ref and keeps the others'), and
                props[kinds.index('sigil')] = build_ritual.sigil_prop(s)[0]   # refresh the sigil's placement
            else:
                props.insert(1, build_ritual.sigil_prop(s)[0])
                if s.get('prop_refs'):
                    s['prop_refs'].insert(1, '')
            if 'glyph' not in kinds:
                props.insert(1, build_ritual.glyph_prop(s))
                if s.get('prop_refs'):
                    s['prop_refs'].insert(1, '')
            return                                       # already relaid (a plan read back)
        k = ring if ring is not None else roster.RING_NONE_CANDLES
        fire = next(p for p in props if p[0] == 'fire')
        theta = math.atan2(fire[3] - c[1], fire[2] - c[0])

        def world(r, deg):
            a = theta + math.radians(deg)
            return c[0] + r * math.cos(a), c[1] + r * math.sin(a)

        gc = ground(c[0], c[1], 0.5)
        assert gc, ('no ground at the circle', c)
        zc = gc[0]
        half = build_ritual.decal_width(ring) / 2.0
        under = [ground(*world(half * f, d), 0.3) for f in (0.33, 0.66, 1.0) for d in range(0, 360, 30)]
        assert sum(1 for g in under if g) >= len(under) - 3, ('decal: no ground', c)
        spread = max(abs(g[0] - zc) for g in under if g)
        assert spread <= roster.RITE_DECAL_TOL, ('decal: ground off its box', c, round(spread))
        yaw = yaw_to(c[0], c[1], fire[2], fire[3])
        kept = [p for p in props if p[0] in ('corpse', 'fire', 'firelight', 'sit', 'bedroll', 'firewood', 'chest')]
        old = {p[0]: p for p in props}
        out = [['decal', f'{build_ritual.decal_id(ring):06X}:{OWN}', round(c[0], 1), round(c[1], 1), round(zc, 1),
                round(math.pi / 2, 4), 0.0, round(yaw, 4), 1.0]]
        # the coffin: outside the circle, away from the fire, clear of the members and the camp's props
        coffin = None
        why = collections.Counter()
        for r, deg in roster.RITE_COFFIN:
            wx, wy = world(r, deg)
            if any(math.dist((wx, wy), m[:2]) < roster.RITE_COFFIN_CLEAR for m in s['members']):
                why['member'] += 1
                continue
            if any(math.dist((wx, wy), (p[2], p[3])) < roster.RITE_COFFIN_CLEAR for p in kept):
                why['prop'] += 1
                continue
            f = fit(wx, wy, 90)
            if f is None or spot_why(wx, wy, f[0], c) or abs(f[0] - zc) > 60:
                why['ground' if f is None else (spot_why(wx, wy, f[0], c) or 'height')] += 1
                continue
            rx, ry, rz = euler(tilt_to(f[1]) @ ref_matrix((0.0, 0.0, yaw_to(wx, wy, c[0], c[1]) + math.pi / 2)))
            coffin = ['coffin', old['coffin'][1], round(wx, 1), round(wy, 1), round(f[0], 1), round(rx, 4), round(ry, 4),
                      round(rz % (2 * math.pi), 4), 1.0]
            break
        assert coffin, ('no room for the coffin', c, dict(why))
        out.append(coffin)
        out.append(['candlelight', f'{build_ritual.ID_LIGHT:06X}:{OWN}', round(c[0], 1), round(c[1], 1),
                    round(zc + roster.RITE_LIGHT_Z, 1), 0.0, 0.0, 0.0, 1.0])
        for i in range(roster.RITE_CANDLES):
            deg = i * 360.0 / roster.RITE_CANDLES
            for dr, dd in ((0, 0), (-12, 0), (12, 0), (0, 5), (0, -5), (-20, 8), (-20, -8)):
                wx, wy = world(roster.RITE_CANDLE_R * k + dr, deg + dd)
                g = ground(wx, wy, 0.5)
                if g and abs(g[0] - zc) <= 50:
                    out.append(['candle', old['candle'][1], round(wx, 1), round(wy, 1), round(g[0], 1), 0.0, 0.0,
                                round(yaw, 4), 1.0])
                    break
            else:
                raise AssertionError(('no ground for candle', i, c))
        bones = [p for p in props if p[0] in ('skull', 'ribcage')]
        spots = iter(roster.RITE_BONES)
        for b in bones:
            for deg in spots:
                wx, wy = world(roster.RITE_CANDLE_R * k + roster.RITE_BONES_OUT, deg)
                g = ground(wx, wy, 0.5)
                if not g or abs(g[0] - zc) > 50 or math.dist((wx, wy), coffin[2:4]) < roster.RITE_COFFIN_CLEAR or \
                        any(math.dist((wx, wy), m[:2]) < roster.RITE_BONES_CLEAR for m in s['members']):
                    continue
                out.append([b[0], b[1], round(wx, 1), round(wy, 1), round(g[0], 1), 0.0, 0.0, b[7], 1.0])
                break
            else:
                raise AssertionError(('no room for the bones', c))
        s['props'] = out + kept
        s['props'].insert(1, build_ritual.sigil_prop(s)[0])   # the violet flames on the circle's ring
        s['props'].insert(1, build_ritual.glyph_prop(s))       # the glowing pentagram decal over the scorch
        s['ritual'] = [round(c[0], 1), round(c[1], 1), round(zc + roster.RITE_LEVITATE, 1), round(yaw, 4)]

    rng = random.Random(SEED)
    cand = sorted(tris, key=lambda t: t[0])
    rng.shuffle(cand)
    sites, site_grid = [], G.Grid([])
    got = collections.Counter()
    why, levels = collections.Counter(), collections.Counter()
    pool = collections.defaultdict(list)
    for cen, flat, _, _ in cand:
        x, y, z = cen
        g = G.cell_of(x, y)
        if flat < roster.CAMP_FLAT or not cell_ok(g) or z < water_z(g) + 100 or site_grid.near(x, y, SITE_SPACING):
            continue
        if any_npc.near(x, y, CLEAR_NPC) or humans.near(x, y, G.CLEAR_HUMAN) or farm.near(x, y, G.CLEAR_FARM):
            continue
        if roads.near(x, y, G.CLEAR_ROAD) or mod_objs.near(x, y, G.CLEAR_MOD_OBJECT):
            continue
        if water.near(x, y, G.CLEAR_WATER[0]) or falls.near(x, y, G.CLEAR_FALLS[0]):
            continue
        if quest_grid.near(x, y, QUEST_CLEAR) or pack_grid.near(x, y, PACK_CLEAR):
            continue
        if any(math.dist((x, y), p[:2]) < r for p, r in mq01) or not marker_clear(x, y):
            continue
        lv, nlv = local_level(x, y)
        if lv is None:
            why['no level'] += 1
            continue
        if lv < roster.MIN_LEVEL:
            why['start area'] += 1
            continue
        levels[int(lv // 5 * 5)] += 1
        pool[roster.tier_for(lv)].append((cen, lv, nlv))
    rings = collections.Counter()
    if REVISE:                                           # the live plan as it stands; the fresh pool only serves new spots
        sites = json.load(open(OUT, encoding='utf-8'))
        for s_ in sites:
            site_grid.b[(int(s_['center'][0] // 4096), int(s_['center'][1] // 4096))].append(s_['center'])
            got[s_['tier']] += 1
        print(f'revising the live plan: {len(sites)} camps read from {OUT}')
    for tier in (() if REVISE else roster.PLACE_ORDER):
      for cen, lv, nlv in pool[tier]:
        if got[tier] >= roster.CAMP_TARGET[tier]:
            break
        x, y, z = cen
        g = G.cell_of(x, y)
        if site_grid.near(x, y, SITE_SPACING):
            continue
        lineup = roster.camp_lineup(rng, tier)
        placed = lay_out(cen, rng, tier, lineup)
        if not placed:
            why['layout'] += 1
            continue
        props, members, ring = placed
        cells_used = {G.cell_of(p[2], p[3]) for p in props} | {G.cell_of(m[0], m[1]) for m in members}
        if not all(cl in by_grid and cell_ok(cl) for cl in cells_used):
            continue                                     # a corner of the camp would fall in an excluded/missing cell
        near = min(markers, key=lambda m: math.dist(m['pos'][:2], (x, y)))
        sites.append(dict(tier=tier, level=lv, level_samples=nlv, center=[round(v, 1) for v in cen], cell=list(g),
                          cell_fk=by_grid[g]['fk'], near=near['marker_name'],
                          near_dist=round(math.dist(near['pos'][:2], (x, y))),
                          roles=lineup, members=members, props=props))
        site_grid.b[(int(x // 4096), int(y // 4096))].append(cen)
        got[tier] += 1
        rings[ring] += 1
    if not REVISE:                                       # (zen.json: the retired outdoor arena; left alone in a revision)
        plan_zen(pool[4], site_grid, ground, spot_ok, cell_ok, by_grid, markers, yaw_to)
    # --- re-site every camp that is not on even, open LAND (2026-12-07): the nearest candidate of its tier that is,
    # laid out with its own rng so no other camp changes; its old refs retire in the survivors block below -----------
    def as_built(s):
        """A copy of the camp as 03 will build it: the circle relaid (relay_ritual lays the candles and bones on the
        navmesh each run) and the props settled onto the LAND; (copy, why the circle does not fit or None, the prop
        count before settling: fewer after = settle dropped one)."""
        trial = copy.deepcopy(s)
        try:
            relay_ritual(trial)
        except AssertionError as e:
            return trial, f'circle: {e.args[0]}', len(trial['props'])
        n = len(trial['props'])
        settle(trial, {}, collections.Counter())
        return trial, None, n

    print('ground under each camp as built (gap = height over the LAND; STATIC = the centre stands on a mesh):')
    faults = {}
    for i, s in enumerate(sites):
        trial, circle_bad, n_relaid = as_built(s)
        fault = circle_bad or site_fault(trial['center'], trial['props'], trial['members'], UNEVEN_TOL, final=True)
        faults[id(s)] = fault
        x, y, z = trial['center']
        pts = [(p[2], p[3], p[4], p[0]) for _, p in ground_props(trial['props'])] + [(m[0], m[1], m[2], 'member') for m in trial['members']]
        gaps = [(k, land_gap(px, py, pz), math.dist((px, py), (x, y))) for px, py, pz, k in pts]
        gg = [g for k, g, d in gaps if g is not None]
        ringz = [pz for px, py, pz, k in pts if math.dist((px, py), (x, y)) <= CIRCLE_R]
        allz = [pz for px, py, pz, k in pts]
        cg = land_gap(x, y, z)
        print(f'  {i:2} {s["near"][:24]:24} T{s["tier"]} cell {str(s["cell"]):10} centre gap {"-" if cg is None else round(cg):>5}'
              f' {"STATIC" if on_static(trial["center"]) else "      "} off>24 {sum(1 for g in gg if abs(g) > 24):2}/{len(gg):2}'
              f' worst {round(max(gg, key=abs)) if gg else "-":>5} under {sum(1 for g in gg if g < -24):2}'
              f' z-spread ring {round(max(ringz) - min(ringz)) if ringz else "-":>4} camp {round(max(allz) - min(allz)):>4}'
              f' props {len(trial["props"]):2}/{n_relaid:2} trunk@centre {bool(trunks.near(x, y, TRUNK_CLEAR[0]))}'
              + (f'  -> {fault}' if fault else ''))
    moved = []
    severity = ('in water', 'over water', 'at a cliff', 'a tree trunk', 'circle', 'uneven')   # the camps that must move pick first
    todo = sorted((s for s in sites if faults[id(s)]),
                  key=lambda s: next((i for i, k in enumerate(severity) if faults[id(s)].startswith(k)), 9))
    for s in todo:
        fault = faults[id(s)]
        print(f'  re-siting the {s["near"]} camp (tier {s["tier"]}, cell {s["cell"]}): {fault}')
        sites.remove(s)
        others = G.Grid([t_['center'] for t_ in sites])
        rng2 = random.Random(SEED * 7 + round(abs(s['center'][0]) + abs(s['center'][1])))
        new, why2 = None, collections.Counter()
        bands = [s['tier']] + [t2 for t2 in (s['tier'] - 1, s['tier'] + 1) if 1 <= t2 <= 4]
        attempts = [(t2, sp) for sp in (SITE_SPACING, int(SITE_SPACING * 0.75)) for t2 in bands]

        def candidates():                               # own band at the usual spacing first, nearest first
            for t2, sp in attempts:
                for cen_, lv_, nlv_ in sorted(pool[t2], key=lambda t_: math.dist(t_[0][:2], s['center'][:2])):
                    yield t2, sp, cen_, lv_, nlv_
        for t2, spacing, cen, lv, nlv in candidates():
            x, y, z = cen
            g = G.cell_of(x, y)
            if others.near(x, y, spacing) or math.dist((x, y), s['center'][:2]) < 1000:
                why2['spacing'] += 1
                continue
            gap = land_gap(x, y, z)
            if gap is None or abs(gap) > GROUND_TOL or trunks.near(x, y, TRUNK_CLEAR[0]):
                why2['centre off the LAND / trunk'] += 1
                continue
            lineup = roster.camp_lineup(rng2, s['tier'])
            placed = lay_out(cen, rng2, s['tier'], lineup)
            if not placed:
                why2['layout'] += 1
                continue
            props, members, ring = placed
            cells_used = {G.cell_of(p[2], p[3]) for p in props} | {G.cell_of(m[0], m[1]) for m in members}
            if not all(cl in by_grid and cell_ok(cl) for cl in cells_used):
                why2['cell'] += 1
                continue
            f2 = site_fault(cen, props, members)
            if f2:
                why2['uneven' if f2.startswith('uneven') else f2] += 1
                continue
            sp = space_faults(props)
            if sp:
                why2['props in ' + sp[0][1]] += 1
                continue
            near = min(markers, key=lambda m: math.dist(m['pos'][:2], (x, y)))
            new = dict(tier=s['tier'], level=lv, level_samples=nlv, center=[round(v, 1) for v in cen], cell=list(g),
                       cell_fk=by_grid[g]['fk'], near=near['marker_name'],
                       near_dist=round(math.dist(near['pos'][:2], (x, y))),
                       roles=lineup, members=members, props=props, moved_from=s['center'],
                       pool_tier=t2, spacing=spacing)
            trial, circle_bad, n_relaid = as_built(new)    # as 03 builds it: the circle relaid, then settled
            if circle_bad:
                why2['circle'] += 1
                new = None
                continue
            f3 = site_fault(trial['center'], trial['props'], trial['members'], final=True, spread=CAND_SPREAD)
            if f3:
                why2['as built: ' + ('uneven' if f3.startswith('uneven') else f3)] += 1
                new = None
                continue
            if len(trial['props']) < n_relaid:               # settle would drop a prop: not open enough
                why2['as built: a prop dropped'] += 1
                new = None
                continue
            rings[ring] += 1
            break
        print('    candidates refused: ' + ', '.join(f'{k} {v}' for k, v in why2.most_common()))
        assert new, ('no even open ground for the camp', s['near'], fault)
        sites.append(new)
        moved.append((s, new))
        if REVISE:                                       # the chest keeps its predecessor's document
            new['props'][[p[0] for p in new['props']].index('chest')][1] = s['props'][[p[0] for p in s['props']].index('chest')][1]
        print(f'    -> {new["near"]} ({new["near_dist"]} from the marker, cell {new["cell"]}, '
              f'{math.dist(new["center"][:2], s["center"][:2]):.0f} units from the old site, local level {lv}'
              + (f', a tier-{new["pool_tier"]} band spot' if new['pool_tier'] != s['tier'] else '')
              + (f', {new["spacing"]} from the others' if new['spacing'] != SITE_SPACING else '') + ')')
    bad = []
    for s in sites:
        try:
            relay_ritual(s)
        except AssertionError as e:
            bad.append(e.args[0])
    assert not bad, 'ritual circles that do not fit:\n' + '\n'.join(map(str, bad))
    if not REVISE:                                       # (a revision keeps every chest's document: saves keep the stock)
        build_lore.assign_chests(sites)                # each camp's chest holds one of the Unsent's documents
    # carry the ref FormIDs 03 gave each surviving camp (saves keep their refs)
    # (by prop kind, in order: the first build's ring became the decal; a slot with no earlier ref gets '' and 03 a new
    # FormID; the circle's ref is the floating skeleton's, ritual_ref)
    old_pos = {}                                       # ref -> where the last build placed it (settle's new-ID rule)
    if os.path.isfile(OUT):
        old = {tuple(s['center']): s for s in json.load(open(OUT, encoding='utf-8'))}
        for o in old.values():
            for p_, r in zip(o['props'], o.get('prop_refs', [])):
                if r:
                    old_pos[r] = (p_[2], p_[3], p_[4])
            for m, r in zip(o['members'], o.get('refs', [])):
                if r:
                    old_pos[r] = (m[0], m[1], m[2])
        for s in sites:
            o = old.get(tuple(s['center']))
            if o is None and s.get('moved_from'):          # re-sited this run: its old refs retire, it takes none
                o_old = old.get(tuple(s['moved_from']))
                if o_old:
                    s['retired_refs'] = sorted(set(o_old.get('retired_refs', [])) | {
                        r for r in o_old.get('refs', []) + o_old.get('prop_refs', []) + [o_old.get('ritual_ref', '')] if r})
                continue
            if not o:
                continue
            if o.get('retired_refs'):
                s['retired_refs'] = list(o['retired_refs'])
            if len(o.get('refs', [])) == len(s['members']):
                s['refs'] = o['refs']
            pool = collections.defaultdict(list)
            for p_, r in zip(o['props'], o.get('prop_refs', [])):
                pool['decal' if p_[0] == 'circle' else p_[0]].append(r)
            s['prop_refs'] = [pool[p_[0]].pop(0) if pool[p_[0]] else '' for p_ in s['props']]
            if o.get('ritual_ref'):
                s['ritual_ref'] = o['ritual_ref']
    log = collections.Counter()
    for s in sites:
        settle(s, old_pos, log)
    for s in sites:
        f = site_fault(s['center'], s['props'], s['members'], final=True)
        assert f is None, ('a camp still off even open ground', s['near'], f)
        assert not space_faults(s['props']), ('a prop still in an object', s['near'], space_faults(s['props']))
    print(f'{len(moved)} camps re-sited; props ' + ', '.join(f'{k} {v}' for k, v in sorted(log.items())) +
          f'; {sum(len(s.get("retired_refs", [])) for s in sites)} refs retired in all')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(sites, fh, indent=1)
        fh.write('\n')
    print(f'{len(sites)} camps, {sum(len(s["members"]) for s in sites)} members, '
          f'{sum(len(s["props"]) for s in sites)} props -> {OUT}')
    for t in sorted(roster.CAMP_TARGET):
        print(f'  tier {t}: {got[t]}/{roster.CAMP_TARGET[t]}')
    print('  sites passing the clearances, by local level: ' + ', '.join(f'{k}-{k + 4}: {v}' for k, v in sorted(levels.items())))
    print('  ritual ring scales: ' + ', '.join(f'{k} {v}' for k, v in rings.items()))
    print('  prop failures: ' + ', '.join(f'{k[0]}/{k[1]} {v}' for k, v in FAIL.most_common(14)))
    print('  rejected after the clearances: ' + ', '.join(f'{k} {v}' for k, v in why.most_common()))
    for s in sorted(sites, key=lambda s: (s['tier'], s['near'])):
        print(f'  T{s["tier"]} lvl {s["level"]:4.1f} ({s["level_samples"]:3}) {s["near"]:32} {s["near_dist"]:5}  '
              f'cell {s["cell"]}  {" ".join(s["roles"])}')


def plan_zen(pool, site_grid, ground, spot_ok, cell_ok, by_grid, markers, yaw_to):
    """Zen's arena: among the tier-4 candidates (one per ZEN_GRID square, highest local level first), the first
    ZEN_SHORTLIST whose ZEN_RINGS x ZEN_ANGLES samples are walkable navmesh within ZEN_HEIGHT of the centre: all of
    them within ZEN_INNER, ZEN_COVER of the whole disc; of those the highest level, then the best covered, then the
    flattest. Writes zen.json: the centre, Zen, his hub and the circle's
    props. No randomness: camps.json is untouched."""
    seen, short = set(), []
    for cen, lv, nlv in sorted(pool, key=lambda e: (-round(e[1], 1), e[0])):
        x, y, z = cen
        key = (int(x // ZEN_GRID), int(y // ZEN_GRID))
        if key in seen or site_grid.near(x, y, ZEN_SPACING):
            continue
        seen.add(key)
        samples, total, inner_ok = [], 0, True
        for r in ZEN_RINGS:
            for k in range(ZEN_ANGLES if r else 1):
                a = 2 * math.pi * k / ZEN_ANGLES
                sx, sy = x + r * math.cos(a), y + r * math.sin(a)
                total += 1
                g = ground(sx, sy, ZEN_FLAT)
                if g and abs(g[0] - z) <= ZEN_HEIGHT and spot_ok(sx, sy, g[0], cen):
                    samples.append((sx, sy, g[0]))
                elif r <= ZEN_INNER:
                    inner_ok = False
                    break
            if not inner_ok:
                break
        if not inner_ok or len(samples) < ZEN_COVER * total:
            continue
        P = np.array([s_ for s_ in samples if math.dist(s_[:2], (x, y)) <= ZEN_PLANE_R])
        A = np.c_[P[:, 0] - x, P[:, 1] - y, np.ones(len(P))]
        (gx, gy, _), *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
        if 1.0 / math.sqrt(gx * gx + gy * gy + 1.0) <= math.cos(math.radians(ZEN_TILT)):
            continue                                # the floor lies on that plane: no steeper than ZEN_TILT
        cells_used = {G.cell_of(sx, sy) for sx, sy, _ in samples}
        if all(cl in by_grid and cell_ok(cl) for cl in cells_used):
            short.append((round(lv, 1), round(len(samples) / total, 2), -float(np.std([s_[2] for s_ in samples])),
                          cen, lv, nlv, samples))
            if len(short) >= ZEN_SHORTLIST:
                break
    assert short, 'no arena for Zen'
    _, cover, _, cen, lv, nlv, samples = max(short, key=lambda e: (e[0], e[1], e[2]))
    x, y, z = cen
    near = min(markers, key=lambda m: math.dist(m['pos'][:2], (x, y)))
    face = yaw_to(x, y, near['pos'][0], near['pos'][1])           # he looks the way the player most likely comes

    def plane(cx, cy, radius):
        P = np.array([s_ for s_ in samples if math.dist(s_[:2], (cx, cy)) <= radius])
        A = np.c_[P[:, 0] - cx, P[:, 1] - cy, np.ones(len(P))]
        (gx, gy, z0), *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
        nrm = np.array([-gx, -gy, 1.0])
        return nrm / np.linalg.norm(nrm), float(z0)

    def on_ground(px, py, flat=0.5):
        g = ground(px, py, flat)
        return g[0] if g else None

    props = []
    nrm, z0 = plane(x, y, ZEN_PLANE_R)
    assert nrm[2] > math.cos(math.radians(ZEN_TILT)), ('arena too steep', nrm)
    rx, ry, rz = euler(tilt_to(nrm) @ ref_matrix((0.0, 0.0, face)))
    rot = [round(rx, 4), round(ry, 4), round(rz % (2 * math.pi), 4)]
    props.append(['floor', OWN_LIT, round(x, 1), round(y, 1), round(z0 + 2.0, 1)] + rot + [ZEN_FLOOR])
    props.append(['circle', '14F4AE:Skyrim.esm', round(x, 1), round(y, 1), round(z0 - 3.0, 1)] + rot + [ZEN_FLOOR])
    props.append(['candlelight', '088238:Skyrim.esm', round(x, 1), round(y, 1), round(z0 + 140.0, 1), 0.0, 0.0, 0.0, 1.0])
    props.append(['hub', XMARKER, round(x, 1), round(y, 1), round(z0, 1), 0.0, 0.0, round(face, 4), 1.0])

    def ring(kind, base, n, radius, offset, scale=1.0, tilt=False, facing=True):
        for k in range(n):
            for dr, da in ZEN_PROP_NUDGE:           # the slot, else the nearest walkable spot beside it
                a = offset + 2 * math.pi * k / n + da
                px, py = x + (radius + dr) * math.cos(a), y + (radius + dr) * math.sin(a)
                pz = on_ground(px, py)
                if pz is not None and abs(pz - z) <= ZEN_HEIGHT:
                    break
            else:
                continue
            yaw = yaw_to(px, py, x, y) if facing else (a * 2.7) % (2 * math.pi)
            r_ = [0.0, 0.0, round(yaw % (2 * math.pi), 4)]
            if tilt:
                n2, z2 = plane(px, py, 160)
                if len([s_ for s_ in samples if math.dist(s_[:2], (px, py)) <= 160]) >= 3 and n2[2] > math.cos(math.radians(12)):
                    r3 = euler(tilt_to(n2) @ ref_matrix((0.0, 0.0, yaw)))
                    r_ = [round(r3[0], 4), round(r3[1], 4), round(r3[2] % (2 * math.pi), 4)]
            props.append([kind, base, round(px, 1), round(py, 1), round(pz, 1)] + r_ + [scale])

    ring('candle', '0368B8:Skyrim.esm', 12, 165 * ZEN_FLOOR, math.pi / 12)
    ring('coffin', '0EB094:Skyrim.esm', 4, 500, face + math.pi / 4, tilt=True)
    ring('corpse', '14DA95:Skyrim.esm', 3, 640, face + math.pi / 3)
    ring('skull', '0C49EF:Skyrim.esm', 6, 470, face + 0.3, tilt=True, facing=False)
    ring('ribcage', '0C49ED:Skyrim.esm', 3, 560, face + 1.1, tilt=True, facing=False)
    assert sum(p_[0] == 'coffin' for p_ in props) >= 3, 'coffins'
    zen = [round(x, 1), round(y, 1), round(z0 + 4.0, 1), round(face, 4)]
    g = G.cell_of(x, y)
    site = dict(level=lv, level_samples=nlv, center=[round(v, 1) for v in cen], cell=list(g), cell_fk=by_grid[g]['fk'],
                near=near['marker_name'], near_dist=round(math.dist(near['pos'][:2], (x, y))),
                roughness=round(float(np.std([s_[2] for s_ in samples])), 1), cover=cover, shortlist=len(short), zen=zen, props=props)
    if os.path.isfile(ZEN_OUT):                     # carry 03's ref FormIDs when the arena did not move
        old = json.load(open(ZEN_OUT, encoding='utf-8'))
        if old.get('center') == site['center'] and len(old.get('prop_refs', [])) == len(props):
            site['zen_ref'], site['prop_refs'] = old.get('zen_ref'), old['prop_refs']
    with open(ZEN_OUT, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(site, fh, indent=1)
        fh.write('\n')
    print(f'Zen: arena at {site["center"]} (cell {site["cell"]}, level {lv:.1f}), {site["near_dist"]} from '
          f'{site["near"]}, roughness {site["roughness"]}, cover {cover}, {len(props)} props; {len(short)} sites shortlisted')


if __name__ == '__main__':
    main()
