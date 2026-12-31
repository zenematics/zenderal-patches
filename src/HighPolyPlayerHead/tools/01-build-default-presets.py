"""The curator's ten RaceMenu presets, one per playable race and sex, as the race menu's defaults.

ZenHighPolyPlayerHead.dll puts the race's preset on the character before the game builds the face. It reads [MalePresets]
and [FemalePresets] in ZenHighPolyPlayerHead.ini: race FormID -> file name. This writes the files it names into
SKSE/Plugins/CharGen/Presets/, where RaceMenu's Load Preset list shows them too.

What changes from the curator's files:
- every head part from a light (ESL-flagged) plugin is named by its local id (Fog Wood's Dakeyras lost an ESL goatee whose
  identifier carried the light index bits), and its plugin goes into modNames; plugins the list doesn't run leave it;
- the females' eye sculpt is left out (2026-12-29): it hangs the upper lash line lower over the eye, and it stayed on a
  character who went on to a vanilla head. The males have none.
Every head part's plugin must be active in the Ultra profile.

Usage: python src/HighPolyPlayerHead/tools/01-build-default-presets.py --sex male|female
           --source <folder with the curator's .jslot> [--source ...] [--target <folder that receives SKSE/...>]...
Default targets: this patch's data/ and Zenderal - Patch Collection (which ships the DLL).
The males' sources of 2026-12-29 are kept in E:/Zenderal-backups/2026-12-29-hph-1.6.0.
"""
import argparse
import json
import os
import re
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PATCH = os.path.normpath(os.path.join(HERE, '..'))
ROOT = os.path.normpath(os.path.join(PATCH, '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MODLIST = TOOLS['modlistRoot']
PROFILE = os.path.join(MODLIST, 'profiles', 'Ultra')
OUT_REL = os.path.join('SKSE', 'Plugins', 'CharGen', 'Presets')
INI = os.path.join(PATCH, 'data', 'SKSE', 'Plugins', 'ZenHighPolyPlayerHead.ini')
ESL_FLAG = 0x200
EYE_SCULPT = 'eyesfemalechargen.tri'

# race (Skyrim.esm, Enderal 2.1 + DS Unique Races names) -> (the curator's file, the shipped name)
PRESETS = {
    'male': [
        ('013746', 'Half Arazealean', "Zen's Aza Male.jslot", 'Male - Half-Arazealean'),
        ('013748', 'Half Qyranian', "Zen's - Qyr Male.jslot", 'Male - Half-Qyranian'),
        ('013741', 'Half Kilean', "Zen's Kile male.jslot", 'Male - Half-Kilean'),
        ('013743', 'Half Aeterna', "Zen's Aeterna Male.jslot", 'Male - Half-Aeterna'),
        ('013749', 'Starling', "Zen's Warlock.jslot", 'Male - Starling'),
    ],
    'female': [
        ('013746', 'Half Arazealean', 'Female - Half-Arazealean.jslot', 'Female - Half-Arazealean'),
        ('013748', 'Half Qyranian', 'Female - Half-Qyranian.jslot', 'Female - Half-Qyranian'),
        ('013741', 'Half Kilean', 'Female - Half-Kilean.jslot', 'Female - Half-Kilean'),
        ('013743', 'Half Aeterna', 'Female - Half-Aeterna.jslot', 'Female - Half-Aeterna'),
        ('013749', 'Starling', 'Female-Starling.jslot', 'Female - Starling'),
    ],
}
EYE_SCULPTS = {'male': 0, 'female': 1}


def active_plugins():
    names = {'skyrim.esm', 'update.esm', 'enderal - forgotten stories.esm'}   # loaded without a plugins.txt line
    for line in open(os.path.join(PROFILE, 'plugins.txt'), encoding='utf-8-sig'):
        line = line.strip()
        if line.startswith('*'):
            names.add(line[1:].lower())
    return names


def winning_plugin(name):
    """The plugin file MO2 serves: the highest-priority enabled mod holding it (modlist.txt lists highest first)."""
    for line in open(os.path.join(PROFILE, 'modlist.txt'), encoding='utf-8-sig'):
        line = line.rstrip('\r\n')
        if not line.startswith('+'):
            continue
        p = os.path.join(MODLIST, 'mods', line[1:], name)
        if os.path.isfile(p):
            return p
    p = os.path.join(TOOLS['gameDataDir'], name)
    return p if os.path.isfile(p) else None


def is_light(name):
    p = winning_plugin(name)
    assert p, 'plugin not in the list: ' + name
    with open(p, 'rb') as f:
        head = f.read(12)
    return bool(struct.unpack_from('<I', head, 8)[0] & ESL_FLAG) or name.lower().endswith('.esl')


def ini_mapping(sex):
    mapping, section = {}, None
    for line in open(INI, encoding='utf-8-sig'):
        line = line.strip()
        if not line or line[0] in ';#':
            continue
        if line.startswith('['):
            section = line[1:line.index(']')].strip().lower()
            continue
        if section == sex + 'presets' and '=' in line:
            key, value = (s.strip() for s in line.split('=', 1))
            mapping[key.split('|')[-1].upper().rjust(6, '0')] = value
    return mapping


def build(src, sex, active):
    j = json.load(open(src, encoding='utf-8'))
    names = [n for n in j.get('modNames', []) if n.lower() in active]
    notes = ['%s left out of modNames: not in the list' % n for n in j.get('modNames', []) if n.lower() not in active]
    for part in j['headParts']:
        plugin, hexid = part['formIdentifier'].split('|')
        assert plugin.lower() in active, '%s: head part plugin not active in Ultra: %s' % (os.path.basename(src), plugin)
        local = int(hexid, 16)
        if is_light(plugin) and local > 0xFFF:
            part['formIdentifier'] = '%s|%06X' % (plugin, local & 0xFFF)
            notes.append('%s|%s -> %06X' % (plugin, hexid, local & 0xFFF))
        if plugin not in names:
            names.append(plugin)
            notes.append(plugin + ' added to modNames')
    j['modNames'] = names
    sculpt = j['morphs'].get('sculpt') or []
    kept = [s for s in sculpt if not s['host'].lower().endswith(EYE_SCULPT)]
    assert len(sculpt) - len(kept) == EYE_SCULPTS[sex], '%s: eye sculpts: %d' % (os.path.basename(src), len(sculpt) - len(kept))
    if len(kept) != len(sculpt):
        j['morphs']['sculpt'] = kept
        notes.append('eye sculpt left out')
    return j, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sex', required=True, choices=sorted(PRESETS))
    ap.add_argument('--source', required=True, action='append', help="folder holding the curator's .jslot files (repeatable)")
    ap.add_argument('--target', action='append',
                    help='folder that receives SKSE/Plugins/CharGen/Presets (repeatable)')
    args = ap.parse_args()
    targets = args.target or [os.path.join(PATCH, 'data'),
                              os.path.join(MODLIST, 'mods', 'Zenderal - Patch Collection')]

    presets = PRESETS[args.sex]
    mapping = ini_mapping(args.sex)
    want = {race: out for race, _, _, out in presets}
    assert mapping == want, 'ZenHighPolyPlayerHead.ini [%sPresets] %r does not match PRESETS %r' % (args.sex, mapping, want)

    active = active_plugins()
    for race, label, src_name, out_name in presets:
        found = [p for p in (os.path.join(d, src_name) for d in args.source) if os.path.isfile(p)]
        assert len(found) == 1, '%s: found %d times in the source folders' % (src_name, len(found))
        j, notes = build(found[0], args.sex, active)
        text = json.dumps(j, separators=(',', ':'), ensure_ascii=False)   # compact, as Fog Wood's tools/06 writes
        assert re.fullmatch(r'[\w .\-]+', out_name), out_name
        for target in targets:
            out = os.path.join(target, OUT_REL, out_name + '.jslot')
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        parts = ', '.join(p['formIdentifier'] for p in j['headParts'])
        print('%s %-16s %s.jslot  (%s)' % (race, label, out_name, parts))
        for n in notes:
            print('      ', n)
    for target in targets:
        print('wrote into', os.path.join(target, OUT_REL))


if __name__ == '__main__':
    main()
