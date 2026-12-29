"""The Honest Penny as a copy of The False Dog (the Undercity's own tavern, UndercityBarracks0FalseDogTavern 0E4959),
called by tools/01.

History: first SureAI's unused Apothecarii wing dressed by hand ("makes no sense", first test 2026-11-20), then a copy of
The Drunken Bee (Riverville's tavern, FlusshaimTavern 019C50; second and third tests), which the curator found too
clean for the rundown Undercity (2026-11-21): now The False Dog, his pick of the two Undercity taverns. The rules below
are written for any source cell; the Bee's notes are kept where they explain a rule.

Curator 2026-11-20 (first in-game look at phase 2-4): the Penny built into SureAI's unused Apothecarii wing "makes no
sense" (furniture placed from top-down measurements, a desk on a stairway), so it is now a pre-existing tavern layout:
a NEW interior cell holding a copy of every placed object of the Bee and of its navmesh, re-dressed for the guild.

Why the Bee: Riften-kit rooms like the Undercity around it (the Marketplace door is a RiftenDoorLoad01), one entrance
room, a hall with the bar, three side rooms and an east room reached through one corridor: the guild's rooms map onto
it (Brakk at the entrance, Tilda at Cora's bar, Benno at the bench by the book towers, Odo in the north room, the
members' beds in the south rooms, Halfcrown's booth in the east room behind Bram). 561 refs in base Enderal + FS.

Sources: base Enderal's refs with Forgotten Stories' overrides merged per FormKey (FS deletes the lute marker
05660F and the bard's spot 1495B2 and rebuilt the navmesh, 231 triangles), all from reference/base-2.1.4.4.

Not copied (DROP_*): every NPC; Riverville's location markers (XMarkerHeadings with LocationRefTypes); the window
daylight set (the Penny is underground: _00E_Tavern_LightFXSwitcher 037A3A, its enable-parent marker 037A39 and the
lights, glow fills and dust beams under it); the tavern games (their tables' scripts want the Bee's dealer NPC: the
two gambling tables, four gambling chairs and two gambling chests) and everything lying on those tables; Cora's
merchant chest. Every copy loses its
EditorID, ownership (the cell owner, the guild, covers it), location reference and location ref types; links to
other copied refs are remapped, links to dropped refs removed (asserted none remain).

    import penny; p = penny.build(fk, ids)    # ids: FormIDs for the copies (an Ids from tools/01)
"""
import glob
import math
import os
import re

SK = ':Skyrim.esm'
SRC = 'UndercityBarracks0FalseDogTavern'
SRC_FK = '0E4959' + SK
SRC_DOOR = '0E5E4B' + SK                 # RiftenDoorLoad01 to the Main Cavern: becomes the Penny's door to the Old Marketplace
SRC_NAVM = '0E5E44' + SK
FLOOR = -200.0
# Where Enderal puts whoever comes through SRC_DOOR: the TeleportDestination of the Main Cavern's door into the False
# Dog (0E5AA1, UndercityBarracks0Entrance 0813CB), on the stair landing's navmesh (z 17.62). The Penny's door is the
# same door at the same place, so the Old Marketplace door sends people here. The first False Dog build computed 64 units
# in front of the door at the DOOR's height, -5.36: 23 units under the landing. The player was pushed up through it,
# Ostric stayed below the navmesh and never walked down the stairs (2026-11-21).
SRC_ARRIVAL = ('-500.39505, 331.46027, 17.620731', '0, 0, 1.570796')
DAYLIGHT_PARENT = None                   # the Bee's window daylight set (037A39); the False Dog is underground already
DAYLIGHT_SWITCHER = None
# left out by base EditorID: the tavern games (tables, chairs, chests: their scripts want a dealer NPC), the merchant
# chests (ours are placed under the floor), the dance markers (no dancers), and the False Dog's quest boxes:
# _00E_CQJ04_CheckTavernTGBX (Jespar's companion quest checks the tavern), _00E_NQ_G_06_DebugBox,
# _00E_Game_SyncAnimationTGBX (the dancers' sync), FS's SearchChest
DROP_BASE_PREFIXES = ('_00E_TavernGames_', '_00E_GamblingChest_', '_00E_Merchant_', '_00E_Dance_', '_00E_SingAndDrink',
                      '_00E_CQJ04_', '_00E_NQ_G_06_', '_00E_Game_SyncAnimation', 'SearchChest')
DROP_SCRIPTS = ('_00E_Gambling_ChairSC',)    # the False Dog's invisible gambling seat (ChairInvisibleSingleR 0E5D65)
GAMBLING_TABLE = '_00E_TavernGames_GamblingTable'
# objects left out after FormIDs are handed out (base EditorID, x, y): every other copy keeps its FormID.
# Curator 2026-11-21: "the Honest Penny's back room needs the bed removed" (Halfcrown's room behind 0E5E3E)
# Ninth round (curator: Halfcrown's desk further back, "remove other things behind her"): the booth moved 120 east,
# so the False Dog's dresser (and the lamp on it), wardrobe, barrel and hay behind her chair go, and its rug, which the
# moved booth rug would overlap
LEAVE_OUT_LATE = [('_00E_DungeonBedSingleR', (1516.6, -1124.4)),
                  ('Dresser01EMPTY', (1730.0, -1027.2)), ('RuinsFloorCandleLampSmallOn', (1764.3, -1023.0)),
                  ('CommonWardrobe01EMPTY', (1808.9, -915.3)), ('_00E_Barrel03Static', (1826.8, -1010.9)),
                  ('HayScatter05', (1772.0, -954.0)), ('Rug07', (1580.7, -955.2))]
RIDER_RADIUS = 75.0                     # the farthest thing on a gambling table, the board game, is 58 from its centre
NAVI_DOOR_UNKNOWN = -460622861           # the Bee's own NAVI door entry and door triangle carry this value
NVMI_UNKNOWN2 = -1511415748              # constant on every Enderal NAVI entry (src/FogWood/tools/01)

FILE_RE = re.compile(r'^(.*) - ([0-9A-F]{6})_(.+)\.yaml$')
ITEM_RE = re.compile(r'^- MutagenObjectType: (\w+)\n((?:  .*\n)*)', re.M)


def _bases(base_root):
    out = {}
    for tree in ('Skyrim', 'EnderalFS'):
        for p in glob.glob(os.path.join(base_root, tree, '*', '*.yaml')):
            m = FILE_RE.match(os.path.basename(p))
            if m:
                out[f'{m.group(2)}:{m.group(3)}'] = (os.path.basename(os.path.dirname(p)), m.group(1))
    return out


def _lists(text):
    """{'Persistent': [(type, fk, block)], 'Temporary': [...]} of a cell file."""
    out = {}
    for name in ('Persistent', 'Temporary'):
        m = re.search(rf'^{name}:\n((?:(?:- |  ).*\n)*)', text + '\n', re.M)
        items = []
        if m:
            for it in ITEM_RE.finditer(m.group(1)):
                block = it.group(0)
                fk = re.search(r'^  FormKey: (.+?)$', block, re.M).group(1)
                items.append((it.group(1), fk, block))
        out[name] = items
    return out


def _navmesh_block(text):
    m = re.search(r'^NavigationMeshes:\n((?:(?:- |  ).*\n)*)', text + '\n', re.M)
    assert m, 'no navmesh'
    blocks = re.findall(r'^- FormKey: .*\n(?:  .*\n)*', m.group(1), re.M)
    assert len(blocks) == 1, len(blocks)
    return blocks[0]


def _key_block(block, key):
    """The text of a 2-space key and its nested lines inside a ref item, or ''."""
    m = re.search(rf'^  {key}:.*\n(?:(?:    |  - ).*\n)*', block, re.M)
    return m.group(0) if m else ''


def source(read, cell_file, base_root):
    """The Bee as SureAI left it in 2.1: base refs with FS's per-FormKey overrides, FS deletions removed;
    returns (header text from FS's override, [(list, type, fk, block)], navmesh block)."""
    base_t = read(cell_file(os.path.join(base_root, 'Skyrim'), SRC))
    fs_file = cell_file(os.path.join(base_root, 'EnderalFS'), SRC)
    fs_t = read(fs_file) if fs_file else ''

    base, fs = _lists(base_t), _lists(fs_t)
    fs_by = {fk: (lst, typ, blk) for lst in fs for typ, fk, blk in fs[lst]}
    out, seen = [], set()
    for lst in ('Persistent', 'Temporary'):
        for typ, fk, blk in base[lst]:
            seen.add(fk)
            if fk in fs_by:
                lst2, typ2, blk2 = fs_by[fk]
                if re.search(r'^  IsDeleted: True$', blk2, re.M):
                    continue
                out.append((lst2, typ2, fk, blk2))
            else:
                out.append((lst, typ, fk, blk))
    for fk, (lst, typ, blk) in fs_by.items():
        if fk not in seen and not re.search(r'^  IsDeleted: True$', blk, re.M):
            out.append((lst, typ, fk, blk))
    # FS's version wins where FS overrides the cell (the Bee: header and a rebuilt navmesh; the False Dog: refs only)
    hdr_src = fs_t if fs_t and re.search(r'^Lighting:', fs_t, re.M) else base_t
    header = re.split(r'^(?:NavigationMeshes|Persistent|Temporary):', hdr_src, maxsplit=1, flags=re.M)[0]
    nav_src = fs_t if fs_t and re.search(r'^NavigationMeshes:', fs_t, re.M) else base_t
    return header, out, _navmesh_block(nav_src)


def build(read, cell_file, base_root, fk, take, cell_local, navm_local, pull=()):
    """Copy the Bee. take() hands out FormIDs. Returns a dict:
       header (Bee's header fields to reuse), persistent/temporary (lists of YAML items), navmesh (YAML item),
       mapping (Bee FK -> ours), door (our door FK), door_block (its item, teleport still the Bee's: replaced by
       the caller), navm (our NAVM FK), dropped (Bee FK -> reason), pulled.
       pull: (base EditorID, (x, y, z)) of objects to leave out like LEAVE_OUT_LATE (their FormIDs stay unused) and hand
       back instead, cleaned like every copy, as pulled = [(EditorID, (x, y, z), 'Persistent'|'Temporary', item)] with
       `  FormKey: PULLED`: the caller places them elsewhere under new FormIDs (ringroom.py: the Penny Ring's room)."""
    bases = _bases(base_root)
    header, items, nav = source(read, cell_file, base_root)
    all_fks = {fk_ for _, _, fk_, _ in items}

    def base_of(blk):
        m = re.search(r'^  Base: (.+?)$', blk, re.M)
        return bases.get(m.group(1), ('?', '?')) if m else ('-', '-')

    dropped = {}
    for lst, typ, k, blk in items:
        kind, edid = base_of(blk)
        if typ == 'PlacedNpc':
            dropped[k] = 'npc'
        elif edid == 'XMarkerHeading' and ('LocationRefTypes:' in blk or 'LocationReference:' in blk):
            dropped[k] = "the source location's marker"
        elif DAYLIGHT_PARENT and (k in (DAYLIGHT_PARENT, DAYLIGHT_SWITCHER)
                                  or f'Reference: {DAYLIGHT_PARENT}' in _key_block(blk, 'EnableParent')):
            dropped[k] = 'window daylight'
        elif edid.startswith(DROP_BASE_PREFIXES):
            dropped[k] = 'tavern games / merchant chest / dance / quest box'
        elif any(f'Name: {sc}' in blk for sc in DROP_SCRIPTS):
            dropped[k] = 'gambling seat'
    # what lay on the two gambling tables (cards, dice, coins, quills, a candle, a flagon, the board game): the
    # tables are activators without bounds, so their top is found by radius and height. Left in, it floated (first
    # rebuild, curator's video 2026-11-20).
    # FormIDs are handed out before the riders below are left out, so each copy keeps the FormID it had in the first
    # rebuild (saves hold changes to placed objects by FormID); a rider's FormID stays unused.
    mapping = {}
    for lst, typ, k, blk in items:
        if k not in dropped:
            mapping[k] = fk(take())
    tables = []
    for lst, typ, k, blk in items:
        if dropped.get(k) and base_of(blk)[1].startswith(GAMBLING_TABLE):
            p = re.search(r'  Placement:\n    Position: (.*)', blk)
            tables.append([float(v) for v in p.group(1).split(',')])
    assert tables, 'no gambling table found: check RIDER rule for this source' 
    riders = set()
    for lst, typ, k, blk in items:
        p = re.search(r'  Placement:\n    Position: (.*)', blk)
        if k in dropped or not p:
            continue
        x, y, z = [float(v) for v in p.group(1).split(',')]
        if any(math.dist((x, y), t[:2]) < RIDER_RADIUS for t in tables) and FLOOR + 40 < z < FLOOR + 90:
            dropped[k] = 'on a gambling table'
            riders.add(mapping.pop(k))
        elif any(base_of(blk)[1] == ed and math.dist((x, y), at) < 40 for ed, at in LEAVE_OUT_LATE):
            dropped[k] = 'left out (curator)'
            riders.add(mapping.pop(k))
        elif any(base_of(blk)[1] == ed and math.dist((x, y, z), at) < 0.5 for ed, at in pull):
            dropped[k] = 'pulled'
            riders.add(mapping.pop(k))
    assert sum(1 for v in dropped.values() if v == 'left out (curator)') == len(LEAVE_OUT_LATE), 'LEAVE_OUT_LATE missed'
    assert sum(1 for v in dropped.values() if v == 'pulled') == len(pull), \
        ('pull missed', len(pull), sum(1 for v in dropped.values() if v == 'pulled'))
    navm = fk(navm_local)
    mapping[SRC_NAVM] = navm
    cell = fk(cell_local)

    fk_re = re.compile(r'\b([0-9A-F]{6}:(?:Skyrim\.esm|Enderal - Forgotten Stories\.esm|Update\.esm))\b')

    def remap(text):
        return fk_re.sub(lambda m: mapping.get(m.group(1), m.group(1)), text)

    persistent, temporary, pulled = [], [], []
    door_block = None
    for lst, typ, k, blk in items:
        if k in dropped and dropped[k] != 'pulled':
            continue
        b = blk
        for key in ('EditorID', 'Version2', 'LocationReference', 'PersistentLocation', 'Owner', 'FactionRank'):
            b = re.sub(rf'^  {key}: .*\n', '', b, flags=re.M)
        lrt = _key_block(b, 'LocationRefTypes')
        if lrt:
            b = b.replace(lrt, '', 1)
        links = _key_block(b, 'LinkedReferences')
        if links:
            entries = re.findall(r'^  - .*\n(?:    .*\n)*', links, re.M)
            keep = []
            for e in entries:
                target = re.search(r'^(?:  - |    )Reference: (.+?)$', e, re.M).group(1)
                if target not in dropped:
                    keep.append(e)
            new = ('  LinkedReferences:\n' + ''.join(keep)) if keep else ''
            b = b.replace(links, new, 1)
        b = re.sub(r'^  FormKey: \S+$', '  FormKey: ' + ('PULLED' if k in dropped else mapping[k]), b, count=1,
                   flags=re.M)
        b = remap(b)
        leftover = [x for x in fk_re.findall(b) if x in all_fks or x == SRC_NAVM]
        assert not leftover, ('copy still names a Bee ref', k, leftover)
        assert not [r for r in riders if r in b], ('copy names a left-out rider', k)
        if k == SRC_DOOR:
            door_block = b
            continue                     # the caller adds it with its new teleport
        if k in dropped:
            p = re.search(r'  Placement:\n    Position: (.*)', b)
            pulled.append((base_of(blk)[1], tuple(float(v) for v in p.group(1).split(',')), lst, b))
            continue
        (persistent if lst == 'Persistent' else temporary).append(b)
    assert door_block, 'the Bee door was not copied'

    # the navmesh: ours, in our cell, its door triangle on our door
    n = re.sub(r'^- FormKey: \S+$', f'- FormKey: {navm}', nav, count=1, flags=re.M)
    n, c = re.subn(r'^(      Parent: )\S+$', rf'\g<1>{cell}', n, count=1, flags=re.M)
    assert c == 1
    n = remap(n)
    assert SRC_FK not in n and SRC_DOOR not in n

    verts = [[float(v) for v in s.split(',')] for s in re.findall(r'^    - (-?[\d.E+-]+, -?[\d.E+-]+, -?[\d.E+-]+)$', n, re.M)]
    centre = [sum(v[i] for v in verts) / len(verts) for i in range(3)]
    return dict(header=header, persistent=persistent, temporary=temporary, navmesh=n, mapping=mapping,
                door=mapping[SRC_DOOR], door_block=door_block, navm=navm, centre=centre, dropped=dropped,
                copied=len(mapping) - 1, pulled=pulled)


def navi(fs_name, navm, door, cell, centre):
    """The navmesh info map override (FS's NAVI 000802) holding only the Penny's entry: every NAVM needs one
    (arch-docs/workspace/spriggit.md). Shaped like the Bee's own entry in Skyrim.esm's NAVI."""
    point = ', '.join(f'{v:.4f}'.rstrip('0').rstrip('.') for v in centre)
    return '\n'.join([f'FormKey: 000802:{fs_name}', 'Version2: 1', 'NavMeshVersion: 12', 'MapInfos:',
                      f'- NavigationMesh: {navm}', f'  Point: {point}', '  LinkedDoors:',
                      f'  - Unknown: {NAVI_DOOR_UNKNOWN}', f'    Door: {door}', f'  Unknown2: {NVMI_UNKNOWN2}',
                      '  Parent:', '    MutagenObjectType: NavigationMapInfoCellParent', f'    ParentCell: {cell}']) + '\n'


def nav_cross_section(nav, axis, at, lo, hi):
    """The navmesh's extent along the other axis on the line axis == at, between lo and hi (for gate widths)."""
    pts = []
    for verts, tris in nav:
        for t in tris:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                p, q = verts[a], verts[b]
                pa, qa = p[axis], q[axis]
                if (pa - at) * (qa - at) <= 0 and pa != qa:
                    f = (at - pa) / (qa - pa)
                    o = p[1 - axis] + f * (q[1 - axis] - p[1 - axis])
                    if lo <= o <= hi:
                        pts.append(o)
    return (min(pts), max(pts)) if pts else None


def nearest_on(nav, on_navmesh, x, y, z, step=8, reach=200):
    """The navmesh point nearest (x, y) on a small spiral search (for NPC spots next to furniture)."""
    if on_navmesh(nav, x, y, z, dz=40):
        return x, y
    for r in range(step, reach + 1, step):
        for i in range(max(8, int(2 * math.pi * r / step))):
            a = 2 * math.pi * i / max(8, int(2 * math.pi * r / step))
            px, py = x + r * math.cos(a), y + r * math.sin(a)
            if on_navmesh(nav, px, py, z, dz=40):
                return round(px, 1), round(py, 1)
    raise AssertionError(('no navmesh near', x, y))
