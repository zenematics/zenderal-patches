"""Voice Zen, First of the Unsent, from the curator's own recordings (curator 2026-12-04: "voiced by me").

The sheet is dialogue/zen-lines.csv (zen.py writes it with the plugin: recording name = the INFO's EditorID, its
text, a direction and when it plays). Record each line as <file>.wav / .mp3 (any rate, mono or stereo) and run

    python src/Necromancers/tools/07-install-zen-voice.py --src "<folder of ZNC_Zen_Intro_1.wav ...>"
        [--only ZNC_Zen_Intro_1,ZNC_Zen_Final_1]   just these recordings
        [--boost-db 6]                             raise each line's speech level this much (default 6: the
                                                   curator's "double the volume", 2026-12-05; 0 = as recorded)
        [--silent]                                 a line with no recording and no installed .fuz gets a silent .fuz
                                                   of its reading time, so its subtitle stays up
        [--target <MO2 mod folder>]                default <modlistRoot>/mods/Zenderal - Necromancers
    python src/Necromancers/tools/07-install-zen-voice.py --lines   # the sheet, for the recording session
    python src/Necromancers/tools/07-install-zen-voice.py --final-sound [--target ...]
        his last words as a plain .wav (Sound/FX/Zenderal/Necromancers/ZenFinal.wav) from the installed .fuz: the
        dialogue line is never voiced in bleedout (it begins and ends at once), so his defeat plays this instead
        (2026-12-07). Written after every install that includes ZNC_Zen_Final_1.

Each line becomes a .fuz with Fog Wood's pipeline (src/FogWood/tools/03-install-rogue-voice.py, imported: the
recording to 44.1 kHz mono, LipGenerator with the record's exact text, xwmaencode, LIPFuzer) at

    <target>\\Sound\\Voice\\Zenderal - Necromancers.esp\\ZNC_ZenVoice\\<quest>_<topic>_<00 + INFO ID>_1.fuz

(quest and topic cut only when together they pass 25 characters: arch-docs/workspace/voice-files.md). Zen has his own
voice type (no Traits template); his Echoes take his voice type through theirs but say nothing (every line asks
GetIsID Zen). Audio is not committed. Rerun after zen.py changes a line's text: the lip sync is generated from it.

Loudness (2026-12-05, "he's too quiet"): the recordings peak near full scale, so each line's gain is the one that
raises its speech RMS (samples above 1%) by --boost-db through a lookahead peak limiter (ceiling -1.5 dBFS, gain
ramps 2 x 3 ms: longer ramps held whole syllables down and reached only +4 dB, shorter ones would distort a low
voice), capped at MAX_GAIN 3x: the three short shouts with one hard peak then reach +5 to +6 dB, not 13 dB of
limiting. The xWMA is decoded back and asserted to stay under full scale. The first install (gain 1.0) was too quiet.
"""
import argparse
import csv
import glob
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP_DIR = os.path.join(ROOT, 'src', 'Necromancers', 'NecromancersESP')
SHEET = os.path.join(ROOT, 'src', 'Necromancers', 'dialogue', 'zen-lines.csv')
PLUGIN = 'Zenderal - Necromancers.esp'
VOICE = 'ZNC_ZenVoice'          # zen.ID_VOICE's EditorID
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
CEILING = 10 ** (-1.5 / 20)     # the limiter's ceiling; xWMA's overshoot is checked on the decoded file
RADIUS = 0.003                  # s: the limiter's gain reaches a peak's need this long before it, recovers as long
MAX_GAIN = 3.0                  # no line is raised more than this, whatever --boost-db asks
FINAL_LINE = 'ZNC_Zen_Final_1'  # his last words: also written as a plain sound (final_sound)
FINAL_SOUND = os.path.join('Sound', 'FX', 'Zenderal', 'Necromancers', 'ZenFinal.wav')   # = zen.py FINAL_SOUND_FILE


def fogwood_voice():
    """Fog Wood's .fuz pipeline (decode, lip, xWMA, fuze, file name): one implementation for every voice tool."""
    path = os.path.join(ROOT, 'src', 'FogWood', 'tools', '03-install-rogue-voice.py')
    spec = importlib.util.spec_from_file_location('zfw_voice', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def running_min(a, r):
    """min of a[i-r .. i+r] for every i (van Herk / Gil-Werman; the music installer's)."""
    w = 2 * r + 1
    pad = np.concatenate([np.full(r, np.inf), a, np.full(r + w, np.inf)])
    pad = pad[:len(pad) // w * w].reshape(-1, w)
    pre = np.minimum.accumulate(pad, axis=1).ravel()
    suf = np.minimum.accumulate(pad[:, ::-1], axis=1)[:, ::-1].ravel()
    j = np.arange(len(a))
    return np.minimum(suf[j], pre[j + w - 1])


def moving_avg(a, r):
    """mean of a[i-r .. i+r] for every i (edges repeated)."""
    c = np.concatenate([[0.0], np.cumsum(np.pad(a, r, mode='edge'))])
    return (c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)


def limited(data, gain, rate):
    """data x gain through a lookahead peak limiter: each sample's needed gain, its minimum over RADIUS either side,
    averaged over the same radius, so no sample passes CEILING and the gain moves in ramps. -> (audio, deepest dB)."""
    x = data.astype(np.float64) * gain
    r = int(RADIUS * rate)
    g = moving_avg(running_min(np.minimum(1.0, CEILING / np.maximum(np.abs(x), 1e-12)), r), r)
    y = x * g
    assert float(np.abs(y).max()) <= CEILING + 1e-9
    return y, 20 * np.log10(float(g.min()))


def louder(data, boost_db, rate, max_gain=MAX_GAIN):
    """The gain (1 .. max_gain) whose limited result has speech RMS boost_db above the recording's.
    -> (audio float32, gain, raise in dB, deepest limiting in dB)."""
    d = data.astype(np.float64)
    speech = np.abs(d) > 0.01
    assert speech.any(), 'nothing above -40 dB'
    base = (d[speech] ** 2).mean()

    def raise_db(gain):
        y, deep = limited(d, gain, rate)
        return 10 * np.log10((y[speech] ** 2).mean() / base), y, deep

    lo, hi = 1.0, max_gain
    if raise_db(hi)[0] <= boost_db:
        lo = hi
    else:
        for _ in range(24):                       # raise_db grows with the gain: bisect
            mid = (lo + hi) / 2
            if raise_db(mid)[0] < boost_db:
                lo = mid
            else:
                hi = mid
    up, y, deep = raise_db(lo)
    return y.astype(np.float32), lo, up, deep


def decoded_full_scale(xwm, work, exe):
    """samples of the decoded xWMA at full scale (xwmaencode decodes .xwm -> .wav)."""
    import subprocess, wave
    back = os.path.join(work, os.path.basename(xwm) + '.back.wav')
    subprocess.run([exe, xwm, back], capture_output=True, check=True)
    w = wave.open(back, 'rb')
    assert w.getsampwidth() == 2, back
    pcm = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2')
    w.close()
    return int((np.abs(pcm.astype(np.int32)) >= 32767).sum())


def final_sound(target, fw, infos):
    """His last words as a plain sound (zen.py ID_FINAL_SNDR plays FINAL_SOUND): said in bleedout, the dialogue line
    begins and ends in the same second with no voice (20:16 log, 2026-12-05: every other line ends after its length),
    so ZNC_ZenScript.Defeat plays this when the line's End comes at once. Decoded from the installed .fuz's xWMA, so it
    is the same take at the same loudness. -> the .wav's path."""
    quest, topic, local, _ = infos[FINAL_LINE]
    fuz = os.path.join(target, 'Sound', 'Voice', PLUGIN, VOICE, fw.voice_name(quest, topic, local, 1) + '.fuz')
    assert os.path.isfile(fuz), 'no installed %s: install the line first' % fuz
    b = open(fuz, 'rb').read()
    assert b[:4] == b'FUZE', fuz
    lip = int.from_bytes(b[8:12], 'little')
    xwm = b[12 + lip:]
    assert xwm[:4] == b'RIFF' and xwm[8:12] == b'XWMA', fuz
    work = tempfile.mkdtemp(prefix='zen_final_')
    src = os.path.join(work, 'final.xwm')
    with open(src, 'wb') as fh:
        fh.write(xwm)
    import subprocess, wave
    wav = os.path.join(work, 'final.wav')
    subprocess.run([fw.XWMAENCODE, src, wav], capture_output=True, check=True)
    w = wave.open(wav, 'rb')
    secs = w.getnframes() / float(w.getframerate())
    shape = (w.getnchannels(), w.getsampwidth(), w.getframerate())
    w.close()
    assert secs > 3.0 and shape[1] == 2, (secs, shape)
    dst = os.path.join(target, FINAL_SOUND)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(wav, dst)
    shutil.rmtree(work, ignore_errors=True)
    print('%s: %.1f s, %d ch, %d Hz -> %s' % (FINAL_LINE, secs, shape[0], shape[2], dst))
    return dst


def load(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def plugin_lines():
    """INFO EditorID -> (quest EditorID, topic EditorID, local ID, {response number: text})."""
    quests = {}
    for f in glob.glob(os.path.join(ESP_DIR, 'Quests', '*.yaml')) + glob.glob(os.path.join(ESP_DIR, 'Quests', '*', 'RecordData.yaml')):
        q = load(f)
        quests[q['FormKey']] = q['EditorID']
    voice = [load(f)['EditorID'] for f in glob.glob(os.path.join(ESP_DIR, 'VoiceTypes', '*.yaml'))]
    assert VOICE in voice, 'no voice type %s in the plugin' % VOICE
    infos = {}
    for d in glob.glob(os.path.join(ESP_DIR, 'DialogTopics', '*')):
        topic = load(os.path.join(d, 'RecordData.yaml'))
        for r in glob.glob(os.path.join(d, 'Responses', '*.yaml')):
            info = load(r)
            texts = {resp['ResponseNumber']: resp['Text']['Value'] for resp in info.get('Responses') or []}
            infos[info['EditorID']] = (quests[topic['Quest']], topic['EditorID'],
                                       int(info['FormKey'].split(':')[0], 16), texts)
    return infos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', help='folder with <recording name>.wav / .mp3')
    ap.add_argument('--only', help='comma-separated recording names')
    ap.add_argument('--boost-db', type=float, default=6.0)
    ap.add_argument('--silent', action='store_true')
    ap.add_argument('--lines', action='store_true', help='print the sheet and stop')
    ap.add_argument('--final-sound', action='store_true',
                    help='only write his last words as a plain sound from the installed .fuz (final_sound)')
    ap.add_argument('--target', default=os.path.join(TOOLS['modlistRoot'], 'mods', 'Zenderal - Necromancers'))
    args = ap.parse_args()
    sheet = list(csv.DictReader(io.open(SHEET, encoding='utf-8-sig')))
    if args.lines:
        for r in sheet:
            print('%-22s [%s] %s\n%24s(%s; %s)' % (r['file'], r['kind'], r['text'], '', r['direction'], r['when']))
        return
    if args.final_sound:
        final_sound(args.target, fogwood_voice(), plugin_lines())
        return
    assert args.src or args.silent, '--src (recordings) or --silent is required'
    fw = fogwood_voice()
    for exe in (fw.LIPGEN, fw.LIPFUZER, fw.XWMAENCODE):
        assert os.path.isfile(exe), 'missing ' + exe
    assert os.path.isfile(os.path.join(args.target, PLUGIN)), 'no %s in %s' % (PLUGIN, args.target)

    infos = plugin_lines()
    by_name = {r['file']: r for r in sheet}
    assert set(by_name) == set(infos), 'sheet and plugin differ: %s' % sorted(set(by_name) ^ set(infos))
    recordings = {}
    for f in sorted(os.listdir(args.src)) if args.src else []:
        stem, ext = os.path.splitext(f)
        if ext.lower() in fw.SOURCE_EXTS:
            assert stem not in recordings, 'two recordings named %s' % stem
            recordings[stem] = os.path.join(args.src, f)
    unknown = sorted(set(recordings) - set(by_name))
    assert not unknown, 'recordings not in zen-lines.csv (renamed?): %s' % unknown
    wanted = set(args.only.split(',')) if args.only else None
    if wanted:
        assert args.silent or wanted <= set(recordings), 'no recording for %s' % sorted(wanted - set(recordings))
        recordings = {k: v for k, v in recordings.items() if k in wanted}

    out_dir = os.path.join(args.target, 'Sound', 'Voice', PLUGIN, VOICE)
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix='zen_voice_')
    jobs = list(recordings.items())
    if args.silent:
        jobs += [(n, None) for n in sorted(by_name) if n not in recordings and (not wanted or n in wanted)]
    done, silenced = 0, []
    for name, src in jobs:
        quest, topic, local, texts = infos[name]
        assert list(texts) == [1], '%s: one response expected, got %s' % (name, sorted(texts))
        text = texts[1]
        assert text == by_name[name]['text'], '%s: text differs between plugin and sheet:\n  %r\n  %r' % (
            name, text, by_name[name]['text'])
        assert '%06X' % local == by_name[name]['info'], name
        dst = os.path.join(out_dir, fw.voice_name(quest, topic, local, 1) + '.fuz')
        if src is None:
            if os.path.isfile(dst):
                continue                                  # --silent never replaces an installed line
            data = np.zeros(int((0.6 + 0.07 * len(text)) * fw.RATE), dtype=np.float32)   # the reading time
            silenced.append(name)
        else:
            wav = src if src.lower().endswith('.wav') else fw.decode_to_wav(src, os.path.join(work, name + '_src.wav'))
            data, _ = fw.load_wav_mono_44k(wav)
            assert len(data) > fw.RATE * 0.2, '%s: %.2f s of audio' % (name, len(data) / float(fw.RATE))
            data, gain, up, deep = louder(data, args.boost_db, fw.RATE)
            level = 'x%.2f, speech +%.1f dB, limiter %.1f dB' % (gain, up, deep)
        fuz = fw.build_fuz(work, name, data, text)
        if src is not None:
            full = decoded_full_scale(os.path.join(work, name, name + '.xwm'), work, fw.XWMAENCODE)
            assert full == 0, '%s: %d decoded samples at full scale (lower CEILING)' % (name, full)
        else:
            level = 'silent'
        shutil.copyfile(fuz, dst)
        print('%-22s %5.1f s  %-40s -> %s' % (name, len(data) / float(fw.RATE), level, os.path.basename(dst)))
        done += 1
    shutil.rmtree(work, ignore_errors=True)
    print('\n%d lines installed into %s (%d silent placeholders)' % (done, out_dir, len(silenced)))
    if FINAL_LINE in dict(jobs) and FINAL_LINE not in silenced:
        final_sound(args.target, fw, infos)
    missing = sorted(n for n in by_name if not os.path.isfile(os.path.join(
        out_dir, fw.voice_name(infos[n][0], infos[n][1], infos[n][2], 1) + '.fuz')))
    if missing:
        print('%d lines have no .fuz (subtitle flashes by): %s' % (len(missing), ', '.join(missing)))


if __name__ == '__main__':
    sys.exit(main())
