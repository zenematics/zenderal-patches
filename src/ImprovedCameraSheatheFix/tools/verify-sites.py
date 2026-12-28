"""Check a build's patch sites against an ImprovedCameraSE.dll on disk, before building the plugin.

    python verify-sites.py <path to ImprovedCameraSE.dll> [build]

For every site of the build it compares the context bytes in src/main.cpp with the DLL at that RVA, checks that
the patched range lies inside the context, and prints the bytes the patch replaces. Add a new build's sites to
SITES when porting (see arch-docs/patches/ImprovedCameraSheatheFix.md, "Porting to a new Improved Camera build").
"""
import os
import re
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '..', 'src', 'main.cpp'), encoding='utf-8').read()

# build -> [(context RVA, context array in main.cpp, patch RVA or None, patch length)]
SITES = {
    '2.0.0.2226': [
        (0x367DC, 'kFovExpected', 0x367DC, 18),
        (0x36ACB, 'kFovPending', 0x36ADD, 3),
        (0x368F6, 'kFovStoreCtx', 0x368FB, 5),
        (0x36B5E, 'kFovStoreCtx', 0x36B63, 5),
        (0x34B46, 'kAnimBranch', 0x34B64, 8),
        (0xB3EC3, 'kForceThirdPersonHook', 0xB3EDA, 1),
        (0x34A9F, 'kPendingBlock', 0x34AA6, 1),
        (0x395F7, 'kFurnitureEnter', 0x395FB, 14),
        (0x3CF68, 'kAnimEnterBitmask', 0x3CF71, 5),
        (0x3CFCE, 'kAnimEnterCartRide', 0x3CFD3, 14),
        (0x3D070, 'kAnimEnterFromFirstPerson', 0x3D077, 19),
        (0xB3EB0, 'kFuncEntry', None, 0),
        (0x34A30, 'kSetModeEntry', None, 0),
    ],
    '2.0.0.2326': [
        (0x347B0, 'kFovExpected2326', 0x347B6, 23),
        (0x34A96, 'kFovPending2326', 0x34AA8, 3),
        (0x348B1, 'kFovStoreLerp2326', 0x348B9, 4),
        (0x34B29, 'kFovStoreCtx', 0x34B2E, 5),
        (0x32A0A, 'kAnimBranch2326', 0x32A26, 8),
        (0xB5143, 'kForceThirdPersonHook2326', 0xB515A, 1),
        (0x32963, 'kPendingBlock', 0x3296A, 1),
        (0x379A7, 'kFurnitureEnter', 0x379AB, 14),
        (0x3B9C8, 'kAnimEnterBitmask2326', 0x3B9D1, 5),
        (0x3BA2E, 'kAnimEnterCartRide2326', 0x3BA33, 14),
        (0x3BAB3, 'kAnimEnterFromFirstPerson2326', 0x3BABC, 19),
        (0xB5130, 'kFuncEntry', None, 0),
        (0x328F0, 'kSetModeEntry', None, 0),
    ],
}


def array(name):
    m = re.search(r'constexpr std::array<std::uint8_t, (\d+)>\s+' + re.escape(name) + r'\{(.*?)\};', SRC, re.S)
    if not m:
        raise SystemExit('no array %s in main.cpp' % name)
    body = re.sub(r'//[^\n]*', '', m.group(2))
    values = [int(x, 16) for x in re.findall(r'0x([0-9A-Fa-f]{2})', body)]
    if len(values) != int(m.group(1)):
        raise SystemExit('%s: %d bytes written, %s declared' % (name, len(values), m.group(1)))
    return bytes(values)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    dll = open(sys.argv[1], 'rb').read()
    pe = struct.unpack_from('<I', dll, 0x3C)[0]
    count = struct.unpack_from('<H', dll, pe + 6)[0]
    opt = struct.unpack_from('<H', dll, pe + 20)[0]
    sections = [struct.unpack_from('<IIII', dll, pe + 24 + opt + 40 * i + 8) for i in range(count)]
    print('TimeDateStamp %08X' % struct.unpack_from('<I', dll, pe + 8)[0])

    def offset(rva):
        for _vsize, va, rsize, raw in sections:
            if va <= rva < va + rsize:
                return raw + rva - va
        raise SystemExit('RVA %X is in no section' % rva)

    builds = [sys.argv[2]] if len(sys.argv) > 2 else list(SITES)
    for build in builds:
        good = True
        print('--- %s' % build)
        for ctx_rva, name, patch_rva, patch_len in SITES[build]:
            want = array(name)
            got = dll[offset(ctx_rva):offset(ctx_rva) + len(want)]
            match = want == got
            line = '%-4s %-30s +%X (%d bytes)' % ('ok' if match else 'FAIL', name, ctx_rva, len(want))
            if patch_rva is not None:
                inside = ctx_rva <= patch_rva and patch_rva + patch_len <= ctx_rva + len(want)
                line += ' | patch +%X len %d %s: %s' % (patch_rva, patch_len, 'inside' if inside else 'OUTSIDE THE CONTEXT',
                                                        dll[offset(patch_rva):offset(patch_rva) + patch_len].hex(' '))
                match = match and inside
            print(line)
            good = good and match
        print('%s: %s' % (build, 'every site matches this DLL' if good else 'does NOT match this DLL'))


if __name__ == '__main__':
    main()
