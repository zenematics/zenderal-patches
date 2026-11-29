"""Top-down survey renders of interior cells, for picking the Pathless Hand's hideout base and its entrance.

Reads the serialized masters in reference/base/ (Skyrim.esm tree, then Enderal - Forgotten Stories.esm's overrides on
top, merged per FormKey) and draws, per floor level:

  - the navmesh (the walkable floor; colour = height within the level),
  - doors (red; label = where they lead, lock level, and "NAV" when Enderal's navmesh has a door link on them),
  - placed NPCs (blue, named), furniture (brown), containers (gold), activators (purple), lights (yellow dots),
  - architecture statics as thin grey outlines.

Read-only: writes PNGs and a summary to --out, nothing else.

    python 00-survey-cells.py --out DIR CELL_EDITORID [CELL_EDITORID ...]
    python 00-survey-cells.py --out DIR --unused     # list interior cells no load door leads into
"""
import argparse
import glob
import math
import os
import re
import sys

import yaml
from PIL import Image, ImageDraw, ImageFont

# Enderal 2.1.4.4's masters (reference/base/ is still 2.0.12.4: never read the list's records from it)
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'reference', 'base-2.1.4.4'))
TREES = ['Skyrim', 'EnderalFS']          # later trees override earlier ones, per FormKey
BASE_TYPES = {
    'Statics': 'STAT', 'MoveableStatics': 'MSTT', 'Furniture': 'FURN', 'Containers': 'CONT', 'Doors': 'DOOR',
    'Lights': 'LIGH', 'Activators': 'ACTI', 'Florae': 'FLOR', 'IdleMarkers': 'IDLM', 'MiscItems': 'MISC',
    'Books': 'BOOK', 'Ingestibles': 'ALCH', 'Weapons': 'WEAP', 'Armors': 'ARMO', 'Ingredients': 'INGR',
    'Keys': 'KEYM', 'SoulGems': 'SLGM', 'Trees': 'TREE', 'AddonNodes': 'ADDN', 'Npcs': 'NPC_',
    'TalkingActivators': 'TACT', 'Hazards': 'HAZD', 'TextureSets': 'TXST', 'Scrolls': 'SCRL', 'Ammunitions': 'AMMO',
    'LeveledNpcs': 'LVLN', 'Grasses': 'GRAS', 'Explosions': 'EXPL', 'Projectiles': 'PROJ',
}
FILE_RE = re.compile(r'^(.*) - ([0-9A-F]{6})_(.+)\.yaml$')
NAME_RE = re.compile(r'^Name:(?:\n  TargetLanguage: \w+\n  Values:\n(?:  - Language: (?!English).*\n    String: .*\n)*'
                     r'  - Language: English\n    String: (.*)|\n  TargetLanguage: \w+\n  Value: \'?(.*?)\'?$| (.*))', re.M)
OBND_RE = re.compile(r'^ObjectBounds:\n  First: (\S+), (\S+), (\S+)\n  Second: (\S+), (\S+), (\S+)', re.M)
LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)


def font(size, bold=False):
    path = 'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf'
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


class Bases:
    """FormKey -> (record type, EditorID, file), with bounds/names read lazily."""

    def __init__(self):
        self.index = {}
        for tree in TREES:
            for folder, rtype in BASE_TYPES.items():
                for p in glob.glob(os.path.join(ROOT, tree, folder, '*.yaml')):
                    m = FILE_RE.match(os.path.basename(p))
                    if m:
                        self.index[f'{m.group(2)}:{m.group(3)}'] = (rtype, m.group(1), p)
                for p in glob.glob(os.path.join(ROOT, tree, folder, '*', 'RecordData.yaml')):
                    m = FILE_RE.match(os.path.basename(os.path.dirname(p)) + '.yaml')
                    if m:
                        self.index[f'{m.group(2)}:{m.group(3)}'] = (rtype, m.group(1), p)
        for esp in OVERLAYS:
            for folder, rtype in BASE_TYPES.items():
                for p in glob.glob(os.path.join(esp, folder, '*.yaml')):
                    m = FILE_RE.match(os.path.basename(p))
                    if m:
                        self.index[f'{m.group(2)}:{m.group(3)}'] = (rtype, m.group(1), p)
        self._cache = {}

    def info(self, fk):
        if fk in self._cache:
            return self._cache[fk]
        rtype, edid, path = self.index.get(fk, ('?', fk, None))
        bounds, name = None, ''
        if path:
            text = open(path, encoding='utf-8', errors='replace').read()
            m = OBND_RE.search(text)
            if m:
                v = [float(x) for x in m.groups()]
                bounds = (v[0], v[1], v[2], v[3], v[4], v[5])
            m = NAME_RE.search(text)
            if m:
                name = next((g for g in m.groups() if g), '').strip()
        self._cache[fk] = (rtype, edid, bounds, name)
        return self._cache[fk]


OVERLAYS = []        # extra Spriggit plugin folders (e.g. our own ESP) merged on top, per FormKey


def find_cell_dirs(edid):
    out = []
    for tree in TREES:
        out += glob.glob(os.path.join(ROOT, tree, 'Cells', '*', '*', f'{edid} - *'))
    for esp in OVERLAYS:
        out += glob.glob(os.path.join(esp, 'Cells', '*', '*', f'{edid} - *'))
    return out


def load_cell(edid):
    dirs = find_cell_dirs(edid)
    if not dirs:
        raise SystemExit(f'cell {edid} not found')
    header, navs, refs = {}, {}, {}
    for d in dirs:                                     # Skyrim tree first, FS overrides after
        rec = yaml.load(open(os.path.join(d, 'RecordData.yaml'), encoding='utf-8'), Loader=LOADER)
        for k, v in rec.items():
            if k not in ('NavigationMeshes', 'Persistent', 'Temporary'):
                header[k] = v
        for n in rec.get('NavigationMeshes') or []:
            navs[n['FormKey']] = n
        for key in ('Persistent', 'Temporary'):
            for r in rec.get(key) or []:
                r = dict(r)
                r['_persistent'] = key == 'Persistent'
                refs[r['FormKey']] = r
    return header, navs, refs


def eng(name):
    if isinstance(name, dict):
        for v in name.get('Values') or []:
            if v.get('Language') == 'English':
                return v.get('String', '')
        return ''
    return name or ''


def vec(s):
    return [float(x) for x in str(s).split(',')]


_ref_cell = None


def ref_to_cell():
    """Every interior ref FormKey -> (cell EditorID, cell name), by a line scan of all interior cells."""
    global _ref_cell
    if _ref_cell is not None:
        return _ref_cell
    _ref_cell = {}
    ref_re = re.compile(r'^  FormKey: (\S+)', re.M)
    for tree in TREES:
        for p in glob.glob(os.path.join(ROOT, tree, 'Cells', '*', '*', '*', 'RecordData.yaml')):
            text = open(p, encoding='utf-8', errors='replace').read()
            edid = re.search(r'^EditorID: (\S+)', text, re.M)
            name = NAME_RE.search(text)
            label = (edid.group(1) if edid else '?', next((g for g in name.groups() if g), '').strip() if name else '')
            for fk in ref_re.findall(text):
                _ref_cell.setdefault(fk, label)
    return _ref_cell


def unused_cells(out):
    """Interior cells with no load door at all: nothing in the game teleports into them by a door."""
    rows = []
    for p in glob.glob(os.path.join(ROOT, 'Skyrim', 'Cells', '*', '*', '*', 'RecordData.yaml')):
        text = open(p, encoding='utf-8', errors='replace').read()
        if 'IsInteriorCell' not in text:
            continue
        cell = os.path.basename(os.path.dirname(p))
        fs = find_cell_dirs(cell.split(' - ')[0])
        fs_text = ''.join(open(os.path.join(d, 'RecordData.yaml'), encoding='utf-8', errors='replace').read()
                          for d in fs if 'EnderalFS' in d)
        if 'TeleportDestination' in text or 'TeleportDestination' in fs_text:
            continue
        n_refs = len(re.findall(r'^  FormKey: ', text, re.M))
        has_nav = 'NavigationMeshes:' in text
        name = NAME_RE.search(text)
        rows.append((n_refs, cell, next((g for g in name.groups() if g), '').strip() if name else '', has_nav))
    rows.sort(reverse=True)
    with open(os.path.join(out, 'unused-interior-cells.txt'), 'w', encoding='utf-8') as f:
        f.write('refs\tnavmesh\tcell\tname\n')
        for n, cell, name, nav in rows:
            f.write(f'{n}\t{"yes" if nav else "no"}\t{cell}\t{name}\n')
    return rows


def rotz(x, y, rz):
    # Bethesda placement: world = Rz(-rz) * local
    c, s = math.cos(rz), math.sin(rz)
    return x * c + y * s, -x * s + y * c


def levels_of(tris):
    zs = sorted(t[3] for t in tris)
    if not zs:
        return []
    groups, cur = [], [zs[0]]
    for z in zs[1:]:
        if z - cur[-1] > 150:
            groups.append((cur[0], cur[-1]))
            cur = [z]
        else:
            cur.append(z)
    groups.append((cur[0], cur[-1]))
    return groups


def parse_zones(specs):
    """--zone 'x0,y0,x1,y1:label' in world units."""
    out = []
    for s in specs or []:
        box, label = s.split(':', 1)
        out.append(([float(v) for v in box.split(',')], label))
    return out


def parse_marks(specs):
    """--mark 'FORMKEY:label', e.g. '0CC545:Skyrim.esm:door A' (FormKey = hex:plugin)."""
    out = {}
    for s in specs or []:
        hexid, plugin, label = s.split(':', 2)
        out[f'{hexid}:{plugin}'] = label
    return out


def render(edid, bases, out, zones=(), marks=None):
    marks = marks or {}
    header, navs, refs = load_cell(edid)
    name = eng(header.get('Name'))
    fk = header.get('FormKey', '')
    tris = []                                          # (pts2d, zmin, zmax, zmean)
    for n in navs.values():
        data = n.get('Data') or {}
        verts = [vec(v) for v in data.get('Vertices') or []]
        for t in data.get('Triangles') or []:
            ids = [int(i) for i in str(t['Vertices']).split(',')]
            pts = [verts[i] for i in ids]
            zs = [p[2] for p in pts]
            tris.append(([(p[0], p[1]) for p in pts], min(zs), max(zs), sum(zs) / 3))
    placed = []
    rc = None
    for r in refs.values():
        flags = int(r.get('MajorRecordFlagsRaw') or 0)
        if flags & 0x20:                               # deleted
            continue
        pl = r.get('Placement')
        if not pl or 'Base' not in r:
            continue
        pos, rot = vec(pl.get('Position', '0, 0, 0')), vec(pl.get('Rotation', '0, 0, 0'))
        rtype, bedid, bounds, bname = bases.info(r['Base'])
        if r.get('MutagenObjectType') == 'PlacedNpc':
            rtype = 'NPC_'
        label = ''
        if rtype == 'DOOR':
            td = r.get('TeleportDestination')
            if td:
                rc = rc or ref_to_cell()
                dest = rc.get(td['Door'])
                label = f'-> {dest[1] or dest[0]}' if dest else '-> exterior'
            lock = r.get('Lock')
            if lock:
                lvl = lock.get('Level')
                label += f' [lock {"KEY" if str(lvl) == "255" else lvl}]'
            if r.get('NavigationDoorLink'):
                label += ' NAV'
            if not td:
                label = (bedid[:22] + ' ' + label).strip()
        elif rtype == 'NPC_':
            label = bname or bedid
        elif rtype == 'FURN':
            label = ''
        placed.append(dict(fk=r['FormKey'], type=rtype, edid=bedid, bounds=bounds, pos=pos, rz=rot[2],
                           scale=float(r.get('Scale') or 1.0), label=label,
                           disabled=bool(flags & 0x800)))
    if not tris and not placed:
        print(f'{edid}: empty')
        return None
    xs = [p[0] for t in tris for p in t[0]] or [p['pos'][0] for p in placed]
    ys = [p[1] for t in tris for p in t[0]] or [p['pos'][1] for p in placed]
    x0, x1, y0, y1 = min(xs) - 300, max(xs) + 300, min(ys) - 300, max(ys) + 300
    levels = levels_of(tris) or [(-1e9, 1e9)]
    span = max(x1 - x0, y1 - y0)
    px = max(0.25, min(1.2, 1300 / span))              # pixels per game unit
    W, H = int((x1 - x0) * px) + 40, int((y1 - y0) * px) + 110
    panels = []
    for li, (lz0, lz1) in enumerate(levels):
        img = Image.new('RGB', (W, H), (250, 250, 247))
        d = ImageDraw.Draw(img)

        def P(x, y):
            return (20 + (x - x0) * px, 90 + (y1 - y) * px)

        # other levels' floor, faint
        for pts, zmin, zmax, zm in tris:
            if not (lz0 - 1 <= zm <= lz1 + 1):
                d.polygon([P(*p) for p in pts], fill=(236, 236, 236))
        for pts, zmin, zmax, zm in tris:
            if lz0 - 1 <= zm <= lz1 + 1:
                f = 0 if lz1 == lz0 else (zm - lz0) / (lz1 - lz0)
                col = (int(170 + 50 * f), int(205 + 30 * f), int(235 - 10 * f))
                d.polygon([P(*p) for p in pts], fill=col, outline=(150, 175, 200))
        zlo, zhi = lz0 - 80, lz1 + 260
        order = {'STAT': 0, 'MSTT': 0, 'TREE': 0, 'FLOR': 1, 'FURN': 2, 'CONT': 3, 'ACTI': 3, 'TACT': 3,
                 'LIGH': 4, 'DOOR': 5, 'NPC_': 6}
        labels = []
        for o in sorted(placed, key=lambda o: order.get(o['type'], 1)):
            z = o['pos'][2]
            if len(levels) > 1 and not (zlo <= z <= zhi):
                continue
            t = o['type']
            if t in ('MISC', 'BOOK', 'ALCH', 'WEAP', 'ARMO', 'INGR', 'KEYM', 'SLGM', 'SCRL', 'AMMO', 'IDLM', 'TXST',
                     'ADDN', 'GRAS', '?', 'HAZD', 'EXPL', 'PROJ'):
                continue
            cx, cy = o['pos'][0], o['pos'][1]
            b = o['bounds']
            box = None
            if b:
                s = o['scale']
                corners = [(b[0] * s, b[1] * s), (b[3] * s, b[1] * s), (b[3] * s, b[4] * s), (b[0] * s, b[4] * s)]
                box = [P(cx + rx, cy + ry) for rx, ry in (rotz(x, y, o['rz']) for x, y in corners)]
            if t in ('STAT', 'MSTT', 'TREE'):
                if box and (b[5] - b[2]) * o['scale'] > 60:
                    d.polygon(box, outline=(175, 175, 175))
            elif t == 'FLOR':
                pass
            elif t == 'FURN':
                if box:
                    d.polygon(box, fill=(196, 150, 100), outline=(120, 80, 40))
            elif t == 'CONT':
                if box:
                    d.polygon(box, fill=(235, 200, 70), outline=(150, 120, 20))
            elif t in ('ACTI', 'TACT'):
                if box and max(b[3] - b[0], b[4] - b[1]) * o['scale'] < 400:   # skip trigger/sound volumes
                    d.polygon(box, outline=(150, 60, 190))
            elif t == 'LIGH':
                x, y = P(cx, cy)
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 210, 0))
            elif t == 'DOOR':
                x, y = P(cx, cy)
                if box:
                    d.polygon(box, fill=(220, 50, 50), outline=(120, 0, 0))
                d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(200, 0, 0), width=3)
                labels.append((x + 8, y - 8, o['label'] + (' (disabled)' if o['disabled'] else ''), (170, 0, 0)))
            elif t == 'NPC_':
                x, y = P(cx, cy)
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(40, 90, 220))
                labels.append((x + 8, y - 8, o['label'], (20, 50, 160)))
        f = font(13)
        for x, y, text, col in labels:
            if text:
                d.text((x, y), text, fill=col, font=f, stroke_width=2, stroke_fill=(255, 255, 255))
        for (zx0, zy0, zx1, zy1), text in zones:
            a, b2 = P(zx0, zy1), P(zx1, zy0)
            d.rectangle((a[0], a[1], b2[0], b2[1]), outline=(200, 0, 160), width=4)
            d.text((a[0] + 6, a[1] + 4), text, fill=(150, 0, 120), font=font(17, True),
                   stroke_width=3, stroke_fill=(255, 255, 255))
        for o in placed:
            if o['fk'] in marks:
                x, y = P(o['pos'][0], o['pos'][1])
                d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=(200, 0, 160), width=5)
                d.text((x + 26, y - 30), marks[o['fk']], fill=(150, 0, 120), font=font(20, True),
                       stroke_width=3, stroke_fill=(255, 255, 255))
        title = f'{name or edid}   [{edid} {fk}]'
        if len(levels) > 1:
            title += f'   level {li + 1}/{len(levels)} (z {lz0:.0f}..{lz1:.0f})'
        d.text((20, 12), title, fill=(0, 0, 0), font=font(20, True))
        sub = (f'{len(placed)} refs, {len(tris)} navmesh triangles.  Blue floor = navmesh (lighter = higher). '
               'Red = doors, blue dots = NPCs, brown = furniture, gold = containers, purple = activators.')
        d.text((20, 40), sub, fill=(60, 60, 60), font=font(13))
        bar = 512 * px                                  # scale bar
        d.line((20, H - 18, 20 + bar, H - 18), fill=(0, 0, 0), width=3)
        d.text((26 + bar, H - 26), '512 units = 7.3 m', fill=(0, 0, 0), font=font(13))
        d.text((W - 60, 62), 'N ^', fill=(0, 0, 0), font=font(16, True))
        panels.append(img)
    # stack levels side by side when that keeps the sheet readable, else below each other
    if len(panels) == 1:
        sheet = panels[0]
    elif W >= H:
        sheet = Image.new('RGB', (W, H * len(panels)), (255, 255, 255))
        for i, im in enumerate(panels):
            sheet.paste(im, (0, i * H))
    else:
        sheet = Image.new('RGB', (W * len(panels), H), (255, 255, 255))
        for i, im in enumerate(panels):
            sheet.paste(im, (i * W, 0))
    path = os.path.join(out, f'{edid}.png')
    sheet.save(path)
    doors = [(o['label'], o['fk']) for o in placed if o['type'] == 'DOOR']
    npcs = [o['label'] for o in placed if o['type'] == 'NPC_']
    print(f'{edid}: {name!r} refs={len(placed)} tris={len(tris)} levels={len(levels)} '
          f'doors={len(doors)} npcs={len(npcs)} -> {path}')
    return dict(edid=edid, name=name, refs=len(placed), tris=len(tris), levels=len(levels), doors=doors, npcs=npcs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--unused', action='store_true')
    ap.add_argument('--zone', action='append', help="world box 'x0,y0,x1,y1:label' (first cell only)")
    ap.add_argument('--mark', action='append', help="ref 'HEXID:Plugin.esm:label' (any cell)")
    ap.add_argument('--overlay', action='append', help='a Spriggit plugin folder merged on top (our own ESP)')
    ap.add_argument('cells', nargs='*')
    a = ap.parse_args()
    OVERLAYS.extend(a.overlay or [])
    os.makedirs(a.out, exist_ok=True)
    if a.unused:
        rows = unused_cells(a.out)
        for n, cell, name, nav in rows[:60]:
            print(f'{n:5} {"nav" if nav else "   "} {cell} | {name}')
    if a.cells:
        bases = Bases()
        zones, marks = parse_zones(a.zone), parse_marks(a.mark)
        for i, c in enumerate(a.cells):
            render(c, bases, a.out, zones if i == 0 else (), marks)


if __name__ == '__main__':
    sys.exit(main())
