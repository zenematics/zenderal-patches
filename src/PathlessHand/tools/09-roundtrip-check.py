"""Round-trip check: rebuild PathlessHandESP with Spriggit, serialize the .esp back, and compare every record
semantically (lists sorted, flag notation, quoting and Mutagen's omitted defaults ignored). Exit 1 on a real loss.

    python 09-roundtrip-check.py <work dir>       (writes <work dir>/Zenderal - Pathless Hand.esp and <work dir>/rt/)
"""
import glob
import json
import os
import shutil
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP_DIR = os.path.normpath(os.path.join(HERE, '..', 'PathlessHandESP'))
PLUGIN = 'Zenderal - Pathless Hand.esp'
LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
IGNORED = {'MajorRecordFlagsRaw', 'SkyrimMajorRecordFlags', 'IsCompressed', 'Version2', 'MajorFlags'}
DEFAULTS = {'ComparisonValue': 0, 'Aggression': 'Unaggressive', 'Mood': 'Neutral', 'AggroRadiusBehavior': False,
            'Confidence': 'Cowardly', 'Rotation': (0.0, 0.0, 0.0), 'ActorID': 0, 'ID': 0, 'AliasID': 0,
            'StartPhase': 0, 'EndPhase': 0, 'Flags': [], 'Value': 0, 'Weight': 0, 'Index': 0,
            'MaleFemaleGender': 'Male', 'BaseCost': 0, 'TargetType': 'Self'}
EMPTY_TEXT = {'TargetLanguage': 'English', 'Value': ''}


def norm(x):
    if isinstance(x, dict):
        if x == EMPTY_TEXT:
            return None
        d = {k: norm(v) for k, v in x.items() if k not in IGNORED}
        return {k: v for k, v in d.items() if not (k in DEFAULTS and DEFAULTS[k] == v) and v not in ({}, None)}
    if isinstance(x, list):
        return sorted((norm(i) for i in x), key=lambda e: json.dumps(e, sort_keys=True, default=str))
    if isinstance(x, str):
        s = x.strip()
        try:
            if ',' in s:
                return tuple(round(float(p), 3) + 0.0 for p in s.split(','))
            return round(float(s), 3)
        except ValueError:
            return s
    if isinstance(x, int) and not isinstance(x, bool) and abs(x) > 2 ** 53:
        return x                       # a hex blob YAML read as an integer (a navmesh's NavmeshGrid): compare exactly
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return round(float(x), 3)
    return x


def load(path):
    return json.dumps(norm(yaml.load(open(path, encoding='utf-8'), Loader=LOADER) or {}), sort_keys=True,
                      default=str, indent=0).splitlines()


def main():
    work = sys.argv[1]
    cfg = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8'))
    cli = cfg['spriggitCli']
    os.makedirs(work, exist_ok=True)
    esp = os.path.join(work, PLUGIN)
    rt = os.path.join(work, 'rt')
    shutil.rmtree(rt, ignore_errors=True)
    for cmd in ([cli, 'deserialize', '--InputPath', ESP_DIR, '--OutputPath', esp],
                [cli, 'serialize', '--InputPath', esp, '--OutputPath', rt, '--GameRelease', 'EnderalSE',
                 '--PackageName', 'Spriggit.Yaml.Skyrim', '--PackageVersion', '0.40.0']):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print('\n'.join((r.stdout + r.stderr).splitlines()[-15:]))
            sys.exit(1)
    bad = []
    files = glob.glob(os.path.join(ESP_DIR, '**', '*.yaml'), recursive=True)
    for f in files:
        rel = os.path.relpath(f, ESP_DIR)
        g = os.path.join(rt, rel)
        if not os.path.exists(g):
            bad.append((rel, ['missing after the round trip']))
            continue
        a, b = load(f), load(g)
        if a != b:
            import difflib
            bad.append((rel, list(difflib.unified_diff(a, b, lineterm='', n=0))[2:12]))
    for rel, d in bad:
        print('DIFF', rel)
        print('\n'.join('   ' + ln for ln in d))
    print(f'{len(files)} files, {len(bad)} with real differences; plugin {os.path.getsize(esp)} bytes')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
