#!/usr/bin/env python3
"""Build the four pick-one INI option mods and the "Performance" MO2 profile from the live Ultra profile.

Options: "Zenderal - INI Performance / Standard / Ultra / 4K". Ultra is a copy of the shipped settings.
Reads "Zenderal - Settings" and never writes to it. In Ultra it only keeps the four options listed, unticked,
above Texture Downscaler. Rerun after any change to Ultra or to Zenderal - Settings: the settings files are
whole-file overrides, so a stale copy hides a fix made for Ultra.

  python 01-build-performance-profile.py            build
  python 01-build-performance-profile.py --check    write nothing; exit 1 if the output is out of date

Anything a rerun would change is copied to <drive>/Zenderal-backups first. Saves are never touched.
"""
import datetime, json, re, shutil, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ROOT = Path(json.loads((REPO / '.claude/config/tools.json').read_text('utf-8-sig'))['modlistRoot'])
SRC_PROFILE, DST_PROFILE = ROOT / 'profiles/Ultra', ROOT / 'profiles/Performance'
SRC_MOD = ROOT / 'mods/Zenderal - Settings'
OLD_MOD = 'Zenderal - Performance Settings'     # the Performance option's name before 2027-01-02
DOWNSCALER = 'Texture Downscaler'

# ---- the tuning -------------------------------------------------------------------------------
# Bottled Shaders owns the render scale: 0=DLAA 1=Quality 2=Balanced 3=Performance 4=Ultra Performance.
# Compiler thread counts are left out on purpose: without the keys Bottled Shaders picks them per PC.
BOOT = 'Disable at Boot'
LIGHTER = {('Light Limit Fix', 'SkipRedundantLightAttach'): True,      # CPU: unmoved lights re-checked every 60 frames
           ('Skylighting', 'OcclusionUpdateInterval'): 100.0}          # CPU+GPU: ms between height map renders (33)
MEDIUM = {**LIGHTER, ('Radiance Cascades GI', 'InteriorHalfRate'): True, (BOOT, 'RadianceReflections'): True,
          ('Volumetric Lighting', 'ExteriorQuality'): 1, ('Volumetric Lighting', 'InteriorQuality'): 1}   # 2 = High
LOW = {**MEDIUM, ('Skylighting', 'OcclusionUpdateInterval'): 200.0,
       ('Volumetric Lighting', 'ExteriorQuality'): 0, ('Volumetric Lighting', 'InteriorQuality'): 0,
       ('Exponential Height Fog', 'volumetricFogEnabled'): 0,
       (BOOT, 'CapsuleShadows'): True, (BOOT, 'SoftBody'): True}
PREFS = {'iShadowMapResolution': '2048', 'fShadowDistance': '6000.0000',
         'iVolumetricLightingQuality': '0', 'bScreenSpaceReflectionEnabled': '0',
         'fLODFadeOutMultObjects': '7.0000', 'fLODFadeOutMultItems': '6.0000',
         'fLODFadeOutMultActors': '8.0000'}
GAME_INI = {'iShadowMapResolutionPrimary': '2048'}
# First match wins, so the exemptions and the narrow rules come first. 0 = full size.
FULL_SIZE = [
    ('_shell', 0), ('\\interface\\', 0), ('\\sky\\', 0), ('\\terrain\\', 0), ('\\lod\\', 0),
    ('\\dyndolod\\', 0), ('\\lodgen\\', 0), ('\\tintmasks\\', 0), ('\\facegendata\\', 0),
    ('\\effects\\gradients\\', 0)]
KEEP_2K = [
    ('Diffuse:\\landscape\\', 2048), ('Diffuse:rocks', 2048), ('Diffuse:grass', 2048),
    ('Diffuse:\\dragon\\', 2048), ('Diffuse:\\pbr\\', 2048),
    ('\\actors\\character\\', 2048), ('Diffuse:\\armor\\', 2048), ('Diffuse:\\clothes\\', 2048)]
# nr / fg: Theo's Neural Rendering and frame generation. textures: (colour maps, everything else, extra rules);
# they only apply while Texture Downscaler is ticked. Missing key = the option leaves that file alone.
OPTIONS = {
    'Performance': dict(shaders={('Upscaling', 'qualityMode'): 2, **LOW}, nr=False, fg=False,
                        physics={('smp', 'maximumActiveSkeletons'): 15, ('smp', 'budgetMs'): 2.5,
                                 ('solver', 'numIterations'): 16, ('solver', 'maxSubSteps'): 2},
                        textures=(1024, 1024, KEEP_2K)),
    'Standard': dict(shaders={('Upscaling', 'qualityMode'): 2, **MEDIUM}, nr=False, fg=True,
                     physics={('smp', 'maximumActiveSkeletons'): 30, ('smp', 'budgetMs'): 3.5},
                     textures=(2048, 2048, [])),
    'Ultra': dict(shaders={}, nr=True, fg=True, physics={}),
    '4K': dict(shaders={('Upscaling', 'qualityMode'): 3, **LIGHTER}, nr=False, fg=True, physics={},
               textures=(4096, 2048, [])),
}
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


# Bottled Shaders only saves values that differ from its defaults, so a key may be absent from the file: look in the DLL.
KNOWN = (ROOT / 'mods/Bottled Shaders/SKSE/Plugins/CommunityShaders.dll').read_bytes()


def set_json(path, values):
    data = json.loads(path.read_text('utf-8-sig'))
    for (section, key), value in values.items():
        if f'{key}'.encode() not in KNOWN and key not in data.get(section, {}):
            sys.exit(f'{path.name}: {section}/{key} is unknown; check the mod was not updated')
        data.setdefault(section, {})[key] = value
    return json.dumps(data, indent=4, ensure_ascii=False) + '\n'


def theo(text, nr, fg):
    if nr and fg:
        return text
    text = text if nr else sub_one(text, r'^(NeuralRenderingEnabled[ ]*=[ ]*)[^\r\n]*', 'false', 'NeuralRenderingEnabled')
    if re.search(r'^\[FrameGeneration\]', text, re.M):
        sys.exit('TheosRenderPipeline.User.ini now has [FrameGeneration]; update this script')
    return text if fg else text.rstrip() + '\r\n\r\n[FrameGeneration]\r\nEnabled = false\r\n'


def downscaler(colour, other, rules):
    kinds = ('Diffuse', 'Normal', 'Parallax', 'Material', 'Glow', 'Mask')
    lines = ['[General]', 'Enabled=1', 'LogLevel=2', 'TrackUsedFolders=0', 'VramThreshold=0', '', '[Textures]']
    lines += [f'{k}={colour if k == "Diffuse" else other}' for k in kinds] + ['', '[Folders]']
    lines += [f'{k}={v}' for k, v in FULL_SIZE + rules]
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


def mod_name(option):
    return f'Zenderal - INI {option}'


def with_options(text, ticked=None, drop=()):
    names = [mod_name(o) for o in OPTIONS]
    lines = ['-' + l[1:] if l.startswith('+') and l[1:] in drop else l
             for l in text.split('\r\n') if l[1:] not in (*names, OLD_MOD)]
    at = [i for i, l in enumerate(lines) if l[1:] == DOWNSCALER]
    settings = [i for i, l in enumerate(lines) if l == '+' + SRC_MOD.name]
    if len(at) != 1 or len(settings) != 1 or at[0] > settings[0]:
        sys.exit('modlist.txt: need one Texture Downscaler entry above an enabled Zenderal - Settings')
    if ticked:
        lines[at[0]] = '+' + DOWNSCALER
    lines[at[0]:at[0]] = [('+' if n == ticked else '-') + n for n in names]
    return '\r\n'.join(lines)


def option_files(option, o):
    mod, plug = ROOT / 'mods' / mod_name(option), Path('SKSE/Plugins')
    out = {mod / 'meta.ini': '[General]\r\ngameName=EnderalSE\r\nmodid=0\r\nversion=1.0.0\r\n'
           'comments=Generated by zenderal-patches src/PerformanceProfile/tools/01. Tick only one INI option.\r\n'}
    for path, values in ((plug / 'CommunityShaders/SettingsUser.json', o['shaders']),
                         (plug / 'hdtSkinnedMeshConfigs/userConfigs.json', o['physics'])):
        out[mod / path] = set_json(SRC_MOD / path, values) if values else read(SRC_MOD / path)
    render = plug / 'TheosRenderPipeline.User.ini'
    out[mod / render] = theo(read(SRC_MOD / render), o['nr'], o['fg'])
    if 'textures' in o:
        out[mod / plug / 'TextureDownscaler.ini'] = downscaler(*o['textures'])
    return out


def build():
    ultra = read(SRC_PROFILE / 'modlist.txt')
    drop_mods, drop_plugins = unshipped(ultra)
    out = {SRC_PROFILE / 'modlist.txt': with_options(ultra)}
    for option, o in OPTIONS.items():
        out.update(option_files(option, o))
    for name in ('archives.txt', 'initweaks.ini', 'lockedorder.txt', 'savepath.ini', 'settings.ini'):
        out[DST_PROFILE / name] = read(SRC_PROFILE / name)
    out[DST_PROFILE / 'modlist.txt'] = with_options(ultra, mod_name('Performance'), drop_mods)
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
    if stale and 'ModOrganizer.exe' in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        sys.exit('Close Mod Organizer first: it would overwrite the mod lists')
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
