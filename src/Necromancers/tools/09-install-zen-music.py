"""Zen's boss music (curator 2026-12-05: "can you make the boss music this. Stage 1 is the build up Stage 2 gets intense
Stage 3 build up again Stage 4 Intense"): Synthezx's "Broken Spirit" (Motion Array, the curator's licence: the audio is
never committed), cut into four loops and a finale and encoded with the Creation Kit's xwmaencode (Enderal's own music
is xWMA; 48 kHz stereo, 192 kbps) into

    <target>\\Music\\Zenderal\\Necromancers\\ZNC_ZenStage1..4.xwm, ZNC_ZenFinale.xwm

which zen.py's music tracks name (MUSIC). Run

    python src/Necromancers/tools/09-install-zen-music.py --src "<MA_Synthezx_Broken Spirit.wav>"
        [--target <MO2 mod folder>]   default <modlistRoot>/mods/Zenderal - Necromancers
        [--buildup-db 3.5]            the build-ups (stages 1 and 3: the track before bar 32) over the source
        [--intense-db 7.0]            the intense part (stages 2 and 4 and the finale: bar 32 on) over the source

The first build took -2.5 dB to sit at Enderal's battle music (Prophet / Bloodthirst's loudest-quarter RMS -15.3 /
-15.2 dBFS); the curator then: "music is too quiet needs to be double the volume I think", so +6 dB on that. A plain
+3.5 dB into the peak limiter did it for the build-ups only: the intense loops, mastered near full scale, came out
2 dB louder, and the track's own ~5 dB rise from build-up to intense shrank to ~1.5 dB (measured 2026-12-05). So the
two halves take their own gain (the step falls on bar 32's cut, which no loop crosses), then a soft clipper (softclip():
tanh over SOFT_KNEE) and the lookahead peak limiter (limit(): LIMIT_CEILING -2.5 dBFS, gain ramps over LIMIT_RADIUS
either side of each peak), over the whole track before it is cut, so they run on across every loop's seam. Loudest-
quarter RMS, first build -> now (decoded): stages 1/3 -19.3/-20.0 -> -13.6/-14.9, stages 2/4 -14.4/-14.5 -> -8.8 dBFS.

The track is 140 BPM: a bar is 1.7143 s and the bar lines fall at BAR0 + n x BAR (measured: a tempo comb on the
spectral flux, then the downbeat transients of bars 18, 32, 50 and 54). Its sections each end in one bar of reverb
tail before the next section's downbeat (bars 17, 31, 49, 53), so each loop runs from a section's downbeat to the next
section's and its wrap (tail -> downbeat) is the move the track itself makes:

    stage 1  build-up A   first note after the intro hit (~4.7 s) .. bar 18   (bar 17 = its tail)
    stage 2  intense      bar 32 .. bar 50                                    (bar 49 = its tail)
    stage 3  build-up B   bar 18 .. bar 32                                    (bar 31 = its tail)
    stage 4  intense      bar 32 .. bar 54, the climax bars 50-52 included    (bar 53 = its tail)
    finale   bar 53 (the tail) .. the end: the last hit, once, as he falls

Every cut is put CUT_LEAD before its downbeat's transient, which the script finds in the audio and asserts on the
grid (CUT_TOLERANCE). The music types cycle their one track (zen.py), so a loop's end is followed by its start;
whatever gap the engine leaves at a restart falls where the tail is quietest.
"""
import argparse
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
FOLDER = os.path.join('Music', 'Zenderal', 'Necromancers')

BPM = 140.0
BAR = 4 * 60.0 / BPM
BAR0 = 0.4166                   # bar 0's line (the intro hit's transient at 0.42 s)
CUT_LEAD = 0.004                # a cut sits this far before its downbeat's transient
CUT_TOLERANCE = 0.03            # a found transient further than this off the grid stops the script
FIRST_NOTE_AFTER = 4.0          # build-up A's first note: the first sound after the intro hit's silence (3.6-4.6 s)
SILENCE = 10 ** (-60 / 20)
FADE_IN = 0.003
FADE_OUT = 0.008
FINALE_FADE = 0.05
BITRATE = 192000
LENGTH = 97.29                  # the source, to catch a different file
LIMIT_CEILING = 10 ** (-2.5 / 20)  # -2.5 dBFS: xWMA's own overshoot stays under full scale (asserted on the decoded
#                                   files; at -1 dBFS one sample of stage 2 decoded at full scale, and with the soft
#                                   clipper 32 did at -1.5, 2 at -2)
LIMIT_RADIUS = 0.015            # s: the gain reaches a peak's need this long before it and recovers this long after
SOFT_KNEE = 0.6                 # samples past this bend smoothly (tanh) toward 1.0 before the limiter
SPLIT_BAR = 32                  # the intense part starts on this bar's cut (stage 3's end, stages 2 and 4's start)
SECTIONS = [                    # (file, start, end): a bar's downbeat, ('line', bar), 'first' or 'end'
    ('ZNC_ZenStage1', 'first', 18),
    ('ZNC_ZenStage2', 32, 50),
    ('ZNC_ZenStage3', 18, 32),
    ('ZNC_ZenStage4', 32, 54),
    ('ZNC_ZenFinale', ('line', 53), 'end'),   # a tail bar has no downbeat: its grid line
]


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
    """mean of a[i-r .. i+r] for every i (edges repeated)."""
    c = np.concatenate([[0.0], np.cumsum(np.pad(a, r, mode='edge'))])
    return (c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)


def limit(x, sr):
    """Lookahead peak limiter: the gain each sample needs to stay under LIMIT_CEILING, its minimum over LIMIT_RADIUS
    either side, then averaged over the same radius. Every sample averaged into a peak's gain had that peak in its
    minimum window, so no sample passes the ceiling, and the gain moves in ramps of 2 x LIMIT_RADIUS, not steps.
    Returns the limited audio and the deepest reduction in dB."""
    r = int(LIMIT_RADIUS * sr)
    need = np.minimum(1.0, LIMIT_CEILING / np.maximum(np.abs(x).max(axis=1), 1e-12))
    g = moving_avg(running_min(need, r), r)
    y = x * g[:, None]
    assert np.abs(y).max() <= LIMIT_CEILING + 1e-9, np.abs(y).max()
    return y, 20 * np.log10(g.min()), float((g < 0.999).mean())


def softclip(y, knee):
    """|y| past knee bent smoothly toward 1.0 (knee + (1 - knee) tanh((|y| - knee) / (1 - knee))); below it untouched."""
    a = np.abs(y)
    over = a > knee
    out = y.copy()
    out[over] = np.sign(y[over]) * (knee + (1 - knee) * np.tanh((a[over] - knee) / (1 - knee)))
    return out


def downbeat(x, sr, bar):
    """The sample where bar `bar`'s downbeat transient starts: in a window round its grid line, the first 1 ms frame
    louder than a tenth of the window's loudest."""
    line = BAR0 + bar * BAR
    a, z = int((line - 0.05) * sr), int((line + 0.1) * sr)
    m = np.abs(x[a:z]).max(axis=1)
    fr = sr // 1000
    peaks = np.array([m[i:i + fr].max() for i in range(0, len(m) - fr, fr)])
    i = int(np.argmax(peaks >= peaks.max() * 0.1))
    t = (a + i * fr) / sr
    assert abs(t - line) < CUT_TOLERANCE, f'bar {bar}: transient at {t:.3f} s, grid line {line:.3f} s'
    return a + i * fr


def first_note(x, sr):
    a = int(FIRST_NOTE_AFTER * sr)
    loud = np.nonzero(np.abs(x[a:]).max(axis=1) > SILENCE)[0]
    assert len(loud), 'no sound after the intro'
    return a + int(loud[0])


def cut(x, sr, start, end, audio):
    """The section's samples of `audio` (the gained, limited track); its cut points are found in `x` (the source)."""
    lead = int(CUT_LEAD * sr)
    if start == 'first':
        s = first_note(x, sr) - lead
    elif isinstance(start, tuple):
        s = int((BAR0 + start[1] * BAR) * sr)
    else:
        s = downbeat(x, sr, start) - lead
    e = len(x) if end == 'end' else downbeat(x, sr, end) - lead
    y = audio[s:e].copy()
    fi = int(FADE_IN * sr)
    y[:fi] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi)))[:, None]
    fo = int((FINALE_FADE if end == 'end' else FADE_OUT) * sr)
    y[-fo:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))[:, None]
    return y, s / sr, e / sr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', required=True, help='MA_Synthezx_Broken Spirit.wav (the full 1:37 version)')
    ap.add_argument('--target', default=os.path.join(TOOLS['modlistRoot'], 'mods', 'Zenderal - Necromancers'))
    ap.add_argument('--buildup-db', type=float, default=3.5)
    ap.add_argument('--intense-db', type=float, default=7.0)
    args = ap.parse_args()
    assert os.path.isfile(XWMAENCODE), XWMAENCODE
    assert os.path.isdir(args.target), args.target
    x, sr = read_wav(args.src)
    assert x.shape[1] == 2 and sr == 48000, (x.shape, sr)
    assert abs(len(x) / sr - LENGTH) < 0.05, f'{len(x) / sr:.2f} s: not the full Broken Spirit ({LENGTH} s)'
    split = downbeat(x, sr, SPLIT_BAR) - int(CUT_LEAD * sr)
    gain = np.full(len(x), 10 ** (args.buildup_db / 20))
    gain[split:] = 10 ** (args.intense_db / 20)
    pre = x * gain[:, None]
    bent = float((np.abs(pre) > SOFT_KNEE).mean())
    loud, depth, share = limit(softclip(pre, SOFT_KNEE), sr)
    print(f'build-ups {args.buildup_db:+.1f} dB, intense {args.intense_db:+.1f} dB from {split / sr:.3f} s; soft clip on '
          f'{bent * 100:.1f}% of samples; limiter: deepest {depth:.1f} dB, {share * 100:.1f}% of the track reduced')
    out_dir = os.path.join(args.target, FOLDER)
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix='zen_music_')
    try:
        for name, start, end in SECTIONS:
            y, t0, t1 = cut(x, sr, start, end, loud)
            peak = np.abs(y).max()
            wav = os.path.join(work, name + '.wav')
            xwm = os.path.join(work, name + '.xwm')
            write_wav16(wav, y, sr)
            r = subprocess.run([XWMAENCODE, '-b', str(BITRATE), wav, xwm], capture_output=True, text=True)
            assert r.returncode == 0 and os.path.isfile(xwm), (name, r.stdout[-500:], r.stderr[-500:])
            back = os.path.join(work, name + '.back.wav')
            subprocess.run([XWMAENCODE, xwm, back], capture_output=True, check=True)
            yb, srb = read_wav(back)
            assert srb == sr and abs(len(yb) - len(y)) < sr * 0.1, (name, srb, len(yb) / srb, len(y) / sr)
            clipped = int((np.abs(yb) >= 32767 / 32768).sum())
            assert clipped == 0, (name, clipped, 'decoded samples at full scale')
            m = yb.mean(axis=1)
            win = srb * 2
            dbs = np.sort([20 * np.log10(np.sqrt((m[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, len(m) - win, win)] or [-99.0])
            rms = float(np.mean(dbs[-max(1, len(dbs) // 4):]))
            shutil.copyfile(xwm, os.path.join(out_dir, name + '.xwm'))
            bars = (t1 - t0) / BAR
            print(f'{name}: {t0:6.3f}-{t1:6.3f} s ({t1 - t0:5.2f} s, {bars:5.2f} bars), peak {peak:.2f}, loudest-quarter RMS {rms:.1f} dBFS, '
                  f'{os.path.getsize(xwm) // 1024} KB, decoded {len(yb) / srb:.2f} s')
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('into', out_dir)


if __name__ == '__main__':
    sys.exit(main())
