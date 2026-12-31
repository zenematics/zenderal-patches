"""The Soulglass poses (curator 2026-12-31, his generated reference picture 13:55: "this is what I want": the left arm held out
forward at chest height, slightly bent, the open hand palm UP, the orb floating just above the palm).

Built on the game's own left-hand magic clips (the body, right arm and head keep each clip's motion): every frame the left arm is
re-solved onto a hand target along REACH_DIR from the shoulder, at a reach fraction that depends on the clip's role (PROFILES:
rest = the picture; the charge draws the arm back a little; the release thrusts it out and back), then the hand is aimed palm up
(leaning PALM_TILT_DEG toward the viewer), fingers forward.

The arm is solved THE WAY THE GAME'S CLIPS ARE BUILT, measured on mlh_idle/selfchargeloop/selfconcentration/aimedconcentration/
release (tools 22 scratch): the forearm and the two forearm twist bones carry NO roll (0..-6 deg from the reference pose in every
clip); the forearm only hinges about its reference-local -x (45..83 deg in the charge loop); the roll of the arm lives in the
upper arm (-5..-96 deg) and in the hand's own twist (-38..+57 deg). The first cut of this module put 200 deg of roll on the twist
bones and the arm came out "warped and twisted" (his screenshots 14:05). So: the elbow swivel angle is scanned, for each the
upper arm's roll is fixed by the hinge (the hinge axis must be normal to the shoulder-elbow-hand plane), the forearm is the
source clip's local rotation re-bent about that hinge, and the hand takes the rest; the swivel (and a little palm roll / finger
yaw slack) is chosen to keep the hand's twist and swing and the upper arm's roll inside what the game's clips use.

The clip is rewritten with PyNifly's anim_skyrim plus the source's float tracks (src/PistolRamrodReload/tools/hkx_floats.py:
without them the engine hides the magic nodes, and the orb with them)."""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
sys.path.insert(0, os.path.join(TOOLS['pynifly'], 'hkx'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'PistolRamrodReload', 'tools'))
import anim_skyrim as A  # noqa: E402
import hkx_floats  # noqa: E402

HAND = 'NPC L Hand [LHnd]'
FOREARM = 'NPC L Forearm [LLar]'
UPPERARM = 'NPC L UpperArm [LUar]'
RIGHT_UPPERARM = 'NPC R UpperArm [RUar]'
CAMERA = 'Camera1st [Cam1]'
HINGE_LOCAL = np.array([-1.0, 0.0, 0.0])            # the elbow hinge in the forearm's reference-local frame (measured)
PALM_TILT_DEG = {'_1stperson': 25.0, '': 12.0}      # the palm leans this much from straight up toward the viewer
REACH_DIR = {'_1stperson': (0.97, -0.05, -0.22), '': (0.90, 0.25, -0.42)}   # 16:05: 'needs lowering more' at -0.26   # 3P: shoulder height, a little left, nearly straight (his reference picture, 15:35: 'raised too high' before)   # (forward, left/outward, up) from the shoulder (further out = more supination needed)
# e = how far the arm is thrust: 0 drawn back (the charge), 0.5 the picture (rest), 1 the full thrust (the release's peak)
REACH = lambda e: 0.84 + 0.12 * e                   # noqa: E731  fraction of upper arm + forearm (0.96 at the full thrust: the reference pose's own 24 deg elbow bend is the straightest the rig goes)
RISE = lambda e: 0.12 * max(0.0, e - 0.5) * 2      # noqa: E731  added to the up component on the thrust
PROFILES = {                                        # clip role -> e(p) over normalised clip time p
    'rest': lambda p: 0.5,
    'precharge': lambda p: 0.5 - 0.5 * (3 * p * p - 2 * p * p * p),                           # rest -> drawn back
    'charge': lambda p: 0.0,
    'release': lambda p: (math.sin(math.pi / 2 * p / 0.35) if p < 0.35                        # thrust out...
                          else 1.0 - 0.5 * (1 - math.cos(math.pi * (p - 0.35) / 0.65)) / 1.0 * 1.0),   # ...and ease back to rest (0.5)
}
# what the game's clips use (measured): the search keeps the hand and upper arm inside these
# THE WRIST IS NEVER INVENTED (15:10). Every hand rotation the solver may use comes from the game's own mlh_* clips of that view (a
# library of hand locals + finger locals, every third frame of every clip, built by tools/21): a free hand turn of -70 deg sheared the
# first-person wrist ("the arm is crooked and warped", his 15:03 recording), and the clips never twist the hand that way. The search
# picks the library wrist + the elbow swivel that puts the palm closest to up (3P: mlh_pretelekinesis's palm-up hand, 0.98; 1P:
# mlh_wardcharge's, 0.89 with the elbow swung out 30 deg), keeps that wrist for the whole clip, and only moves the arm.
# FIRST PERSON IS CONSTRUCTED, NOT SEARCHED (15:30, his 15:2x screenshot: hand at the left edge, elbow swung inward "that's not how
# elbows work"). The hand sits at a fixed spot in the CAMERA's frame (so it never bobs), the elbow is swung OUTWARD and down like the
# game's own aimed-ready pose (swivel +20; the search had picked -35, inward), and the wrist is the T-pose wrist supinated by a fixed
# angle inside the authored range (readyloop sits at -26, selfcharge at +57; palm-up with fingers forward needs about +60).
CAM_HAND = {'rest': (-15.0, 34.0, -12.0), 'charge': (-14.0, 27.0, -10.0), 'release': (-13.0, 40.0, -8.0)}   # 16:00: moved left out of the aiming view (was x -4)   # (right, forward, up) in the camera's frame
SWIVEL_1P = 20.0
FINGER_TILT_DEG = 15.0                                         # the fingers point forward and this much up: a cupped hand under the orb
# SUPINATION LIVES IN THE FOREARM (15:45). With the fingers forward, this rig's hand twist about its own z (= the forearm axis) turns the
# palm DOWN, so palm-up needs ~-90..-100 deg of it (the 3P self-release clip itself goes to -66). MEASURED on the game's clips, both views,
# every frame: ForearmTwist1 (near the wrist) rolls about its local x by 1.0 x the hand's twist, ForearmTwist2 (near the elbow) by 0.5 x,
# so the sleeve twists gradually. Both bones are REPLACED from the new hand's twist (the source's keys follow the hand we took out: that
# was the 27-57 deg per-frame steps). The 14:05 cut put 200 deg on them (the "warped and twisted" arm); the 15:15 cut rolled the
# upper arm to -114 instead (the "crooked" one).
TWIST_SHARE = {'NPC L ForearmTwist1 [LLt1]': 1.0, 'NPC L ForearmTwist2 [LLt2]': 0.5}
UPPER_TWIST = {'_1stperson': (-90.0, 5.0), '': (-110.0, 5.0)}   # the upper arm's roll (measured: 1P 4..-84, 3P -23..-96)
SWIVEL = {'_1stperson': (-35.0, 50.0), '': (-20.0, 60.0)}      # the elbow's swing from straight down (measured: 1P -2..50, 3P 12..58; 1P needs -30 for the palm)
FINGERS_FWD_MIN = 0.3                                          # the fingers may turn inward, not back
SKELETONS = {'_1stperson': 'meshes\\actors\\character\\_1stperson\\characterassets\\skeletonfirst.hkx',
             '': 'meshes\\actors\\character\\character assets\\skeleton.hkx'}


def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat_quat(m):
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    n = math.sqrt(sum(c * c for c in q))
    return [c / n for c in q]


def world(sk, anim, f):
    out = [None] * len(sk.parents)
    for i, p in enumerate(sk.parents):
        t = anim.tracks[i]; m = np.eye(4); m[:3, :3] = quat_mat(t.rotations[f]) * t.scales[f][0]; m[:3, 3] = t.translations[f]
        out[i] = m if p < 0 else out[p] @ m
    return out


def unit(v):
    return v / np.linalg.norm(v)


def axis_angle(axis, ang):
    axis = unit(np.asarray(axis, dtype=float)); x, y, z = axis; c, s, C = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def twist_about(R, axis):
    """The signed angle of rotation matrix R's twist component about `axis` (swing-twist split)."""
    q = mat_quat(R); v = np.array(q[:3]); w = q[3]; a = unit(np.asarray(axis, dtype=float))
    p = v @ a
    tw = np.array([p * a[0], p * a[1], p * a[2], w]); n = np.linalg.norm(tw)
    if n < 1e-9:
        return 0.0
    tw /= n
    if tw[3] < 0:                                                              # the same rotation, scalar part positive: angle in (-180, 180]
        tw = -tw
    return 2.0 * math.atan2(tw[:3] @ a, tw[3])


def signed_angle(a, b, axis):
    a = unit(np.asarray(a, dtype=float)); b = unit(np.asarray(b, dtype=float)); axis = unit(np.asarray(axis, dtype=float))
    a = unit(a - axis * (a @ axis)); b = unit(b - axis * (b @ axis))
    return math.atan2(np.cross(a, b) @ axis, a @ b)


def slerp(q0, q1, w):
    q0 = np.asarray(q0, dtype=float); q1 = np.asarray(q1, dtype=float)
    if q0 @ q1 < 0:
        q1 = -q1
    d = max(-1.0, min(1.0, float(q0 @ q1)))
    if d > 0.9995:
        q = q0 + w * (q1 - q0); return list(q / np.linalg.norm(q))
    th = math.acos(d); return list((math.sin((1 - w) * th) * q0 + math.sin(w * th) * q1) / math.sin(th))


def frame_from(z, x_hint):
    """A rotation matrix with +z along z and +x as close to x_hint as possible."""
    z = unit(np.asarray(z, dtype=float)); x = np.asarray(x_hint, dtype=float); x = unit(x - z * (x @ z)); y = np.cross(z, x)
    return np.stack([x, y, z], axis=1)


class Arm:
    """The left arm of one view's skeleton: solves shoulder/elbow for a hand position with a library (game-authored) wrist."""

    def __init__(self, sk):
        self.sk = sk; idx = {n: i for i, n in enumerate(sk.bones)}
        self.iu, self.ifa, self.ih = idx[UPPERARM], idx[FOREARM], idx[HAND]
        assert sk.parents[self.ih] == self.ifa and sk.parents[self.ifa] == self.iu
        self.icl = sk.parents[self.iu]
        self.ref = {i: quat_mat(sk.reference_pose[i].rotation) for i in (self.iu, self.ifa, self.ih)}
        self.fingers = [i for i, n in enumerate(sk.bones) if 'NPC L Finger' in n]
        self.hinge_u = self.ref[self.ifa] @ HINGE_LOCAL                      # the hinge axis in the upper arm's frame

    def chain(self, w, S, H, phi, up):
        """Upper arm + forearm world rotations for hand target H with the elbow swung phi deg from straight down (None if the hinge
        cannot do it), plus the upper arm's roll vs its reference."""
        a = float(np.linalg.norm(w[self.ifa][:3, 3] - w[self.iu][:3, 3])); b = float(np.linalg.norm(w[self.ih][:3, 3] - w[self.ifa][:3, 3]))
        d = float(np.linalg.norm(H - S)); d = min(max(d, abs(a - b) + 1e-3), a + b - 1e-3); u = unit(H - S)
        cos_a = (a * a + d * d - b * b) / (2 * a * d); r = a * math.sqrt(max(0.0, 1 - cos_a * cos_a)); C = S + u * a * cos_a
        down = unit(-up - u * (-up @ u)) if abs(up @ u) < 0.98 else unit(np.cross(u, [1.0, 0, 0])); side = np.cross(u, down)
        E = C + r * (math.cos(math.radians(phi)) * down + math.sin(math.radians(phi)) * side)
        u_dir = unit(E - S); f_dir = unit(H - E); m = np.cross(u_dir, f_dir)
        if np.linalg.norm(m) < 1e-4:
            return None
        m = unit(m); clav_inv = np.linalg.inv(w[self.icl][:3, :3] / np.linalg.norm(w[self.icl][:3, 0]))
        for s in (1.0, -1.0):
            R_u = frame_from(u_dir, s * m) @ frame_from([0, 0, 1], self.hinge_u).T    # local z -> u_dir, local hinge -> s*m
            z0 = R_u @ self.ref[self.ifa] @ np.array([0, 0, 1.0])
            bend = signed_angle(z0, f_dir, R_u @ self.hinge_u)
            if not (math.radians(1) < bend < math.radians(165)):
                continue                                                    # an elbow bends one way
            R_f = R_u @ self.ref[self.ifa] @ axis_angle(HINGE_LOCAL, bend)
            tw_u = math.degrees(twist_about(self.ref[self.iu].T @ clav_inv @ R_u, [0, 0, 1]))
            return R_u, R_f, tw_u, math.degrees(bend), E
        return None

    def construct(self, w, S, H, up, fwd, phi):
        """Upper arm + forearm for hand target H with the elbow swung phi deg outward; the hand set to palm-up, fingers forward (tilted
        FINGER_TILT_DEG up), thumb outward; the roll this needs about the forearm axis is returned for the twist bones."""
        a = float(np.linalg.norm(w[self.ifa][:3, 3] - S)); b = float(np.linalg.norm(w[self.ih][:3, 3] - w[self.ifa][:3, 3]))
        d = float(np.linalg.norm(H - S))
        if d > 0.93 * (a + b):                                                     # the walk/run clips carry the shoulder 5-7 units behind the
            H = S + unit(H - S) * 0.93 * (a + b)                                   # camera: pull the hand in along its line rather than lock the elbow
        ch = self.chain(w, S, H, phi, up); assert ch is not None, 'the hinge cannot reach the target'
        R_u, R_f, tw_u, bend, E = ch
        z = unit(fwd * math.cos(math.radians(FINGER_TILT_DEG)) + up * math.sin(math.radians(FINGER_TILT_DEG)))
        y = -up; y = unit(y - z * (y @ z)); x = np.cross(y, z)
        R_h = np.stack([x, y, z], axis=1)
        roll = math.degrees(twist_about(self.ref[self.ih].T @ R_f.T @ R_h, [0, 0, 1]))   # about the fingers = the forearm axis
        return R_u, R_f, R_h, dict(phi=phi, bend=bend, tw_u=tw_u, roll=roll, palm_up=float(-R_h[:, 1] @ up), fingers_fwd=float(R_h[:, 2] @ fwd), E=E, entry=None)

    def solve(self, w, S, H, up, fwd, view, library, prev=None):
        """-> (R_u, R_f, R_h, info). prev: the last frame's info (its wrist is kept, the swivel moves a little)."""
        (u_lo, u_hi), (s_lo, s_hi) = UPPER_TWIST[view], SWIVEL[view]
        phis = range(int(s_lo), int(s_hi) + 1, 5) if prev is None else range(prev['phi'] - 8, prev['phi'] + 9, 4)
        entries = library if prev is None else [prev['entry']]
        best = None
        for phi in phis:
            ch = self.chain(w, S, H, phi, up)
            if ch is None:
                continue
            R_u, R_f, tw_u, bend, E = ch
            pen_arm = max(0.0, u_lo - tw_u) ** 2 + max(0.0, tw_u - u_hi) ** 2 + max(0.0, s_lo - phi) ** 2 + max(0.0, phi - s_hi) ** 2
            pen_arm += 0 if prev is None else 0.5 * abs(phi - prev['phi'])
            for entry in entries:
                R_h = R_f @ entry['hand']; palm = -R_h[:, 1]; fing = R_h[:, 2]
                score = 100.0 * (palm @ up) - 30.0 * max(0.0, FINGERS_FWD_MIN - fing @ fwd) - pen_arm
                if best is None or score > best[0]:
                    best = (score, R_u, R_f, R_h, dict(phi=phi, bend=bend, tw_u=tw_u, palm_up=float(palm @ up), fingers_fwd=float(fing @ fwd), entry=entry, E=E))
        assert best is not None
        return best[1], best[2], best[3], best[4]


def pose(view, clip_bytes, skeleton_bytes, tmp_dir, tag, role, library):
    """clip_bytes (a Havok packfile of a left-hand magic clip for `view`) -> the same clip with the left arm in the Soulglass pose
    for `role` (a PROFILES key), as bytes. library: [{'name', 'frame', 'hand': 3x3, 'fingers': {bone index: quat}}] from the view's
    own mlh_* clips."""
    os.makedirs(tmp_dir, exist_ok=True)
    sk_path = os.path.join(tmp_dir, f'skeleton{view}.hkx'); open(sk_path, 'wb').write(skeleton_bytes)
    src = os.path.join(tmp_dir, f'{tag}{view}_src.hkx'); open(src, 'wb').write(clip_bytes)
    sk = A.load_skyrim_skeleton(sk_path); anim = A.load_skyrim_animation(src)
    assert len(anim.tracks) == len(sk.bones), (len(anim.tracks), len(sk.bones))
    arm = Arm(sk); idx = {n: i for i, n in enumerate(sk.bones)}
    rdir = REACH_DIR[view]; prof = PROFILES[role]
    up = np.array([0.0, 0.0, 1.0]); infos = []; dists = []

    def set_rot(i, parent_world, Rw):
        local = np.linalg.inv(parent_world[:3, :3] / np.linalg.norm(parent_world[:3, 0])) @ Rw
        anim.tracks[i].rotations[f] = mat_quat(local)

    def mat4(i):
        return np.vstack([np.hstack([quat_mat(anim.tracks[i].rotations[f]), np.array(anim.tracks[i].translations[f])[:, None]]), [0, 0, 0, 1]])

    for f in range(anim.num_frames):
        w = world(sk, anim, f)
        if CAMERA in idx:
            fwd = w[idx[CAMERA]][:3, 1].copy()                                     # 1P: the camera's forward
        else:
            fwd = np.array([0.0, 1.0, 0.0])                                        # 3P: the clip's own forward (in-place clips)
        fwd[2] = 0.0; fwd = unit(fwd); left = unit(np.cross(up, fwd))
        e = prof(f / max(1, anim.num_frames - 1))
        S = w[arm.iu][:3, 3].copy(); a = float(np.linalg.norm(w[arm.ifa][:3, 3] - S)); b = float(np.linalg.norm(w[arm.ih][:3, 3] - w[arm.ifa][:3, 3]))
        if CAMERA in idx:
            # e: 0 = charge (drawn back), 0.5 = rest, 1 = release (thrust): blend the three camera-frame spots
            c0, c1, c2 = (np.array(CAM_HAND[k]) for k in ('charge', 'rest', 'release'))
            ch = c0 + (c1 - c0) * (e / 0.5) if e <= 0.5 else c1 + (c2 - c1) * ((e - 0.5) / 0.5)
            cam = w[idx[CAMERA]]; H = (cam @ np.append(ch, 1.0))[:3]
            R_u, R_f, R_h, info = arm.construct(w, S, H, up, fwd, SWIVEL_1P)
        else:
            H = S + unit(rdir[0] * fwd + rdir[1] * left + (rdir[2] + RISE(e)) * up) * REACH(e) * (a + b)
            R_u, R_f, R_h, info = arm.solve(w, S, H, up, fwd, view, library, infos[-1] if infos else None)
        set_rot(arm.iu, w[arm.icl], R_u)
        wu = w[arm.icl] @ mat4(arm.iu)
        set_rot(arm.ifa, wu, R_f)
        wfa = wu @ mat4(arm.ifa)
        set_rot(arm.ih, wfa, R_h)
        hand_twist = twist_about(arm.ref[arm.ih].T @ R_f.T @ R_h, [0, 0, 1])      # the hand's roll about the forearm axis vs the T-pose
        for name, share in TWIST_SHARE.items():                                    # the twist bones follow it the way the game's clips do
            i = idx[name]; L = quat_mat(sk.reference_pose[i].rotation) @ axis_angle([1.0, 0, 0], share * hand_twist)
            anim.tracks[i].rotations[f] = mat_quat(L)
        hp = (wfa @ np.append(anim.tracks[arm.ih].translations[f], 1.0))[:3]; dists.append(float(np.linalg.norm(hp - H)))
        if info['entry'] is not None:
            for i, q in info['entry']['fingers'].items():                          # the library wrist's own fingers
                anim.tracks[i].rotations[f] = list(q)
        infos.append(info)
    floats = hkx_floats.read(clip_bytes)
    out = os.path.join(tmp_dir, f'{tag}{view}_{role}.hkx')
    hkx_floats.write(out, anim, floats, ptr_size=8)
    chk = A.load_skyrim_animation(out); assert chk.num_frames == anim.num_frames and len(chk.tracks) == len(anim.tracks), 'rewrite changed the clip shape'
    w = world(sk, chk, 0); got = -w[arm.ih][:3, 1]
    assert got[2] > 0.6, got                                                   # the written clip really reads palm-up
    assert max(dists) < 8.0, max(dists)                                        # the hand reached its target every frame (the walk/run pull-in is up to ~6 units)
    i0 = infos[0]
    wrist = f'wrist from {i0["entry"]["name"]} f{i0["entry"]["frame"]}' if i0['entry'] else f'forearm roll {i0["roll"]:.0f}'
    print(f'  {role:9s} {view or "3p":10s}: hand {w[arm.ih][:3, 3].round(1)} palm {got.round(2)} (fingers fwd {i0["fingers_fwd"]:.2f}); {wrist}; '
          f'elbow swivel {min(i["phi"] for i in infos)}..{max(i["phi"] for i in infos)} bend {i0["bend"]:.0f}; upper-arm twist {min(i["tw_u"] for i in infos):.0f}..{max(i["tw_u"] for i in infos):.0f}; '
          f'{anim.num_frames} frames, {len(floats.slots)} float slots kept')
    return open(out, 'rb').read()


def build_library(view, skeleton_bytes, clips, tmp_dir, step=3):
    """clips: [(name, bytes)] of the view's mlh_* clips -> the wrist library for pose()."""
    os.makedirs(tmp_dir, exist_ok=True)
    sk_path = os.path.join(tmp_dir, f'skeleton{view}.hkx'); open(sk_path, 'wb').write(skeleton_bytes)
    sk = A.load_skyrim_skeleton(sk_path); arm = Arm(sk); lib = []
    for name, data in clips:
        pth = os.path.join(tmp_dir, 'library_probe.hkx'); open(pth, 'wb').write(data); a = A.load_skyrim_animation(pth)
        if len(a.tracks) != len(sk.bones):
            continue
        for f in range(0, a.num_frames, step):
            lib.append({'name': name, 'frame': f, 'hand': quat_mat(a.tracks[arm.ih].rotations[f]),
                        'fingers': {i: tuple(a.tracks[i].rotations[f]) for i in arm.fingers}})
    assert len(lib) > 100, len(lib)
    return lib
