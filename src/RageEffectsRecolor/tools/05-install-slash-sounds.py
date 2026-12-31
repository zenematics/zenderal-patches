"""The Rage actions' sounds -> the curator's sword slashes (2026-12-08: "replace Rage sound effects with these slash
effects", 14 Motion Array / SB Productions clips in Music/Zen boss/Zen FX). A Dark Warrior's Tale plays one .wav per
action through its own sound descriptors (`_CDW_DarkWarrior*_SFX`, one SoundFiles entry each, stereo 16-bit from its
BSA); a loose file at the same path wins over the BSA, so no record is touched. Six of the fourteen, matched to each
original's length (a sound descriptor plays the file whole), converted 24-bit -> 16-bit (top 16 bits, as Prophecy's
tools/07), rate and channels kept (the originals are 44.1 / 48 kHz stereo), peak-normalised to the original's peak.
Written to Patch Collection and the standalone Rage Effects Recolor mod. Not committed (licensed audio).

Usage: python 05-install-slash-sounds.py [--modlist E:/Zenderal]"""
import argparse, io, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Prophecy', 'tools'))
import _bsa

CLIPS = os.path.join(os.path.expanduser('~'), 'Music', 'Zen boss', 'Zen FX')
PACK_BSA = os.path.join('mods', "A Dark Warrior's Tale", 'KittyClass_DarkWarrior.bsa')
OUT_MODS = ('Zenderal - Patch Collection', 'Zenderal - Rage Effects Recolor')
FOLDER = os.path.join('sound', 'fx', 'KittyClass_DarkWarrior')
# pack file (lower case, as the BSA lists it) -> clip number; lengths: the originals 1.15 / 1.32 / 1.55 / 1.69 / 1.98 /
# 2.93 s, the clips 1.16 / 1.40 / 1.60 / 1.68 / 1.88 / 2.92 s
MAP = {
    'darkwarriorbeamslashproj.wav': 2,            # Shadow Carve (forward)
    'darkwarriorbeamslash2proj.wav': 13,          # Shadowbringer (standing)
    'darkwarriorslashproj.wav': 3,                # Bloodletter (side)
    'darkwarriorflashproj.wav': 9,                # Soulrender (side; Sword9 since 2026-12-08 20:00, curator's pick, was 10)
    'darkwarriorpiercehazard.wav': 6,             # Dark Deluge (back)
    'darkwarriorbeamslashproj_upgraded.wav': 4,   # Heavenfall (sprint; Sword4 since 2026-12-08 19:45, curator's pick, was 8)
    # Heavenfall's second layer (curator 20:15: "also add this to Heavensfall on trigger"): the pack's LayerB descriptor 0008A4
    # is referenced by no record, so tools/02 puts it on Heavenfall's damage projectile 000878; a full file name = that clip
    'darkwarriorbeamslashproj_upgraded_layerb.wav': 'MA_Negativist_GoryKnifeImpacts_1.wav',
}


def read(data):
    assert data[:4] == b'RIFF' and data[8:12] == b'WAVE'
    i, fmt, pcm = 12, None, None
    while i < len(data) - 8:
        cid, sz = data[i:i + 4], struct.unpack_from('<I', data, i + 4)[0]
        if cid == b'fmt ':
            fmt = struct.unpack_from('<HHIIHH', data, i + 8)
        elif cid == b'data':
            pcm = data[i + 8:i + 8 + sz]
        i += 8 + sz + (sz & 1)
    tag, ch, sr, _, _, bits = fmt
    assert tag == 1 and bits in (16, 24), fmt
    if bits == 24:
        b = np.frombuffer(pcm[:len(pcm) // 3 * 3], dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        s = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        s = np.where(s & 0x800000, s - 0x1000000, s).astype(np.float64) / 256.0
    else:
        s = np.frombuffer(pcm, dtype='<i2').astype(np.float64)
    return ch, sr, s


def write(path, ch, sr, s):
    pcm = np.clip(np.round(s), -32768, 32767).astype('<i2').tobytes()
    hdr = b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVE' + b'fmt ' + struct.pack('<IHHIIHH', 16, 1, ch, sr, sr * ch * 2, ch * 2, 16)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(hdr + b'data' + struct.pack('<I', len(pcm)) + pcm)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default='E:/Zenderal')
    a = ap.parse_args()
    d, l = _bsa.listing(os.path.join(a.modlist, PACK_BSA))
    for name, num in MAP.items():
        key = [k for k in l if k.lower().endswith(name)]
        if key:
            och, osr, os_ = read(_bsa.read(d, l[key[0]]))
            opeak, out_name = np.abs(os_).max(), os.path.basename(key[0])
            was = f'was {och} ch {osr} Hz {len(os_) / och / osr:.2f} s, peak {opeak:.0f}'
        else:   # the LayerB file is named by its descriptor but missing from the BSA: full scale, as the pack's others peak
            opeak, was, out_name = 32767.0, 'no original in the BSA', name
        clip = num if isinstance(num, str) else f'MA_SBProductions_MedievalSwordSlashes_Sword{num}.wav'
        ch, sr, s = read(open(os.path.join(CLIPS, clip), 'rb').read())
        s = s * (opeak / np.abs(s).max())
        for mod in OUT_MODS:
            write(os.path.join(a.modlist, 'mods', mod, FOLDER, out_name), ch, sr, s)
        print(f'{name:44} <- {clip:48} {ch} ch {sr} Hz {len(s) / ch / sr:.2f} s ({was})')


if __name__ == '__main__':
    main()
