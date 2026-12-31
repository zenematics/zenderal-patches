"""Voice the Unsent's lore lines (build_lore.py; sheet dialogue/unsent-lines.csv, written by 13-build-lore.py).

The members speak with the eight bandit voice types of their Traits templates (build_lore.voice_types(): five male,
three female), so each line is recorded twice, a male and a female take (dialogue/recording/Unsent_male.txt and
Unsent_female.txt: the casting note, then every line with its file name, situation, direction and text;
build_lore.VOICES), named after the INFO:

    ZNC_Unsent_Idle01_M.wav   ZNC_Unsent_Idle01_F.wav      (.wav or .mp3, any rate, mono or stereo)

and the take goes into every voice type of that sex. A take named as the first sheet had it, with no suffix
(ZNC_Unsent_Idle01.wav: the curator recorded those male, 2026-12-06), is the male take. A take named for one voice type (ZNC_Unsent_Idle01_MaleBandit.wav)
replaces the sex's take for that voice type only.

    python src/Necromancers/tools/14-install-unsent-voice.py --src "<folder of takes>"
        [--only ZNC_Unsent_Idle01,ZNC_Unsent_Death02]  just these lines
        [--boost-db 6]                                 as 07-install-zen-voice.py (its limiter, imported)
        [--silent]                                     a line with no take and no installed .fuz gets a silent .fuz
                                                       of its reading time, so its subtitle stays up
        [--target <MO2 mod folder>]                    default <modlistRoot>/mods/Zenderal - Necromancers
    python src/Necromancers/tools/14-install-unsent-voice.py --lines  # the sheet, for the recording session

Files: <target>\\Sound\\Voice\\Zenderal - Necromancers.esp\\<voice type>\\<quest>_<topic>_<00 + INFO ID>_1.fuz, built by
Fog Wood's pipeline (LipGenerator with the record's exact text). Audio is not committed. Rerun after a text change.
"""
import argparse
import csv
import glob
import importlib.util
import io
import os
import shutil
import sys
import tempfile

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_lore  # noqa: E402
from common import PLUGIN, ROOT  # noqa: E402


def zen_voice():
    spec = importlib.util.spec_from_file_location('zen_voice', os.path.join(HERE, '07-install-zen-voice.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def plugin_lines():
    """INFO EditorID -> (quest EditorID, topic EditorID, local ID, text) for the lore quest's lines."""
    quest = load(glob.glob(os.path.join(ROOT, 'Quests', f'* - {build_lore.ID_QUEST:06X}_{PLUGIN}.yaml'))[0])
    out = {}
    for n in range(len(build_lore.TOPICS)):
        d = glob.glob(os.path.join(ROOT, 'DialogTopics', f'* - {build_lore.ID_TOPIC0 + n:06X}_{PLUGIN}'))[0]
        topic = load(os.path.join(d, 'RecordData.yaml'))
        assert topic['Quest'] == quest['FormKey']
        for r in glob.glob(os.path.join(d, 'Responses', '*.yaml')):
            info = load(r)
            if info['EditorID'] == build_lore.info_edid('LostHush'):
                continue                                   # the blank answer: no voice
            resp = info['Responses']
            assert len(resp) == 1 and resp[0]['ResponseNumber'] == 1, r
            out[info['EditorID']] = (quest['EditorID'], topic['EditorID'], int(info['FormKey'].split(':')[0], 16),
                                     resp[0]['Text']['Value'])
    return out


def main():
    zv = zen_voice()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', help='folder with <INFO>_M / _F / _<voice type> takes')
    ap.add_argument('--only', help='comma-separated INFO EditorIDs')
    ap.add_argument('--boost-db', type=float, default=6.0)
    ap.add_argument('--silent', action='store_true')
    ap.add_argument('--lines', action='store_true', help='print the sheet and stop')
    ap.add_argument('--target', default=os.path.join(zv.TOOLS['modlistRoot'], 'mods', 'Zenderal - Necromancers'))
    args = ap.parse_args()
    sheet = list(csv.DictReader(io.open(build_lore.SHEET, encoding='utf-8-sig')))
    if args.lines:
        for r in sheet:
            print('%-24s %-6s [%s] %s\n%26s(%s; %s)' % (r['file'], r['voice'], r['kind'], r['text'], '',
                                                       r['direction'], r['when']))
        return
    assert args.src or args.silent, '--src (takes) or --silent is required'
    fw = zv.fogwood_voice()
    for exe in (fw.LIPGEN, fw.LIPFUZER, fw.XWMAENCODE):
        assert os.path.isfile(exe), 'missing ' + exe
    assert os.path.isfile(os.path.join(args.target, PLUGIN)), 'no %s in %s' % (PLUGIN, args.target)

    infos = plugin_lines()
    by_name = {r['line']: r for r in sheet}
    assert len(sheet) == 2 * len(by_name), 'the sheet should have a male and a female take of every line'
    assert set(by_name) == set(infos), 'sheet and plugin differ: %s' % sorted(set(by_name) ^ set(infos))
    voices = build_lore.voice_types()                      # {FormKey: (EditorID, female)}
    print('voice types: ' + ', '.join(f'{e} ({"F" if f else "M"})' for e, f in sorted(voices.values())))
    takes = {}
    for f in sorted(os.listdir(args.src)) if args.src else []:
        stem, ext = os.path.splitext(f)
        if ext.lower() not in fw.SOURCE_EXTS:
            continue
        if stem in by_name:
            name, who = stem, 'M'                          # the first sheet's names (no suffix): recorded male
        else:
            whos = [w for w in ['M', 'F'] + [e for e, _ in voices.values()] if stem.endswith('_' + w)]
            assert whos, 'take for no voice type (name it <INFO>_M / _F / _<voice type>): ' + f
            who = max(whos, key=len)                       # VT_Female_Bandit_01 also ends in _01
            name = stem[:-len(who) - 1]
        assert name in by_name, 'take for no line in unsent-lines.csv (renamed?): ' + f
        assert (name, who) not in takes, 'two takes named ' + stem
        takes[(name, who)] = os.path.join(args.src, f)
    wanted = set(args.only.split(',')) if args.only else set(by_name)
    assert wanted <= set(by_name), sorted(wanted - set(by_name))

    work = tempfile.mkdtemp(prefix='unsent_voice_')
    built, done, silent = {}, 0, 0
    for name in sorted(wanted):
        quest, topic, local, text = infos[name]
        assert text == by_name[name]['text'], '%s: text differs between plugin and sheet' % name
        assert '%06X' % local == by_name[name]['info'], name
        for vfk, (vedid, female) in sorted(voices.items(), key=lambda kv: kv[1]):
            src = takes.get((name, vedid)) or takes.get((name, 'F' if female else 'M'))
            out_dir = os.path.join(args.target, 'Sound', 'Voice', PLUGIN, vedid)
            dst = os.path.join(out_dir, fw.voice_name(quest, topic, local, 1) + '.fuz')
            if src is None:
                if not args.silent or os.path.isfile(dst):
                    continue                               # --silent never replaces an installed line
            key = src or 'silent'
            if (name, key) not in built:
                stem = '%s_%d' % (name, len(built))
                if src is None:
                    data = np.zeros(int((0.6 + 0.07 * len(text)) * fw.RATE), dtype=np.float32)
                    level = 'silent'
                else:
                    wav = src if src.lower().endswith('.wav') else fw.decode_to_wav(src, os.path.join(work, stem + '_src.wav'))
                    data, _ = fw.load_wav_mono_44k(wav)
                    assert len(data) > fw.RATE * 0.2, '%s: %.2f s of audio' % (src, len(data) / float(fw.RATE))
                    data, gain, up, deep = zv.louder(data, args.boost_db, fw.RATE)
                    level = 'x%.2f, speech +%.1f dB, limiter %.1f dB' % (gain, up, deep)
                fuz = fw.build_fuz(work, stem, data, text)
                if src is not None:
                    full = zv.decoded_full_scale(os.path.join(work, stem, stem + '.xwm'), work, fw.XWMAENCODE)
                    assert full == 0, '%s: %d decoded samples at full scale' % (src, full)
                built[(name, key)] = (fuz, level, len(data) / float(fw.RATE))
            fuz, level, secs = built[(name, key)]
            os.makedirs(out_dir, exist_ok=True)
            shutil.copyfile(fuz, dst)
            done += 1
            silent += src is None
            print('%-22s %-22s %5.1f s  %s' % (name, vedid, secs, level))
    shutil.rmtree(work, ignore_errors=True)
    print('\n%d files installed (%d silent placeholders), %d lines x %d voice types' % (
        done, silent, len(wanted), len(voices)))
    missing = []
    for name in sorted(by_name):
        quest, topic, local, _ = infos[name]
        for vedid, _ in voices.values():
            if not os.path.isfile(os.path.join(args.target, 'Sound', 'Voice', PLUGIN, vedid,
                                               fw.voice_name(quest, topic, local, 1) + '.fuz')):
                missing.append(f'{name}/{vedid}')
    if missing:
        print('%d files missing (subtitle flashes by): %s' % (len(missing), ', '.join(missing[:12])))


if __name__ == '__main__':
    sys.exit(main())
