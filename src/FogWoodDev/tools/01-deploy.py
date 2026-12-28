"""Build and deploy the curator's personal Fog Wood Dev plugin (never shipped).

Deserializes src/FogWoodDev/FogWoodDevESP with the pinned Spriggit CLI straight into the MO2 mod
`Zenderal - Fog Wood Dev (testing)`, adds that mod to the Wabbajack Ignore list (Zenderal.compiler_settings) if it is
not there, and with --enable ticks the mod and its plugin in the Ultra profile (modlist.txt, plugins.txt, loadorder.txt;
refused while Mod Organizer is running, which rewrites those files on exit).

The plugin is one GLOB, ZFW_DevMode = 1. Zenderal - Fog Wood.esp's script (ZFW_ArenaQuest.DevMode) checks the plugin is
loaded and the global is 1; then the console does not end a run and god mode is not refused.

    python -I src/FogWoodDev/tools/01-deploy.py [--enable] [--profile Ultra]
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
YAML = os.path.join(ROOT, 'src', 'FogWoodDev', 'FogWoodDevESP')
MOD = 'Zenderal - Fog Wood Dev (testing)'
PLUGIN = 'Zenderal - Fog Wood Dev.esp'
AFTER_PLUGIN = 'Zenderal - Fog Wood.esp'
ABOVE_MOD = 'Zenderal - Patch Collection'
BS = chr(92)


def tools():
    with open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8') as f:
        return json.load(f)


def mo2_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ModOrganizer.exe'], capture_output=True, text=True).stdout
    return 'ModOrganizer.exe' in out


def deserialize(t):
    dest_dir = os.path.join(t['modsDir'], MOD)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, PLUGIN)
    cmd = [t['spriggitCli'], 'deserialize', '--InputPath', YAML, '--OutputPath', dest]
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(r.stdout[-1500:])
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit('spriggit deserialize failed (%d)' % r.returncode)
    assert os.path.isfile(dest) and os.path.getsize(dest) > 0, dest
    print('plugin written: %s (%d bytes)' % (dest, os.path.getsize(dest)))
    return dest


def ignore_rule(t):
    path = os.path.join(t['modlistRoot'], 'Zenderal.compiler_settings')
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    nl = '\r\n' if '\r\n' in text else '\n'
    settings = json.loads(text)
    known = 'mods' + BS + 'Zenderal - Testing Cheats'
    assert known in settings['Ignore'], 'known Ignore entry not found: the file format changed, look before editing'
    entry = 'mods' + BS + MOD
    if entry in settings['Ignore']:
        print('Ignore rule already present:', entry)
        return
    head = '  "Ignore": [' + nl
    assert text.count(head) == 1, 'Ignore array header not found once'
    new_line = '    "mods' + BS * 2 + MOD + '",' + nl
    text = text.replace(head, head + new_line)
    assert entry in json.loads(text)['Ignore'], 'the inserted rule did not parse back'
    open(path, 'wb').write(text.encode('utf-8'))
    print('Ignore rule added:', entry)


def _rw(path, fn):
    raw = open(path, 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    lines = fn(lines)
    open(path, 'wb').write(nl.join(lines).encode('utf-8'))


def enable(t, profile):
    if mo2_running():
        raise SystemExit('Mod Organizer is running: close it first (it rewrites the profile files on exit)')
    pdir = os.path.join(t['modlistRoot'], 'profiles', profile)
    assert os.path.isdir(pdir), pdir

    def modlist(lines):
        for i, l in enumerate(lines):
            if l[1:] == MOD:
                lines[i] = '+' + MOD
                print('modlist.txt: ticked')
                return lines
        idx = lines.index('+' + ABOVE_MOD)
        lines.insert(idx, '+' + MOD)          # higher priority than Patch Collection (a plugin only: position is cosmetic)
        print('modlist.txt: added above', ABOVE_MOD)
        return lines

    def plugins(lines):
        for i, l in enumerate(lines):
            if l.lstrip('*') == PLUGIN:
                lines[i] = '*' + PLUGIN
                print('plugins.txt: active')
                return lines
        idx = lines.index('*' + AFTER_PLUGIN)
        lines.insert(idx + 1, '*' + PLUGIN)
        print('plugins.txt: added after', AFTER_PLUGIN)
        return lines

    def loadorder(lines):
        if PLUGIN in lines:
            print('loadorder.txt: present')
            return lines
        idx = lines.index(AFTER_PLUGIN)
        lines.insert(idx + 1, PLUGIN)
        print('loadorder.txt: added after', AFTER_PLUGIN)
        return lines

    _rw(os.path.join(pdir, 'modlist.txt'), modlist)
    _rw(os.path.join(pdir, 'plugins.txt'), plugins)
    _rw(os.path.join(pdir, 'loadorder.txt'), loadorder)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--enable', action='store_true', help='tick the mod and plugin in the MO2 profile')
    ap.add_argument('--profile', default='Ultra')
    a = ap.parse_args()
    t = tools()
    deserialize(t)
    ignore_rule(t)
    if a.enable:
        enable(t, a.profile)


if __name__ == '__main__':
    main()
