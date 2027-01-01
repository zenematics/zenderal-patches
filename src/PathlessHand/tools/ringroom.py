"""The Pathless Hand: the Penny Ring's room, a bay added east of The Honest Penny's back room (curator 2026-12-04,
after the eighth test: "the fighters often miss and hit other NPCs watching the fight", "Tobin seems to win everytime",
"give them a Boxing ring, maybe extend the space ... a further attaching room from the highlighted area [the back
room's east wall under the stone vault: arched window, clothesline, notice board, stacked chairs] ... a Boxing Ring
that has a small step to access and has the 2 fighters in ... people watching all around it").

Called by 01-build-hideout.py right after penny.build() (whose `pull` leaves the pieces below out of the False Dog copy
without shifting any other copy's FormID): apply() places them, adds the new bay and the ring, and rebuilds the
Penny's navmesh round them. Records here: placed objects 0xF00-0xF3F (the people and marks are fightclub.py's,
0xF40-0xF7F).

- The room: the back room's east bay (x 976-1488, y -576..-64 under SureAI's 512-unit vault
  WRIntCastleCeilingStoneOpen01) gets a twin east of it: the vault copied 512 east, four floor tiles, north and south
  walls (the bay's own north-wall pieces, the south ones turned to face in) and its east wall MOVED 512 east, window,
  window light, logs and all, with the table and stacked chairs, crates, barrel, clothesline and the "Bets of the
  night" board that stood along it (same places relative to the wall). The chair and barrel that stood in the middle
  of that wall are left out (an east-side spectator stands there now). The old wall line is open under the arch.
- The ring: two Stockade scaffold decks (Riften's StockadeScaffoldTop0Sided01, the top at scale 1.0 and a slightly
  smaller one under it, 40 above the floor), Riften's seven posts and three-sided rope set on it (open side west, the
  old room's side), and the step: two half-size decks (20 above the floor) before the open side. An Imperial candle
  chandelier and a warm light hang over it.
- The navmesh: SureAI's six triangles east of the line 86-85-90-91 (the bay's east half, cut round the clutter that
  moved) are replaced by a grid over both bays with holes for the ring, the step and the two clutter corners, a ramp up
  the step, the ring's top (inside the posts) and a strip zipped to SureAI's line; links and the grid rebuilt by
  navedit.py, which first checks its rules on SureAI's mesh.
- The room box: the False Dog's main RoomMarker is stretched over the bay (widen_room): outside every room the bay's
  lights were not drawn while the player stood in the back room (ninth test).
"""
import math
import re

import navedit

SK = ':Skyrim.esm'
SHIFT = 512.0
FLOOR = -200.0

# ---------------------------------------------------------------- what moves 512 east (Penny = False Dog coordinates)
# (base EditorID, exact position) -> penny.build(pull=...). Order = new FormIDs 0xF00 + index: never reorder.
MOVED = [
    ('WHIntWoodWallStoneGQ01', (1368.0, -64.0, -144.0)),                    # 0C6B, the wall's north panel
    ('_00E_WHIntWoodWallStoneWindow03Var', (1368.0, -320.0, -144.0)),       # 0C4D, the arched window
    ('WHIntWoodWallStoneGQ01', (1368.0, -576.0, -144.0)),                   # 0C6C, the south panel
    ('WHIntWoodWallKitStoneWallGQ01', (1480.0, -192.0, -368.0)),            # 0C4E, the stone base
    ('WHIntWoodWallKitStoneWallGQ01', (1480.0, -448.0, -368.0)),            # 0C4F
    ('WHIntWoodLogVerticalThin01', (1479.1774, -568.0775, -360.0)),         # 0C98, logs: corners, sill, window posts
    ('WHIntWoodLogVerticalThin01', (1478.5914, -72.024925, -358.6258)),     # 0C99
    ('WHIntWoodLogVerticalThin01', (1484.6538, -569.21875, -120.0)),        # 0C9A
    ('WHIntWoodLogVerticalThin01', (1484.6538, -313.21875, -120.0)),        # 0C9B
    ('WHIntWoodLogVerticalThin01', (1482.9276, -448.81848, -108.0914)),     # 0CAC
    ('WHIntWoodLogVerticalThin01', (1485.0452, -192.1488, -108.0914)),      # 0CAD
    ('_00E_UndercityMuddbyBlueFadeNS', (1370.9075, -335.98322, -104.19286)),  # 0CAB, the window's light
    ('CommonTable02', (1449.0863, -150.5363, -145.5729)),                   # 0CA5, the table on its side
    ('CommonChair02Static', (1394.4062, -168.62431, -60.32556)),            # 0CA7, the chairs stacked on it
    ('CommonChair01Static', (1405.8756, -218.92654, -61.224564)),           # 0CA8
    ('_00E_Crate03', (1434.971, -533.3299, -166.29001)),                    # 0CF6
    ('_00E_Crate04', (1436.971, -446.25317, -176.403)),                     # 0CF7
    ('_00E_DesertCrate01', (1438.7224, -434.1096, -153.45961)),             # 0CF8
    ('CollisionMarker', (1438.7224, -434.10956, -122.95961)),               # 0C1C, the desert crate's collision box
    ('_00E_Barrel03Static', (1372.7748, -543.46277, -201.75679)),           # 0CF9
    ('_00E_UndercityPromotionPlaylist', (1363.9663, -482.66513, -155.17455)),  # 0D98, the bets board's poster
    ('StockadeScaffoldTop0Sided01', (1364.7065, -484.98373, -157.14413)),   # 0D99, ... and its board
    ('_00E_Clothesline01', (1426.8942, -482.9336, -69.76544)),              # 0D11
]
DROPPED = [('CommonChair01Static', (1438.7806, -263.90494, -200.0)),       # 0CA6: the east spectator's place
           ('_00E_DungeonBarrel02', (1438.5615, -369.2443, -201.7568))]     # 0CFA
PULL = MOVED + DROPPED

# ---------------------------------------------------------------- the new bay (copies of the old bay's own pieces)
BAY_X = (1488.0, 2000.0)                    # x range of the new bay (the old one: 976-1488), y -576..-64
TILE, VAULT, WALL, UPPER, LOG = 0xC73, 0xC62, 0xC3A, 0xC90, 0xC91   # the Penny copies whose blocks are copied
NEW = [  # (key, source copy, position, rotation (rad) or None to keep, scale or None)
    ('Floor1', TILE, (1616.0, -192.0, -200.0), None, None),
    ('Floor2', TILE, (1616.0, -448.0, -200.0), None, None),
    ('Floor3', TILE, (1872.0, -192.0, -200.0), None, None),
    ('Floor4', TILE, (1872.0, -448.0, -200.0), None, None),
    ('Vault', VAULT, (1744.0, -320.0, -8.0), None, None),
    ('NorthWall1', WALL, (1616.0, -64.0, -200.0), (0, 0, 0), None),          # faces south, as 0C3A does
    ('NorthWall2', WALL, (1872.0, -64.0, -200.0), (0, 0, 0), None),
    ('NorthUpper1', UPPER, (1616.0, -64.0, 64.0), (0, 0, 0), None),          # the arch above it (0C90's row)
    ('NorthUpper2', UPPER, (1872.0, -64.0, 64.0), (0, 0, 0), None),
    ('SouthWall1', WALL, (1616.0, -576.0, -200.0), (0, 0, math.pi), None),   # faces north
    ('SouthWall2', WALL, (1872.0, -576.0, -200.0), (0, 0, math.pi), None),
    ('SouthUpper1', UPPER, (1616.0, -576.0, 64.0), (0, 0, math.pi), None),
    ('SouthUpper2', UPPER, (1872.0, -576.0, 64.0), (0, 0, math.pi), None),
    ('CornerLog', LOG, (1480.0, -64.0, -200.0), None, None),                 # the old north wall ends at 1472
]

# ---------------------------------------------------------------- the ring (Riften's stockade scaffold kit)
RING = (1680.0, -320.0)                     # its centre: under the new vault, 63 west of its middle (the board)
RING_TOP = -160.0                           # the deck's top (fightclub.py stands the fighters there)
DECK = '0533C0' + SK                        # StockadeScaffoldTop0Sided01: local x -125.3..123.2, y +-131.4, z -15.4..4.2
POSTS = '0183DA' + SK                       # StockadeScaffoldTopPost03: corner + mid posts on 3 sides, at +-109
ROPES = '0183D9' + SK                       # StockadeScaffoldTopRope03: the same 3 sides (open: local -x)
DECK_X, DECK_Y, DECK_TOP, DECK_BOTTOM = (-125.3, 123.2), 131.4, 4.2, -15.4
STEP_SCALE, BASE_SCALE = 0.5, 0.97
CHANDELIER = '05F21D' + SK                  # ImpChandellierCandle01 (the Penny's common room has one): 133 wide
LIGHT = '07B8C5' + SK                       # _00E_CandleWarmFlickerNS (no shadows), as the room's other candles
RING_PARTS = ['RingDeck', 'RingBase', 'RingPosts', 'RingRopes', 'StepTop', 'StepBase', 'Chandelier', 'RingLight']
KEYS = [k for k, *_ in NEW] + RING_PARTS
ID = {k: 0xF00 + len(MOVED) + n for n, k in enumerate(KEYS)}
assert 0xF00 + len(MOVED) + len(KEYS) <= 0xF40


def ring_parts():
    """(key, base, position, scale) of the ring's pieces."""
    cx, cy = RING
    deck_z = RING_TOP - DECK_TOP
    base_z = RING_TOP - 20 - BASE_SCALE * DECK_TOP
    step_x = cx + DECK_X[0] - STEP_SCALE * DECK_X[1]          # its east edge on the deck's west edge
    return [('RingDeck', DECK, (cx, cy, deck_z), 1.0),
            ('RingBase', DECK, (cx, cy, base_z), BASE_SCALE),
            ('RingPosts', POSTS, (cx, cy, deck_z), 1.0),
            ('RingRopes', ROPES, (cx, cy, deck_z), 1.0),
            ('StepTop', DECK, (step_x, cy, RING_TOP - 20 - STEP_SCALE * DECK_TOP), STEP_SCALE),
            ('StepBase', DECK, (step_x, cy, FLOOR + 10 - 0.98 * STEP_SCALE * DECK_TOP), 0.98 * STEP_SCALE),
            ('Chandelier', CHANDELIER, (cx, cy, 0.0), 1.0),
            ('RingLight', LIGHT, (cx, cy, 10.0), 1.0)]


# ---------------------------------------------------------------- navmesh
DOOMED = [30, 89, 90, 91, 92, 93]           # SureAI's triangles east of the chain below (checked by their vertices)
CHAIN = [(91, (1357.7, -73.4)), (90, (1248.8, -160.2)), (85, (1269.1, -237.0)), (86, (1297.3, -556.2))]  # N -> S
XB = [1376, 1410, 1460, 1500, 1532, 1586, 1633, 1680, 1727, 1774, 1818, 1872, 1915, 1958]
YB = [-556, -511, -466, -414, -375, -360, -320, -265, -226, -174, -127, -80]
HOLES = {'ring': (1532, 1818, -466, -174), 'step': (1410, 1532, -414, -226),
         'table and chairs': (1872, 1958, -265, -80), 'crates': (1872, 1958, -556, -360),
         'board': (1818, 1872, -556, -414)}
RAMP_X, RAMP_Y = (1410, 1586), (-375, -265)
RAMP_Z = {1410: FLOOR, 1460: RING_TOP - 20, 1500: RING_TOP - 20, 1532: RING_TOP - 20, 1586: RING_TOP}
TOP_X, TOP_Y = (1586, 1774), (-414, -226)      # inside the posts (centres +-109, radius ~10: measured)


def check_layout():
    cx, cy = RING
    deck = (cx + DECK_X[0], cx + DECK_X[1], cy - DECK_Y, cy + DECK_Y)
    x0, x1, y0, y1 = HOLES['ring']
    assert x0 <= deck[0] - 10 and x1 >= deck[1] + 10 and y0 <= deck[2] - 10 and y1 >= deck[3] + 10, 'ring hole'
    step = ring_parts()[4][2][0]
    sx = (step + STEP_SCALE * DECK_X[0], step + STEP_SCALE * DECK_X[1])
    assert abs(sx[1] - deck[0]) < 0.01, sx
    x0, x1, y0, y1 = HOLES['step']
    assert x0 <= sx[0] - 15 and x1 >= sx[1] - 30 and y0 <= cy - STEP_SCALE * DECK_Y - 10 \
        and y1 >= cy + STEP_SCALE * DECK_Y + 10, 'step hole'
    assert RAMP_X[0] <= sx[0] - 15 and cy - STEP_SCALE * DECK_Y < RAMP_Y[0] and RAMP_Y[1] < cy + STEP_SCALE * DECK_Y
    assert cx - 99 <= TOP_X[0] and TOP_X[1] <= cx + 99 and cy - 99 <= TOP_Y[0] and TOP_Y[1] <= cy + 99, 'inside posts'
    for v in RAMP_X + TOP_X:
        assert v in XB, v
    for v in RAMP_Y + TOP_Y:
        assert v in YB, v
    assert set(RAMP_Z) == {x for x in XB if RAMP_X[0] <= x <= RAMP_X[1]}


def rebuild_navmesh(text):
    """The Penny's navmesh with the ring room: SureAI's east half of the bay out, our grid in. Returns (text, centre)."""
    check_layout()
    navedit.self_check(text)
    n = navedit.Nav(text)
    for i, (x, y) in CHAIN:
        assert math.dist(n.verts[i][:2], (x, y)) < 0.2 and n.verts[i][2] == FLOOR, (i, n.verts[i])
    # the doomed triangles: SureAI's triangles centred east of x 1290 in the bay, no others
    def centroid(t):
        return [sum(n.verts[k][c] for k in t['v']) / 3 for c in (0, 1)]
    east = {ti for ti, t in enumerate(n.tris) if centroid(t)[0] > 1290 and -565 < centroid(t)[1] < -60}
    assert east == set(DOOMED), sorted(east)
    # the kept triangles touch the doomed ones only along the chain
    touching = set()
    for ti, t in enumerate(n.tris):
        if ti in DOOMED:
            continue
        for e, link in enumerate(t['links']):
            if link in DOOMED:
                a, b = t['v'][e], t['v'][(e + 1) % 3]
                touching.add((min(a, b), max(a, b)))
    chain = [i for i, _ in CHAIN]
    assert touching == {(min(a, b), max(a, b)) for a, b in zip(chain, chain[1:])}, touching
    n.drop(DOOMED)
    vmap = n.compact()
    chain = [vmap[i] for i in chain]
    for t in n.tris:                       # nothing kept reaches into the new region
        assert all(n.verts[k][0] < 1360 or not -560 < n.verts[k][1] < -70 for k in t['v']), t['v']

    vid = {}

    def V(x, y, z):
        key = (round(x, 3), round(y, 3), round(z, 3))
        if key not in vid:
            vid[key] = n.vertex(*key)
        return vid[key]

    added = []

    def quad(a, b, c, d):                  # a-b-c-d round the cell
        added.append(n.triangle(a, b, c))
        added.append(n.triangle(a, c, d))

    def hole(xc, yc):
        return any(x0 < xc < x1 and y0 < yc < y1 for x0, x1, y0, y1 in HOLES.values())

    for x0, x1 in zip(XB, XB[1:]):        # the floor
        for y0, y1 in zip(YB, YB[1:]):
            if not hole((x0 + x1) / 2, (y0 + y1) / 2):
                quad(V(x0, y0, FLOOR), V(x1, y0, FLOOR), V(x1, y1, FLOOR), V(x0, y1, FLOOR))
    rx = [x for x in XB if RAMP_X[0] <= x <= RAMP_X[1]]
    ry = [y for y in YB if RAMP_Y[0] <= y <= RAMP_Y[1]]
    for x0, x1 in zip(rx, rx[1:]):         # up the step
        for y0, y1 in zip(ry, ry[1:]):
            quad(V(x0, y0, RAMP_Z[x0]), V(x1, y0, RAMP_Z[x1]), V(x1, y1, RAMP_Z[x1]), V(x0, y1, RAMP_Z[x0]))
    tx = [x for x in XB if TOP_X[0] <= x <= TOP_X[1]]
    ty = [y for y in YB if TOP_Y[0] <= y <= TOP_Y[1]]
    for x0, x1 in zip(tx, tx[1:]):         # the ring's top
        for y0, y1 in zip(ty, ty[1:]):
            quad(V(x0, y0, RING_TOP), V(x1, y0, RING_TOP), V(x1, y1, RING_TOP), V(x0, y1, RING_TOP))
    # SureAI's chain zipped to the grid's west line (both run north -> south)
    L = chain
    R = [V(XB[0], y, FLOOR) for y in reversed(YB)]
    i = j = 0
    while i < len(L) - 1 or j < len(R) - 1:
        if j == len(R) - 1 or (i < len(L) - 1 and n.verts[L[i + 1]][1] >= n.verts[R[j + 1]][1]):
            added.append(n.triangle(L[i], L[i + 1], R[j]))
            i += 1
        else:
            added.append(n.triangle(L[i], R[j], R[j + 1]))
            j += 1
    n.relink()
    assert not n.flipped(), ('triangles wound the wrong way round', n.flipped())
    # every new triangle reachable from SureAI's mesh, and the ring's top from the floor
    seen, todo = {0}, [0]
    while todo:
        t = todo.pop()
        for link in n.tris[t]['links']:
            if link >= 0 and link not in seen:
                seen.add(link)
                todo.append(link)
    assert set(added) <= seen, 'a new triangle is cut off'
    # no new triangle overlaps another: their areas add up to the region's
    def area(t):
        (ax, ay, _), (bx, by, _), (cx, cy, _) = (n.verts[k] for k in n.tris[t]['v'])
        return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
    floor_tris = [t for t in added if all(n.verts[k][2] == FLOOR for k in n.tris[t]['v'])]
    grid = (XB[-1] - XB[0]) * (YB[-1] - YB[0]) - sum(
        (min(x1, XB[-1]) - max(x0, XB[0])) * (min(y1, YB[-1]) - max(y0, YB[0])) for x0, x1, y0, y1 in HOLES.values())
    overlap = sum((min(a[1], b[1]) - max(a[0], b[0])) * (min(a[3], b[3]) - max(a[2], b[2]))
                  for ka, a in HOLES.items() for kb, b in HOLES.items() if ka < kb
                  and min(a[1], b[1]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[2], b[2]))
    poly = [(XB[0], YB[0]), (XB[0], YB[-1])] + [tuple(n.verts[k][:2]) for k in L]   # the zipped strip
    strip = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2
    got = sum(area(t) for t in floor_tris)
    assert abs(got - (grid + overlap + strip)) < 1.0, (got, grid + overlap + strip)
    out = n.text()
    centre = [sum(v[i] for v in n.verts) / len(n.verts) for i in range(3)]
    print(f'  Penny Ring room: navmesh {len(n.verts)} vertices, {len(n.tris)} triangles ({len(added)} new, '
          f'{len(DOOMED)} of SureAI\'s replaced)')
    return out, centre


# ---------------------------------------------------------------- the refs
def f2s(v):
    return navedit.f2s(v)


def place(block, fk, pos=None, rot=None, scale=None):
    b, c = re.subn(r'^  FormKey: .+$', f'  FormKey: {fk}', block, count=1, flags=re.M)
    assert c == 1
    if pos is not None:
        b, c = re.subn(r'^    Position: .*$', '    Position: ' + ', '.join(f2s(v) for v in pos), b, count=1, flags=re.M)
        assert c == 1, b
    if rot is not None:
        line = '    Rotation: ' + ', '.join(f2s(v) for v in rot)
        if re.search(r'^    Rotation: ', b, re.M):
            b = re.sub(r'^    Rotation: .*$', line, b, count=1, flags=re.M)
        else:
            b = re.sub(r'^(    Position: .*)$', r'\1\n' + line, b, count=1, flags=re.M)
    if scale is not None:
        if re.search(r'^  Scale: ', b, re.M):
            b = re.sub(r'^  Scale: .*$', f'  Scale: {f2s(scale)}', b, count=1, flags=re.M)
        else:
            b = b.replace('  Placement:\n', f'  Scale: {f2s(scale)}\n  Placement:\n', 1)
    return b


# the False Dog's main room box (RoomMarker 00001F, the Penny copy's 0xC0D): x -67..1510, y -588..692, which ends at
# the back room's old east wall. While the camera is inside a room the engine draws only that room's lights (and those
# of rooms seen through its portals); the new bay was in no room, so it stood unlit from the back room and lit up the
# moment the player stepped past the old wall line, out of every room (ninth test, 2026-12-04: "theres no light until
# you step over into the new room"). The box is stretched SHIFT east over the bay; its FormID stays (its two portals
# name it, and a room marker never takes a change form in a save). Its south face, y -588.3, is the antechamber room's
# north face (0xC0E, portal 0xD72), so it stays where it is.
ROOM_AT = (721.5184, 51.85849, -72.0)


def widen_room(p):
    hits = []
    for lst in (p['persistent'], p['temporary']):
        for i, b in enumerate(lst):
            if not re.search(r'^  Base: 00001F:Skyrim\.esm\s*$', b, re.M):
                continue
            pos = [float(v) for v in re.search(r'^    Position: (.*)$', b, re.M).group(1).split(',')]
            if math.dist(pos, ROOM_AT) < 0.5:
                hits.append((lst, i, pos))
    assert len(hits) == 1, hits
    lst, i, (x, y, z) = hits[0]
    b = lst[i]
    rz = float(re.search(r'^    Rotation: (.*)$', b, re.M).group(1).split(',')[2])
    assert abs(math.sin(rz)) < 1e-4, rz                       # turned 0 or pi: the box is world-axis aligned
    half = [float(v) for v in re.search(r'^  BoundHalfExtents: (.*)$', b, re.M).group(1).split(',')]
    full = [float(v) for v in re.search(r'^    Bounds: (.*)$', b, re.M).group(1).split(',')]
    assert all(abs(f - 2 * h) < 0.01 for f, h in zip(full, half)), (half, full)
    west, east = x - half[0], x + half[0]
    assert 1500.0 < east < 1520.0 and abs(y - half[1] - -588.2596) < 0.01, (east, y - half[1])
    east += SHIFT
    cx, hx = (west + east) / 2, (east - west) / 2
    for pat, rep in ((r'^(  BoundHalfExtents: )\S+,', rf'\g<1>{f2s(hx)},'),
                     (r'^(    Bounds: )\S+,', rf'\g<1>{f2s(2 * hx)},'),
                     (r'^(    Position: )\S+,', rf'\g<1>{f2s(cx)},')):
        b, n = re.subn(pat, rep, b, count=1, flags=re.M)
        assert n == 1, pat
    lst[i] = b
    print(f'  Penny Ring room: main room box x {west:.1f}..{east:.1f} (was ..{east - SHIFT:.1f}), y {y - half[1]:.1f}'
          f'..{y + half[1]:.1f}')


def apply(p, fk):
    """Edit penny.build()'s result in place: the pulled pieces placed SHIFT east, the new bay and ring added, the
    navmesh rebuilt."""
    pulled = {}
    for edid, pos, lst, b in p['pulled']:
        pulled[(edid, pos)] = (lst, b)
    for n, (edid, pos) in enumerate(MOVED):
        key = next(k for k in pulled if k[0] == edid and math.dist(k[1], pos) < 0.5)
        lst, b = pulled.pop(key)
        x, y, z = key[1]
        (p['persistent'] if lst == 'Persistent' else p['temporary']).append(place(b, fk(0xF00 + n), (x + SHIFT, y, z)))
    assert sorted(e for e, _ in pulled) == sorted(e for e, _ in DROPPED), pulled.keys()
    blocks = {}
    for b in p['persistent'] + p['temporary']:
        blocks[re.search(r'^  FormKey: (.+?)\s*$', b, re.M).group(1)] = b
    for key, src, pos, rot, scale in NEW:
        p['temporary'].append(place(blocks[fk(src)], fk(ID[key]), pos, rot, scale))
    for key, base, (x, y, z), scale in ring_parts():
        b = (f'- MutagenObjectType: PlacedObject\n  FormKey: {fk(ID[key])}\n  Base: {base}\n'
             + (f'  Scale: {f2s(scale)}\n' if scale != 1.0 else '')
             + f'  Placement:\n    Position: {f2s(x)}, {f2s(y)}, {f2s(z)}\n    Rotation: 0, 0, 0\n')
        p['temporary'].append(b)
    widen_room(p)
    p['navmesh'], p['centre'] = rebuild_navmesh(p['navmesh'])
    print(f'  Penny Ring room: {len(MOVED)} pieces moved {SHIFT:.0f} east, {len(DROPPED)} left out, '
          f'{len(NEW)} bay pieces and {len(RING_PARTS)} ring pieces added (0xF00-0x{0xF00 + len(MOVED) + len(KEYS) - 1:X})')
