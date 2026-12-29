"""Gadget throws (curator 2026-12-26: "can we add a first and third person throw animation for them?", then "I don't see any
throw animation" and "it needs to be done even with a weapon in hand"): an overhand throw for the Landmines and Cryo
Grenade powers, in both views, over whatever the player is doing.

Build 1 replaced the shout clips a lesser power plays, and nothing was seen: the wind-up (the inhale) ends the moment the
key is let go, the exhale starts past the throw, and while moving shout_behavior gives the arms only half their weight
against the run. This build leaves the shout out of it (ZenProphecyRage.dll 1.46.0 takes the key press of these two powers)
and plays the throw on the overlay state the list's Offset Movement Animation (GPMA, required by Helmet Toggle 2) already has
in both 0_master graphs, so no Pandora run:
  - event `OffsetGPMA` enters it from anywhere, `iGPMAOffsetType` 1 / 2 = right / left arm: the overlay clip owns the spine,
    neck, head and that arm in third person, the arm alone (clavicle down) in first; legs, the other arm and its weapon go on
  - `OffsetGPMAStop` leaves it over 0.5 s; every clip here carries it as an annotation at STOP, so the throw ends by itself
  - OAR picks the clip by `iGPMAAnimationType` = THROW's code (tools/01), which ZP_GadgetThrow sets from ZP_Aim.ThrowVariant
The overlay blends bone-local poses, so the same clip would throw 85 degrees to the right on a katana stance, whose hips
are turned that far: one third-person clip per hip turn (THROW hips), its spine twisted back toward the crosshair (at most
TWIST_MAX over the three spine bones), and one first-person clip per place the list's stances put Spine2 (THROW views).

Third person: KEYS_3P give the throwing hand from its shoulder in the crosshair's frame (right, forward, up) as fractions of
the arm's reach (PistolRamrodReload tools/01's shoulder-elbow-hand IK), the torso's turn and lean; first person: KEYS_1P give
the hand in the camera's frame, in view for the whole wind-up. Both for the right hand; the left is mirrored. The hand is a
fist until the release. Bodies: vanilla's male idle, hands and attach nodes: vanilla's dual-wield idle, with a vanilla clip's
float tracks (without them the game hides the weapons).

Everything goes into Zenderal - Patch Collection as one OAR mod (MOD). Rerun after a change to THROW (after tools/01).
Usage:  python src/Prophecy/tools/14-build-throw-anims.py [<modlist root>] [--out <folder>] [--preview <png>]
"""
import importlib.util
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(ROOT, 'src')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R1P = _load('ramrod1p', os.path.join(SRC, 'FlintlockOverhaul', 'tools', '10-build-ramrod-reload-1p.py'))
PR = _load('pistolreload', os.path.join(SRC, 'PistolRamrodReload', 'tools', '01-build-pistol-reload.py'))
FLOATS = _load('hkx_floats', os.path.join(SRC, 'PistolRamrodReload', 'tools', 'hkx_floats.py'))
ANN = _load('hkx_annotate', os.path.join(SRC, 'FHRFirstPerson', 'tools', 'hkx_annotate.py'))
R3P, ADS, QRS, _bsa, A = R1P.R3P, R1P.ADS, R1P.QRS, R1P._bsa, R1P.anim_skyrim

MOD = 'Zenderal - Gadget Throws'
PC = 'Zenderal - Patch Collection'
RAGE_JSON = os.path.join(SRC, 'Prophecy', 'data', 'SKSE', 'Plugins', 'ZenProphecyRage.json')
PRIORITY = 764300          # above Helmet Toggle 2's overlay clips (750001-750017); the values never meet anyway
ANIMS_3P = ['meshes', 'actors', 'character', 'animations']
ANIMS_1P = ['meshes', 'actors', 'character', '_1stperson', 'animations']
CLIP_3P, CLIP_1P = 'GPMAOffsetAnimation.hkx', 'GPMAOffsetAnimation_IC_.hkx'
FPS = 30
LENGTH = 1.8               # the overlay's clip loops: a long rest after STOP, so a late stop never throws twice
RELEASE = 0.45             # s: the object leaves the hand (ZP_GadgetThrow's ReleaseSeconds)
STOP = 0.80                # s: `OffsetGPMAStop`, the start of the 0.5 s blend back
TWIST_MAX = 80.0           # degrees between the hips and the shoulders
SPINE = ('NPC Spine [Spn0]', 'NPC Spine1 [Spn1]', 'NPC Spine2 [Spn2]')
SPINE_TURN, SPINE_LEAN = (0.35, 0.7, 1.0), (0.4, 0.75, 1.0)
NECK, HEAD, PELVIS = 'NPC Neck [Neck]', 'NPC Head [Head]', 'NPC Pelvis [Pelv]'
# (s, hand from the right shoulder (right, forward, up) / the arm's reach, elbow side in the same frame,
#  the shoulders' turn from the crosshair (+ = left), lean (+ = forward)); None = the idle's own arm
KEYS_3P = [(0.00, None, None, -10.0, 0.0),
           (0.27, (0.34, -0.30, 0.58), (0.9, -0.1, 0.1), -42.0, -10.0),            # cocked: the hand up behind the head
           (0.34, (0.32, -0.38, 0.60), (0.9, -0.1, 0.1), -46.0, -12.0),
           (RELEASE, (0.02, 0.50, 0.76), (0.7, 0.2, 0.3), 8.0, 10.0),              # over the top
           (0.54, (-0.12, 0.88, 0.20), (0.7, 0.2, 0.3), 28.0, 20.0),               # out toward the target
           (0.68, (-0.36, 0.60, -0.36), (0.8, 0.3, 0.1), 38.0, 24.0),              # follow-through, low across the body
           (0.84, (-0.34, 0.50, -0.46), (0.8, 0.3, 0.1), 34.0, 20.0),
           (1.15, None, None, 0.0, 0.0)]
REACH_MAX = 0.95
# first person: the right hand in the camera's frame (right, forward, up from the eye, units), the elbow from the shoulder
KEYS_1P = [(0.00, None, None),
           (0.17, (13.0, 21.0, -5.0), (14.0, -2.0, -12.0)),                        # up into the view
           (0.32, (15.0, 12.5, 5.0), (18.0, -6.0, -6.0)),                          # drawn back beside the face, still seen
           (RELEASE, (7.0, 26.0, 8.0), (16.0, 2.0, -8.0)),                         # over the top
           (0.54, (1.5, 31.0, -2.0), (14.0, 6.0, -10.0)),
           (0.68, (-5.0, 24.0, -14.0), (14.0, 6.0, -10.0)),                        # follow-through out of the bottom
           (0.90, (-3.0, 15.0, -26.0), (14.0, 0.0, -12.0)),
           (1.15, None, None)]
OPEN_AT, OPEN_FOR = RELEASE - 0.03, 0.08   # the fist opens as the object leaves
HALF_FOV = math.tan(math.radians(50))      # previews and the "in view" report: 100 degrees across, 16:9


def unit3(m):
    return m[:3, :3] / np.linalg.norm(m[:3, 0])


def rot_x(deg):
    return PR.rot_axis(np.array([1.0, 0, 0]), deg)


def rot_z(deg):
    return PR.rot_axis(np.array([0, 0, 1.0]), deg)


def yaw(rot):
    """Turn of a bone's forward axis about the vertical, degrees, + = left."""
    return math.degrees(math.atan2(-rot[0, 1], rot[1, 1]))


def curve(keys, t):
    """Catmull-Rom through (time, vector) keys (non-uniform, flat ends): the hand never stops at a key, as smoothstep between
    keys would make it."""
    ts = [k[0] for k in keys]
    vs = [np.asarray(k[1], dtype=float) for k in keys]
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    def tangent(j):
        if j in (0, len(ts) - 1):
            return np.zeros_like(vs[0])
        return (vs[j + 1] - vs[j - 1]) / (ts[j + 1] - ts[j - 1])
    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * vs[i] + (u ** 3 - 2 * u ** 2 + u) * h * tangent(i) +
            (-2 * u ** 3 + 3 * u ** 2) * vs[i + 1] + (u ** 3 - u ** 2) * h * tangent(i + 1))


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def set_world_rotation(rig, anim, f, bone, rot):
    p = rig.parents[bone]
    parent = unit3(rig.world(anim, f)[p]) if p >= 0 else np.eye(3)
    R3P.set_rotation(anim, bone, f, parent.T @ rot)


def blank(src, frames):
    """A clip of `frames` frames, every one holding src's frame 0."""
    anim = src
    for t in anim.tracks:
        t.translations = [list(t.translations[0]) for _ in range(frames)]
        t.rotations = [list(t.rotations[0]) for _ in range(frames)]
        t.scales = [list(t.scales[0]) for _ in range(frames)]
    anim.num_frames, anim.frame_duration = frames, 1.0 / FPS
    anim.duration = (frames - 1) / FPS
    anim.annotations = [A.Annotation(time=STOP, text='OffsetGPMAStop')]
    return anim


def fingers(anim, f, t, side, grip, relaxed):
    s = smooth((t - OPEN_AT) / OPEN_FOR)
    for b, q in grip.items():
        if ('NPC %s Finger' % side) in b:
            i = anim.index_of[b]
            anim.tracks[i].rotations[f] = [float(x) for x in ADS.slerp(q, relaxed[b], s)]


def build_3p(rig, dw, idle, side, hips, relaxed):
    """The third-person clip for one hand and one hip turn: (anim, worst hand miss, worst wrist strain, report)."""
    ix = rig.index
    anim = blank(dw(), int(round(LENGTH * FPS)) + 1)
    anim.index_of = ix
    grip = {n: list(anim.tracks[ix[n]].rotations[0]) for n in relaxed}
    wi = rig.world(idle, 0)
    turn0 = {n: yaw(unit3(wi[ix[n]])) for n in SPINE + (NECK, HEAD, PELVIS)}
    iu, ifa, ih = (ix[n] for n in PR.SIDES[side][:3])
    m = 1.0 if side == 'R' else -1.0
    w0 = rig.world(anim, 0)
    reach = float(np.linalg.norm(w0[ifa][:3, 3] - w0[iu][:3, 3]) + np.linalg.norm(w0[ih][:3, 3] - w0[ifa][:3, 3]))
    hand_local = unit3(w0[ifa]).T @ unit3(w0[ih])
    # the idle's own arm for the None keys, from vanilla's idle (the arm hanging), in the right hand's frame
    d = (wi[ih][:3, 3] - wi[iu][:3, 3]) / reach
    e = wi[ifa][:3, 3] - wi[iu][:3, 3]
    rest, rest_pole = np.array([m * d[0], d[1], d[2]]), np.array([m * e[0] + 6.0, e[1] - 6.0, 0.0])
    rest_pole /= np.linalg.norm(rest_pole)
    hand = [(k[0], rest if k[1] is None else k[1]) for k in KEYS_3P]
    pole = [(k[0], rest_pole if k[2] is None else k[2]) for k in KEYS_3P]
    body = [(k[0], (k[3], k[4])) for k in KEYS_3P]
    worst, strain, most = 0.0, 0.0, 0.0
    for f in range(anim.num_frames):
        t = f / FPS
        turn, lean = curve(body, t)
        turn *= m
        torso = hips + max(-TWIST_MAX, min(TWIST_MAX, turn - hips))
        most = max(most, abs(torso - hips))
        set_world_rotation(rig, anim, f, ix[PELVIS], rot_z(hips - turn0[PELVIS]) @ unit3(wi[ix[PELVIS]]))
        for n, st, sl in zip(SPINE, SPINE_TURN, SPINE_LEAN):
            y = hips + (torso - hips) * st
            set_world_rotation(rig, anim, f, ix[n], rot_x(-lean * sl) @ rot_z(y - turn0[n]) @ unit3(wi[ix[n]]))
        face = torso + max(-65.0, min(65.0, 0.15 * turn - torso))              # the face on the crosshair, as far as a neck turns
        set_world_rotation(rig, anim, f, ix[NECK], rot_x(-lean * 0.6) @ rot_z((torso + face) / 2 - turn0[NECK]) @ unit3(wi[ix[NECK]]))
        set_world_rotation(rig, anim, f, ix[HEAD], rot_x(-lean * 0.25) @ rot_z(face - turn0[HEAD]) @ unit3(wi[ix[HEAD]]))
        w = rig.world(anim, f)
        off = curve(hand, t)
        if np.linalg.norm(off) > REACH_MAX:
            off = off / np.linalg.norm(off) * REACH_MAX
        W = w[iu][:3, 3] + np.array([m * off[0], off[1], off[2]]) * reach
        p = curve(pole, t)
        P = ADS.unit(np.array([m * p[0], p[1], p[2]]))
        _, _, _, fore, _ = PR.arm_chain(rig, w, side, W, P)
        target = np.eye(4)
        target[:3, :3], target[:3, 3] = fore @ hand_local, W
        miss, (bend, roll) = PR.solve_arm(rig, anim, f, side, target, P, k=1.0)
        worst, strain = max(worst, miss), max(strain, PR.wrist_cost(bend, roll))
        fingers(anim, f, t, side, grip, relaxed)
    fr = int(round(RELEASE * FPS))
    w = rig.world(anim, fr)
    go = rig.world(anim, fr + 2)[ih][:3, 3] - rig.world(anim, fr - 2)[ih][:3, 3]
    return anim, worst, strain, 'spine twist up to %.0f, hand %.0f over the head at the release, moving %.0f deg off the crosshair at %.0f units/s' % (
        most, w[ih][2, 3] - w[ix[HEAD]][2, 3], math.degrees(math.atan2(go[0], go[1])), np.linalg.norm(go) * FPS / 4)


def build_1p(rt, dw, side, view, relaxed):
    """The first-person clip for one hand and one place of Spine2 in the camera's frame: (anim, frames in view)."""
    anim = blank(dw(), int(round(LENGTH * FPS)) + 1)
    anim.index_of = rt.i1
    grip = {n: list(anim.tracks[rt.i1[n]].rotations[0]) for n in relaxed if n in rt.i1}
    base = rt.locals1(anim, 0)
    w0 = rt.world1(base)
    cam = w0[rt.cam1].copy()
    cam[:3, :3] = unit3(cam)
    sp = w0[rt.spine2].copy()
    now = yaw(cam[:3, :3].T @ unit3(sp))
    scale = np.linalg.norm(sp[:3, 0])
    sp[:3, :3] = cam[:3, :3] @ rot_z(view[3] - now) @ cam[:3, :3].T @ unit3(sp) * scale
    sp[:3, 3] = (cam @ np.r_[view[:3], 1])[:3]
    base[rt.spine2] = R1P.local_of(w0[rt.spine1], sp)
    w0 = rt.world1(base)
    iu, ifa, ih = (rt.i1[n] for n in PR.SIDES[side][:3])
    m = 1.0 if side == 'R' else -1.0
    hand_local = np.linalg.inv(unit3(w0[ifa])) @ unit3(w0[ih])
    reach = float(np.linalg.norm(w0[ifa][:3, 3] - w0[iu][:3, 3]) + np.linalg.norm(w0[ih][:3, 3] - w0[ifa][:3, 3]))
    local = lambda p: (np.linalg.inv(cam) @ np.r_[p, 1])[:3]  # noqa: E731
    h0, e0 = local(w0[ih][:3, 3]), local(w0[ifa][:3, 3]) - local(w0[iu][:3, 3])
    rest = np.array([m * h0[0], h0[1], min(h0[2], -26.0)])                      # the idle's, sunk out of the view
    rest_pole = np.array([m * e0[0], e0[1], e0[2]])
    hand = [(k[0], rest if k[1] is None else k[1]) for k in KEYS_1P]
    pole = [(k[0], rest_pole if k[2] is None else k[2]) for k in KEYS_1P]
    frames, seen = [], []
    for f in range(anim.num_frames):
        t = f / FPS
        loc = [x.copy() for x in base]
        w1 = rt.world1(loc)
        S = w1[iu][:3, 3]
        h, p = curve(hand, t), curve(pole, t)
        H = (cam @ np.r_[m * h[0], h[1], h[2], 1])[:3]
        if np.linalg.norm(H - S) > REACH_MAX * reach:
            H = S + (H - S) / np.linalg.norm(H - S) * REACH_MAX * reach
        P = S + cam[:3, :3] @ np.array([m * p[0], p[1], p[2]])
        target = w1[ih].copy()
        target[:3, 3] = H
        rt.solve_arm(loc, w1, (iu, ifa, ih), target, P)
        target[:3, :3] = unit3(w1[ifa]) @ hand_local
        rt.solve_arm(loc, w1, (iu, ifa, ih), target, P)
        frames.append(loc)
        q = local(w1[ih][:3, 3])
        seen.append(q[1] > 1 and abs(q[0]) / q[1] < HALF_FOV and abs(q[2]) / q[1] < HALF_FOV * 9 / 16)
    for i, tr in enumerate(anim.tracks):
        for f, loc in enumerate(frames):
            tt, q, s = R1P.split(loc[i])
            if f and sum(x * y for x, y in zip(q, tr.rotations[f - 1])) < 0:
                q = [-x for x in q]
            tr.translations[f], tr.rotations[f], tr.scales[f] = tt, q, [s, s, s]
    for f in range(anim.num_frames):
        fingers(anim, f, f / FPS, side, grip, relaxed)
    return anim, [f for f, v in enumerate(seen) if v]


def fix_signs(anim):
    for tr in anim.tracks:
        for f in range(1, len(tr.rotations)):
            if sum(x * y for x, y in zip(tr.rotations[f], tr.rotations[f - 1])) < 0:
                tr.rotations[f] = [-x for x in tr.rotations[f]]


def save(path, anim, floats):
    fix_signs(anim)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    FLOATS.write(path, ADS.havok_blocks(anim), floats, ptr_size=8)
    ADS.check_blocks(path)
    with open(path, 'rb') as fh:
        blob = fh.read()
    ANN.check_string_alignment(ANN.Packfile(blob), path)
    if FLOATS.read(blob) is None:
        sys.exit('%s: no float tracks' % path)
    got = A.load_skyrim_animation(path)
    ADS.check_finite(got, path)
    if [(round(x.time, 3), x.text) for x in got.annotations] != [(STOP, 'OffsetGPMAStop')]:
        sys.exit('%s: the stop annotation is missing: %r' % (path, got.annotations))
    if got.num_frames != anim.num_frames or abs(got.duration - anim.duration) > 1e-3:
        sys.exit('%s: length differs after writing' % path)
    return got


def value(op, number):
    return {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0',
            'Value A': {'graphVariable': 'iGPMAAnimationType', 'graphVariableType': 'Int'}, 'Comparison': op, 'Value B': {'value': float(number)}}


BODY = [PELVIS, *SPINE, NECK, HEAD] + ['NPC %s %s' % (s, n % s) for s in 'RL' for n in (
    'Clavicle [%sClv]', 'UpperArm [%sUar]', 'Forearm [%sLar]', 'Hand [%sHnd]', 'Thigh [%sThg]', 'Calf [%sClf]', 'Foot [%sft ]')]


def preview(rig, rt, rows3, rows1, path):
    """Stick figures: per third-person clip a row from behind the shoulder (the game's camera) and one from the side; per
    first-person clip a row through a 100-degree camera."""
    from PIL import Image, ImageDraw
    frames = [0, 5, 8, 10, 12, 13, 14, 16, 18, 20, 24]
    cell = 150
    img = Image.new('RGB', (cell * len(frames), cell * (2 * len(rows3) + len(rows1))), (28, 28, 32))
    d = ImageDraw.Draw(img)
    row = 0
    for label, anim, side in rows3:
        for view in ('behind', 'side'):
            for c, f in enumerate(frames):
                w = rig.world(anim, f)
                ox, oy = c * cell + cell // 2, row * cell + cell - 8
                for n in BODY:
                    if n not in rig.index:
                        continue
                    b = rig.index[n]
                    p = rig.parents[b]
                    if p < 0:
                        continue
                    a, e = w[p][:3, 3], w[b][:3, 3]
                    ax = 0 if view == 'behind' else 1
                    col = (255, 140, 60) if ('NPC %s ' % side) in n and any(k in n for k in ('Arm', 'arm', 'Hand')) else (170, 170, 190)
                    d.line([(ox + a[ax], oy - a[2]), (ox + e[ax], oy - e[2])], fill=col, width=3)
                hd = w[rig.index[HEAD]][:3, 3]
                ax = 0 if view == 'behind' else 1
                d.ellipse([ox + hd[ax] - 6, oy - hd[2] - 12, ox + hd[ax] + 6, oy - hd[2]], outline=(170, 170, 190))
                d.text((c * cell + 3, row * cell + 2), '%s %s %.2f' % (label, view, f / FPS), fill=(230, 230, 230))
            row += 1
    for label, anim, side in rows1:
        for c, f in enumerate(frames):
            w = rt.world1(rt.locals1(anim, f))
            inv = np.linalg.inv(w[rt.cam1])
            ox, oy, box = c * cell + cell // 2, row * cell + cell // 2, cell * 0.46
            d.rectangle([ox - box, oy - box * 9 / 16, ox + box, oy + box * 9 / 16], outline=(90, 90, 110))
            for n in ('Clavicle [%sClv]', 'UpperArm [%sUar]', 'Forearm [%sLar]', 'Hand [%sHnd]', 'Finger20 [%sF20]', 'Finger21 [%sF21]'):
                b = rt.i1['NPC %s %s' % (side, n % side)]
                q = [(inv @ np.r_[w[k][:3, 3], 1])[:3] for k in (rt.sk1.parents[b], b)]
                if min(q[0][1], q[1][1]) < 1:
                    continue
                pt = [(ox + v[0] / v[1] / HALF_FOV * box, oy - v[2] / v[1] / HALF_FOV * box) for v in q]
                d.line(pt, fill=(255, 140, 60), width=4)
            d.text((c * cell + 3, row * cell + 2), '%s 1P %.2f' % (label, f / FPS), fill=(230, 230, 230))
        row += 1
    img.save(path)


def main():
    args = sys.argv[1:]
    opt = {}
    for k in ('--out', '--preview'):
        if k in args:
            i = args.index(k)
            opt[k] = args[i + 1]
            del args[i:i + 2]
    root = args[0] if args else ADS.TOOLS['modlistRoot']
    with open(RAGE_JSON, encoding='utf-8') as fh:
        throw = json.load(fh)['throw']
    code, hips, views = throw['code'], throw['hips'], throw['views']
    if len(hips) > 10 or len(views) > 10:
        sys.exit('THROW: at most ten hip turns and ten views fit the code')
    _, mods = QRS.profile_mods(root)
    if 'Offset Movement Animation - Nemesis - Modders Resource' not in mods:
        sys.exit('Offset Movement Animation - Nemesis - Modders Resource is not enabled: the overlay state is missing')
    bsa = _bsa.listing(os.path.join(root, 'Stock Game', 'Data', 'Skyrim - Animations.bsa'))
    tmp = os.path.join(os.environ.get('TEMP', '.'), '_gadgetthrow.hkx')

    def vanilla(*parts):
        return _bsa.read(bsa[0], bsa[1]['\\'.join(parts).lower()])

    def load(data, how=A.load_skyrim_animation):
        with open(tmp, 'wb') as fh:
            fh.write(data)
        got = how(tmp)
        os.remove(tmp)
        return got

    sk3 = load(_bsa.read(bsa[0], bsa[1][R3P.SKELETON]), A.load_skyrim_skeleton)
    sk1 = load(_bsa.read(bsa[0], bsa[1][ADS.SKELETON]), A.load_skyrim_skeleton)
    rig, rt = R3P.Rig3P(sk3), R1P.Retarget(sk1, sk3)
    d3, d1 = vanilla(*ANIMS_3P, 'dw1hm1hmidle.hkx'), vanilla(*ANIMS_1P, 'dw1hm1hmidle.hkx')
    f3, f1 = (FLOATS.read(vanilla(*a, '1hm_shout_exhale.hkx')) for a in (ANIMS_3P, ANIMS_1P))
    idle = load(vanilla(*ANIMS_3P, 'male', 'mt_idle.hkx'))
    relaxed = {n: list(idle.tracks[i].rotations[0]) for n, i in rig.index.items() if 'Finger' in n and i < len(idle.tracks)}
    base = opt.get('--out') or os.path.join(root, 'mods', PC)
    oar3 = os.path.join(base, *ANIMS_3P, 'OpenAnimationReplacer', MOD)
    oar1 = os.path.join(base, *ANIMS_1P, 'OpenAnimationReplacer', MOD)
    for p in (oar3, oar1):
        if os.path.isdir(p):
            shutil.rmtree(p)
    desc = 'Landmines and the Cryo Grenade are thrown overhand, over any stance (Zenderal Prophecy, ZP_GadgetThrow).'
    rows3, rows1, n = [], [], 0
    for hi, (side, word) in enumerate((('R', 'right'), ('L', 'left'))):
        for yi, h in enumerate(hips):
            anim, worst, strain, rep = build_3p(rig, lambda: load(d3), idle, side, float(h), relaxed)
            sub = os.path.join(oar3, 'Throw %s, hips %+d' % (word, h))
            got = save(os.path.join(sub, CLIP_3P), anim, f3)
            first = code + 100 * hi + 10 * yi
            ADS.write_config(sub, {'name': 'Throw %s hand, hips %+d' % (word, h), 'description': desc, 'priority': PRIORITY + first - code,
                                   'replaceOnEcho': True, 'conditions': [value('>=', first), value('<', first + 10)]})
            print('  3P %-5s hips %+4d: hand miss <= %.2f, wrist strain <= %.0f; %s' % (word, h, worst, strain, rep))
            if worst > 0.5:
                sys.exit('the hand missed its key by %.2f' % worst)
            if h in (5, -85):
                rows3.append(('%s %+d' % (side, h), got, side))
            n += 1
        for vi, v in enumerate(views):
            anim, seen = build_1p(rt, lambda: load(d1), side, v, relaxed)
            sub = os.path.join(oar1, 'Throw %s, view %d' % (word, vi))
            got = save(os.path.join(sub, CLIP_1P), anim, f1)
            ADS.write_config(sub, {'name': 'Throw %s hand, view %d' % (word, vi), 'description': desc, 'priority': PRIORITY + 10 * hi + vi, 'replaceOnEcho': True,
                                   'conditions': [{'condition': 'OR', 'requiredVersion': '1.0.0.0', 'Conditions': [
                                       value('==', code + 100 * hi + 10 * yi + vi) for yi in range(len(hips))]}]})
            print('  1P %-5s view %d (Spine2 at %s, turned %+d): the hand is in view on frames %s-%s (%d frames, %.2f s)' % (
                word, vi, v[:3], v[3], seen[0] if seen else '-', seen[-1] if seen else '-', len(seen), len(seen) / FPS))
            if len(seen) < 10:
                sys.exit('the throwing hand is in view for only %d frames' % len(seen))
            rows1.append(('%s v%d' % (side, vi), got, side))
            n += 1
    for p in (oar3, oar1):
        ADS.write_config(p, {'name': MOD, 'author': 'Zenderal', 'description': desc})
    print('%d clips in %s' % (n, base))
    if '--preview' in opt:
        preview(rig, rt, rows3, rows1, opt['--preview'])
        print('preview:', opt['--preview'])


if __name__ == '__main__':
    main()
