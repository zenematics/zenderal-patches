#!/usr/bin/env python3
"""Build the "Performance" MO2 profile and its settings mod from the live Ultra profile.

Reads Ultra and "Zenderal - Settings"; never writes to either. Rerun after any change to them:
the settings files are whole-file overrides, so a stale copy hides a fix made for Ultra.

  python 01-build-performance-profile.py            build
  python 01-build-performance-profile.py --check    write nothing; exit 1 if the output is out of date

Anything a rerun would change is copied to <drive>/Zenderal-backups first. Saves are never touched.
"""
import configparser, datetime, json, re, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ROOT = Path(json.loads((REPO / '.claude/config/tools.json').read_text('utf-8-sig'))['modlistRoot'])
SRC_PROFILE, DST_PROFILE = ROOT / 'profiles/Ultra', ROOT / 'profiles/Performance'
SRC_MOD, DST_MOD = ROOT / 'mods/Zenderal - Settings', ROOT / 'mods/Zenderal - Performance Settings'
DOWNSCALER = 'Texture Downscaler'

# ---- the tuning -------------------------------------------------------------------------------
# Bottled Shaders owns the render scale: 0=DLAA 1=Quality 2=Balanced 3=Performance 4=Ultra Performance.
# Compiler thread counts are left out on purpose: without the keys Bottled Shaders picks them per PC.
SHADERS = {('Upscaling', 'qualityMode'): 1}
PHYSICS = {('smp', 'maximumActiveSkeletons'): 15, ('smp', 'budgetMs'): 2.5,
           ('solver', 'numIterations'): 16, ('solver', 'maxSubSteps'): 2}
PREFS = {'iShadowMapResolution': '2048', 'fShadowDistance': '6000.0000',
         'iVolumetricLightingQuality': '0', 'bScreenSpaceReflectionEnabled': '0',
         'fLODFadeOutMultObjects': '7.0000', 'fLODFadeOutMultItems': '6.0000',
         'fLODFadeOutMultActors': '8.0000'}
GAME_INI = {'iShadowMapResolutionPrimary': '2048'}
# First match wins, so the exemptions and the narrow rules come first. 0 = full size.
TEXTURE_RULES = [
    ('_shell', 0), ('\\interface\\', 0), ('\\sky\\', 0), ('\\terrain\\', 0), ('\\lod\\', 0),
    ('\\dyndolod\\', 0), ('\\lodgen\\', 0), ('\\tintmasks\\', 0), ('\\facegendata\\', 0),
    ('\\effects\\gradients\\', 0),
    ('Diffuse:\\landscape\\', 2048), ('Diffuse:rocks', 2048), ('Diffuse:grass', 2048),
    ('Diffuse:\\dragon\\', 2048), ('Diffuse:\\pbr\\', 2048),
    ('\\actors\\character\\', 2048), ('Diffuse:\\armor\\', 2048), ('Diffuse:\\clothes\\', 2048)]
TEXTURE_DEFAULT = 1024
# -----------------------------------------------------------------------------------------------


def read(path):
    return path.read_bytes().decode('utf-8')


def sub_one(text, pattern, repl, what):
    text, n = re.subn(pattern, lambda m: m.group(1) + repl, text, flags=re.M)
    if n != 1:
        sys.exit(f'{what}: expected 1 match, found {n}')
    return text


def set_ini(text, values, name):
    for key, value in values.items():
        text = sub_one(text, rf'^({re.escape(key)}=)[^\r\n]*', value, f'{name} {key}')
    return text


def set_json(path, values):
    data = json.loads(path.read_text('utf-8-sig'))
    for (section, key), value in values.items():
        if key not in data[section]:
            sys.exit(f'{path.name}: {section}/{key} is gone; check the mod was not updated')
        data[section][key] = value
    return json.dumps(data, indent=4, ensure_ascii=False) + '\n'


def theo(text):
    text = sub_one(text, r'^(NeuralRenderingEnabled[ ]*=[ ]*)[^\r\n]*', 'false', 'NeuralRenderingEnabled')
    if re.search(r'^\[FrameGeneration\]', text, re.M):
        sys.exit('TheosRenderPipeline.User.ini now has [FrameGeneration]; update this script')
    return text.rstrip() + '\r\n\r\n[FrameGeneration]\r\nEnabled = false\r\n'


def downscaler():
    kinds = ('Diffuse', 'Normal', 'Parallax', 'Material', 'Glow', 'Mask')
    lines = ['[General]', 'Enabled=1', 'LogLevel=2', 'TrackUsedFolders=0', 'VramThreshold=0', '', '[Textures]']
    lines += [f'{k}={TEXTURE_DEFAULT}' for k in kinds] + ['', '[Folders]']
    lines += [f'{k}={v}' for k, v in TEXTURE_RULES]
    return '\r\n'.join(lines) + '\r\n'


def unshipped(text):
    """Ticked mods the Wabbajack compiler ignores (personal, testing), and the plugins only they supply."""
    rules = json.loads((ROOT / 'Zenderal.compiler_settings').read_text('utf-8-sig'))['Ignore']
    ignored = {r.split('\\', 1)[1].lower() for r in rules if r.startswith('mods\\')}
    on = [l[1:] for l in text.split('\r\n') if l.startswith('+')]

    def plugins(mods):
        return {f.name.lower() for m in mods for f in (ROOT / 'mods' / m).glob('*.es[pml]')}
    drop = {m for m in on if m.lower() in ignored}
    return drop, plugins(drop) - plugins(m for m in on if m not in drop)


def without_plugins(text, drop):
    return '\r\n'.join(l for l in text.split('\r\n') if l.lstrip('*').lower() not in drop)


def modlist(text, drop):
    lines = ['-' + l[1:] if l.startswith('+') and l[1:] in drop else l
             for l in text.split('\r\n') if l[1:] != DST_MOD.name]
    at = [i for i, l in enumerate(lines) if l[1:] == DOWNSCALER]
    settings = [i for i, l in enumerate(lines) if l == '+' + SRC_MOD.name]
    if len(at) != 1 or len(settings) != 1 or at[0] > settings[0]:
        sys.exit('modlist.txt: need one Texture Downscaler entry above an enabled Zenderal - Settings')
    lines[at[0]:at[0] + 1] = ['+' + DST_MOD.name, '+' + DOWNSCALER]
    return '\r\n'.join(lines)


def build():
    ultra = read(SRC_PROFILE / 'modlist.txt')
    drop_mods, drop_plugins = unshipped(ultra)
    plug = Path('SKSE/Plugins')
    shaders, physics = plug / 'CommunityShaders/SettingsUser.json', plug / 'hdtSkinnedMeshConfigs/userConfigs.json'
    render = plug / 'TheosRenderPipeline.User.ini'
    out = {DST_MOD / shaders: set_json(SRC_MOD / shaders, SHADERS),
           DST_MOD / physics: set_json(SRC_MOD / physics, PHYSICS),
           DST_MOD / render: theo(read(SRC_MOD / render)),
           DST_MOD / plug / 'TextureDownscaler.ini': downscaler(),
           DST_MOD / 'meta.ini': '[General]\r\ngameName=EnderalSE\r\nmodid=0\r\nversion=1.0.0\r\n'
               'comments=Generated by zenderal-patches src/PerformanceProfile/tools/01. Performance profile only.\r\n'}
    for name in ('archives.txt', 'initweaks.ini', 'lockedorder.txt', 'savepath.ini', 'settings.ini'):
        out[DST_PROFILE / name] = read(SRC_PROFILE / name)
    out[DST_PROFILE / 'modlist.txt'] = modlist(ultra, drop_mods)
    for name in ('loadorder.txt', 'plugins.txt'):
        out[DST_PROFILE / name] = without_plugins(read(SRC_PROFILE / name), drop_plugins)
    out[DST_PROFILE / 'EnderalPrefs.ini'] = set_ini(read(SRC_PROFILE / 'EnderalPrefs.ini'), PREFS, 'EnderalPrefs')
    out[DST_PROFILE / 'Enderal.ini'] = set_ini(read(SRC_PROFILE / 'Enderal.ini'), GAME_INI, 'Enderal')
    return {p: t.encode('utf-8') for p, t in out.items()}   # all computed before anything is written


def main():
    out = build()
    stale = [p for p, b in out.items() if not p.exists() or p.read_bytes() != b]
    if '--check' in sys.argv:
        print('\n'.join(f'out of date: {p.relative_to(ROOT)}' for p in stale) or 'up to date')
        return 1 if stale else 0
    mo2 = configparser.RawConfigParser(strict=False)
    mo2.read_string(read(ROOT / 'ModOrganizer.ini').lstrip('\ufeff'))
    if stale and mo2.get('General', 'selected_profile', fallback='') == f'@ByteArray({DST_PROFILE.name})':
        sys.exit('Performance is the selected MO2 profile: switch to Ultra first, or MO2 may overwrite this')
    backup = Path(ROOT.anchor) / 'Zenderal-backups' / f'{datetime.datetime.now():%Y-%m-%d-%H%M%S}-performance-profile'
    for p in stale:
        if p.exists():
            to = backup / p.relative_to(ROOT)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, to)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(out[p])
        print('wrote', p.relative_to(ROOT))
    (DST_PROFILE / 'saves').mkdir(exist_ok=True)
    print(f'{len(stale)} written, {len(out) - len(stale)} unchanged')
    return 0


if __name__ == '__main__':
    sys.exit(main())
