"""Every ambient fire sound descriptor in the live load order, and which plugins set it.

Master-aware binary scan of the MO2 profile's enabled plugins (StealthTuning's 00 scan, SNDR group instead of
GMST): for each descriptor in TARGETS, every plugin that defines/overrides it with its StaticAttenuation (BNAM,
dB x 100), category (GNAM) and output model (ONAM).

Writes tools/fire-sounds.json ({FormKey: {"edid": ..., "chain": [[plugin, attenuation dB, category, model], ...]}}).
Run from the repo root: python -I src/QuieterFires/tools/00-scan-fire-sounds.py
"""
import json
import os
import re
import struct
import sys
import zlib

PROFILE = r'E:/Zenderal/profiles/Ultra'
MODS = r'E:/Zenderal/mods'
GAME_DATA = r'E:/Zenderal/Stock Game/Data'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fire-sounds.json')

# the looping fire sounds that placed sound markers play (SOUN -> SNDR, read from reference/base-2.1.4.4):
# campfires, fireplaces and embers, braziers and sconces, wall torches, the forge's embers. Not fire magic, not the
# fire trap, not FXFireOut, not burning bodies, and not the torch in the hand (OBJTorchBurnLPSD 03CDEA, a light's
# own sound): REPORT_ONLY lists it so the scan shows where it stands.
TARGETS = {
    '03F204:Skyrim.esm': 'FXFireCampfireLPSD',
    '0F143F:Skyrim.esm': 'FXFireGiantCampfireLP',
    '03F8B8:Skyrim.esm': 'FXFireEmbers01ForgeLPSD',
    '03F3E2:Skyrim.esm': 'FXFireEmbers01LPSD',
    '03EDC5:Skyrim.esm': 'FXFireEmbers02LPSD',
    '0E9DDF:Skyrim.esm': 'FXFireEmbers03LPSD',
    '100FA4:Skyrim.esm': 'FXFireLarge01LPSD',
    '0DDE3B:Skyrim.esm': 'FXFireMedium01LPSD',
    '03D11C:Skyrim.esm': 'FXFireSconceMediumLPSD',
    '10EEA0:Skyrim.esm': 'AMBDungeonDwemerFlameLPSD',
    '131576:Skyrim.esm': '_00E_FXFireCampfireLPSD',
    '137214:Skyrim.esm': '_00E_FXFireCampfireLPSDDUPLICATE001',
    '131571:Skyrim.esm': '_00E_FXFireEmbers01LPSD',
    '137222:Skyrim.esm': '_00E_FXFireEmbers01LPSDDUPLICATE001',
    '131573:Skyrim.esm': '_00E_FXFireEmbers02LPSD',
    '137210:Skyrim.esm': '_00E_FXFireEmbers02LPSDDUPLICATE001',
    '13156D:Skyrim.esm': '_00E_FXFireTorchLPSD',
    '1372FD:Skyrim.esm': '_00E_FXFireTorchLPSDDUPLICATE001',
}
REPORT_ONLY = {'03CDEA:Skyrim.esm': 'OBJTorchBurnLPSD'}


def plugin_paths():
    mods = [l[1:].strip() for l in open(os.path.join(PROFILE, 'modlist.txt'), encoding='utf-8') if l.startswith('+')]
    loc = {}
    for f in os.listdir(GAME_DATA):
        if f.lower().endswith(('.esm', '.esp', '.esl')):
            loc[f.lower()] = os.path.join(GAME_DATA, f)
    for m in reversed(mods):           # modlist.txt is highest-priority first; later assignment wins
        d = os.path.join(MODS, m)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith(('.esm', '.esp', '.esl')):
                    loc[f.lower()] = os.path.join(d, f)
    order = ['Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm']
    for l in open(os.path.join(PROFILE, 'plugins.txt'), encoding='utf-8'):
        l = l.strip()
        if l.startswith('*') and l[1:] not in order:
            order.append(l[1:])
    return [(p, loc[p.lower()]) for p in order if p.lower() in loc]


def subrecords(body):
    p = 0
    while p + 6 <= len(body):
        typ = body[p:p + 4]
        size = struct.unpack_from('<H', body, p + 4)[0]
        yield typ, body[p + 6:p + 6 + size]
        p += 6 + size


def scan(path):
    data = open(path, 'rb').read()
    hdr_size = struct.unpack_from('<I', data, 4)[0]
    flags = struct.unpack_from('<I', data, 8)[0]
    masters = [m.decode('utf-8', 'replace') for m in re.findall(rb'MAST..([^\x00]*)\x00', data[24:24 + hdr_size])]
    self_name = os.path.basename(path)

    def fk(fid):
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else self_name
        local = fid & 0xFFFFFF
        if idx >= len(masters) and flags & 0x200:
            local = fid & 0xFFF
        return '%06X:%s' % (local, owner)

    out = {}
    pos = 24 + hdr_size
    while pos < len(data):
        typ = data[pos:pos + 4]
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if typ == b'GRUP':
            label = data[pos + 8:pos + 12]
            gtype = struct.unpack_from('<i', data, pos + 12)[0]
            if gtype == 0 and label != b'SNDR':
                pos += size
                continue
            pos += 24
            continue
        if typ == b'SNDR':
            rflags, fid = struct.unpack_from('<II', data, pos + 8)
            key = fk(fid)
            if (key in TARGETS or key in REPORT_ONLY) and not rflags & 0x20:
                body = data[pos + 24:pos + 24 + size]
                if rflags & 0x40000:
                    body = zlib.decompress(body[4:])
                att, cat, model = 0.0, None, None
                for t, d in subrecords(body):
                    if t == b'BNAM' and len(d) >= 6:
                        att = struct.unpack_from('<H', d, 4)[0] / 100.0
                    elif t == b'GNAM':
                        cat = fk(struct.unpack_from('<I', d)[0])
                    elif t == b'ONAM':
                        model = fk(struct.unpack_from('<I', d)[0])
                out[key] = (att, cat, model)
        pos += 24 + size
    return out


def main():
    result = {k: {'edid': v, 'target': k in TARGETS, 'chain': []} for k, v in {**TARGETS, **REPORT_ONLY}.items()}
    for name, path in plugin_paths():
        for key, (att, cat, model) in scan(path).items():
            result[key]['chain'].append([name, att, cat, model])
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=1, sort_keys=True)
    for key, r in sorted(result.items(), key=lambda kv: kv[1]['edid']):
        print('%-38s %s' % (r['edid'][:38], ' > '.join('%s %.2f' % (n, a) for n, a, c, m in r['chain'])))
        if not r['chain']:
            print('   NOT FOUND in the load order')
    missing = [r['edid'] for r in result.values() if r['target'] and not r['chain']]
    if missing:
        sys.exit('targets not in the load order: %s' % missing)


if __name__ == '__main__':
    sys.exit(main())
