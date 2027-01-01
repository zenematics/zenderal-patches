"""Repair the Gentleman's Flintlock pistol shaders (player report 2027-01-01: Flintlock Pistol drawn solid yellow-green).

Pistool and Pistool02-04 are Environment Map shaders (type 1, scale 2.0) whose cubemap slot holds a flat 2D texture
(`*_metallicroughness.dds` / `*_metallic.dds`). The pixel shader declares that slot a TextureCube, so what it reads is
undefined and differs per GPU/driver. They become plain type 0 shaders, like the pack's own dueling pistols and like
PG Patcher's repair of other meshes: type 0, SLSF1 Environment_Mapping cleared, the type's trailing env-scale float
removed, slots 4 and 5 emptied. A real cubemap is no option without a metal mask: the whole stock would be chrome.
FlintlockPistol03's normal map path has a typo (`textures\\extures\\`), so it never loaded.

fix(bytes) -> (bytes, [what changed]); works on BS stream 83 and 100, and leaves every other byte alone.
Usage:  python pistol_shader.py <file.nif> ...     repairs files in place
"""
import struct, sys

ENVIRONMENT_MAPPING = 0x80
TYPE0_SIZE = 100
TYPO, TYPO_FIX = b'textures\\extures\\', b'textures\\'
FLAT = (b'_metallicroughness.dds', b'flintlock_pistols_metallic.dds')   # 2D textures found in the cubemap slot


def _layout(b):
    """(offset of the block size array, block types, block sizes, offset of block 0)"""
    o = b.index(b'\n') + 1 + 5
    _, nb, bsver = struct.unpack_from('<III', b, o); o += 12
    if bsver not in (83, 100):
        raise SystemExit(f'unexpected BS stream version {bsver}')
    for _ in range(3):
        o += 1 + b[o]
    nt, = struct.unpack_from('<H', b, o); o += 2
    types = []
    for _ in range(nt):
        n, = struct.unpack_from('<I', b, o); o += 4
        types.append(b[o:o + n].decode()); o += n
    idx = struct.unpack_from(f'<{nb}H', b, o); o += 2 * nb
    size_at = o
    sizes = list(struct.unpack_from(f'<{nb}I', b, o)); o += 4 * nb
    ns, _ = struct.unpack_from('<II', b, o); o += 8
    for _ in range(ns):
        n, = struct.unpack_from('<I', b, o); o += 4 + n
    ng, = struct.unpack_from('<I', b, o); o += 4 + 4 * ng
    return size_at, [types[i] for i in idx], sizes, o


def fix(b):
    size_at, types, sizes, start = _layout(b)
    blocks, o = [], start
    for s in sizes:
        blocks.append(b[o:o + s]); o += s
    footer, done = b[o:], []
    for i, t in enumerate(types):
        if t != 'BSLightingShaderProperty':
            continue
        p = bytearray(blocks[i])
        stype, _, extra = struct.unpack_from('<3I', p, 0)
        f1_at = 16 + 4 * extra
        texset, = struct.unpack_from('<i', p, f1_at + 24)
        if types[texset] != 'BSShaderTextureSet':
            raise SystemExit('shader does not point at a texture set')
        ts = blocks[texset]
        n, = struct.unpack_from('<I', ts, 0)
        q, tex = 4, []
        for _ in range(n):
            k, = struct.unpack_from('<I', ts, q); q += 4
            tex.append(ts[q:q + k]); q += k
        if q != len(ts):
            raise SystemExit('texture set did not parse to its end')
        if TYPO in tex[1].lower():
            at = tex[1].lower().index(TYPO)
            tex[1] = tex[1][:at] + TYPO_FIX + tex[1][at + len(TYPO):]
            done.append('normal map path')
        if stype == 1 and tex[4].lower().rstrip(b'\0').endswith(FLAT):
            if len(p) != TYPE0_SIZE + 4 * extra + 4:
                raise SystemExit(f'unexpected type 1 shader size {len(p)}')
            flags, = struct.unpack_from('<I', p, f1_at)
            if not flags & ENVIRONMENT_MAPPING:
                raise SystemExit('type 1 shader without Environment_Mapping')
            struct.pack_into('<I', p, 0, 0)
            struct.pack_into('<I', p, f1_at, flags & ~ENVIRONMENT_MAPPING)
            blocks[i] = bytes(p[:-4])
            tex[4] = tex[5] = b''
            done.append('flat texture in the cubemap slot')
        blocks[texset] = struct.pack('<I', n) + b''.join(struct.pack('<I', len(x)) + x for x in tex)
    head = b[:size_at] + struct.pack(f'<{len(blocks)}I', *map(len, blocks)) + b[size_at + 4 * len(blocks):start]
    return head + b''.join(blocks) + footer, done


if __name__ == '__main__':
    for path in sys.argv[1:]:
        with open(path, 'rb') as fh:
            old = fh.read()
        new, what = fix(old)
        if what:
            with open(path, 'wb') as fh:
                fh.write(new)
        print(path, '->', ', '.join(what) or 'nothing to repair')
