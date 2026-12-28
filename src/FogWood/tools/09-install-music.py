r"""The Fog Wood's music (curator 2026-12-07: "add this as the normal wave music" - AuraSound's "Hidden Place", then "add this
as another song to cycle for normal waves" - AuraSound's "Bones"; "lets make the lightborn each have their own theme song" -
seven Synthezx pieces, Tyr's "Tension Bow" first; all Motion Array, the curator's licence: the audio is never committed).
Each whole track, its silent ends trimmed, brought to a loudest-quarter RMS target, soft-clipped and peak-limited
(Necromancers tools/09's chain: Enderal's own battle music sits at -15 dBFS and the curator wanted Zen's "double the
volume"), encoded with the Creation Kit's xwmaencode (Enderal's own music is xWMA; 48 kHz stereo, 192 kbps) into

    <target>\Music\Zenderal\FogWood\ZFW_LB_WaveMusic.xwm, ZFW_LB_WaveMusic2.xwm, ZFW_LB_WaveMusic3.xwm   the run (MUSC ZFW_LB_MusicWave cycles them)
    <target>\Music\Zenderal\FogWood\ZFW_LB_BossMusic.xwm                         Tyr (MUSC ZFW_LB_Music, over the run's)
    <target>\Music\Zenderal\FogWood\ZFW_LB_Music_<god>.xwm                       the other six (MUSC ZFW_LB_Music_<god>)

which tools/07's MUST records name; WHICH wav is whose is tools/07's THEMES / WAVE_WAVS (read here). A one-track type
cycles its track, so its end is followed by its start. Run

    python src/FogWood/tools/09-install-music.py --music-dir "<the folder holding the wavs>"
        [--only <xwm name> ...]        encode only these (default: all ten)
        [--target <MO2 mod folder>]    default <modlistRoot>/mods/Zenderal - Patch Collection (the Fog Wood's live copy)
        [--wave-db -12] [--boss-db -9.5]   loudest-quarter RMS targets, dBFS (Enderal's Bloodthirst / Prophet: -15.2 / -15.3;
                                           Zen's intense loops: -8.8, the level the curator approved)

(no -I: numpy is in the user site).
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
CK_TOOLS = os.path.join(os.path.dirname(os.path.dirname(TOOLS['papyrusCompiler'])), 'Tools')
XWMAENCODE = os.path.join(CK_TOOLS, 'Audio', 'xwmaencode.exe')
FOLDER = os.path.join('Music', 'Zenderal', 'FogWood')   # = tools/07 MUSIC_FOLDER


def lightborn_tool():
    """tools/07, for THEMES / WAVE_WAVS / theme_file / LB_WAVE_FILE(2): one table of which wav is whose."""
    spec = importlib.util.spec_from_file_location('build_lightborn', os.path.join(HERE, '07-build-lightborn.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

BITRATE = 192000
TRIM_DB = -60.0                 # the ends are cut where the track first/last rises above this
FADE_IN = 0.005
FADE_OUT = 0.05
LIMIT_CEILING = 10 ** (-2.5 / 20)   # -2.5 dBFS: xWMA's own overshoot stays under full scale (Necromancers tools/09, asserted on the decoded files)
LIMIT_RADIUS = 0.015            # s: the gain reaches a peak's need this long before it and recovers this long after
SOFT_KNEE = 0.6                 # samples past this bend smoothly (tanh) toward 1.0 before the limiter
RMS_WINDOW = 2.0                # s: loudest-quarter RMS = the mean of the loudest quarter of these windows


def read_wav(path):
    w = wave.open(path)
    n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    if sw == 2:
        v = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / (1 << 23)
    else:
        raise SystemExit(f'{path}: {sw * 8}-bit audio is not read here')
    return v.reshape(-1, ch), sr


def write_wav16(path, x, sr):
    """16-bit PCM with TPDF dither (xwmaencode reads 16-bit PCM)."""
    rng = np.random.default_rng(140)
    d = (rng.random(x.shape) - rng.random(x.shape)) / 32768
    q = np.clip(np.round((x + d) * 32767), -32768, 32767).astype('<i2')
    w = wave.open(path, 'wb')
    w.setnchannels(x.shape[1])
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(q.tobytes())
    w.close()


def running_min(a, r):
    """min of a[i-r .. i+r] for every i (van Herk / Gil-Werman on numpy blocks)."""
    w = 2 * r + 1
    pad = np.concatenate([np.full(r, np.inf), a, np.full(r + w, np.inf)])
    pad = pad[:len(pad) // w * w].reshape(-1, w)
    pre = np.minimum.accumulate(pad, axis=1).ravel()
    suf = np.minimum.accumulate(pad[:, ::-1], axis=1)[:, ::-1].ravel()
    j = np.arange(len(a))
    return np.minimum(suf[j], pre[j + w - 1])


def moving_avg(a, r):
    c = np.concatenate([[0.0], np.cumsum(np.pad(a, r, mode='edge'))])
    return (c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)


def limit(x, sr):
    """Lookahead peak limiter (Necromancers tools/09): no sample passes LIMIT_CEILING, the gain moves in ramps of 2 x LIMIT_RADIUS."""
    r = int(LIMIT_RADIUS * sr)
    need = np.minimum(1.0, LIMIT_CEILING / np.maximum(np.abs(x).max(axis=1), 1e-12))
    g = moving_avg(running_min(need, r), r)
    y = x * g[:, None]
    assert np.abs(y).max() <= LIMIT_CEILING + 1e-9, np.abs(y).max()
    return y, 20 * np.log10(g.min()), float((g < 0.999).mean())


def softclip(y, knee):
    a = np.abs(y)
    over = a > knee
    out = y.copy()
    out[over] = np.sign(y[over]) * (knee + (1 - knee) * np.tanh((a[over] - knee) / (1 - knee)))
    return out


def loudest_quarter_rms(x, sr):
    m = x.mean(axis=1)
    win = int(sr * RMS_WINDOW)
    dbs = np.sort([20 * np.log10(np.sqrt((m[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, len(m) - win, win)] or [-99.0])
    return float(np.mean(dbs[-max(1, len(dbs) // 4):]))


def trim(x, sr):
    """The track from its first to its last sample above TRIM_DB, with short fades: the cycle's restart has no silent gap."""
    loud = np.nonzero(np.abs(x).max(axis=1) > 10 ** (TRIM_DB / 20))[0]
    assert len(loud), 'silent file'
    s, e = int(loud[0]), int(loud[-1]) + 1
    y = x[s:e].copy()
    fi, fo = int(FADE_IN * sr), int(FADE_OUT * sr)
    y[:fi] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi)))[:, None]
    y[-fo:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))[:, None]
    return y, s / sr, (len(x) - e) / sr


def encode(name, src, target_db, out_dir, work):
    x, sr = read_wav(src)
    assert x.shape[1] == 2, (src, x.shape)
    y, cut_head, cut_tail = trim(x, sr)
    before = loudest_quarter_rms(y, sr)
    gain = 10 ** ((target_db - before) / 20)
    pre = y * gain
    bent = float((np.abs(pre) > SOFT_KNEE).mean())
    loud, depth, share = limit(softclip(pre, SOFT_KNEE), sr)
    wav = os.path.join(work, name + '.wav')
    xwm = os.path.join(work, name + '.xwm')
    write_wav16(wav, loud, sr)
    r = subprocess.run([XWMAENCODE, '-b', str(BITRATE), wav, xwm], capture_output=True, text=True)
    assert r.returncode == 0 and os.path.isfile(xwm), (name, r.stdout[-500:], r.stderr[-500:])
    back = os.path.join(work, name + '.back.wav')
    subprocess.run([XWMAENCODE, xwm, back], capture_output=True, check=True)
    yb, srb = read_wav(back)
    assert srb == sr and abs(len(yb) - len(loud)) < sr * 0.1, (name, srb, len(yb) / srb, len(loud) / sr)
    clipped = int((np.abs(yb) >= 32767 / 32768).sum())
    assert clipped == 0, (name, clipped, 'decoded samples at full scale')
    after = loudest_quarter_rms(yb, srb)
    dest = os.path.join(out_dir, name)
    shutil.copyfile(xwm, dest)
    print(f'{name}: {os.path.basename(src)} {len(x) / sr:.1f} s -> {len(loud) / sr:.1f} s (trimmed {cut_head:.2f} s head, {cut_tail:.2f} s tail), '
          f'{sr} Hz; loudest-quarter RMS {before:.1f} -> {after:.1f} dBFS (target {target_db:.1f}, gain {20 * np.log10(gain):+.1f} dB); '
          f'soft clip on {bent * 100:.2f}% of samples, limiter deepest {depth:.1f} dB on {share * 100:.1f}%; {os.path.getsize(xwm) // 1024} KB')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--music-dir', required=True, help="the folder holding the curator's wavs (tools/07 THEMES / WAVE_WAVS name them)")
    ap.add_argument('--only', nargs='*', default=None, help='xwm names to encode (default all)')
    ap.add_argument('--target', default=os.path.join(TOOLS['modlistRoot'], 'mods', 'Zenderal - Patch Collection'))
    ap.add_argument('--wave-db', type=float, default=-12.0)
    ap.add_argument('--boss-db', type=float, default=-9.5)
    args = ap.parse_args()
    assert os.path.isfile(XWMAENCODE), XWMAENCODE
    assert os.path.isdir(args.target), args.target
    assert os.path.isdir(args.music_dir), args.music_dir
    lb = lightborn_tool()
    jobs = [(wfile, wav, args.wave_db) for wfile, wav in zip(lb.LB_WAVE_FILES, lb.WAVE_WAVS)]
    jobs += [(lb.theme_file(key), wav, args.boss_db) for key, wav in lb.THEMES.items()]
    assert len({j[0] for j in jobs}) == len(jobs), 'two tracks on one file'
    if args.only:
        missing = set(args.only) - {j[0] for j in jobs}
        assert not missing, missing
        jobs = [j for j in jobs if j[0] in args.only]
    for name, wav, _ in jobs:
        assert os.path.isfile(os.path.join(args.music_dir, wav)), (name, wav)
    out_dir = os.path.join(args.target, FOLDER)
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix='fogwood_music_')
    try:
        for name, wav, db in jobs:
            encode(name, os.path.join(args.music_dir, wav), db, out_dir, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('%d files into %s' % (len(jobs), out_dir))
    return 0


if __name__ == '__main__':
    sys.exit(main())
