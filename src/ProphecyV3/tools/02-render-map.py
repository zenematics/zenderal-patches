"""Render the constellation map from ZenProphecyUI.json (the mx/my the game draws) to a PNG, and report crossing edges
and nodes that sit on another edge. Usage: python src/ProphecyV3/tools/02-render-map.py [TreeName] [out.png]
(2026-12-31: written to tidy the Occult cluster; curator "lines overlapping with each other")."""
import json, math, sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, '..', 'data', 'SKSE', 'Plugins', 'ZenProphecyUI.json'), encoding='utf-8'))
only = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].endswith('.png') else None
out = next((a for a in sys.argv[1:] if a.endswith('.png')), os.path.join(HERE, '..', '..', '..', 'build', 'tmp', 'map.png'))
trees = [t for t in d['trees'] if not only or t['name'] == only]
byidx = {n['index']: (n, t) for t in d['trees'] for n in t['nodes']}
pts = [(n['mx'], n['my']) for t in trees for n in t['nodes']]
if only:   # the neighbours' nodes within reach, greyed
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    r = max(math.hypot(p[0] - cx, p[1] - cy) for p in pts) + 3
    near = [n for t in d['trees'] if t not in trees for n in t['nodes'] if math.hypot(n['mx'] - cx, n['my'] - cy) < r]
else:
    near = []
allp = pts + [(n['mx'], n['my']) for n in near]
minx, maxx = min(p[0] for p in allp) - 1.5, max(p[0] for p in allp) + 1.5
miny, maxy = min(p[1] for p in allp) - 1.0, max(p[1] for p in allp) + 1.0
S = 110
SIDES = ('below', 'above', 'right', 'left')   # 01-build-layout's SIDES order
W, H = int((maxx - minx) * S), int((maxy - miny) * S)
img = Image.new('RGB', (W, H), (18, 16, 22)); dr = ImageDraw.Draw(img)
try: font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)
except Exception: font = ImageFont.load_default()
P = lambda x, y: ((x - minx) * S, (maxy - y) * S)   # y up on the map

def edges(t):
    for n in t['nodes']:
        for p in n.get('parents', []):
            yield byidx[p][0], n
def seg_cross(a, b, c, d_):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    if len({a, b, c, d_}) < 4: return False
    return (o(a,b,c) > 0) != (o(a,b,d_) > 0) and (o(c,d_,a) > 0) != (o(c,d_,b) > 0)
def pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    L = (bx-ax)**2 + (by-ay)**2
    u = 0 if L == 0 else max(0, min(1, ((px-ax)*(bx-ax) + (py-ay)*(by-ay)) / L))
    return math.hypot(px - (ax + u*(bx-ax)), py - (ay + u*(by-ay)))

for n in near:
    x, y = P(n['mx'], n['my']); dr.ellipse([x-5, y-5, x+5, y+5], outline=(70, 70, 80)); dr.text((x+8, y-8), n['name'], fill=(80, 80, 90), font=font)
problems = []
for t in trees:
    col = tuple(t.get('color', [160, 120, 200]))
    E = [((a['mx'], a['my']), (b['mx'], b['my']), a['name'], b['name']) for a, b in edges(t)]
    for i in range(len(E)):
        for j in range(i + 1, len(E)):
            if seg_cross(E[i][0], E[i][1], E[j][0], E[j][1]): problems.append(f'CROSS {E[i][2]}-{E[i][3]} x {E[j][2]}-{E[j][3]}')
        for n in t['nodes']:
            if n['name'] in (E[i][2], E[i][3]): continue
            dd = pt_seg((n['mx'], n['my']), E[i][0], E[i][1])
            if dd < 0.6: problems.append(f'NEAR {n["name"]} {dd:.2f} from {E[i][2]}-{E[i][3]}')
    for a, b, *_ in E:
        dr.line([P(*a), P(*b)], fill=col, width=2)
    for n in t['nodes']:
        x, y = P(n['mx'], n['my']); r = 11 if n.get('minLevel', 0) >= 30 else (6 if n.get('minor') else 8)
        dr.ellipse([x-r, y-r, x+r, y+r], outline=(235, 230, 240), width=2, fill=(40, 30, 50))
        side = SIDES[n.get('labelSide', 0)] if isinstance(n.get('labelSide', 0), int) else n['labelSide']; tw = dr.textlength(n['name'], font=font)
        tx = x + 14 if side == 'right' else (x - 14 - tw if side == 'left' else x - tw / 2)
        ty = y - 10 if side in ('left', 'right') else (y - 30 if side == 'above' else y + 12)
        dr.text((tx, ty), n['name'], fill=(225, 215, 235), font=font)
    nodes = t['nodes']
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            dd = math.hypot(nodes[i]['mx'] - nodes[j]['mx'], nodes[i]['my'] - nodes[j]['my'])
            if dd < 0.9: problems.append(f'CLOSE {nodes[i]["name"]} / {nodes[j]["name"]} {dd:.2f}')
img.save(out); print(out, f'{W}x{H}'); print('\n'.join(problems) if problems else 'no crossings, no node within 0.6 of another edge, none closer than 0.9')
