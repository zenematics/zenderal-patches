"""Prophecy's mixed sound files (curator 2026-10-28), each played by the engine, not by Shatterveil's DLL (its
DLL-played sounds are silent on 1.7.104, see ShatterveilAE.md). Each is clips mixed at start times:
- the Veil Wyrm shout (ZP_Prophecy_VeilWyrmGlassImpactSD 0xAE0): two Motion Array clips from the curator's Music
  folder - the glass impact, and the whale starting under its tail (straight after the impact's 5.25 s, whose last
  ~2 s are under -30 dB, it came too late); and, from 2026-10-29, the curator's Glass-002 with the impact ("add
  this sound to Sorcery's wyrm shout, as an addition") - a 96 kHz clip, downsampled to the mix's 48 kHz;
- Blink Step's swoosh (ZP_Prophecy_BlinkStepSwooshSound): one Motion Array clip, converted only;
- The Hunt's howl (ZP_Prophecy_TheHuntHowlSound): one Motion Array clip, converted only;
Skyrim plays 16-bit PCM only; 24-bit clips are converted (top 16 bits, no dither). A clip at a whole multiple of the
first clip's rate is low-pass filtered (windowed sinc) and decimated to it. The .wavs are not committed (licensed
audio / another mod's); rerun this to rebuild them.

Usage: python 07-build-sounds.py [output mod dir]   (default: the Prophecy v3 MO2 mod)"""
import os, struct, sys
import numpy as np

MUSIC = os.path.join(os.path.expanduser('~'), 'Music')
# output (under the mod) -> [(clip, start in seconds)]. A clip without a folder is in the curator's Music folder.
# The impact is loud to ~3.0 s; the whale swells from ~0.6 s into its own clip
SOUNDS = {
    r'Sound\FX\ZenProphecy\ZP_VeilWyrmGlassImpact.wav': [('MA_GarnaVutka_Trailer_Glass_Impacts_09.wav', 0.0),
                                                        ('MA_SBProductions_WhaleCollection_Whale7.wav', 2.0),
                                                        ('Glass-002.wav', 0.0)],
    # Blink Step's swoosh (2026-10-29): one clip, only converted to 16-bit
    r'Sound\FX\ZenProphecy\ZP_BlinkStepSwoosh.wav': [('MA_Originals_FastSwooshTransitions_5.wav', 0.0)],
    # The Hunt's howl (2026-10-29): one clip, only converted to 16-bit
    r'Sound\FX\ZenProphecy\ZP_TheHuntHowl.wav': [('MA_Studiobell_WolfHowl_Version (2).wav', 0.0)],
    # Fan the Hammer's cast (2026-11-05): one clip, converted
    r'Sound\FX\ZenProphecy\ZP_FanTheHammerCast.wav': [('MA_SoundsByGFXSounds_RocketLauncherTargetAcquired_4.wav', 0.0)],
    # Wrath of the Lightborn's cast (2026-11-05): church bells, one clip, converted
    r'Sound\FX\ZenProphecy\ZP_WrathBells.wav': [('MA_SoundsByGFXSounds_ChurchBellsRinging_4.wav', 0.0)],
    # Twister / Tornado wind (2026-12-27, curator's five severe-twister clips, converted): one at random on each cast's
    # release, the first looping on the tornado itself
    r'Sound\FX\ZenProphecy\ZP_TwisterWind1.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_1.wav', 0.0, 1.3)],
    r'Sound\FX\ZenProphecy\ZP_TwisterWind2.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_2.wav', 0.0, 1.8)],
    r'Sound\FX\ZenProphecy\ZP_TwisterWind3.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_3.wav', 0.0, 1.7)],
    r'Sound\FX\ZenProphecy\ZP_TwisterWind4.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_4.wav', 0.0, 2.2)],
    r'Sound\FX\ZenProphecy\ZP_TwisterWind5.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_5.wav', 0.0, 1.2)],
    # the Tornado's loop (2026-12-27 18:35, curator: "use this for the Tornado sound as it persists"): a steady forest wind
    r'Sound\FX\ZenProphecy\ZP_TornadoWindLoop.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_Beison_Winter_Heavy_Wind_in_Forest_3.wav', 0.0)],
    # Tornado's release (20:20, curator: "add this sound when releasing Tornado (firing the spell) after charging the cast"):
    # the deep whoosh (1.5 s, 24-bit) laid over the first severe-twister wind clip, so the release keeps its wind
    r'Sound\FX\ZenProphecy\ZP_TornadoRelease.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_Negativist_SoftDeepWhooshes_3.wav', 0.0),
                                                    (r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Severe_Twister_Wind_1.wav', 0.0, 1.3)],
    # the wind spells' charge (20:25, curator: "have this sound play during the casting wrap up for the wind spells"): flag
    # flapping, its quiet first 4 s skipped, cut to a 6 s loop (LENGTH); the SNDR loops it while charging
    r'Sound\FX\ZenProphecy\ZP_WindCharge.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_Nataliya_Bermas_Flag_Flapping_01.wav', 0.0, 4.0)],
    # Storm Cloud's release (18:40, curator: "use this for the storm cloud after casting"): a thunderclap
    r'Sound\FX\ZenProphecy\ZP_StormThunder.wav': [(r'Zenderal Voiced\Zen FX\Storm\MA_Readsounds_Thunder_5.wav', 0.0)],
    # Gust's channel loop (18:50, curator: "mix this sound to the channel Gust spell"): a wind-and-whoosh clip, looped by the SNDR
    # 19:25 (curator: "needs to loop the wind, at the moment it comes and goes"): a steady 12 s bed of the forest wind, the
    # whoosh (its quiet first second skipped) laid over the start, cut and faded to loop (LENGTH)
    r'Sound\FX\ZenProphecy\ZP_GustWind.wav': [(r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_Beison_Winter_Heavy_Wind_in_Forest_3.wav', 0.0),
                                              (r'Zenderal Voiced\Zen FX\Twister & Tornado\MA_BBRealSound_Wind_And_Whoosh_Transition_4.wav', 0.0, 1.0)],
}
MOD = r'E:\Zenderal\mods\Zenderal - Prophecy v3 (Constellation)'
# outputs cut to a length (seconds), with 40 ms fades at both ends so they loop without a click
LENGTH = {r'Sound\FX\ZenProphecy\ZP_GustWind.wav': 12.0, r'Sound\FX\ZenProphecy\ZP_WindCharge.wav': 6.0}


def read(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'RIFF' and d[8:12] == b'WAVE', path
    i, fmt, data = 12, None, None
    while i < len(d) - 8:
        cid, sz = d[i:i + 4], struct.unpack_from('<I', d, i + 4)[0]
        if cid == b'fmt ':
            fmt = struct.unpack_from('<HHIIHH', d, i + 8)
        elif cid == b'data':
            data = d[i + 8:i + 8 + sz]
        i += 8 + sz + (sz & 1)
    tag, ch, sr, _, _, bits = fmt
    assert tag == 1 and bits in (16, 24), f'{path}: format {fmt}'
    if bits == 24:
        b = np.frombuffer(data[:len(data) // 3 * 3], dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        s = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        s = np.where(s & 0x800000, s - 0x1000000, s)
        s = np.clip(np.round(s / 256), -32768, 32767).astype(np.int16)
    else:
        s = np.frombuffer(data, dtype='<i2')
    return ch, sr, s


def decimate(ch, s, k):
    """Interleaved int16 at k x the rate -> float samples at the rate: 255-tap Hamming-windowed sinc low-pass at 0.45 of
    the new rate, then every k-th frame."""
    n = np.arange(255) - 127
    h = np.sinc(2 * 0.45 / k * n) * (2 * 0.45 / k) * np.hamming(255)
    h /= h.sum()
    x = s.reshape(-1, ch).astype(np.float64)
    y = np.stack([np.convolve(x[:, c], h, mode='same') for c in range(ch)], axis=1)[::k]
    return y.reshape(-1)


def build(out, clips):
    clips = [(c + (0.0,))[:3] for c in clips]   # (clip, start, skip): skip seconds of the clip's own head (19:25: the twister winds open with 1.5-2.4 s of silence)
    parts = [read(os.path.join(MUSIC, c)) for c, _, _ in clips]
    ch0, sr0 = parts[0][:2]
    for i, (ch, sr, s) in enumerate(parts):
        if ch == ch0 and sr != sr0 and sr % sr0 == 0:
            parts[i] = (ch, sr0, decimate(ch, s, sr // sr0))
            print(f'{clips[i][0]}: {sr} Hz -> {sr0} Hz')
    assert len({(ch, sr) for ch, sr, _ in parts}) == 1, 'clips differ in channels/rate'
    ch, sr = parts[0][:2]
    parts = [(c, r, s[int(round(skip * r)) * c:]) for (c, r, s), (_, _, skip) in zip(parts, clips)]
    starts = [int(round(t0 * sr)) * ch for _, t0, _ in clips]
    mix = np.zeros(max(st + len(s) for st, (_, _, s) in zip(starts, parts)), dtype=np.float64)
    for st, (_, _, s) in zip(starts, parts):
        mix[st:st + len(s)] += s
    rel = os.path.relpath(out, mod) if 'mod' in dir() else None
    key = next((k for k in LENGTH if out.replace('/', '\\').lower().endswith(k.lower())), None)
    if key:
        mix = mix[:int(LENGTH[key] * sr) * ch].copy()
        f = int(0.04 * sr) * ch
        ramp = np.repeat(np.linspace(0.0, 1.0, f // ch), ch)
        mix[:f] *= ramp; mix[-f:] *= ramp[::-1]
    peak = np.abs(mix).max()
    if peak > 32767:                    # overlap clipped: scale the whole mix down to just under full scale
        mix *= 32767 / peak
        print(f'mix peak {peak:.0f} > 32767: scaled by {32767 / peak:.3f}')
    pcm = np.round(mix).astype('<i2').tobytes()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    hdr = (b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVE' + b'fmt ' +
           struct.pack('<IHHIIHH', 16, 1, ch, sr, sr * ch * 2, ch * 2, 16) + b'data' + struct.pack('<I', len(pcm)))
    open(out, 'wb').write(hdr + pcm)
    print(f'{out}: ' + ', '.join(f'{os.path.basename(c)} at {t0:.2f} s' for c, t0, _ in clips) +
          f' = {len(mix) / ch / sr:.2f} s, {ch} ch {sr} Hz 16-bit')


# Ravenous Swarm's tell (2026-12-31 evening): the ghost-child laugh, converted only
SOUNDS[r'Sound\FX\ZenProphecy\ZP_SwarmTell.wav'] = [(r'Zenderal Voiced\Zen FX\Occult\Ghost laughter\Motionarray_Floraphonic_Young_Child_Ghost_Laughing_4.wav', 0.0)]
# Cursed Bond's tell: the haunting gasp, converted only
SOUNDS[r'Sound\FX\ZenProphecy\ZP_BondTell.wav'] = [(r'Zenderal Voiced\MA_Floraphonic_Haunting_Breath_Gasp_10.wav', 0.0)]
# Hands of the Grave's tell: ghost moans, converted only
SOUNDS[r'Sound\FX\ZenProphecy\ZP_HandsTell.wav'] = [(r'Zenderal Voiced\Zen FX\Occult\Ghost laughter\MA_Originals_ScaryGhostMoansAndScreams_5.wav', 0.0)]
# Wave of Subjugation's tell (as the hold begins): a horror hit, converted only
SOUNDS[r'Sound\FX\ZenProphecy\ZP_WaveTell.wav'] = [(r'Zenderal Voiced\Zen FX\Occult\Spell Whisper\Scary_Horror_Hits_10.wav', 0.0)]

# Seamless loops (2026-12-31 evening, the Soulglass orb's charge whisper): output -> (clip, body start, body end, crossfade seconds).
# The body [start, end) is cut out of the clip and its first `fade` seconds are crossfaded FROM the clip's next `fade` seconds after
# the end, so the loop's end runs straight into its start. Mono (the descriptor is a 3D mono output model), peak -1 dBFS. Incantation 03
# fades out from ~7 s, so the body ends at 7.5 s.
LOOPS = {
    r'Sound\FX\ZenProphecy\ZP_SoulglassWhisperLP.wav': (r'Zenderal Voiced\Zen FX\Occult\More whisper\MA_WOWSound_Whispery Voice Incantation 03.wav', 0.5, 7.5, 0.5),
}


def build_loop(out, spec):
    clip, a, b, fade = spec
    ch, sr, s = read(os.path.join(MUSIC, clip))
    x = s.reshape(-1, ch).astype(np.float64).mean(axis=1)          # mono
    a0, b0, f = int(round(a * sr)), int(round(b * sr)), int(round(fade * sr))
    assert b0 + f <= len(x), f'{clip}: the loop body + crossfade runs past the clip ({len(x) / sr:.2f} s)'
    body = x[a0:b0].copy(); t = np.linspace(0.0, 1.0, f)
    body[:f] = body[:f] * t + x[b0:b0 + f] * (1.0 - t)
    body *= 32767 * 10 ** (-1 / 20) / max(np.abs(body).max(), 1.0)      # -1 dBFS peak (17:40: louder)
    pcm = np.round(body).astype('<i2').tobytes()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    hdr = (b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVE' + b'fmt ' +
           struct.pack('<IHHIIHH', 16, 1, 1, sr, sr * 2, 2, 16) + b'data' + struct.pack('<I', len(pcm)))
    open(out, 'wb').write(hdr + pcm)
    seam = abs(body[-1] - body[0]) / 32767
    assert seam < 0.01, f'{out}: loop seam step {seam:.3f}'
    print(f'{out}: {os.path.basename(clip)} [{a:.1f}, {b:.1f}) s crossfaded {fade:.1f} s = {len(body) / sr:.2f} s loop, mono {sr} Hz 16-bit, seam {seam:.4f}')


def main():
    mod = sys.argv[1] if len(sys.argv) > 1 else MOD
    for out, clips in SOUNDS.items():
        build(os.path.join(mod, out), clips)
    for out, spec in LOOPS.items():
        build_loop(os.path.join(mod, out), spec)


if __name__ == '__main__':
    main()
