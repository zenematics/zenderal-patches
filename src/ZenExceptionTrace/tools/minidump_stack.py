"""Read a Windows minidump of SkyrimSE.exe without any extra package (2026-11-28): the exception record, the faulting
thread's registers, the loaded modules and the faulting thread's stack scanned for return addresses into modules - a call
stack as module+offset, for the crashes Crash Logger SSE misses (WER LocalDumps writes %LOCALAPPDATA%\\CrashDumps\\
SkyrimSE.exe.<pid>.dmp; the matching Report.wer is under C:\\ProgramData\\Microsoft\\Windows\\WER\\ReportArchive).

    python -I src/ZenExceptionTrace/tools/minidump_stack.py [<dump path>]      (default: the newest SkyrimSE dump)

Reading the output (arch-docs/workspace/testing-and-debugging.md, "When Crash Logger writes nothing"):
  * exception parameters (0, FFFFFFFFFFFFFFFF) are a #GP, not a null read: on a movdqa/movaps with a stack operand it means
    the function was ENTERED with a misaligned stack (entry RSP = 0 mod 16 instead of 8) - a hook or trampoline above the
    frame, never the data the function handled. "RSP & 0xF" is printed; add the prologue's frame to recover the entry RSP.
  * SkyrimSE.exe offsets -> Address Library IDs: versionlib-1-7-104-0.bin is format 5, offs[id] at byte 96 (bisect).
  * a DLL's offsets: BuildTools' dumpbin -DISASM (lib/rebuilds/_env.cmd has VSROOT; under Git Bash set MSYS2_ARG_CONV_EXCL="*").
  * the stack scan lists stale values too: the true return address of the faulting frame is at the entry RSP.
These dumps hold stacks and modules, not the heap, and no code pages: disassemble the DLL file itself."""
import glob
import os
import re
import struct
import sys

DUMPS = os.path.join(os.environ.get('LOCALAPPDATA', 'C:/Users/frien/AppData/Local'), 'CrashDumps', 'SkyrimSE.exe.*.dmp')


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        dumps = sorted(glob.glob(DUMPS), key=os.path.getmtime)
        assert dumps, 'no SkyrimSE dump under ' + DUMPS
        path = dumps[-1]
    d = open(path, 'rb').read()
    print('dump', path, len(d), 'bytes')
    assert d[:4] == b'MDMP', 'not a minidump'
    nstreams, dir_rva = struct.unpack_from('<II', d, 8)
    streams = {}
    for k in range(nstreams):
        t, size, rva = struct.unpack_from('<III', d, dir_rva + 12 * k)
        streams.setdefault(t, []).append((size, rva))

    def mdstring(rva):
        n = struct.unpack_from('<I', d, rva)[0]
        return d[rva + 4: rva + 4 + n].decode('utf-16le', 'replace')

    mods = []
    if 4 in streams:                                     # ModuleListStream
        size, rva = streams[4][0]
        n = struct.unpack_from('<I', d, rva)[0]
        for k in range(n):
            o = rva + 4 + 108 * k
            base, isize, cks, ts, name_rva = struct.unpack_from('<QIIII', d, o)
            mods.append((base, isize, os.path.basename(mdstring(name_rva)), ts))
    mods.sort()

    def mod_of(addr):
        for base, isize, name, ts in mods:
            if base <= addr < base + isize:
                return name, addr - base
        return None, None

    exc_tid = rsp = None
    if 6 in streams:                                     # ExceptionStream
        size, rva = streams[6][0]
        exc_tid = struct.unpack_from('<I', d, rva)[0]
        code, flags, rec, addr, nparams = struct.unpack_from('<IIQQI', d, rva + 8)
        params = struct.unpack_from('<15Q', d, rva + 8 + 32)
        csize, crva = struct.unpack_from('<II', d, rva + 8 + 32 + 120)
        name, off = mod_of(addr)
        print('exception %08X at %016X (%s+%X) on thread %d, parameters %s' % (code, addr, name, off or 0, exc_tid, ['%X' % p for p in params[:nparams]]))
        if code == 0xC0000005 and nparams >= 2 and params[1] == 0xFFFFFFFFFFFFFFFF:
            print('  -> parameters (x, -1): a #GP, not a null dereference; on an aligned SSE store to the stack = misaligned entry stack')
        ctx = d[crva: crva + csize]
        rax, rcx, rdx, rbx, rsp, rbp, rsi, rdi = struct.unpack_from('<8Q', ctx, 0x78)
        rip = struct.unpack_from('<Q', ctx, 0xF8)[0]
        print('RIP %016X RSP %016X (RSP & 0xF = %X) RBP %016X RAX %016X RCX %016X RDX %016X' % (rip, rsp, rsp & 0xF, rbp, rax, rcx, rdx))

    print('modules:', len(mods))
    if 3 in streams and exc_tid is not None:            # ThreadListStream: the faulting thread's stack
        size, rva = streams[3][0]
        n = struct.unpack_from('<I', d, rva)[0]
        for k in range(n):
            o = rva + 4 + 48 * k
            if struct.unpack_from('<I', d, o)[0] != exc_tid:
                continue
            sstart, ssize, srva = struct.unpack_from('<QII', d, o + 24)
            stack = d[srva: srva + ssize]
            print('faulting thread stack %016X +%X; return-address candidates from RSP up (stack addr : value = module+offset):' % (sstart, ssize))
            lo = max(0, rsp - sstart)
            shown = 0
            for p in range(lo - (lo % 8), ssize - 7, 8):
                v = struct.unpack_from('<Q', stack, p)[0]
                name, off = mod_of(v)
                if name and name.lower().endswith(('.exe', '.dll')):
                    print('  %016X : %016X = %s+%X' % (sstart + p, v, name, off))
                    shown += 1
                    if shown >= 80:
                        print('  ...')
                        break
            texts = [t.decode() for t in re.findall(rb'[ -~]{8,}', stack[lo: lo + 0x800])]
            if texts:
                print('ascii near RSP:', texts[:12])
            break


if __name__ == '__main__':
    main()
