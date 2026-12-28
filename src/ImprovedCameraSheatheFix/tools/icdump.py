"""Compact printer for dumpbin /disasm output: icdump.py <disasm.txt> <label-substring | RVA-RVA> [...]"""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
lines = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')
INS = re.compile(r'^  00000001(8[0-9A-F]{7}): ((?:[0-9A-F]{2} )+) *(.*)$')
CONT = re.compile(r'^ {20}((?:[0-9A-F]{2} ?)+)\s*$')

def rows(start, end):
    cur = None
    for l in lines[start:end]:
        m = INS.match(l)
        if m:
            if cur:
                yield cur
            cur = [int(m.group(1)[1:], 16), m.group(2).replace(' ', ''), m.group(3).strip()]
            continue
        m2 = CONT.match(l)
        if m2 and cur:
            cur[1] += m2.group(1).replace(' ', '')
        elif l and not l.startswith(' '):
            if cur:
                yield cur
                cur = None
            yield [None, '', l]
    if cur:
        yield cur

def show(start, end, lo=None, hi=None):
    for a, b, i in rows(start, end):
        if a is None:
            print(' ' * 8 + i[:110])
            continue
        if lo is not None and not (lo <= a <= hi):
            continue
        i = re.sub(r'00000001800?', '', i)
        print('%-6X %-36s %s' % (a, b[:36], i[:100]))

labels = [(n, l) for n, l in enumerate(lines) if l and not l.startswith(' ') and l.endswith(':')]
for arg in sys.argv[2:]:
    m = re.fullmatch(r'([0-9A-Fa-f]+)-([0-9A-Fa-f]+)', arg)
    if m:
        lo, hi = int(m.group(1), 16), int(m.group(2), 16)
        # find the first line at or after lo
        first = next(n for n, l in enumerate(lines) if (mm := INS.match(l)) and int(mm.group(1)[1:], 16) >= lo)
        last = next(n for n, l in enumerate(lines[first:], first) if (mm := INS.match(l)) and int(mm.group(1)[1:], 16) > hi)
        show(max(first - 1, 0), last, lo, hi)
        print()
        continue
    hits = [(n, l) for n, l in labels if arg in l]
    for n, l in hits[:3]:
        nxt = next((n2 for n2, _ in labels if n2 > n), len(lines))
        show(n, nxt)
        print()
    if not hits:
        print('no label contains', arg)
