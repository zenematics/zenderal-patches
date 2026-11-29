"""Shared by the Starling Tinker rework (tools/03-build-tinker.py, tools/tinker_preview.py): the load order's
textures, the set's meshes and each shape's alternate-texture index.

The alternate-texture index of a shape is its place among the mesh's geometry blocks in depth-first order from the
root (Sting and Rise's swap_targets, checked against vanilla Nettlebane's 1st-person static)."""
import glob
import importlib.util
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ST = os.path.join(REPO, 'src', 'StingAndRise', 'tools')
TOOLS = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MODS = os.path.join(TOOLS['modlistRoot'], 'mods')
HBR = os.path.join(MODS, 'Homebrew Dwemer Armor', 'meshes')

_spec = importlib.util.spec_from_file_location('sr_assets', os.path.join(ST, '01-build-assets.py'))
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)
nifse = sr.nifse

# loose texture sources our generated textures may derive from (credit them); every other texture comes from the
# game's own archives, even where a loose retexture wins in the list (its art is not ours to redistribute)
LOOSE_OK = ('Pretty Enderal Armory',)
GEOMETRY = ('BSTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape', 'NiTriShape', 'NiParticleSystem')
NODES = ('BSFadeNode', 'NiNode', 'NiBillboardNode', 'BSLeafAnimNode', 'BSValueNode', 'BSOrderedNode', 'BSMultiBoundNode')
SLOTS = ('diffuse', 'normal', 'glow', 'height', 'env', 'envmask', 'inner', 'specular', 'unused')

_bsas = sorted(glob.glob(os.path.join(sr.DATA, '*.bsa')))
_bsa_cache = {}


def texture_raw(rel, loose=True):
    """(source label, bytes) of a texture: a loose copy from LOOSE_OK mods (when `loose`), else the game's BSAs."""
    rel = rel.lower().replace('/', '\\')
    if loose:
        for m in sr.profile_mods():
            if m not in LOOSE_OK:
                continue
            p = sr.find_ci(os.path.join(MODS, m), rel)
            if p:
                return m, open(p, 'rb').read()
    for b in _bsas:
        if b not in _bsa_cache:
            _bsa_cache[b] = sr._bsa.listing(b)
        data, listing = _bsa_cache[b]
        if rel in listing:
            return os.path.basename(b), sr._bsa.read(data, listing[rel])
    raise FileNotFoundError(rel)


_img = {}


def texture(rel):
    """Float RGBA of a texture (see texture_raw), cached."""
    key = rel.lower()
    if key not in _img:
        _img[key] = sr.load_image(texture_raw(rel)[1])
    return _img[key]


def geometry(path):
    """[dict(index, name, block, textures {slot: path}, env)] of a mesh's geometry in alternate-texture order."""
    nif = nifse.Nif(open(path, 'rb').read())
    order = []

    def walk(k):
        t = nif.btype(k)
        if t in GEOMETRY:
            order.append(k)
        elif t in NODES:
            for c in nifse.node_children(nif.blocks[k])[1]:
                if c >= 0:
                    walk(c)
    for r in nif.roots:
        walk(r)
    out = []
    for i, k in enumerate(order):
        b = nif.blocks[k]
        name = nif.string(struct.unpack_from('<i', b, 0)[0])
        tex, env = {}, False
        if nif.btype(k) in ('BSTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape'):
            shader = struct.unpack_from('<i', b, nifse.av_fields(b)['end'] + 20)[0]
            if shader >= 0 and nif.btype(shader) == 'BSLightingShaderProperty':
                sb = nif.blocks[shader]
                at = nifse.net_end(sb, 4)
                env = bool(struct.unpack_from('<I', sb, at)[0] & 0x80)          # Environment_Mapping
                ts = struct.unpack_from('<i', sb, at + 24)[0]
                if ts >= 0:
                    tb = nif.blocks[ts]
                    p = 4
                    for slot in range(struct.unpack_from('<I', tb, 0)[0]):
                        m = struct.unpack_from('<I', tb, p)[0]
                        v = tb[p + 4:p + 4 + m].decode('latin1').rstrip('\x00')
                        if v and slot < len(SLOTS):
                            tex[SLOTS[slot]] = v
                        p += 4 + m
        out.append(dict(index=i, name=name, block=k, textures=tex, env=env))
    return out
