"""Soulglass: the orb's resting and firing poses (curator 2026-12-31, from his recording: "once the casting animation starts and the
hand palm faces upward and the orb too, I want that to be the resting position of the Orb and hand, and use the channeling casting
animation when it fires a spell (like when you cast flames and the hand pushes forward), have the orb in front of the hand").

The orb is a worn item whose hidden spell (SPEL 0xCA3, tools/01 ORB_WORN) sits in the LEFT hand, so the hand plays the game's own
left-hand magic clips - the SELF-cast set, since the spell is self-targeted: idle mlh_idle, charge mlh_selfprecharge then
mlh_selfchargeloop (the palm-up hold the curator pointed at in his recording), release mlh_selfrelease. (The first cut swapped the
idle to mlh_chargeloop, the AIMED charge: back of the hand to the camera, fingers curled - his screenshot, wrong.) This writes an
Open Animation Replacer submod, gated on that spell in the left hand, that swaps:
  mlh_idle, mlh_readyloop, mlh_selfprecharge, mlh_selfchargeloop  <-  mlh_selfconcentration  (Healing's pose: the hand out in
      front at chest height, open palm UP, the orb hovering above it - the curator's reference picture; the self charge loop, the
      second cut, raises the hand high with the palm to the face)
  mlh_selfrelease, mlh_release                                     <-  mlh_aimedconcentration (the channelling push: arm out, palm
      forward, the orb in front)
The curator's cast reference (13:10) is the arm straight out with the palm still UP and the orb above it; no game clip has that
(every extended-arm clip turns the palm forward, every palm-up clip bends the arm), so the Flames push stands in. A custom clip
(the Flames pose with the hand bones rolled palm-up) would be the next step if he wants the picture exactly.
in both views (the game's own clips from Skyrim - Animations.bsa; Enderal overrides mlh_idle only, replaced here anyway). No annotations: none of the sources carry any (hkx_annotate.read), the game drives the
magic states by its own events. Output: src/Prophecy/orb (gitignored, shipped by build/manifest.json's Prophecy release).
Unverified: whether the release state waits for the 2.8-3.2 s concentration clip to end (a slower cast rate) - if so, swap
RELEASE_SOURCE back to mlh_release (0.83 s: the same push, shorter)."""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _bsa  # noqa: E402
import _orbpose  # noqa: E402   (the rest clip with the hand turned palm up: curator 2026-12-31, 13:50 recording)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'src', 'Prophecy', 'orb')
CFG = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8'))
BSA = os.path.join(CFG['gameDataDir'], 'Skyrim - Animations.bsa')
MOD_NAME = 'Zenderal Occult Orb'
SUBMOD = 'Soulglass'
PRIORITY = 139334100
SPELL = {'pluginName': 'Zenderal - Prophecy.esp', 'formID': 'CA3'}      # ZP_Prophecy_SoulglassCast (tools/01 orb_worn('spell'))
REST_SOURCE = 'mlh_selfchargeloop.hkx'
# slot -> (the game clip it is built on, the _orbpose role). Every slot is the game's own clip for that slot with the left arm
# re-solved into the Soulglass pose: the idle/ready loops hold the picture's pose on the charge loop's slow body motion, the
# pre-charge draws the arm back, the charge loop holds it back, the releases thrust it out and ease back.
SWAPS = {'mlh_idle.hkx': (REST_SOURCE, 'rest'), 'mlh_readyloop.hkx': (REST_SOURCE, 'rest'),
         # the Self-spell ready pose the game plays while MOVING (and its two lead-ins): without them the arm swung out to the side on
         # every step (curator 15:03: "moving / running / sprinting also move the orb to the side"); each on its own body motion
         'mlh_selfreadyloop.hkx': ('mlh_selfreadyloop.hkx', 'rest'), 'mlh_preready.hkx': ('mlh_preready.hkx', 'rest'), 'mlh_preselfcon.hkx': ('mlh_preselfcon.hkx', 'rest'),
         'mlh_selfprecharge.hkx': ('mlh_selfprecharge.hkx', 'precharge'), 'mlh_selfchargeloop.hkx': (REST_SOURCE, 'charge'),
         'mlh_selfrelease.hkx': ('mlh_selfrelease.hkx', 'release'),
         'mlh_release.hkx': ('mlh_selfrelease.hkx', 'release')}   # the aimed release's own 3P clip lunges the body; the solver flips on it, so the self release's body serves both
# FIRST PERSON ONLY: with a spell in the left hand the game plays separate WHOLE-ARM clips while moving (measured 16:10: all absolute,
# each holding the left hand at its own spot), so every step replaced the orb arm with the vanilla one (curator: "moving / running in
# first person moves the hand and orb to the side, stop this"). Each gets the camera-relative orb arm on its own body/camera motion;
# the magcast_* set plays while holding a charge on the move, so it takes the charge pose.
_DIRS = ('forward', 'forwardleft', 'forwardright', 'backward', 'backwardleft', 'backwardright', 'left', 'right')
SWAPS_1P = {}
for _d in _DIRS:
    SWAPS_1P[f'mag_walk{_d}.hkx'] = (f'mag_walk{_d}.hkx', 'rest'); SWAPS_1P[f'mag_run{_d}.hkx'] = (f'mag_run{_d}.hkx', 'rest')
for _d in ('strafeleft', 'straferight'):
    SWAPS_1P[f'mag_run{_d}.hkx'] = (f'mag_run{_d}.hkx', 'rest')
for _n in ('magcast_runbackward', 'magcast_runbackwrdleft', 'magcast_runbckwrdright', 'magcast_runforward', 'magcast_runforwardleft', 'magcast_runfrwrdright',
           'magcast_runleft', 'magcast_runright', 'magcast_runstrafeleft', 'magcast_runstraferight', 'magcast_walkbackward', 'magcast_walkbckwrdleft',
           'magcast_walkbckwrdrht', 'magcast_walkforward', 'magcast_walkforwrdleft', 'magcast_walkfrwrdright', 'magcast_walkleft', 'magcast_walkright'):
    SWAPS_1P[_n + '.hkx'] = (_n + '.hkx', 'charge')
for _n in ('magic_sprintforward', 'magic_lhand_1stp_walk', 'magic_lhand_1stp_run', 'magic_rhand_1stp_walk', 'magic_rhand_1stp_run'):
    SWAPS_1P[_n + '.hkx'] = (_n + '.hkx', 'rest')
VIEWS = ('animations', os.path.join('_1stperson', 'animations'))
NL = '\n'


def write_json(path, data):
    with open(path, 'w', encoding='utf-8', newline=NL) as fh:
        json.dump(data, fh, indent=4)
        fh.write(NL)


def main():
    d, listing = _bsa.listing(BSA)
    written = 0
    for view in VIEWS:
        base = os.path.join(OUT, 'meshes', 'actors', 'character', view, 'OpenAnimationReplacer', MOD_NAME)
        sub = os.path.join(base, SUBMOD)
        if os.path.isdir(sub):
            shutil.rmtree(sub)                    # no stale swaps from an earlier cut
        os.makedirs(sub)
        write_json(os.path.join(base, 'config.json'),
                   {'name': MOD_NAME, 'author': 'Zenderal',
                    'description': "Soulglass, the Occult orb: the charge pose as the resting pose and the channelling push as the cast, "
                                   "on the game's own left-hand magic clips (src/Prophecy/tools/21)."})
        write_json(os.path.join(sub, 'config.json'),
                   {'name': SUBMOD, 'description': 'The hidden Soulglass spell in the left hand.', 'priority': PRIORITY,
                    'conditions': [{'condition': 'IsEquipped', 'requiredVersion': '1.0.0.0', 'Form': SPELL, 'Left hand': True}]})
        vkey = '_1stperson' if view.startswith('_1stperson') else ''
        skeleton = _bsa.read(d, listing[_orbpose.SKELETONS[vkey].lower()])
        prefix = ('meshes\\actors\\character\\' + view + '\\').lower().replace('/', '\\')
        clips = [(k[len(prefix):], _bsa.read(d, listing[k])) for k in sorted(listing) if k.startswith(prefix) and k[len(prefix):].startswith('mlh_') and '\\' not in k[len(prefix):]]
        library = _orbpose.build_library(vkey, skeleton, clips, os.path.join(ROOT, 'build', 'tmp', 'orbpose'))
        print(f'  {view}: wrist library of {len(library)} authored hand poses from {len(clips)} mlh_* clips')
        swaps = dict(SWAPS); swaps.update(SWAPS_1P if vkey else {})
        for dst, (src, role) in swaps.items():
            key = ('meshes\\actors\\character\\' + view + '\\' + src).lower().replace('/', '\\')
            assert key in listing, key
            data = _orbpose.pose(vkey, _bsa.read(d, listing[key]), skeleton, os.path.join(ROOT, 'build', 'tmp', 'orbpose'), dst[:-4], role, library)
            assert data[:4] == b'\x57\xe0\xe0\x57', (key, data[:4])      # a Havok packfile
            open(os.path.join(sub, dst), 'wb').write(data)
            written += 1
            print(f'  {view}/{MOD_NAME}/{SUBMOD}/{dst}  <-  the {role} pose on {src} ({len(data)} bytes)')
    assert written == len(SWAPS) * len(VIEWS) + len(SWAPS_1P), written
    print(f'{written} clips in {len(VIEWS)} views -> {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    main()
