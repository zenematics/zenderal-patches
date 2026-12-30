"""First-person wand clips for `Zenderal - Sorcery Wand`: Hogwarts in Skyrim's third-person wand clips RETARGETED
onto the first-person arms and lifted into view (round 2, 2026-12-30 14:xx).

Round 1 (13:36 recording, OAR's animation log on) copied the clips byte for byte: the first-person skeleton has the same
99 bones, but a third-person clip keeps third-person arm positions, and from the eyes the arms stay below the screen
with only the wand tip sweeping through. So this is src/FlintlockOverhaul/tools/10's Retarget (the musket and pistol
reloads): per frame, everything under `NPC Spine2` is mapped through the eye into the first-person rig with the
first-person bone lengths, both arms solved shoulder-elbow-hand onto the mapped hands, and the whole arm picture turned
up about the eye by a lift solved per clip so the wand hand's mean elevation in the view is HAND_ELEV_DEG. The bones
above Spine2 and `Camera1st` stay on vanilla's first-person idle (frame 0): the camera never moves (no head bob).

Submods (meshes/actors/character/_1stperson/animations/OpenAnimationReplacer/Zenderal Wand First Person/):
  Idle        1hm_idle.hkx: the ready pose MCO_attack1 starts from, held (vanilla's idle length), so an attack opens
              without a pop. Walk/run/sprint stay the list's (SIGMA holds the wand in view there).
  Combo 1..5  every first-person light-attack clip name (standing, left, both diagonals, sneak) = MCO_attack1..5 with
              `attackStop` at its MCO_Recovery, picked by the ZSW_FirstPersonComboStep global ZenICSheatheFix writes
              (the first-person graph plays one clip per name: no right/left alternation, and OAR re-reads the step on
              each click only with replaceOnEcho).
  Power Standing | W Descendo | A Bombarda | S Verdimillious | D Glacius
              1hm_attackpower.hkx + 1hm_sneakattackpower.hkx = that folder's mco_powerattack1 (MCO Directional Power
              Attacks sends every first-person power attack to the standing clip), picked by Keytrace's held-key
              effects as Hogwarts' own folders are. The clip's PIE tags are kept, but the player's first-person power
              generators never turn annotations into events: ZenICSheatheFix [FirstPersonCombo] sends the tag.
Annotations are added with FHRFirstPerson's hkx_annotate (16-byte aligned: an odd-offset string fires empty).
Float tracks (node visibility) come from vanilla's clip of the same name (PistolRamrodReload hkx_floats).

Usage:  python src/SorceryWand/tools/02-build-first-person.py [--deploy] [--preview]   (needs numpy, PyNifly)
  --preview writes dist/SorceryWand-preview/<clip>.png: the arms and wand as the first-person camera sees them.
"""
import importlib.util
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R10 = _load('ramrod1p', os.path.join(ROOT, 'src', 'FlintlockOverhaul', 'tools', '10-build-ramrod-reload-1p.py'))
PR = _load('pistol_reload', os.path.join(ROOT, 'src', 'PistolRamrodReload', 'tools', '01-build-pistol-reload.py'))
ADS, R3P = R10.ADS, R10.R3P
anim_skyrim, _bsa = ADS.anim_skyrim, ADS._bsa
HF = PR.HF
sys.path.insert(0, os.path.join(ROOT, 'src', 'FHRFirstPerson', 'tools'))
import hkx_annotate  # noqa: E402

TOOLS = ADS.TOOLS
MODS = TOOLS['modsDir']
MOD = 'Zenderal - Sorcery Wand'
DIST = os.path.join(ROOT, 'dist', 'SorceryWand')
PREVIEW = os.path.join(ROOT, 'dist', 'SorceryWand-preview')
REL = os.path.join('meshes', 'actors', 'character', '_1stperson', 'animations', 'OpenAnimationReplacer', 'Zenderal Wand First Person')
HOG = os.path.join(MODS, 'Hogwarts in Skyrim', 'meshes', 'Actors', 'Character', 'animations', 'OpenAnimationReplacer', 'Hogwarts in Skyrim')
PLUGIN = 'Zenderal - Sorcery Wand.esp'
COMBO_GLOBAL = '812'            # GLOB ZSW_FirstPersonComboStep, written by ZenICSheatheFix [FirstPersonCombo]
KEYTRACE = 'Keytrace.esp'       # held-key effects, as Hogwarts' own folders read them: 801 W, 802 A, 803 S, 804 D
# HOW THE CLIPS ARE MADE (v5, 15:30; v2-v4 are in the patch doc). A third-person wand swing is whole-arm theatre: the
# hand winds back 57-86 units and rises 65 from the ready pose (measured over all nine Hogwarts clips), which is behind
# or above a first-person camera. So the hand's PATH is mapped, not the arm's rotations:
#   - the camera, the body and the left arm come from SIGMA's first-person sword idle (the one the game plays with the
#     wand out, OAR log 13:36 "Sigma 1st person swords / Sword high magic"), frame 0: no bob, no pop;
#   - the right hand's displacement from Hogwarts' READY pose (MCO_attack1 frame 0, actor space = the camera's space)
#     is scaled per axis and per sign so the whole set of clips fits HAND_BOX (camera frame: right, forward, up), then
#     clamped to the box, and added to HAND_ANCHOR, the ready hand's place in the view; the arm is solved
#     shoulder-elbow-hand onto it, the elbow bending the way Hogwarts' elbow sits relative to the hand;
#   - the hand's ROTATION is Hogwarts' own (actor space = camera space at the idle), so the wand flicks at full size;
#     fingers, twist bones, the wand and the magic nodes keep Hogwarts' locals; the left arm gets the same map about
#     SIGMA's idle left hand;
#   - the idle is ours too: SIGMA's idle body and camera, the right arm held at HAND_ANCHOR with SIGMA's own breathing
#     (its hand's motion about its frame 0), Hogwarts' ready hand rotation and fingers, so the wand points at the
#     crosshair and every attack opens from the pose on screen.
# The box is the curator's 21:9 at IC's first-person FOV 100 (vertical ~54 deg): elevation -27..+27, azimuth +-50.
ARM_BONES = ('NPC L Clavicle [LClv]', 'NPC R Clavicle [RClv]', 'NPC L UpperArm [LUar]', 'NPC R UpperArm [RUar]',
             'NPC L Forearm [LLar]', 'NPC R Forearm [RLar]', 'NPC L Hand [LHnd]', 'NPC R Hand [RHnd]')
TARGET_IDLE = os.path.join(MODS, 'SIGMA - Sword animations - 1st person', 'meshes', 'actors', 'character', '_1stperson', 'animations',
                           'OpenAnimationReplacer', 'SigmaBoy', 'S_H_M', '1hm_idle.hkx')
READY = ('Base', 'MCO_attack1.hkx')
# v6 (16:40, after the 14:18 recording "goofy and warped"): the first-person arm is SHORT - upper 19.8 + forearm 16.3 = 36
# units from a shoulder 29 below and 6 ahead of the camera - so v5's anchor (34.6 from the shoulder) was a straight arm
# and the box corners were out of reach: solve_arm stopped short and the elbow came forward into the view. The screen is
# taller than v5 assumed too: Skyrim keeps the 16:9 vertical FOV on 21:9 (100 horizontal = +-34 vertical, +-57 wide),
# SIGMA's idle hand at -36 (-29 with IC's -10 camera offset) sits on the bottom edge in the recordings. So the hand lives
# low and near, inside REACH of the shoulder, elbow hanging below it as SIGMA's does; the wand's rotation does the talking.
HAND_ANCHOR = np.array([14.0, 28.0, -14.0])        # the ready hand in the camera frame: elevation -27, azimuth 27, 28 from the shoulder
HAND_BOX = (np.array([2.0, 22.0, -18.0]), np.array([24.0, 34.0, -4.0]))   # worst corner: elevation -39 (IC's -10 camera offset lifts it ~6)
REACH = 0.93                                       # of upper + forearm: targets beyond it are pulled onto that sphere about the shoulder
ELBOW_DIR = np.array([0.0, -6.0, -15.0])           # SIGMA's idle: elbow relative to the hand, camera frame (hangs below)
SCALE_MIN, SCALE_MAX = 0.25, 1.0                   # per-axis, per-sign displacement scales (then clamped to the box)
R_HAND, L_HAND = 'NPC R Hand [RHnd]', 'NPC L Hand [LHnd]'
IDLE_1P = '1hm_idle.hkx'
LIGHT_NAMES = ['1hm_attackright.hkx', '1hm_attackleft.hkx', '1hm_attackrightdiagonal.hkx', '1hm_attacklefttdiagonal.hkx',
               'sneak_1hmattack.hkx']   # every first-person one-handed light attack the list's folders replace (tally 13:40)
POWER_NAMES = ['1hm_attackpower.hkx', '1hm_sneakattackpower.hkx']
WAND = {'condition': 'IsEquippedHasKeyword', 'requiredVersion': '1.0.0.0',
        'Keyword': {'form': {'pluginName': 'Dovapotter.esp', 'formID': '892'}}, 'Left hand': False}


def step_is(n):
    # OAR NumericValue::Parse (SharedTypes.cpp): "value" = number, "form" = global variable, "actorValue", "graphVariable"
    return {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0',
            'Value A': {'form': {'pluginName': PLUGIN, 'formID': COMBO_GLOBAL}}, 'Comparison': '==', 'Value B': {'value': float(n)}}


def key(fid, held=True):
    return {'condition': 'HasMagicEffect', 'requiredVersion': '1.0.0.0', 'negated': not held,
            'Magic effect': {'pluginName': KEYTRACE, 'formID': fid}, 'Active effects only': False}


# (submod, priority, conditions, source folder, source clip, target first-person clip names, kind)
SUBMODS = [('Idle', 2147470300, [WAND], 'SIGMA', os.path.basename(TARGET_IDLE), [IDLE_1P], 'idle')]
SUBMODS += [(f'Combo {n}', 2147470300 + n, [WAND, step_is(n)], 'Base', f'MCO_attack{n}.hkx', LIGHT_NAMES, 'light') for n in range(1, 6)]
SUBMODS += [
    ('Power Standing', 2147470310, [WAND, key('801', False), key('802', False), key('803', False), key('804', False)], 'Base', 'mco_powerattack1.hkx', POWER_NAMES, 'power'),
    ('Power W Descendo', 2147470311, [WAND, key('801')], 'Descendo', 'mco_powerattack1.hkx', POWER_NAMES, 'power'),
    ('Power A Bombarda', 2147470312, [WAND, key('802')], 'Bombarda', 'mco_powerattack1.hkx', POWER_NAMES, 'power'),
    ('Power S Verdimillious', 2147470313, [WAND, key('803')], 'Verdimillious', 'mco_powerattack1.hkx', POWER_NAMES, 'power'),
    ('Power D Glacius', 2147470314, [WAND, key('804')], 'Glacius', 'mco_powerattack1.hkx', POWER_NAMES, 'power'),
]


class Rig:
    """Both skeletons from Skyrim - Animations.bsa, the retargeter, vanilla's first-person clips (layout, float tracks),
    SIGMA's idle (camera, body, breathing), Hogwarts' ready pose and the hand-path map."""

    def __init__(self):
        root = TOOLS['modlistRoot']
        self.bsa = _bsa.listing(os.path.join(root, 'Stock Game', 'Data', 'Skyrim - Animations.bsa'))
        self.tmp = os.path.join(os.environ.get('TEMP', '.'), '_wand_1p.hkx')
        sk1 = anim_skyrim.load_skyrim_skeleton(self._bsa_file(ADS.SKELETON))
        sk3 = anim_skyrim.load_skyrim_skeleton(self._bsa_file(R3P.SKELETON))
        self.rt = R10.Retarget(sk1, sk3)
        self.prefix = '\\'.join(ADS.ANIMS_1P).lower() + '\\'
        self.floats = {}
        for name in [IDLE_1P] + LIGHT_NAMES + POWER_NAMES:
            data = _bsa.read(self.bsa[0], self.bsa[1][self.prefix + name])
            self.floats[name] = HF.read(data)
        self.idle = anim_skyrim.load_skyrim_animation(TARGET_IDLE)
        assert len(self.idle.tracks) == len(sk1.bones), (TARGET_IDLE, len(self.idle.tracks))
        self.base = self.rt.locals1(self.idle, 0)
        self.w_base = self.rt.world1(self.base)
        self.cam = self.w_base[self.rt.cam1]
        self.ready = anim_skyrim.load_skyrim_animation(os.path.join(HOG, *READY))
        self.w_ready = self.rt.world3(self.ready, 0)
        self.arms = {hand: (self.rt.i1[ua], self.rt.i1[fa], self.rt.i1[hand]) for ua, fa, hand in R10.ARM_SIDES}
        self.hand, self.weapon = self.rt.i1[R_HAND], self.rt.i1['Weapon']
        self.anchor = {R_HAND: (self.cam @ np.r_[HAND_ANCHOR, 1.0])[:3], L_HAND: self.w_base[self.rt.i1[L_HAND]][:3, 3].copy()}
        # the map: per axis and sign, the scale that keeps every clip's right hand inside the box
        lo, hi = np.full(3, 0.0), np.full(3, 0.0)
        jh = self.rt.i3[R_HAND]
        for _, _, _, folder, src_name, _, kind in SUBMODS:
            if kind == 'idle':
                continue
            a = anim_skyrim.load_skyrim_animation(os.path.join(HOG, folder, src_name))
            for f in range(a.num_frames):
                d = self.rt.world3(a, f)[jh][:3, 3] - self.w_ready[jh][:3, 3]
                lo, hi = np.minimum(lo, d), np.maximum(hi, d)
        room_lo, room_hi = HAND_ANCHOR - HAND_BOX[0], HAND_BOX[1] - HAND_ANCHOR
        self.s_neg = np.clip(room_lo / np.maximum(-lo, 1e-6), SCALE_MIN, SCALE_MAX)
        self.s_pos = np.clip(room_hi / np.maximum(hi, 1e-6), SCALE_MIN, SCALE_MAX)
        print('hand path over %d clips: %s..%s -> scales back/down %s, forward/up %s' % (
            len(SUBMODS), np.round(lo), np.round(hi), np.round(self.s_neg, 2), np.round(self.s_pos, 2)))

    def _bsa_file(self, key):
        with open(self.tmp, 'wb') as fh:
            fh.write(_bsa.read(self.bsa[0], self.bsa[1][key]))
        return self.tmp

    def view(self, p):
        """A world point in the camera's frame: (right, forward, up)."""
        return (np.linalg.inv(self.cam) @ np.r_[p, 1.0])[:3]

    def map_delta(self, d, clamp):
        """A displacement in the camera frame, scaled per axis and sign; optionally clamped into the box about the anchor."""
        v = np.where(d < 0, d * self.s_neg, d * self.s_pos)
        if clamp:
            v = np.clip(v, HAND_BOX[0] - HAND_ANCHOR, HAND_BOX[1] - HAND_ANCHOR)
        return v

    def _solve(self, loc, hand, target_pos, hand_rot, elbow_dir):
        iu, ifa, ih = self.arms[hand]
        w1 = self.rt.world1(loc)
        S = w1[iu][:3, 3]
        reach = REACH * (np.linalg.norm(loc[ifa][:3, 3]) + np.linalg.norm(loc[ih][:3, 3]))
        d = target_pos - S
        if np.linalg.norm(d) > reach:
            target_pos = S + d * (reach / np.linalg.norm(d))
        target = np.eye(4)
        target[:3, :3] = hand_rot
        target[:3, 3] = target_pos
        self.rt.solve_arm(loc, w1, self.arms[hand], target, target_pos + elbow_dir)
        return target_pos

    def pose_attack(self, a3, f):
        """First-person locals for frame f of the third-person clip a3, and their world transforms."""
        loc = [m.copy() for m in self.base]
        for i in self.rt.mapped:
            n = self.rt.sk1.bones[i]
            if n in ARM_BONES or 'Pauldron' in n:
                continue
            t3 = a3.tracks[self.rt.i3[n]]
            m3 = ADS.trs(t3.translations[f], t3.rotations[f], 1.0)
            m = np.eye(4)
            m[:3, :3] = m3[:3, :3]
            m[:3, 3] = m3[:3, 3] if (n == 'Weapon' or 'AnimObject' in n) else self.base[i][:3, 3]
            loc[i] = m
        w3 = self.rt.world3(a3, f)
        for hand in (R_HAND, L_HAND):
            jh, je = self.rt.i3[hand], self.rt.i3[self.rt.sk1.bones[self.arms[hand][1]]]
            d = self.map_delta(w3[jh][:3, 3] - self.w_ready[jh][:3, 3], clamp=(hand == R_HAND))
            target = self.anchor[hand] + self.cam[:3, :3] @ d
            if hand == R_HAND:
                rot = self.cam[:3, :3] @ w3[jh][:3, :3]                                   # Hogwarts' own hand rotation
            else:
                rot = (self.w_base[self.arms[hand][2]][:3, :3] @ self.w_ready[jh][:3, :3].T) @ w3[jh][:3, :3]
            elbow = self.cam[:3, :3] @ (ELBOW_DIR if hand == R_HAND else (w3[je][:3, 3] - w3[jh][:3, 3]))
            self._solve(loc, hand, target, rot, elbow)
        return loc, self.rt.world1(loc)

    def pose_idle(self, f):
        """SIGMA's idle frame f with the right arm at the anchor (plus SIGMA's own breathing) holding the wand ready."""
        loc = self.rt.locals1(self.idle, f)
        jh = self.rt.i3[R_HAND]
        for i in self.rt.mapped:                                   # the wand hand's fingers, twists, the wand: the ready pose
            n = self.rt.sk1.bones[i]
            if n in ARM_BONES or 'Pauldron' in n or n.startswith('NPC L '):
                continue
            t3 = self.ready.tracks[self.rt.i3[n]]
            m3 = ADS.trs(t3.translations[0], t3.rotations[0], 1.0)
            m = np.eye(4)
            m[:3, :3] = m3[:3, :3]
            m[:3, 3] = m3[:3, 3] if (n == 'Weapon' or 'AnimObject' in n) else self.base[i][:3, 3]
            loc[i] = m
        w = self.rt.world1(loc)
        breathe = w[self.hand][:3, 3] - self.w_base[self.hand][:3, 3]
        je = self.rt.i3[self.rt.sk1.bones[self.arms[R_HAND][1]]]
        self._solve(loc, R_HAND, self.anchor[R_HAND] + breathe, self.cam[:3, :3] @ self.w_ready[jh][:3, :3], self.cam[:3, :3] @ ELBOW_DIR)
        return loc, self.rt.world1(loc)

    def retarget(self, poses, template):
        """A first-person clip (anim) from the posed frames (with the template's layout). Returns (anim, right-hand
        elevation range, azimuth range) in degrees."""
        out = anim_skyrim.load_skyrim_animation(template)
        for t in out.tracks:
            t.translations, t.rotations, t.scales = [], [], []
        el, az = [], []
        for loc, w1 in poses:
            v = self.view(w1[self.hand][:3, 3])
            el.append(math.degrees(math.atan2(v[2], max(v[1], 1e-6))))
            az.append(math.degrees(math.atan2(v[0], max(v[1], 1e-6))))
            for tr, m in zip(out.tracks, loc):
                tt, q, sc = R10.split(m)
                if tr.rotations and sum(x * y for x, y in zip(q, tr.rotations[-1])) < 0:
                    q = [-x for x in q]
                tr.translations.append(tt)
                tr.rotations.append(q)
                tr.scales.append([sc, sc, sc])
        return out, (min(el), max(el)), (min(az), max(az))

    def preview(self, poses, frame_duration, path):
        """The arms and the wand (40 units along the Weapon node's +Y) as the camera sees them: 21:9 at the game's FOV 100,
        which Skyrim keeps as the 16:9 vertical (67.6 deg) and widens to 115; the camera 10 units back as IC's profile has it."""
        from PIL import Image, ImageDraw
        W, H, vfov = 420, 180, 2 * math.degrees(math.atan(math.tan(math.radians(50.0)) * 9 / 16))
        fpx = (H / 2) / math.tan(math.radians(vfov / 2))
        cols = 4
        rows = (len(poses) + cols - 1) // cols
        sheet = Image.new('RGB', (W * cols, H * rows), 'white')
        for k, (f, (loc, w1)) in enumerate(poses):
            img = Image.new('RGB', (W, H), 'white')
            d = ImageDraw.Draw(img)
            cam = w1[self.rt.cam1].copy()
            cam[:3, 3] -= 10.0 * cam[:3, 1]
            inv = np.linalg.inv(cam)

            def proj(p):
                q = (inv @ np.r_[p, 1.0])[:3]
                return None if q[1] < 1.0 else (W / 2 + fpx * q[0] / q[1], H / 2 - fpx * q[2] / q[1])
            for i in self.rt.mapped:
                p = self.rt.sk1.parents[i]
                a, b = proj(w1[p][:3, 3]), proj(w1[i][:3, 3])
                if a and b:
                    d.line([a, b], fill=(60, 60, 200), width=2)
            g = w1[self.weapon]
            a, b = proj(g[:3, 3]), proj((g @ np.r_[0, 40.0, 0, 1])[:3])
            if a and b:
                d.line([a, b], fill=(160, 40, 40), width=4)
            d.line([W / 2 - 6, H / 2, W / 2 + 6, H / 2], fill=(0, 0, 0))
            d.line([W / 2, H / 2 - 6, W / 2, H / 2 + 6], fill=(0, 0, 0))
            d.rectangle([0, 0, W - 1, H - 1], outline=(0, 0, 0))
            d.text((4, 4), 'f%d %.2fs' % (f, f * frame_duration), fill=(0, 0, 0))
            sheet.paste(img, ((k % cols) * W, (k // cols) * H))
        sheet.save(path)


def write_clip(rig, anim, name, out_path, annotations):
    """PyNifly's write with vanilla's float tracks, then the annotations (hkx_annotate: aligned strings)."""
    plain = out_path + '.noann.hkx'
    anim.annotations = []
    PR.write_clip(plain, ADS.havok_blocks(anim), rig.floats[name], reference=True)
    ADS.check_blocks(plain)
    hkx_annotate.annotate(plain, out_path, annotations)
    os.remove(plain)
    dur, got = hkx_annotate.read(out_path)
    assert sorted((round(t, 3), s) for t, s in got) == sorted((round(t, 3), s) for t, s in annotations), (out_path, got)
    back = anim_skyrim.load_skyrim_animation(out_path)
    assert back.num_frames == anim.num_frames and len(back.tracks) == len(anim.tracks), out_path


def build(preview=False):
    rig = Rig()
    root = os.path.join(DIST, REL)
    if os.path.isdir(root):
        shutil.rmtree(root)
    if preview:
        os.makedirs(PREVIEW, exist_ok=True)
    cache = {}
    for name, prio, conds, folder, src_name, targets, kind in SUBMODS:
        out = os.path.join(root, name)
        os.makedirs(out, exist_ok=True)
        if kind == 'idle':
            n, fd, dur = rig.idle.num_frames, rig.idle.frame_duration, rig.idle.duration
            poses = [rig.pose_idle(f) for f in range(n)]
            anns = []
        else:
            src = os.path.join(HOG, folder, src_name)
            a3 = anim_skyrim.load_skyrim_animation(src)
            n, fd, dur = a3.num_frames, a3.frame_duration, a3.duration
            anns = [(a.time, a.text) for a in a3.annotations if not a.text.startswith('animmotion')]  # motion data stays third person's business
            poses = [rig.pose_attack(a3, f) for f in range(n)]
            anns = [(t, x) for t, x in anns if x != 'preHitFrame']        # vanilla's first-person attacks carry no hit frames
            if kind == 'light':
                recovery = [t for t, x in anns if x == 'MCO_Recovery']
                win_open = [t for t, x in anns if x == 'MCO_WinOpen']
                assert len(recovery) == 1 and len(win_open) == 1, (src_name, recovery, win_open)
                # the first-person graph takes the next attackStart only inside AttackWinStart..AttackWinEnd (vanilla
                # 1hm_attackright: 0.83..1.47, its only annotations; 14:18 test: without them every click restarted the
                # clip at 0.25 s). The window is MCO's; after it the arms blend to the idle (attackStop at MCO_Recovery).
                for name_, t in (('AttackWinStart', win_open[0]), ('AttackWinStartLeft', win_open[0]),
                                 ('AttackWinEnd', recovery[0]), ('AttackWinEndLeft', recovery[0]), ('attackStop', recovery[0])):
                    anns.append((t, name_))
        for dst_name in targets:
            template = rig._bsa_file(rig.prefix + dst_name)
            anim, el, az = rig.retarget(poses, template)
            anim.duration, anim.num_frames, anim.frame_duration = dur, n, fd
            write_clip(rig, anim, dst_name, os.path.join(out, dst_name), anns)
        print('%-22s %-14s %-20s hand elevation %+4.0f..%+4.0f, azimuth %+4.0f..%+4.0f, %d frames -> %s'
              % (name, folder, src_name, el[0], el[1], az[0], az[1], n, ', '.join(targets)))
        if preview:
            picks = sorted(set([0, n // 6, n // 3, n // 2, 2 * n // 3, 5 * n // 6, n - 1]))
            rig.preview([(f, poses[f]) for f in picks], fd, os.path.join(PREVIEW, name.replace(' ', '_') + '.png'))
        with open(os.path.join(out, 'config.json'), 'w', encoding='utf-8') as fh:
            json.dump({'name': name, 'description': 'Zenderal - Sorcery Wand (02-build-first-person.py): %s/%s retargeted onto the first-person arms as %s' % (folder, src_name, ', '.join(targets)),
                       'priority': prio, 'overrideAnimationsFolder': '', 'interruptible': False, 'replaceOnEcho': True, 'conditions': conds}, fh, indent=1)
    with open(os.path.join(root, 'config.json'), 'w', encoding='utf-8') as fh:
        json.dump({'name': 'Zenderal Wand First Person', 'author': 'Zenderal', 'description': 'Hogwarts in Skyrim wand combos retargeted into first person (02-build-first-person.py)'}, fh, indent=1)
    os.remove(rig.tmp)
    print('%d submods written' % len(SUBMODS))


def deploy():
    src = os.path.join(DIST, REL)
    dst = os.path.join(MODS, MOD, REL)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    n = sum(len(f) for _, _, f in os.walk(dst))
    print('deployed %d files -> %s' % (n, dst))


if __name__ == '__main__':
    build(preview='--preview' in sys.argv)
    if '--deploy' in sys.argv:
        deploy()
