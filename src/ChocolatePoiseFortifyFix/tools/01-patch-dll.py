"""Chocolate Poise Reforged 4.2 (2026-12-09): a patched copy of ChocolatePoiseReforged.dll whose magic-poise hook counts
only DAMAGE to an actor value, not the end of a Fortify. See arch-docs/patches/ChocolatePoiseFortifyFix.md.

Tester report: casting Blessing of Life often staggers the player, also when Lightborn Recital casts it at the start of
a fight (sneak attacks broken). Cause, read from CPR's source (github BlessingS91/Chocolate-Poise-Reforged,
include/ActiveEffectHandler.h at c4fa836f, unchanged in 5.x) and SkyrimSE.exe 1.7.104:

  * CPR hooks the `Actor::ModActorValue`-style call at ID 35086 +0x2CC (ValueModifierEffect::ModifyActorValue, vtable
    slot 0x20; PeakValueModifierEffect's slot 0x20 is the same function). Its thunk passes `-value` to
    ProcessValueModifier and DROPS the modifier argument (edx). Any decrease of Health through that call is "Damage"
    (ChocolatePoise.json `Magic Effects/Actor Values/Damage/Health` = 1.0) and costs poise.
  * A Fortify Health with the Recover flag (every Blessing of Life effect, EGO's FortifyHealthFFSelf*) reaches the call
    with modifier 1 (kTemporary): 35086 +0x1CB tests the base effect's Recover flag and jumps to +0x2BE with edx = 1.
    Damage reaches it with modifier 2 (kDamage, +0x2B9).
  * When the effect ends, ModifyOnFinish (ID 35084 +0xB1) negates the magnitude and calls slot 0x20: the Health max
    drops by the blessing's 15-70, CPR takes it as 15-70 Health damage (25 + excess scaled: 70 -> ~56 poise) and the
    player staggers. A recast dispels the running blessing first (`_00E_DispelMagicBlessing 042B1E`), so every recast
    and every Recital combat start while a blessing is still up hits poise; so does a blessing running out.

The fix: the thunk keeps the modifier and returns without calling ProcessValueModifier unless it is kDamage (2).
Temporary modifiers are max-value changes (fortify, max-Health drains, fever abilities), never hits; Health damage
spells use kDamage (or CPR's separate DamageHealth hook at 35086 +0x232, untouched), so magic poise damage stays.
Restores (kDamage, positive) still give poise back.

    thunk 0x2B740 (args: rcx actor, edx modifier, r8d av, xmm3 value, [rsp+0x28] caster; frame 0x48)
    before                                       after
    2B74F mov rbx,[rsp+0x70]                     2B74F jmp SAVE
    2B76D xorps xmm6,[rip+..] ; -value           (unchanged)
    2B774 mov r8d,esi ; movaps xmm3,xmm6         2B774 jmp CHECK ; int3
    SAVE  (0x99301): mov rbx,[rsp+0x70] ; mov [rsp+0x60],edx ; jmp 2B754
                     ([rsp+0x60] = the thunk's own r8 home slot, above its frame: the called game function never
                      touches it)
    CHECK (0xC51CC): cmp dword [rsp+0x60],2 ; jne SKIP ; mov r8d,esi ; movaps xmm3,xmm6 ; jmp 2B77A
    SKIP  (0xC51EB): the thunk's own epilogue (rbx, rsi, xmm6, rsp, rdi, ret) without the ProcessValueModifier jump

Checked (asserted below): the bytes at both sites and the thunk's frame; the three caves are int3 padding outside every
.pdata function; nothing branches into the rewritten bytes; no base relocation in any rewritten range; the result reads
back as the instructions above.

Usage: python 01-patch-dll.py [<original ChocolatePoiseReforged.dll> [<output mod dir>]]"""
import hashlib
import os
import struct
import sys

import capstone
import pefile

SRC = 'E:/Zenderal/mods/Chocolate Poise - Reforged/skse/plugins/ChocolatePoiseReforged.dll'
OUT = 'E:/Zenderal/mods/Chocolate Poise - Fortify End Fix (Zenderal)'
MD5 = '729b2b0e7b3facd389fcdee75436af31'      # Nexus 181084 4.2.0, TimeDateStamp 0x6AB9B4F8
TIMESTAMP = 0x6AB9B4F8

THUNK, THUNK_END = 0x2B740, 0x2B796           # ValueModifier_ModifyActorValue::thunk
THUNK_OLD = bytes.fromhex(
    '48895c2408' '4889742410' '57' '4883ec40' '488b5c2470' '418bf0' '0f29742430' '488bf9' '48895c2420' '0f28f3'
    'ff15e3da1000' '0f5735ecb30e00' '448bc6' '0f28de' '488bd7' '488b5c2450' '488b742458' '0f28742430' '4883c440' '5f'
    'e96ad5fdff')
PROCESS = 0x8D00                              # ActiveEffectHandler::ProcessValueModifier
SITE_A, BACK_A = 0x2B74F, 0x2B754             # mov rbx,[rsp+0x70]
SITE_B, BACK_B = 0x2B774, 0x2B77A             # mov r8d,esi ; movaps xmm3,xmm6
SAVE, CHECK, SKIP = 0x99301, 0xC51CC, 0xC51EB
CAVES = {SAVE: 21, CHECK: 20, SKIP: 21}       # int3 runs, measured
K_DAMAGE = 2                                  # RE::ACTOR_VALUE_MODIFIER::kDamage


def rel32(frm_end, to):
    return struct.pack('<i', to - frm_end)


def build():
    save = bytes.fromhex('488b5c2470') + bytes.fromhex('89542460')
    save += b'\xe9' + rel32(SAVE + len(save) + 5, BACK_A)
    check = bytes.fromhex('837c2460') + bytes([K_DAMAGE])
    check += b'\x75' + struct.pack('<b', SKIP - (CHECK + len(check) + 2))
    check += bytes.fromhex('448bc6') + bytes.fromhex('0f28de')
    check += b'\xe9' + rel32(CHECK + len(check) + 5, BACK_B)
    skip = bytes.fromhex('488b5c2450' '488b742458' '0f28742430' '4883c440' '5f' 'c3')
    site_a = b'\xe9' + rel32(SITE_A + 5, SAVE)
    site_b = b'\xe9' + rel32(SITE_B + 5, CHECK) + b'\xcc'
    for addr, code in ((SAVE, save), (CHECK, check), (SKIP, skip)):
        assert len(code) <= CAVES[addr], (hex(addr), len(code))
    return {SITE_A: site_a, SITE_B: site_b, SAVE: save, CHECK: check, SKIP: skip}


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SRC
    out = sys.argv[2] if len(sys.argv) > 2 else OUT
    raw = open(src, 'rb').read()
    assert hashlib.md5(raw).hexdigest() == MD5, f'unexpected ChocolatePoiseReforged.dll (md5 {hashlib.md5(raw).hexdigest()})'
    pe = pefile.PE(data=raw)
    assert pe.FILE_HEADER.TimeDateStamp == TIMESTAMP
    img = pe.get_memory_mapped_image()
    assert img[THUNK:THUNK_END] == THUNK_OLD
    assert img[THUNK_END - 4:THUNK_END] == rel32(THUNK_END, PROCESS)
    for addr, n in CAVES.items():
        assert img[addr:addr + n] == b'\xcc' * n, hex(addr)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)

    exc = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXCEPTION']]
    funcs = sorted(set(struct.unpack_from('<II', img, exc.VirtualAddress + i * 12) for i in range(exc.Size // 12)))
    assert (THUNK, THUNK_END) in funcs
    for addr, n in CAVES.items():
        assert not any(b < addr + n and addr < e for b, e in funcs), f'cave {addr:X} overlaps a function'

    patches = build()
    ranges = [(a, a + len(c)) for a, c in patches.items()]

    # nothing in the DLL branches into the middle of a rewritten range
    for b, e in funcs:
        for ins in md.disasm(img[b:e], b):
            if (ins.mnemonic.startswith('j') or ins.mnemonic == 'call') and ins.op_str.startswith('0x'):
                t = int(ins.op_str, 16)
                for lo, hi in ranges:
                    assert not (lo < t < hi), f'{ins.address:X} branches into {lo:X}-{hi:X}'

    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
    for block in getattr(pe, 'DIRECTORY_ENTRY_BASERELOC', []):
        for e in block.entries:
            for lo, hi in ranges:
                if e.type and lo - 7 < e.rva < hi:
                    raise AssertionError(f'base relocation at {e.rva:X} inside {lo:X}-{hi:X}')

    data = bytearray(raw)
    changed = 0
    for addr, code in patches.items():
        off = pe.get_offset_from_rva(addr)
        changed += sum(a != b for a, b in zip(data[off:off + len(code)], code))
        data[off:off + len(code)] = code
    assert len(data) == len(raw)
    assert pe.OPTIONAL_HEADER.CheckSum == 0       # 4.2 ships 0: leave it so

    img3 = pefile.PE(data=bytes(data)).get_memory_mapped_image()

    def listing(addr, n):
        return [(i.address, i.mnemonic, i.op_str) for i in md.disasm(img3[addr:addr + n], addr) if i.mnemonic != 'int3']

    assert listing(SITE_A, 5) == [(SITE_A, 'jmp', hex(SAVE))]
    assert listing(SITE_B, 6) == [(SITE_B, 'jmp', hex(CHECK))]
    assert listing(SAVE, len(patches[SAVE])) == [
        (SAVE, 'mov', 'rbx, qword ptr [rsp + 0x70]'), (SAVE + 5, 'mov', 'dword ptr [rsp + 0x60], edx'),
        (SAVE + 9, 'jmp', hex(BACK_A))]
    assert listing(CHECK, len(patches[CHECK])) == [
        (CHECK, 'cmp', 'dword ptr [rsp + 0x60], 2'), (CHECK + 5, 'jne', hex(SKIP)), (CHECK + 7, 'mov', 'r8d, esi'),
        (CHECK + 10, 'movaps', 'xmm3, xmm6'), (CHECK + 13, 'jmp', hex(BACK_B))]
    want_skip = [i[1:] for i in listing(0x2B77D, 0x2B791 - 0x2B77D)] + [('ret', '')]
    assert [i[1:] for i in listing(SKIP, len(patches[SKIP]))] == want_skip
    # the rest of the thunk is untouched: back at BACK_B it still builds the call and jumps to ProcessValueModifier
    assert img3[BACK_B:THUNK_END] == img[BACK_B:THUNK_END]
    for addr in (SITE_A, SITE_B, SAVE, CHECK, SKIP):
        for a, m, o in listing(addr, len(patches[addr])):
            print(f'  +{a:06X}  {m:6} {o}')

    plugins = os.path.join(out, 'SKSE', 'Plugins')
    os.makedirs(plugins, exist_ok=True)
    dst = os.path.join(plugins, 'ChocolatePoiseReforged.dll')
    open(dst, 'wb').write(data)
    print(f'wrote {dst} ({changed} bytes changed, md5 {hashlib.md5(data).hexdigest()})')


if __name__ == '__main__':
    main()
