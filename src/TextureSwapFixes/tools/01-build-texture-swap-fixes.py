"""Zenderal - Texture Swap Fixes.esp: texture swaps back on the part they name.

A record's texture swap (AlternateTextures) goes by the part's NUMBER. Replaced meshes list their parts in another order, so
ore veins (SRP Enderal - Dungeons puts ENB glow parts first), campfires, stream ends, RUGNAROK's blue carpet and the first
person Ice Hammer got their texture on the wrong part (found by src/FatLeoranSignFix/tools/00 + 00b, 2026-12-27).

PG Patcher carries every number over to its own copy of the mesh, right or wrong (422 of 424 checked), so the fix goes BELOW
PG_1.esp: each record's winner before PG_1.esp, verbatim, with the number the part has in the mesh PG Patcher reads (the
winner without PG Patcher Output). Load after AutoBlend.esp and the skymoji plugins, before PG_1.esp, then run PG Patcher.

    python 01-build-texture-swap-fixes.py

Source records: reference/mods/TextureSwapFixes-sources (Spriggit copies of the plugins in SOURCES; serialize again after one
of them changes: the values are compared with the live plugins and a difference stops the build)."""
import collections
import glob
import json
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402

PLUGIN = 'Zenderal - Texture Swap Fixes.esp'
OUT = os.path.join(ROOT, 'src', 'TextureSwapFixes', 'TextureSwapFixesESP')
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8'))
MODS, DATA = TOOLS['modsDir'], TOOLS['gameDataDir']
PROFILE = os.path.join(TOOLS['modlistRoot'], 'profiles', 'Ultra')
LAST = 'PG_1.esp'                                        # winners are taken from the plugins before this one
OURS = 'PG Patcher Output'                               # its meshes are made from the ones we number against
SRC = os.path.join(ROOT, 'reference', 'mods', 'TextureSwapFixes-sources')
SOURCES = {'skyrim.esm': os.path.join(ROOT, 'reference', 'base-2.1.4.4', 'Skyrim'),
           'embers xd.esp': os.path.join(SRC, 'EmbersXD'), 'skymojibase.esl': os.path.join(SRC, 'skymojibase'),
           'skymojienderal.esp': os.path.join(SRC, 'skymojienderal'), 'autoblend.esp': os.path.join(SRC, 'AutoBlend')}
ENDERAL = {'skyrim.esm', 'update.esm', 'enderal - forgotten stories.esm'}
ORE = 'dungeons/mines/ore/'
FIRE, FIREOFF = 'clutter/woodfires/campfire01landburning.nif', 'clutter/woodfires/campfire01landoff.nif'
STREAM, CARPET = 'water/tundrastreamtransition01.nif', 'architecture/whiterun/wrclutter/wrjorrvaskrrugstr01.nif'
SCOPE = {FIRE, FIREOFF, STREAM, CARPET, 'clutter/giant/giantcampfire01burning.nif', 'clutter/giant/giantcampfire01off.nif',
         'weapons/steel/1stpersonsteelwarhammer.nif'}
UNUSED = {'skyrim.esm|06D309'}                             # a put-out giant campfire placed nowhere; would need AutoBlend.esp
GROUND = 'L1_RocksBottomLogsLand:5'                      # the ground under Bethesda's campfire; Embers XD calls it Dirt
ALIAS = {(FIRE, 'Dirt'): GROUND, (FIREOFF, GROUND): 'Dirt'}
KINDS = {b'STAT': 'Statics', b'MSTT': 'MoveableStatics', b'ACTI': 'Activators', b'FURN': 'Furniture', b'FLOR': 'Florae'}
SHAPES = ('BSTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape', 'BSLODTriShape', 'NiTriShape', 'BSMeshLODTriShape',
          'NiParticleSystem', 'BSStripParticleSystem')


def rel(model):
    r = model.replace('\\', '/').lower().strip('/')
    return r[7:] if r.startswith('meshes/') else r


def stock(r):
    """the mesh's own path, for a copy PG Patcher made in _pgpatcher_dups/<n>/"""
    return r.split('/', 2)[2] if r.startswith('_pgpatcher_dups/') else r


def in_scope(model):
    r = stock(rel(model))
    return r.startswith(ORE) or r in SCOPE


def enabled():
    with open(os.path.join(PROFILE, 'modlist.txt'), encoding='utf-8') as f:
        return [ln[1:].strip() for ln in f if ln.startswith('+')]


def subrecords(d):
    j = 0
    while j < len(d):
        t, n = d[j:j + 4], struct.unpack_from('<H', d, j + 4)[0]
        yield t, d[j + 6:j + 6 + n]
        j += 6 + n


def winners(mods, last=LAST):
    """key -> (plugin, kind, EditorID, [(model, part, number, texture set key)]) of the last plugin before `last` (None: of all)."""
    with open(os.path.join(PROFILE, 'plugins.txt'), encoding='utf-8') as f:
        names = [ln.strip()[1:] for ln in f if ln.startswith('*')]
    assert last is None or last in names, last
    names = ['Skyrim.esm', 'Update.esm'] + [
        n for n in (names[:names.index(last)] if last else names) if n not in ('Skyrim.esm', 'Update.esm') and (n != PLUGIN or not last)]
    where = {}
    for m in reversed(mods):
        for e in os.scandir(os.path.join(MODS, m)):
            if e.name.lower().endswith(('.esp', '.esm', '.esl')):
                where[e.name.lower()] = e.path
    out = {}
    for n in names:
        p = where.get(n.lower()) or os.path.join(DATA, n)
        if not os.path.exists(p):
            continue
        with open(p, 'rb') as f:
            h = f.read(24)
            mas = [v[:-1].decode('latin-1').lower() for t, v in subrecords(f.read(struct.unpack_from('<I', h, 4)[0])) if t == b'MAST']

            def key(x):
                return (mas[x >> 24] if x >> 24 < len(mas) else n.lower()) + '|%06X' % (x & 0xFFFFFF)
            while True:
                g = f.read(24)
                if len(g) < 24:
                    break
                size = struct.unpack_from('<I', g, 4)[0] - 24
                if g[8:12] not in KINDS:
                    f.seek(size, 1)
                    continue
                b, i = f.read(size), 0
                while i < len(b):
                    s, fl, fid = struct.unpack_from('<III', b, i + 4)
                    d = b[i + 24:i + 24 + s]
                    i += 24 + s
                    if fl & 0x40000:
                        d = zlib.decompress(d[4:])
                    ed, model, sw = '', None, []
                    for t, v in subrecords(d):
                        if t == b'EDID':
                            ed = v[:-1].decode('latin-1')
                        elif t == b'MODL':
                            model = v[:-1].decode('latin-1')
                        elif t == b'MODS':
                            q = 4
                            for _ in range(struct.unpack_from('<I', v)[0]):
                                ln = struct.unpack_from('<I', v, q)[0]
                                tx, ix = struct.unpack_from('<II', v, q + 4 + ln)
                                sw.append((model, v[q + 4:q + 4 + ln].rstrip(b'\0').decode('latin-1'), ix, key(tx)))
                                q += 12 + ln
                    k = key(fid)
                    if k in out or model and in_scope(model):
                        out[k] = (n.lower(), g[8:12], ed, sw if model and in_scope(model) else [])
    return {k: v for k, v in out.items() if v[3]}


def parts(mods, r, without=OURS, cache={}):
    """[(part name, has an effect shader, diffuse)] of the mesh PG Patcher reads, in scene order; asserts block order agrees."""
    if (r, without) not in cache:
        mod = next((m for m in mods if m != without and os.path.exists(os.path.join(MODS, m, 'meshes', *r.split('/')))), None)
        assert mod, r
        with open(os.path.join(MODS, mod, 'meshes', *r.split('/')), 'rb') as f:
            n = nifse.Nif(f.read())
        scene = []

        def walk(i):
            t = n.btype(i)
            if t in SHAPES:
                scene.append(i)
            elif 'Node' in t and not t.startswith('bhk'):
                for c in nifse.node_children(n.blocks[i])[1]:
                    if c >= 0:
                        walk(c)
        walk(0)
        out = []
        for i in scene:
            b, sh, tex = n.blocks[i], -1, ''
            if n.btype(i).endswith('TriShape'):
                sh = struct.unpack_from('<i', b, nifse.av_fields(b)['end'] + 20)[0]
            lit = sh >= 0 and n.btype(sh) == 'BSLightingShaderProperty'
            for o in range(12, 60) if lit else ():
                q = struct.unpack_from('<i', n.blocks[sh], o)[0]
                if 0 <= q < len(n.blocks) and n.btype(q) == 'BSShaderTextureSet':
                    tex = nifse.texture_paths(n.blocks[q])[0].replace('\\', '/').lower().removeprefix('textures/')
                    break
            out.append((n.string(struct.unpack_from('<I', b, 0)[0]) or '', not lit, tex))
        cache[r, without] = (mod, out)
    return cache[r, without]


def autoblend(tex):
    """diffuse of one of AutoBlend's texture sets (given as key or FormKey), or None"""
    m = re.match(r'(?:autoblend\.esp\|)?(\w{6})(?::AutoBlend\.esp)?$', tex)
    if not m or 'autoblend' not in tex.lower():
        return None
    with open(glob.glob(os.path.join(SOURCES['autoblend.esp'], 'TextureSets', f'* - {m.group(1)}_*'))[0], encoding='utf-8') as f:
        return re.search(r'^Diffuse: (.+)$', f.read(), re.M).group(1).strip().replace('\\', '/').lower()


def fixed(swaps, r, ps):
    """The record's swaps [(part, texture set, number)] on the parts they mean, and what was dropped."""
    names = [p[0].lower() for p in ps]
    if r == CARPET:                                      # one part in the game's mesh, eight pieces in RUGNAROK's
        assert len(swaps) == 1 and len(ps) == 8 and all(p.lower().startswith('wrjorrvaskrrugstr0') for p, *_ in ps), (swaps, ps)
        return [(p, swaps[0][1], i) for i, (p, *_) in enumerate(ps)], []
    out, gone = [], []
    for part, tex, num in swaps:
        want = ALIAS.get((r, part), part).lower()
        at = [i for i, p in enumerate(names) if p == want]
        # AutoBlend's second swap sits on a flame or a foam sheet (effect shader: takes no texture set), and SureAI's
        # Campfire01LandBurning_MineGround names a part the mesh no longer has
        if len(at) != 1 or ps[at[0]][1]:
            gone.append((part, num, 'effect' if at else 'not in the mesh'))
        elif autoblend(tex) == ps[at[0]][2]:             # AutoBlend repeats the texture it put in the mesh: no swap needed,
            gone.append((part, num, 'has that texture'))   # and the plugin does not depend on AutoBlend's generated form IDs
        else:
            out.append((ps[at[0]][0], tex, at[0]))
    assert out and len({n for *_, n in out}) == len(out), (r, swaps, out)
    return out, gone


ITEM = re.compile(r'^  - Name: (.+)\n    NewTexture: (.+)\n(?:    Index: (\d+)\n)?', re.M)
BLOCK = re.compile(r'^Model:\n(?:  .*\n)*', re.M)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main():
    mods = enabled()
    files, log, masters, gone_all, missing = {}, collections.Counter(), set(), collections.Counter(), collections.defaultdict(list)
    for k, (plugin, kind, ed, sw) in sorted(winners(mods).items()):
        r = rel(sw[0][0])
        if k.split('|')[0] not in ENDERAL:                   # Embers XD's own and Dragonborn's campfires: nothing uses them
            log['not Enderal\'s own record, unused: ' + r.split('/')[-1]] += 1
            continue
        if k in UNUSED:
            log['placed nowhere: ' + ed] += 1
            continue
        mod, ps = parts(mods, r)
        raw = [(p, t, n) for _, p, n, t in sw]
        if r != CARPET and all(n < len(ps) and ps[n][0].lower() == ALIAS.get((r, p), p).lower() for p, _, n in raw):
            log['already right: ' + ('ore' if r.startswith(ORE) else r.split('/')[-1])] += 1
            continue
        if plugin not in SOURCES:
            missing[plugin].append((k, ed, r, raw, fixed(raw, r, ps)[0]))
            continue
        master, local = k.split('|')
        hits = glob.glob(os.path.join(glob.escape(os.path.join(SOURCES[plugin], KINDS[kind])), f'* - {local}_*.yaml'))
        hits = [h for h in hits if h.lower().endswith(f'_{master}.yaml')]
        assert len(hits) == 1, (k, ed, plugin, hits)
        with open(hits[0], encoding='utf-8') as f:
            text = f.read()
        block = BLOCK.search(text)
        items = [(a.strip(), t.strip(), int(n or 0)) for a, t, n in ITEM.findall(block.group(0))]
        live = [(p, t.split('|')[1], n) for _, p, n, t in sw]
        assert [(a, t.split(':')[0], n) for a, t, n in items] == live, (k, ed, 'the Spriggit copy is out of date', items, live)
        new, gone = fixed(items, r, ps)
        for g in gone:
            gone_all[(r.split('/')[-1],) + g] += 1
        body = ITEM.sub('', block.group(0))
        assert body.count('  AlternateTextures:\n') == 1, (k, ed)
        body = body.replace('  AlternateTextures:\n', '  AlternateTextures:\n' + ''.join(
            f'  - Name: {p}\n    NewTexture: {t}\n' + (f'    Index: {n}\n' if n else '') for p, t, n in new))
        text = text[:block.start()] + body + text[block.end():]
        # the mined-out vein (destruction stage) has a swap of its own: it must be right already
        for m, a, n in re.findall(r'^      File: (.+\.nif)\n(?:      .*\n)*?      - Name: (.+)\n        NewTexture: .+\n(?:        Index: (\d+)\n)?', text, re.M):
            dp = [p[0].lower() for p in parts(mods, rel(m))[1]]
            assert int(n or 0) < len(dp) and dp[int(n or 0)] == a.strip().lower(), (k, ed, m, a, n, dp)
            log['mined-out model checked'] += 1
        masters |= set(re.findall(r'\b[0-9A-F]{6}:(.+?\.es[pml])\b', text))
        log[('ore' if r.startswith(ORE) else r.split('/')[-1]) + ' <- ' + plugin + ', numbered from ' + mod] += 1
        files[f'{KINDS[kind]}/{os.path.basename(hits[0])}'] = text
    for p, v in missing.items():
        print('no Spriggit copy in SOURCES:', p, *v, sep='\n   ')
    assert not missing
    order = ['Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm']
    odd = {(m, f) for m in masters - set(order) for f, t in files.items() if ':' + m in t}
    assert masters <= set(order), sorted(odd)
    use = [m for m in order if m in masters or m in order[:3]]
    for sub in ('Activators', 'Statics', 'MoveableStatics', 'Furniture', 'Florae'):
        for f in glob.glob(os.path.join(glob.escape(os.path.join(OUT, sub)), '*.yaml')):
            os.remove(f)
    for f, t in files.items():
        write(os.path.join(OUT, f), t)
    write(os.path.join(OUT, 'RecordData.yaml'), '\n'.join([
        'SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', f'ModKey: {PLUGIN}', 'GameRelease: EnderalSE',
        'ModHeader:', '  Flags:', '  - Small', '  Author: Zenderal', '  Stats:', '    Version: 1.7', '  MasterReferences:']
        + [x for m in use for x in (f'  - Master: {m}', '    FileSize: 0')] + ['  INTV: 1', '']))
    write(os.path.join(OUT, 'spriggit-meta.json'), json.dumps(
        {'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': PLUGIN}, indent=2) + '\n')
    for a, n in sorted(log.items()):
        print(f'{n:5} {a}')
    for a, n in gone_all.items():
        print('   dropped', n, 'x', a)
    print(len(files), 'records ->', OUT, '| masters', use)


if __name__ == '__main__':
    main()
