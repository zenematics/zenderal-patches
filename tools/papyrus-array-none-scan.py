"""List every array compared with, or set to, None in our compiled scripts: `cast <array-typed temp>, None`.

That cast fails in game ("Cannot cast from None to Int[]" in the Papyrus log) and leaves the temp broken, so later
`new X[n]` into the same temp fail too ("Cannot create an array into a non-array variable"). Test an array as a Bool
(`If arr` / `If !arr`) instead. Rule and history: arch-docs/workspace/papyrus.md, "Never compare an array to None".

    python tools/papyrus-array-none-scan.py            (all src/*/Scripts/compiled/*.pex; prints nothing when clean)
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PEXDIS = os.path.join(HERE, 'pexdis.py')

for f in sorted(glob.glob(os.path.join(HERE, '..', 'src', '*', 'Scripts', 'compiled', '*.pex'))):
    out = subprocess.run([sys.executable, '-I', PEXDIS, f], capture_output=True, text=True, errors='replace').stdout
    func, types = None, {}
    for line in out.splitlines():
        m = re.match(r'\s+locals: (.*)$', line)
        if m:
            types = {}
            for part in m.group(1).split(', '):
                bits = part.rsplit(' ', 1)
                if len(bits) == 2:
                    types[bits[1]] = bits[0]
            continue
        m = re.match(r'\s+(\S.*\(.*\))\s*$', line)
        if m and not re.match(r'\s+\d+ ', line):
            func = m.group(1).strip()
        m = re.match(r'\s+\d+ cast\s+(::temp\d+), None$', line)
        if m and types.get(m.group(1), '').endswith('[]'):
            print('%s  %s  cast %s (%s), None' % (os.path.basename(f), func, m.group(1), types[m.group(1)]))
