"""Player voice (DBVO) for a Zenderal plugin's new dialogue choices, in the list's two player voices.

DBVO 2 (DBVO.dll 2.0.2.2) speaks the player's chosen line from a voice pack, and it looks the file up by the
line's TEXT, so a prompt we wrote is silent until each pack has a file for it. The list's two packs, and their
lookup rule, both measured 2026-12-04 against every dialogue choice in Enderal's own plugins
(reference/base/EnderalFS + Skyrim, 3,687 texts):

  gary  Sound\\DBVO\\KicEnderal_Final_Voice_Pack\\<XXH64 of the UTF-8 text, seed 0, upper hex>.fuz   (DBVO 2 pack)
        The male profile (male.json, current_pack). The audio that plays is VDBVO Enderal's (outranks the
        Nehrimese pack it re-voiced: same names, same .lip tracks, other audio). 3,286 Enderal choices hit with
        UTF-8, 0 with cp1252 (117 of 191 accented ones hit with UTF-8).
  mer   Sound\\DBVO\\FearTcbCiri\\<the text, spaces and <>:"/\\|?* as _>.fuz                     (DBVO 1.0 pack)
        The female profile (female.json, use_legacy_voice_over + legacy_pack). 3,153 Enderal choices hit.
        Accented letters stay (UTF-8 on disk).

Text replacement: male.json has resolve_alias_dialogue off (DBVO hashes the raw prompt, tokens and all),
female.json has it on (the on-screen text). A prompt with a <Global=...> token therefore gets one file under the
raw text and one per value the global can show (VALUES below), all the same recording. The spoken text drops the
token's parenthetical: "I need a scroll to the Penny. (<Global=PH_ScrollPrice> gold)" is recorded as
"I need a scroll to the Penny."

Usage:
    python tools/dbvo-player-lines.py sheet src/PathlessHand/PathlessHandESP [--out <csv>]
        every player choice, what to record, and whether each pack already has it
        (default out: src/<Patch>/dialogue/dbvo-player-lines.csv)
    python tools/dbvo-player-lines.py install src/PathlessHand/PathlessHandESP --voice gary --src <folder>
            --target "<modlistRoot>/mods/Zenderal - Pathless Hand" [--force] [--no-level] [--dry-run]
        <folder>/<file>.wav|.mp3 per line (the sheet's `file` column); lines the pack already has are skipped
        unless --force. Each recording is brought to the pack's median speech level (measured from 120 of its
        own lines), then LipGenerator (with the spoken text) + xwmaencode + LIPFuzer through
        src/FogWood/tools/03-install-rogue-voice.py, and copied under every name the line can be looked up by.
Audio is not committed.
"""
import argparse
import csv
import glob
import importlib.util
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
import xxhash

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MODS = os.path.join(TOOLS['modlistRoot'], 'mods')

PACKS = {
    'gary': dict(folder='KicEnderal_Final_Voice_Pack', kind='hash',
                 mods=('VDBVO Enderal', 'Nehrimese DBVO voicepack')),          # first = the copy that plays
    'mer': dict(folder='FearTcbCiri', kind='legacy',
                mods=('Ciri - Enderal Forgotten Stories', 'Ciri - Enderal Dialogue Fixes')),
}
LEGACY_BAD = set('<>:"/\\|?*')
TOKEN = re.compile(r'<(\w+)=([^>]+)>')


def fogwood():
    """The NPC voice pipeline (decode, read WAV, LipGenerator/xwmaencode/LIPFuzer): one implementation."""
    path = os.path.join(ROOT, 'src', 'FogWood', 'tools', '03-install-rogue-voice.py')
    spec = importlib.util.spec_from_file_location('zfw_voice', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- values a text-replacement token can show

def f32(x):
    return np.float32(x)


def ph_scroll_prices(esp_dir):
    """PH_JobsQuest: TReward[5] = (RankPay[rank] * TypePay[5]) as Int, price = Math.Floor(TReward[5] * 0.35 + 0.5),
    in Papyrus' 32-bit floats; RankPay / TypePay read from PH03_Jobs' properties."""
    q = glob.glob(os.path.join(esp_dir, 'Quests', 'PH03_Jobs - *.yaml'))
    assert len(q) == 1, q
    t = open(q[0], encoding='utf-8').read()

    def prop(name):
        m = re.search(r'Name: %s\n\s+Data:\n((?:\s+- [-0-9.]+\n)+)' % name, t)
        assert m, name
        return [float(v) for v in re.findall(r'- ([-0-9.]+)', m.group(1))]
    rank_pay, type_pay = prop('RankPay'), prop('TypePay')
    prices = set()
    for r in rank_pay:
        reward = int(f32(f32(r) * f32(type_pay[5])))
        prices.add(int(np.floor(f32(f32(f32(reward) * f32(0.35)) + f32(0.5)))))
    return sorted(prices)


VALUES = {('Global', 'PH_ScrollPrice'): ph_scroll_prices}


# ---------------------------------------------------------------- the plugin's player choices

PAT = [r"^%s:\n  TargetLanguage: English\n  Value: (.*)$",
       r"^%s:\n  TargetLanguage: English\n  Values:\n  - Language: English\n    String: (.*)$"]


def field(text, name):
    for p in PAT:
        m = re.search(p % name, text, re.M)
        if m:
            v = m.group(1).strip()
            if v.startswith("'"):
                v = v[1:-1].replace("''", "'")
            elif v.startswith('"'):
                v = json.loads(v)
            return v
    return None


def choices(esp_dir):
    """(recording name, raw prompt) for every player choice: each CUST topic's name, and a response's own
    prompt where it has one (that replaces the topic's name for that response)."""
    out = []
    for d in sorted(glob.glob(os.path.join(esp_dir, 'DialogTopics', '*'))):
        rd = open(os.path.join(d, 'RecordData.yaml'), encoding='utf-8').read()
        m = re.search(r'^SubtypeName: (\w+)', rd, re.M)
        if not m or m.group(1) != 'CUST':
            continue
        name = field(rd, 'Name')
        if name:
            out.append((re.search(r'^EditorID: (.*)$', rd, re.M).group(1), name))
        for r in sorted(glob.glob(os.path.join(d, 'Responses', '*.yaml'))):
            rt = open(r, encoding='utf-8').read()
            p = field(rt, 'Prompt')
            if p:
                out.append((re.search(r'^EditorID: (.*)$', rt, re.M).group(1), p))
    return out


def spoken(raw):
    """What the voice says: the prompt without a parenthetical that holds a token (a price in brackets)."""
    s = re.sub(r'\s*\([^)]*<\w+=[^>]+>[^)]*\)', '', raw).strip()
    if TOKEN.search(s):
        raise SystemExit('%r: a text-replacement token outside brackets needs a decision on what is said' % raw)
    return s


def lookup_texts(raw, esp_dir):
    """Every text DBVO may look the line up by: the raw prompt, and with resolve_alias_dialogue on, the
    on-screen text for each value a token can show."""
    texts = [raw]
    toks = TOKEN.findall(raw)
    if toks:
        assert len(toks) == 1, ('one token per prompt is handled', raw)
        key = toks[0]
        if key not in VALUES:
            raise SystemExit('%r: add the values of %s=%s to VALUES' % ((raw,) + key))
        for v in VALUES[key](esp_dir):
            texts.append(TOKEN.sub(str(v), raw))
    return texts


def file_name(pack, text):
    if PACKS[pack]['kind'] == 'hash':
        return xxhash.xxh64(text.encode('utf-8'), seed=0).hexdigest().upper()
    return ''.join('_' if (c in LEGACY_BAD or c == ' ') else c for c in text)


def pack_files(pack):
    have = set()
    for m in PACKS[pack]['mods']:
        d = os.path.join(MODS, m, 'Sound', 'DBVO', PACKS[pack]['folder'])
        assert os.path.isdir(d), d
        have |= {f[:-4].lower() for f in os.listdir(d) if f.lower().endswith('.fuz')}
    return have


def table(esp_dir):
    """One row per spoken line (choices with the same words share a recording)."""
    have = {p: pack_files(p) for p in PACKS}
    rows = {}
    for rec, raw in choices(esp_dir):
        say = spoken(raw)
        row = rows.setdefault(say, dict(file=rec, prompt=say, topics=[], texts=[]))
        row['topics'].append(rec)
        for t in lookup_texts(raw, esp_dir):
            if t not in row['texts']:
                row['texts'].append(t)
    for row in rows.values():
        for p in PACKS:
            names = [file_name(p, t) for t in row['texts']]
            row[p + '_names'] = names
            # "in pack" only when the pack has the line under its plain (raw) text and every variant
            row[p] = 'in pack' if all(n.lower() in have[p] for n in names) else 'record'
    return list(rows.values())


def default_out(esp_dir):
    patch = os.path.basename(os.path.dirname(os.path.abspath(esp_dir)))
    return os.path.join(ROOT, 'src', patch, 'dialogue', 'dbvo-player-lines.csv')


def cmd_sheet(args):
    rows = table(args.esp)
    out = args.out or default_out(args.esp)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(['file', 'prompt', 'gary', 'mer', 'topics', 'lookup_texts'])
        for r in rows:
            w.writerow([r['file'], r['prompt'], r['gary'], r['mer'], ' '.join(r['topics']), ' | '.join(r['texts'])])
    for p in PACKS:
        need = sum(r[p] == 'record' for r in rows)
        print('%-4s: %d of %d lines to record (%d files with variants)'
              % (p, need, len(rows), sum(len(r[p + '_names']) for r in rows if r[p] == 'record')))
    print('wrote', out)


# ---------------------------------------------------------------- level match and install

def xwm_of(fuz):
    d = open(fuz, 'rb').read()
    assert d[:4] == b'FUZE', fuz
    lip = struct.unpack('<I', d[8:12])[0]
    return d[12 + lip:]


def speech_rms(data, rate=44100):
    """RMS over the 50 ms frames that carry speech (above 10% of the loudest frame)."""
    n = int(rate * 0.05)
    frames = data[:len(data) // n * n].reshape(-1, n)
    if not len(frames):
        return 0.0
    r = np.sqrt((frames.astype(np.float64) ** 2).mean(axis=1))
    act = r[r > 0.1 * r.max()]
    return float(np.sqrt((act ** 2).mean())) if len(act) else 0.0


def pack_level(pack, ffmpeg, work, sample=120):
    d = os.path.join(MODS, PACKS[pack]['mods'][0], 'Sound', 'DBVO', PACKS[pack]['folder'])
    files = sorted(os.listdir(d))
    random.Random(0).shuffle(files)
    levels = []
    for f in files[:sample]:
        x = os.path.join(work, 'probe.xwm')
        open(x, 'wb').write(xwm_of(os.path.join(d, f)))
        p = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-i', x, '-f', 's16le', '-ac', '1',
                            '-ar', '44100', '-'], capture_output=True)
        assert p.returncode == 0, p.stderr
        levels.append(speech_rms(np.frombuffer(p.stdout, dtype='<i2').astype(np.float32) / 32768.0))
    return float(np.median(levels))


def cmd_install(args):
    fw = fogwood()
    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    for exe in (fw.LIPGEN, fw.LIPFUZER, fw.XWMAENCODE):
        assert os.path.isfile(exe), 'missing ' + exe
    assert os.path.isdir(args.target), args.target
    rows = table(args.esp)
    work = tempfile.mkdtemp(prefix='dbvo_player_')
    level = None if args.no_level else pack_level(args.voice, ffmpeg, work)
    if level:
        print('%s speech level: RMS %.4f (%.1f dBFS)' % (args.voice, level, 20 * np.log10(level)))
    out_dir = os.path.join(args.target, 'Sound', 'DBVO', PACKS[args.voice]['folder'])
    done = missing = 0
    for r in rows:
        if r[args.voice] == 'in pack' and not args.force:
            continue
        src = next((p for p in (os.path.join(args.src, r['file'] + e) for e in fw.SOURCE_EXTS) if os.path.isfile(p)), None)
        if not src:
            print('%-22s no recording (%s)' % (r['file'], r['prompt']))
            missing += 1
            continue
        wav = src if src.lower().endswith('.wav') else fw.decode_to_wav(src, os.path.join(work, r['file'] + '_src.wav'))
        data, _ = fw.load_wav_mono_44k(wav)
        gain = 1.0
        if level:
            have = speech_rms(data)
            gain = level / have if have else 1.0
            data = data * gain
            peak = float(np.abs(data).max())
            if peak > 0.99:                       # never clip: give up level rather than distort
                data *= 0.99 / peak
                gain *= 0.99 / peak
        names = r[args.voice + '_names']
        if args.dry_run:
            print('%-22s %s  gain %.2f -> %d file(s)' % (r['file'], os.path.basename(src), gain, len(names)))
            continue
        fuz = fw.build_fuz(work, r['file'], data, r['prompt'])
        os.makedirs(out_dir, exist_ok=True)
        for n in names:
            shutil.copyfile(fuz, os.path.join(out_dir, n + '.fuz'))
        print('%-22s %s  gain %.2f, %.1f s -> %s' % (r['file'], os.path.basename(src), gain, len(data) / 44100.0,
                                                  ', '.join(n + '.fuz' for n in names)))
        done += 1
    shutil.rmtree(work, ignore_errors=True)
    print('\n%d line(s) installed into %s, %d without a recording' % (done, out_dir, missing))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('sheet')
    s.add_argument('esp', help='the plugin\'s Spriggit folder, e.g. src/PathlessHand/PathlessHandESP')
    s.add_argument('--out')
    i = sub.add_parser('install')
    i.add_argument('esp')
    i.add_argument('--voice', required=True, choices=sorted(PACKS))
    i.add_argument('--src', required=True, help='folder with <file>.wav / .mp3 per line')
    i.add_argument('--target', required=True, help='the MO2 mod that ships the plugin')
    i.add_argument('--force', action='store_true', help='also lines the pack already has')
    i.add_argument('--no-level', action='store_true', help='keep the recording\'s own level')
    i.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    {'sheet': cmd_sheet, 'install': cmd_install}[args.cmd](args)


if __name__ == '__main__':
    main()
