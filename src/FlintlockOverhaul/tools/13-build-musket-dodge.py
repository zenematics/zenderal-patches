"""Musket dodges: the gun stays in its resting hold (curator 2026-12-26: "dodging with muskets puts the musket in a
weird position sideways aiming, I want the weapon to remain resting in hands while dodging").

Why it went sideways. First person: nothing gives crossbow-type weapons a dodge clip, so TK Dodge's own played, which
hold a sword: the gun hung ~57 units under the camera, its barrel 25 deg off the view. That is inside
ZenMusketHandling's SightsMaxAngle (45; the resting hold is ~57 deg off, so it is left alone), so the gun-aim
correction pulled the turned gun's sight onto the crosshair (its log: "Gun aim on ... 1P sights" at every dodge).
Third person: Dynamic Dodge's unconditional step dodges (70110-70114) let the left hand go 50-78 units off the gun.

First person (`_1stperson`, into Zenderal - Patch Collection): the resting hold `crossbow_idleheld` carried rigidly by
the camera node, with a small dip of our own; length and `animmotion` root motion are those of the winning dodge clip,
so the dodge travels and lasts the same. Every crossbow-type weapon in hand (OAR type 9): they share the clip and the
fault.

Third person (into Zenderal - Musket Ramrod Reload, which already holds clips derived from other mods; tools/09 wipes
that folder, so run this after 09-12): Dynamic Dodge's step dodges with their root, hips and legs untouched; the spine is
turned back to the resting stance (TILT of the hips' lean kept, the waist twisted at most ~TWIST deg from the hips),
and everything above it is the musket's own resting hold (tools/09's `crossbow_idleheld`). Muskets only. The rolls
(DodgeBack.hkx, ...) are left alone: StepDodge is on in the list, and a roll cannot keep the torso up.
PERMISSION: these are modified copies of Dynamic Dodge Animation's clips (Nexus 79598); ask its author before the list
ships them. Nothing third-party is committed.

Rerun after TK Dodge, Dynamic Dodge or tools/09 changes.
Usage:  python src/FlintlockOverhaul/tools/13-build-musket-dodge.py [<modlist root>]
"""
import importlib.util
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R1P = _load('ramrod1p', os.path.join(HERE, '10-build-ramrod-reload-1p.py'))
FLOATS = _load('hkx_floats', os.path.join(SRC, 'PistolRamrodReload', 'tools', 'hkx_floats.py'))
ANN = _load('hkx_annotate', os.path.join(SRC, 'FHRFirstPerson', 'tools', 'hkx_annotate.py'))
R3P, ADS, QRS, _bsa, A = R1P.R3P, R1P.ADS, R1P.QRS, R1P._bsa, R1P.anim_skyrim

MOD = 'Zenderal - Musket Dodge'
PC = 'Zenderal - Patch Collection'
PRIORITY = 764200          # above Bow Charge Plus' optional dodge set (764160) and Dynamic Dodge (70110-70144)
CLIPS_1P = ['DodgeBack.hkx', 'DodgeLeft.hkx', 'DodgeRight.hkx', 'SneakRun_ForwardRoll.hkx']   # the 1P graph's four
DIP = 1.5                  # first person: the gun sinks this many units in the view at mid-dodge
CAM_DIP = 10.0             # the camera node's own dip, as deep as TK Dodge's clips have it
SIGHTS_MAX = 45.0          # ZenMusketHandling.ini SightsMaxAngle: the barrel must stay further off the view
DYNAMIC = 'Dynamic Dodge Animation'
DYNAMIC_OAR = R3P.ANIMS_3P + ['OpenAnimationReplacer', 'Dynamic Dodge - TK Dodge RE-0.55-rc3']
SUBMODS = ['70110', '70111', '70112', '70113', '70114']
TILT = 0.2                 # share of the hips' lean the torso keeps
TWIST = 45.0               # the waist turns at most this far (deg) from the resting stance
SPINE = [('NPC Spine [Spn0]', 1 / 3), ('NPC Spine1 [Spn1]', 2 / 3), ('NPC Spine2 [Spn2]', 1.0)]
LONGEST = 90.0             # the longest musket's muzzle, units from the grip (tools/09)
DRAWN = {'condition': 'IsWeaponDrawn', 'requiredVersion': '1.0.0.0'}
CROSSBOW = {'condition': 'IsEquippedType', 'requiredVersion': '1.0.0.0', 'Type': {'value': 9.0}, 'Left hand': False}


def quat(m):
    return ADS.mat_quat(m)


def slerp_rot(a, b, w):
    return ADS.quat_mat(ADS.slerp(quat(a), quat(b), w))


def write_locals(anim, frames):
    """frames: per frame the local 4x4 list of every track."""
    for i, t in enumerate(anim.tracks):
        t.translations, t.rotations, t.scales = [], [], []
        for loc in frames:
            tt, q, s = R1P.split(loc[i])
            if t.rotations and sum(x * y for x, y in zip(q, t.rotations[-1])) < 0:
                q = [-x for x in q]
            t.translations.append(tt)
            t.rotations.append(q)
            t.scales.append([s, s, s])


def save(path, anim, floats, source):
    """Write with float tracks (else the game hides the gun), then read everything back."""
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
    key = lambda a: [(round(x.time, 3), x.text) for x in a.annotations]  # noqa: E731
    if key(got) != key(source) or abs(got.duration - source.duration) > 1e-4 or got.num_frames != source.num_frames:
        sys.exit('%s: timing or annotations differ from the dodge clip' % path)
    return got


def first_person(rig, idle, dodge):
    """The resting hold on the camera node, for the dodge clip's length."""
    top = rig.spine2                                       # the arms' branch under the root (LookNode)
    while rig.parents[top] != 0:
        top = rig.parents[top]
    n, out = dodge.num_frames, []
    for f in range(n):
        bell = math.sin(math.pi * f / (n - 1)) ** 2
        loc = [ADS.trs(t.translations[f], t.rotations[f], t.scales[f][0]) for t in idle.tracks]
        loc[rig.cam][2, 3] -= CAM_DIP * bell
        loc[top][2, 3] -= (CAM_DIP + DIP) * bell           # the root is upright: the camera's down is -Z
        out.append(loc)
    return out


def yaw_split(d):
    """d = swing @ Rz(yaw): the turn about the vertical, and the rest."""
    x, y, z, w = quat(d)
    yaw = 2 * math.atan2(z, w)
    yaw = (yaw + math.pi) % (2 * math.pi) - math.pi
    c, s = math.cos(yaw), math.sin(yaw)
    rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return yaw, d @ rz.T


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def third_person(rig, idle, dodge):
    ix, par = rig.index, rig.parents
    pelvis, spine2 = ix['NPC Pelvis [Pelv]'], ix['NPC Spine2 [Spn2]']
    above = set()
    for i, p in enumerate(par):
        if p == spine2 or p in above:
            above.add(i)
    share = {ix[n]: k for n, k in SPINE}
    wi = rig.world(idle, 0)
    local_idle = [wi[i] if p < 0 else np.linalg.inv(wi[p]) @ wi[i] for i, p in enumerate(par)]
    limit, out = math.radians(TWIST), []
    worlds = [rig.world(dodge, f) for f in range(dodge.num_frames)]
    turns = [wd[pelvis][:3, :3] @ wi[pelvis][:3, :3].T for wd in worlds]
    yaws = [yaw_split(t)[0] for t in turns]
    follows = [y - limit * math.tanh(y / limit) for y in yaws]   # the torso follows only what the waist cannot take,
    follows = np.convolve(np.pad(follows, 3, 'edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, 'valid')   # and smoothly
    for f, (wd, turn, follow) in enumerate(zip(worlds, turns, follows)):
        swing = yaw_split(turn)[1]
        torso = slerp_rot(np.eye(3), swing, TILT) @ rot_z(follow)
        w = [None] * len(par)
        for i, p in enumerate(par):
            if i in above:
                w[i] = w[p] @ local_idle[i]
            elif i in share:
                w[i] = w[p] @ local_idle[i]
                w[i][:3, :3] = slerp_rot(turn, torso, share[i]) @ wi[i][:3, :3]
            else:
                w[i] = wd[i].copy()
        out.append([w[i] if p < 0 else np.linalg.inv(w[p]) @ w[i] for i, p in enumerate(par)][:len(dodge.tracks)])
    return out


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ADS.TOOLS['modlistRoot']
    mods_dir = os.path.join(root, 'mods')
    _, mods = QRS.profile_mods(root)
    bsa = _bsa.listing(os.path.join(root, 'Stock Game', 'Data', 'Skyrim - Animations.bsa'))
    tmp = os.path.join(os.environ.get('TEMP', '.'), '_musketdodge.hkx')

    def load(data, how=A.load_skyrim_animation):
        with open(tmp, 'wb') as fh:
            fh.write(data)
        return how(tmp)

    # ---- first person
    rig1 = ADS.Rig(load(_bsa.read(bsa[0], bsa[1][ADS.SKELETON]), A.load_skyrim_skeleton))
    src, idle_data = QRS.winner(mods_dir, mods, bsa, ADS.ANIMS_1P + ['dlc01', R1P.IDLE])
    idle, floats1 = load(idle_data), FLOATS.read(idle_data)
    if len(idle.tracks) != len(rig1.parents) or floats1 is None:
        sys.exit('%s from %s: %d tracks, floats %s' % (R1P.IDLE, src, len(idle.tracks), floats1))
    print('first person: resting hold from %s, float slots %s' % (src, floats1.slots))
    oar1 = os.path.join(mods_dir, PC, *ADS.ANIMS_1P, 'OpenAnimationReplacer', MOD)
    if os.path.isdir(oar1):
        shutil.rmtree(oar1)
    sub = os.path.join(oar1, 'Musket dodge 1P')
    rest = np.linalg.inv(rig1.weapon_in_camera(idle, 0))
    for clip in CLIPS_1P:
        src, data = QRS.winner(mods_dir, mods, bsa, ADS.ANIMS_1P + [clip])
        dodge = load(data)
        anim = load(idle_data)
        write_locals(anim, first_person(rig1, idle, dodge))
        anim.duration, anim.num_frames, anim.frame_duration = dodge.duration, dodge.num_frames, dodge.frame_duration
        anim.annotations = list(dodge.annotations)
        got = save(os.path.join(sub, clip), anim, floats1, dodge)
        off, moved = [], []
        for f in range(got.num_frames):
            m = rig1.weapon_in_camera(got, f)
            off.append(math.degrees(math.acos(np.clip(ADS.unit(m[:3, 1])[1], -1, 1))))
            moved.append(float(np.linalg.norm(m[:3, 3] - np.linalg.inv(rest)[:3, 3])))
        if min(off) < SIGHTS_MAX + 5 or max(moved) > DIP + 1.0:
            sys.exit('%s: barrel %.1f deg off the view, gun moved %.1f' % (clip, min(off), max(moved)))
        print('  %-26s (timing: %s) %.2f s; barrel %.1f-%.1f deg off the view, gun at most %.1f units from rest' % (
            clip, src, got.duration, min(off), max(off), max(moved)))
    ADS.write_config(sub, {'name': 'Musket dodge 1P', 'priority': PRIORITY, 'conditions': [DRAWN, CROSSBOW],
                           'description': 'Dodging with a musket or crossbow: it stays in its resting hold.'})
    ADS.write_config(oar1, {'name': MOD, 'author': 'Zenderal',
                            'description': 'Muskets and crossbows stay in their resting hold through a dodge.'})

    # ---- third person
    rig3 = R3P.Rig3P(load(_bsa.read(bsa[0], bsa[1][R3P.SKELETON]), A.load_skyrim_skeleton))
    reload_oar = os.path.join(mods_dir, R3P.MOD, *R3P.OAR)
    groups = {}                                            # resting hold -> the muskets that use it
    for d in sorted(os.listdir(reload_oar)):
        if d.startswith('Ramrod ') and ',' not in d:
            with open(os.path.join(reload_oar, d, 'dlc01', R1P.IDLE), 'rb') as fh:
                hold = fh.read()
            with open(os.path.join(reload_oar, d, 'config.json'), encoding='utf-8') as fh:
                groups.setdefault(hold, []).append((d[len('Ramrod '):], json.load(fh)['conditions']))
    if len(groups) != len(R3P.VARIANTS):
        sys.exit('expected %d resting holds, found %d' % (len(R3P.VARIANTS), len(groups)))
    oar3 = os.path.join(mods_dir, R3P.MOD, *R3P.ANIMS_3P, 'OpenAnimationReplacer', MOD)
    if os.path.isdir(oar3):
        shutil.rmtree(oar3)
    dynamic = os.path.join(mods_dir, DYNAMIC, *DYNAMIC_OAR)
    pelvis, foot = rig3.index['NPC Pelvis [Pelv]'], rig3.index['NPC L Foot [Lft ]']
    lhand = rig3.index['NPC L Hand [LHnd]']
    for g, (hold, muskets) in enumerate(groups.items()):
        idle = load(hold)
        label = 'hold %d' % (g + 1)
        grip = float(np.linalg.norm(rig3.in_weapon(idle, 0, lhand)))
        any_musket = {'condition': 'OR', 'requiredVersion': '1.0.0.0',
                      'Conditions': [c if len(cs) == 1 else {'condition': 'AND', 'requiredVersion': '1.0.0.0', 'Conditions': cs}
                                     for _, cs in muskets for c in cs[:1]]}
        print('third person, %s: %s' % (label, ', '.join(m for m, _ in muskets)))
        for v, name in enumerate(SUBMODS):
            folder = os.path.join(dynamic, name)
            with open(os.path.join(folder, 'config.json'), encoding='utf-8-sig') as fh:
                conds = json.load(fh)['conditions']
            sub = os.path.join(oar3, '%s %s' % (name, label))
            for clip in sorted(os.listdir(os.path.join(folder, 'TKDodge'))):
                path = os.path.join(folder, 'TKDodge', clip)
                dodge, anim = A.load_skyrim_animation(path), A.load_skyrim_animation(path)
                with open(path, 'rb') as fh:
                    floats = FLOATS.read(fh.read()) or FLOATS.read(hold) or floats1
                write_locals(anim, third_person(rig3, idle, dodge))
                got = save(os.path.join(sub, 'TKDodge', clip), anim, floats, dodge)
                low, pitch, yaw, apart, legs, speed, last = 1e9, [], [], 0, 0, 0, None
                for f in range(got.num_frames):
                    w, wd = rig3.world(got, f), rig3.world(dodge, f)
                    y, p = ADS.unit(w[rig3.weapon][:3, 1]), w[rig3.weapon][:3, 3]
                    low = min(low, (p + LONGEST * y)[2], p[2])
                    pitch.append(math.degrees(math.asin(y[2])))
                    yaw.append(math.degrees(math.atan2(y[0], y[1])))
                    apart = max(apart, abs(np.linalg.norm(rig3.in_weapon(got, f, lhand)) - grip))
                    legs = max(legs, *(float(np.linalg.norm(w[b][:3, 3] - wd[b][:3, 3])) for b in (pelvis, foot)))
                    if last is not None:
                        speed = max(speed, math.degrees(math.acos(np.clip(last @ y, -1, 1))))
                    last = y
                print('  %s %-22s gun pitch %4.0f..%3.0f yaw %4.0f..%3.0f, turns <= %.0f deg/frame, lowest point %.0f; left hand '
                      'grip +-%.1f; hips/feet moved %.2f' % (name, clip, min(pitch), max(pitch), min(yaw), max(yaw), speed, low, apart, legs))
                if low < 1.0 or apart > 0.5 or legs > 0.1 or speed > 20:
                    sys.exit('%s %s: gun in the ground, off the hand or swinging, or the legs changed' % (name, clip))
            ADS.write_config(sub, {'name': '%s %s' % (name, label), 'priority': PRIORITY + 10 * g + v,
                                   'conditions': [DRAWN, any_musket] + conds,
                                   'description': "Dynamic Dodge's step dodge %s with the musket in its resting hold (%s)." % (
                                       name, ', '.join(m for m, _ in muskets))})
    ADS.write_config(oar3, {'name': MOD, 'author': 'Zenderal',
                            'description': "Dynamic Dodge Animation's step dodges with the musket held at rest. Derived from "
                                           "its clips: not for distribution without its author's permission."})
    os.remove(tmp)


if __name__ == '__main__':
    main()
