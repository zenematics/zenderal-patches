"""Lay each Prophecy armor set out in its cell (curator 2026-11-19: the cells are the curator's pick, tools/places.py;
the pieces lie out in the open, not in a chest).

Every piece of a set (counted pieces, alternative heads and extras) is a placed reference of its armor record lying
still (Don't Havok Settle), on the tables near the set's anchor first and on the floor round the anchor after.
A spot is free when the piece's whole footprint (its ground model's box, turned to one of the table's or anchor's
four edge headings) lies on a flat surface at the level's height and nothing rises into the band above it
(walls, furniture, clutter, the pieces already placed), the same rule as Sting and Rise's surface.find_spot.

  * Refs come from every serialization of the cell the live load order uses (tools/00-scan-cells.py -> cells.json:
    the base masters, EGO, and the list mods that add or move refs there: EVGAT, Enderal Occlusioned Dungeons, Dust
    Pit Revised). Refs disabled for good (Initially Disabled, enable parent = the player, opposite) are ignored;
    other initially disabled refs only block.
  * Each cell's header is copied verbatim from its last overrider (cells.json), so our override changes nothing but
    adds the refs.
  * Ground models lie as their nifs have them, except four that stand upright (POSE): the Powder Duelist's hats
    (crown up) and the Eclipse robe, hood and mantle (laid flat, front / outside up), measured from renders.
  * A top-down render of each layout is written to tools/layouts/ (not committed) for review.

Run 00-scan-cells.py first, then this. Usage:  python src/ProphecySets/tools/02-place-sets.py
"""
import glob
import importlib.util
import json
import math
import os
import re
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP = os.path.join(HERE, '..', 'ProphecySetsESP')
ST = os.path.join(REPO, 'src', 'StingAndRise', 'tools')
REF = os.path.join(REPO, 'reference')
PLUGIN = 'Zenderal - Prophecy Armor Sets.esp'
LAYOUTS = os.path.join(HERE, 'layouts')
sys.path.insert(0, ST)
sys.path.insert(0, HERE)
import surface  # noqa: E402
from places import PLACES  # noqa: E402

# the list mods that add or move refs in these cells (cells.json), after the base serializations, in load order
surface.SERIALIZATIONS = surface.SERIALIZATIONS + (
    ('EGO SE - Secure Chests.esp', os.path.join(REF, 'mods', 'EGOSecureChests')),
    ('Enderal_Occlusioned_Dungeons.esp', os.path.join(REF, 'mods', 'OccludedDungeons')),
    ('Dust Pit Revised.esp', os.path.join(REF, 'mods', 'DustPitRevised')),
    ('EVGAT_Enderal.esp', os.path.join(REF, 'mods', 'EVGATEnderal')),
    ('SporesWhisperwoodLeavesGoldenforst.esp', os.path.join(REF, 'mods', 'SporesWhisperwood')),
)
MASTERS = ('Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm', 'Zenderal - Flintlock Overhaul.esp',
           'Zenderal - Prophecy.esp', PLUGIN)
REF_FIRST = 0xA80          # 8 ref IDs per set, in SETS order: 0xA80-0xACF (the first ten sets)
REF_PER_SET = 8
# more ref blocks of 8 (2026-11-29): the eleventh set's, and the Bloodsworn's ninth piece and on (Gorm's light variant)
REF_MORE = {'Deathbinder': [0xB40], 'Bloodsworn': [0xB48], 'Vanguard': [0xB50]}      # blocks up to 0xB7F
SET_ORDER = ('LightbornPenitent', 'BannerBearer', 'Bloodsworn', 'PowderDuelist', 'StarseerRanger', 'Grovewarden',
             'Veilwalker', 'DustPitBrawler', 'Eclipse', 'StarlingTinker', 'Deathbinder', 'Vanguard')   # = 01's SETS


def ref_ids(key):
    i = SET_ORDER.index(key)
    ids = list(range(REF_FIRST + REF_PER_SET * i, REF_FIRST + REF_PER_SET * (i + 1))) if i < 10 else []
    for start in REF_MORE.get(key, []):
        ids += list(range(start, start + REF_PER_SET))
    return ids
TABLE = re.compile(r'table|tisch|desk|counter|workbench', re.I)
SKIP_MODEL = re.compile(r'marker|^effects\\|\\fx', re.I)
CELL = 2.0                 # raster cell, units
NEAR = 2200.0              # refs whose origin lies this close (XY) may reach the region
FLOOR_REACH = 260.0        # the floor region: this far round the anchor
TABLE_REACH = 420.0        # tables whose origin lies this close to the anchor
TOL = {'table': 0.6, 'floor': 2.0}      # how flat a spot must be
BAND = {'table': 70.0, 'floor': 130.0}  # what rises this high above the level blocks it (floor: tables block too)
CLEAR = 2                  # cells of clearance round blockers
# ground models that stand upright in their nif: (rx, ry) radians before the heading (Bethesda's X then Y), lying
# flat; the side up read from renders (the hat's crown points -Y; robe front +Y; hood and mantle outsides -Y)
POSE = {'ZPS_PowderDuelist_Hat': (math.pi / 2, 0.0), 'ZPS_PowderDuelist_HatLongHair': (math.pi / 2, 0.0),
        'ZPS_PowderDuelist_HatShortHair': (math.pi / 2, 0.0), 'ZPS_PowderDuelist_HatPonytail': (math.pi / 2, 0.0)}


def load_sr():
    spec = importlib.util.spec_from_file_location('sr_assets', os.path.join(ST, '01-build-assets.py'))
    sr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sr)
    return sr


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


# ---------------------------------------------------------------- refs and meshes
def cell_refs(eid):
    """{FormKey: dict(base, pos, rot, scale, disabled)} of the cell, every serialization merged (later wins); refs
    disabled for good are left out."""
    refs = {}
    for plugin, d in surface.cell_dirs(eid):
        t = read(os.path.join(d, 'RecordData.yaml'))
        for block in re.split(r'^- MutagenObjectType: ', t, flags=re.M)[1:]:
            fk = re.search(r'^  FormKey: (.+?)\s*$', block, re.M)
            base = re.search(r'^  Base: (.+?)\s*$', block, re.M)
            if not (fk and base):
                continue
            flags = re.search(r'^  MajorRecordFlagsRaw: (\d+)', block, re.M)
            flags = int(flags.group(1)) if flags else 0
            pos = re.search(r'^    Position: (.*)$', block, re.M)
            rot = re.search(r'^    Rotation: (.*)$', block, re.M)
            sc = re.search(r'^  Scale: (\S+)', block, re.M)
            pos = [float(v) for v in pos.group(1).split(',')] if pos else [0.0, 0.0, 0.0]
            gone = (flags & 0x20 or pos[2] < -10000 or
                    (flags & 0x800 and re.search(r'^    Reference: 000014:Skyrim\.esm\n    Flags:\n    - SetEnableStateToOppositeOfParent',
                                                 block, re.M)))
            if gone:
                refs.pop(fk.group(1), None)
                continue
            refs[fk.group(1)] = dict(base=base.group(1), pos=pos,
                                     rot=[float(v) for v in rot.group(1).split(',')] if rot else [0.0, 0.0, 0.0],
                                     scale=float(sc.group(1)) if sc else 1.0, disabled=bool(flags & 0x800))
    return refs


def cell_navmesh(eid):
    """[(V, T)] of the cell's navmeshes (each navmesh's last serialization wins): the walkable ground."""
    navs = {}
    for plugin, d in surface.cell_dirs(eid):
        t = read(os.path.join(d, 'RecordData.yaml'))
        m = re.search(r'^NavigationMeshes:\n((?:[- ].*\n)*)', t, re.M)
        if not m:
            continue
        for block in re.split(r'^- FormKey: ', m.group(1), flags=re.M)[1:]:
            fk = block.split('\n', 1)[0].strip()
            vs = re.search(r'^    Vertices:\n((?:    - .*\n)*)', block, re.M)
            ts = re.findall(r'^    - Vertices: (\d+), (\d+), (\d+)$', block, re.M)
            if not (vs and ts):
                continue
            V = np.array([[float(x) for x in l[6:].split(',')] for l in vs.group(1).splitlines()])
            navs[fk] = (V, np.array(ts, int))
    return list(navs.values())


_base_cache, _mesh_cache = {}, {}


def base_info(fk):
    """(EditorID, model path or None) of a base record."""
    if fk not in _base_cache:
        try:
            t = surface.base_record(fk)
        except AssertionError:
            _base_cache[fk] = ('', None)
            return _base_cache[fk]
        e = re.search(r'^EditorID: (.+?)\s*$', t, re.M)
        _base_cache[fk] = (e.group(1) if e else '', surface.model_path(t))
    return _base_cache[fk]


def local_mesh(sr, model):
    """(V, T) of a model in its own space; skinned shapes read through PyNifly (their bind pose); empty if unreadable."""
    key = model.lower()
    if key not in _mesh_cache:
        V, T = np.zeros((0, 3)), np.zeros((0, 3), int)
        try:
            _, nif = surface.winning_model(sr, model)
            V, T = surface.mesh_triangles(nif)
        except Exception:
            pass
        if not len(T):
            V, T = pynifly_mesh(sr, model)
        _mesh_cache[key] = (V, T)
    return _mesh_cache[key]


def pynifly_mesh(sr, model):
    try:
        rel = 'meshes/' + model.replace(chr(92), '/')
        _, raw = sr.winner(os.path.join(sr.MO2, 'mods'), sr.profile_mods(), rel)
    except Exception:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), 'm.nif')
    open(tmp, 'wb').write(raw)
    if sr.TOOLS['pynifly'] not in sys.path:
        sys.path.insert(0, sr.TOOLS['pynifly'])
    from pyn.pynifly import NifFile
    V, T = [], []
    for s in NifFile(tmp).shapes:
        v, t = np.array(s.verts, float), np.array(s.tris, int)
        if len(v) and len(t):
            T.append(t + sum(len(x) for x in V))
            V.append(v)
    if not V:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    return np.vstack(V), np.vstack(T)


# ---------------------------------------------------------------- rasters
def raster(Vw, T, z0, z1, lo, n):
    """Cells of the region (origin lo, n cells of CELL) touched by triangle points inside the z band [z0, z1]."""
    occ = np.zeros(n, bool)
    if not len(T):
        return occ
    a, b, c = Vw[T[:, 0]], Vw[T[:, 1]], Vw[T[:, 2]]
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    zmax = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2])
    hi = lo + np.array(n) * CELL
    xmin = np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0]); xmax = np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0])
    ymin = np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1]); ymax = np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1])
    keep = (zmax >= z0) & (zmin <= z1) & (xmax >= lo[0]) & (xmin <= hi[0]) & (ymax >= lo[1]) & (ymin <= hi[1])
    for i in np.where(keep)[0]:
        tri = np.array([a[i], b[i], c[i]])
        k = int(max(2, np.ceil(np.linalg.norm(tri[1] - tri[0]) / (CELL / 2)),
                    np.ceil(np.linalg.norm(tri[2] - tri[0]) / (CELL / 2))))
        u, v = np.meshgrid(np.linspace(0, 1, k + 1), np.linspace(0, 1, k + 1))
        m = u + v <= 1
        P = tri[0] + u[m][:, None] * (tri[1] - tri[0]) + v[m][:, None] * (tri[2] - tri[0])
        P = P[(P[:, 2] >= z0) & (P[:, 2] <= z1)]
        ix = np.floor((P[:, 0] - lo[0]) / CELL).astype(int)
        iy = np.floor((P[:, 1] - lo[1]) / CELL).astype(int)
        ok = (ix >= 0) & (ix < n[0]) & (iy >= 0) & (iy < n[1])
        occ[ix[ok], iy[ok]] = True
    return occ


def dilate(occ, r):
    out = occ.copy()
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                sh = np.zeros_like(occ)
                xs = slice(max(dx, 0), occ.shape[0] + min(dx, 0)); xd = slice(max(-dx, 0), occ.shape[0] + min(-dx, 0))
                ys = slice(max(dy, 0), occ.shape[1] + min(dy, 0)); yd = slice(max(-dy, 0), occ.shape[1] + min(-dy, 0))
                sh[xs, ys] = occ[xd, yd]
                out |= sh
    return out


def top_under(world, x, y, below):
    best = None
    for V, T in world:
        z = surface.top_z(V, T, x, y, below)
        if z is not None and (best is None or z > best):
            best = z
    return best


# ---------------------------------------------------------------- one set
def samples(Vw, T, z0, z1, lo, n):
    """(ix, iy, z) of triangle points inside the z band and the region (about CELL / 2 apart)."""
    a, b, c = Vw[T[:, 0]], Vw[T[:, 1]], Vw[T[:, 2]]
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    zmax = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2])
    hi = lo + np.array(n) * CELL
    xmin = np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0]); xmax = np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0])
    ymin = np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1]); ymax = np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1])
    keep = (zmax >= z0) & (zmin <= z1) & (xmax >= lo[0]) & (xmin <= hi[0]) & (ymax >= lo[1]) & (ymin <= hi[1])
    IX, IY, Z = [], [], []
    for i in np.where(keep)[0]:
        tri = np.array([a[i], b[i], c[i]])
        k = int(max(2, np.ceil(np.linalg.norm(tri[1] - tri[0]) / (CELL / 2)),
                    np.ceil(np.linalg.norm(tri[2] - tri[0]) / (CELL / 2)),
                    np.ceil(np.linalg.norm(tri[2] - tri[1]) / (CELL / 2))))
        u, v = np.meshgrid(np.linspace(0, 1, k + 1), np.linspace(0, 1, k + 1))
        m = u + v <= 1
        P = tri[0] + u[m][:, None] * (tri[1] - tri[0]) + v[m][:, None] * (tri[2] - tri[0])
        P = P[(P[:, 2] >= z0) & (P[:, 2] <= z1)]
        ix = np.floor((P[:, 0] - lo[0]) / CELL).astype(int)
        iy = np.floor((P[:, 1] - lo[1]) / CELL).astype(int)
        ok = (ix >= 0) & (ix < n[0]) & (iy >= 0) & (iy < n[1])
        IX.append(ix[ok]); IY.append(iy[ok]); Z.append(P[ok, 2])
    if not IX:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0)
    return np.concatenate(IX), np.concatenate(IY), np.concatenate(Z)


def euler(R):
    """Bethesda's (rx, ry, rz) of a rotation matrix: R = Rz(-rz) Ry(-ry) Rx(-rx) (surface.ref_matrix)."""
    B = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    C = math.atan2(R[2, 1], R[2, 2])
    A = math.atan2(R[1, 0], R[0, 0])
    rot = (-C, -B, -A)
    assert np.allclose(surface.ref_matrix(rot), R, atol=1e-6), 'euler decomposition'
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


class Table:
    """A flat table top: a piece fits where its whole box lies on the top and nothing rises into the band above."""
    kind = 'table'

    def __init__(self, top, lo, hi, world, prefer, headings, label):
        self.top, self.prefer, self.headings, self.label = top, np.asarray(prefer, float), headings, label
        self.lo = np.floor(np.asarray(lo, float))
        self.n = tuple(np.ceil((np.asarray(hi, float) - self.lo) / CELL).astype(int))
        self.ok = np.zeros(self.n, bool)
        self.blocked = np.zeros(self.n, bool)
        for V, T in world:
            self.ok |= raster(V, T, top - TOL['table'], top + TOL['table'], self.lo, self.n)
            self.blocked |= raster(V, T, top + TOL['table'], top + BAND['table'], self.lo, self.n)
        self.free = self.ok & ~dilate(self.blocked, CLEAR)

    def occupy(self, Vw, T):
        self.blocked |= raster(Vw, T, self.top + TOL['table'], self.top + BAND['table'], self.lo, self.n)
        self.free = self.ok & ~dilate(self.blocked, CLEAR)

    def place(self, Vr, T, pose):
        """(position, rotation, world vertices) of the free spot nearest `prefer` the piece's box fits, or None."""
        used = Vr[np.unique(T)]
        lo_i, hi_i = used.min(0), used.max(0)
        w, l = hi_i[0] - lo_i[0], hi_i[1] - lo_i[1]
        cells = np.argwhere(self.free)
        if not len(cells):
            return None
        centres = self.lo + (cells + 0.5) * CELL
        order = np.argsort(np.linalg.norm(centres - self.prefer, axis=1))
        offs = {t: surface.heading_offsets(t, w, l, CELL / 2) for t in self.headings}
        cx, cy = (lo_i[0] + hi_i[0]) / 2, (lo_i[1] + hi_i[1]) / 2
        for k in order[:40000]:
            c = centres[k]
            for t in self.headings:
                P = c + offs[t]
                ix = np.floor((P[:, 0] - self.lo[0]) / CELL).astype(int)
                iy = np.floor((P[:, 1] - self.lo[1]) / CELL).astype(int)
                if (ix < 0).any() or (iy < 0).any() or (ix >= self.n[0]).any() or (iy >= self.n[1]).any():
                    continue
                if self.free[ix, iy].all():
                    off = np.array([cx * np.cos(t) + cy * np.sin(t), -cx * np.sin(t) + cy * np.cos(t)])
                    origin = c - off
                    z = self.top - lo_i[2] + 0.1
                    Vw = Vr @ surface.ref_matrix((0.0, 0.0, t)).T + np.array([origin[0], origin[1], z])
                    rot = (pose[0], pose[1], float(t) % (2 * math.pi))
                    return (float(origin[0]), float(origin[1]), float(z)), rot, Vw
        return None


class Floor:
    """The ground round the anchor as a height map (the highest surface point per cell in a band round the floor
    height). A piece fits where the ground under its box is a plane (least squares) sloping at most MAX_SLOPE, no
    point under it dips more than DIP below the plane and nothing within MARGIN of its box rises more than RISE above
    it; it lies tilted onto that plane, its lowest point 0.1 above it. The plane must be the walkable ground: the
    cell's navmesh lies within NAV of it under the piece's centre (a crate or bench top is flat too)."""
    kind = 'floor'
    RISE, DIP, MARGIN, MAX_SLOPE, NAV = 4.0, 6.0, 4.0, math.radians(18), 12.0
    CEIL = 60.0                # the height map stops here above the floor height: a low cave ceiling is not ground

    def __init__(self, top, lo, hi, world, prefer, headings, label, nav):
        self.nav = nav
        self.top, self.prefer, self.headings, self.label = top, np.asarray(prefer, float), headings, label
        self.lo = np.floor(np.asarray(lo, float))
        self.n = tuple(np.ceil((np.asarray(hi, float) - self.lo) / CELL).astype(int))
        self.H = np.full(self.n, -np.inf)
        self.taken = np.zeros(self.n, bool)    # cells under a piece already placed: never under another one
        for V, T in world:
            self.occupy(V, T)

    def occupy(self, Vw, T):
        ix, iy, z = samples(Vw, T, self.top - 70, self.top + self.CEIL, self.lo, self.n)
        np.maximum.at(self.H, (ix, iy), z)

    def take(self, Vw, T):
        self.occupy(Vw, T)
        ix, iy, _ = samples(Vw, T, -1e9, 1e9, self.lo, self.n)
        self.taken[ix, iy] = True

    def heights(self, P):
        ix = np.floor((P[:, 0] - self.lo[0]) / CELL).astype(int)
        iy = np.floor((P[:, 1] - self.lo[1]) / CELL).astype(int)
        inside = (ix >= 0) & (iy >= 0) & (ix < self.n[0]) & (iy < self.n[1])
        h = np.full(len(P), -np.inf)
        h[inside] = self.H[ix[inside], iy[inside]]
        return h, inside

    def place(self, Vr, T, pose):
        used = Vr[np.unique(T)]
        lo_i, hi_i = used.min(0), used.max(0)
        w, l = hi_i[0] - lo_i[0], hi_i[1] - lo_i[1]
        cx, cy = (lo_i[0] + hi_i[0]) / 2, (lo_i[1] + hi_i[1]) / 2
        good = np.isfinite(self.H) & (np.abs(self.H - self.top) < 45)
        cells = np.argwhere(good)
        centres = self.lo + (cells + 0.5) * CELL
        order = np.argsort(np.linalg.norm(centres - self.prefer, axis=1))
        inner = {t: surface.heading_offsets(t, w, l, CELL) for t in self.headings}
        outer = {t: surface.heading_offsets(t, w + 2 * self.MARGIN, l + 2 * self.MARGIN, CELL) for t in self.headings}
        for k in order[:30000]:
            c = centres[k]
            for t in self.headings:
                hin, ok = self.heights(c + inner[t])
                if not ok.all() or not np.isfinite(hin).all():
                    continue
                A = np.c_[inner[t], np.ones(len(hin))]
                (a, b, c0), *_ = np.linalg.lstsq(A, hin, rcond=None)
                if math.atan(math.hypot(a, b)) > self.MAX_SLOPE:
                    continue
                if (hin - A @ (a, b, c0)).min() < -self.DIP:
                    continue
                if self.nav:
                    nz = top_under(self.nav, c[0], c[1], c0 + self.NAV)
                    if nz is None or abs(nz - c0) > self.NAV:
                        continue
                elif abs(c0 - self.top) > self.NAV:     # a cell without navmesh: the floor's own height
                    continue
                hout, ok2 = self.heights(c + outer[t])
                plane_out = np.c_[outer[t], np.ones(len(hout))] @ (a, b, c0)
                fin = np.isfinite(hout)
                if not ok2.all() or (hout[fin] - plane_out[fin]).max() > self.RISE:
                    continue
                P = c + outer[t]
                if self.taken[np.floor((P[:, 0] - self.lo[0]) / CELL).astype(int),
                              np.floor((P[:, 1] - self.lo[1]) / CELL).astype(int)].any():
                    continue
                nrm = np.array([-a, -b, 1.0])
                nrm /= np.linalg.norm(nrm)
                R = tilt_to(nrm) @ surface.ref_matrix((0.0, 0.0, t))
                off = np.array([cx * np.cos(t) + cy * np.sin(t), -cx * np.sin(t) + cy * np.cos(t)])
                oxy = c - off
                V0 = Vr @ R.T
                planez = (V0[:, 0] + oxy[0] - c[0]) * a + (V0[:, 1] + oxy[1] - c[1]) * b + c0
                oz = float((planez - V0[:, 2]).max()) + 0.1
                Vw = V0 + np.array([oxy[0], oxy[1], oz])
                rot = euler(R @ surface.ref_matrix((pose[0], pose[1], 0.0)))
                return (float(oxy[0]), float(oxy[1]), oz), rot, Vw
        return None


def pieces(key):
    out = []
    for p in sorted(glob.glob(os.path.join(ESP, 'Armors', f'ZPS_{key}_* - *.yaml'))):
        t = read(p)
        edid = re.search(r'^EditorID: (.+?)\s*$', t, re.M).group(1)
        fk = re.search(r'^FormKey: (.+?)\s*$', t, re.M).group(1)
        male = re.search(r'^WorldModel:\n  Male:\n    Model:\n      File: (.+?)\s*$', t, re.M)
        assert male, (edid, 'no male world model')
        out.append((edid, fk, male.group(1)))
    assert out, key
    return out


def place_set(sr, key, place, header_owner):
    refs = cell_refs(place['cell'])
    a = refs[place['anchor']]
    apos = np.array(place.get('at', a['pos']), float)     # 'at': the flat ground beside an anchor on rough ground
    anchor_edid, anchor_model = base_info(a['base'])
    # the world near the anchor
    world, tables = [], []
    for fk, r in refs.items():
        if np.linalg.norm(np.array(r['pos'][:2]) - apos[:2]) > NEAR or abs(r['pos'][2] - apos[2]) > 1500:
            continue
        edid, model = base_info(r['base'])
        if not model or SKIP_MODEL.search(model) or SKIP_MODEL.search(edid):
            continue
        V, T = local_mesh(sr, model)
        if not len(T):
            continue
        Vw = surface.to_world(V, r['pos'], r['rot'], r['scale'])
        lo, hi = Vw.min(0), Vw.max(0)
        if (lo[0] > apos[0] + 600 or hi[0] < apos[0] - 600 or lo[1] > apos[1] + 600 or hi[1] < apos[1] - 600
                or lo[2] > apos[2] + 400 or hi[2] < apos[2] - 300):
            continue
        world.append((Vw, T))
        if (not r['disabled'] and TABLE.search(edid) and abs(r['rot'][0]) < 1e-3 and abs(r['rot'][1]) < 1e-3
                and np.linalg.norm(np.array(r['pos'][:2]) - apos[:2]) <= TABLE_REACH):
            tables.append((fk, edid, r, V, T, Vw))
    # the floor round the anchor: the most common height under a ring round it
    ring = [apos[:2] + rr * np.array([math.cos(t), math.sin(t)]) for rr in (70, 110, 150) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    hs = [top_under(world, x, y, apos[2] + 12) for x, y in ring]
    hs = np.array([h for h in hs if h is not None and h > apos[2] - 60])
    assert len(hs) >= 8, (key, 'no floor round the anchor', len(hs))
    floor = float(np.median(np.round(hs, 0)))
    levels = []
    for fk, edid, r, V, T, Vw in sorted(tables, key=lambda x: np.linalg.norm(np.array(x[2]['pos'][:2]) - apos[:2])):
        lv = surface.levels(V, T, (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max()), min_area=300.0)
        if not lv:
            continue
        z, area = max(lv, key=lambda zw: zw[1])
        top = r['pos'][2] + r['scale'] * z
        if not (floor + 20 <= top <= floor + 130):
            continue
        h = r['rot'][2]
        levels.append(Table(top, Vw.min(0)[:2] - 4, Vw.max(0)[:2] + 4, world, Vw.mean(0)[:2],
                            [h + k * math.pi / 2 for k in range(4)], f'{edid} {fk}'))
    h = a['rot'][2]
    nav = cell_navmesh(place['cell'])
    levels.append(Floor(floor, apos[:2] - FLOOR_REACH, apos[:2] + FLOOR_REACH, world, apos[:2],
                        [h + k * math.pi / 2 for k in range(4)], 'floor', nav))
    # the pieces, largest first
    items = []
    for edid, fk, model in pieces(key):
        V, T = local_mesh(sr, model)
        assert len(T), (edid, 'unreadable ground model', model)
        rx, ry = POSE.get(edid, (0.0, 0.0))
        Vr = V @ surface.ref_matrix((rx, ry, 0.0)).T
        u = Vr[np.unique(T)]
        items.append((float(np.prod(u.max(0)[:2] - u.min(0)[:2])), edid, fk, model, Vr, T, rx, ry))
    items.sort(key=lambda x: -x[0])
    ids = ref_ids(key)
    assert len(items) <= len(ids), (key, len(items))
    placed = []
    for j, (_, edid, fk, model, Vr, T, rx, ry) in enumerate(items):
        for lvl in levels:
            got = lvl.place(Vr, T, (rx, ry))
            if got:
                break
        assert got, (key, edid, 'found no free spot on', [l.label for l in levels])
        pos, rot, Vw = got
        # the placed piece's own mesh, read back from the record's placement, must be where the layout put it
        V0, _ = local_mesh(sr, model)
        assert np.allclose(surface.to_world(V0, pos, rot), Vw, atol=0.05), (key, edid, 'placement read-back')
        for other in levels:
            (other.take if isinstance(other, Floor) else other.occupy)(Vw, T)
        ref_fk = f'{ids[j]:06X}:{PLUGIN}'
        placed.append(dict(ref=ref_fk, base=fk, edid=edid, pos=pos, rot=rot, level=lvl.label, Vw=Vw, T=T))
    render(key, place, world, levels, placed, apos)
    files = surface.cell_override(place['cell'], header_owner, [(p['ref'], p['base'], p['pos'], p['rot']) for p in placed])
    return files, placed, floor


def render(key, place, world, levels, placed, apos):
    from PIL import Image, ImageDraw
    os.makedirs(LAYOUTS, exist_ok=True)
    R, S = 300.0, 4
    lo = apos[:2] - R
    img = Image.new('RGB', (int(2 * R * S / 2), int(2 * R * S / 2)), (20, 20, 30))
    dr = ImageDraw.Draw(img)
    floor = min(l.top for l in levels)
    sc = S / 2

    def px(P):
        return [((p[0] - lo[0]) * sc, (2 * R - (p[1] - lo[1])) * sc) for p in P]
    tris = []
    for V, T in world:
        P = V[T]
        m = (P[:, :, 2].max(1) > floor - 5) & (P[:, :, 2].min(1) < floor + 220)
        m &= (np.abs(P[:, :, 0].mean(1) - apos[0]) < R) & (np.abs(P[:, :, 1].mean(1) - apos[1]) < R)
        for tri in P[m]:
            tris.append((tri[:, 2].max(), tri))
    for zt, tri in sorted(tris, key=lambda x: x[0]):
        g = int(np.clip(60 + (zt - floor) * 1.2, 40, 230))
        dr.polygon(px(tri), fill=(g, g, g))
    cols = [(230, 80, 60), (80, 200, 90), (70, 140, 240), (240, 200, 60), (200, 90, 220), (60, 220, 220),
            (250, 140, 40), (160, 160, 255)]
    for i, p in enumerate(placed):
        for tri in p['Vw'][p['T']][::3]:
            dr.polygon(px(tri), fill=cols[i % len(cols)])
        c = p['Vw'].mean(0)
        dr.text(px([c])[0], p['edid'].split('_', 2)[2], fill=(255, 255, 255))
    a = px([apos])[0]
    dr.ellipse((a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5), outline=(255, 0, 0), width=2)
    dr.text((6, 6), f"{key}: {place['name']} (anchor red, 1 px = {1 / sc:.1f} units)", fill=(255, 255, 0))
    img.save(os.path.join(LAYOUTS, f'{key}.png'))


def check_header(files, key):
    for rel, text in files.items():
        for r in set(re.findall(r'([0-9A-F]{6}:[^\n"]+?\.es[mpl])\b', text)):
            assert r.split(':', 1)[1] in MASTERS, (key, rel, 'the copied header names', r, '- not one of our masters')


def main():
    sr = load_sr()
    cells = json.load(open(os.path.join(HERE, 'cells.json'), encoding='utf-8'))
    read_plugins = {p for p, _ in surface.SERIALIZATIONS}
    shutil.rmtree(os.path.join(ESP, 'Cells'), ignore_errors=True)
    total = 0
    for key in SET_ORDER:
        place = PLACES[key]
        c = cells[place['cell_fk']]
        assert c['set'] == key, (key, c['set'])
        owner = c['headers'][-1]
        foreign = {w[0] for who in c['foreign'].values() for w in who}
        assert owner in read_plugins and foreign <= read_plugins, (key, owner, foreign - read_plugins,
                                                                   '- serialize it into reference/mods and add it')
        files, placed, floor = place_set(sr, key, place, owner)
        check_header(files, key)
        for rel, text in files.items():
            path = os.path.join(ESP, *rel.split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        total += len(placed)
        print(f"  {key:18s} {place['name']:34s} header {owner}; floor {floor:.0f}")
        for p in placed:
            print(f"      {p['ref']}  {p['edid']:34s} {p['level'][:40]:40s} at {tuple(round(v, 1) for v in p['pos'])}")
    print(f'{total} pieces placed in {len(SET_ORDER)} cells; layouts in {LAYOUTS}')


if __name__ == '__main__':
    main()
