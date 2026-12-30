"""Zenderal - Sorcery Wand: the third-person wand idle that matches SIGMA's first-person sword idle, so Improved Camera's
head camera (ZenICSheatheFix [HeadCameraWeapons] AttacksOnly=1: third-person clips seen from the eyes while attacking) cuts
to and from the plain first person with the wand hand in the same place on screen.

The curator (2026-12-30 17:20) chose this over first-person clips of ours: Hogwarts' third-person moveset then runs whole
(combos, directional and charged powers, Maxima), and the only seam is the cut between the cameras at the start and end
of an attack. The cut is hidden by matching the two idles: the third-person idle holds the wand where the first-person
idle holds it (SIGMA's 1hm_idle, the clip OAR picks with the wand out), seen from the head.

Body: vanilla third-person mt_idle (upright; 1hm_idle is a crouched ready stance whose head sits 11 units low). Right arm:
upper arm, forearm and hand solved onto SIGMA's hand placement (its first-person camera frame taken as the player frame
with the eye at the first-person camera, 0 / 0 / 120.5), SIGMA's hand rotation, fingers, twists and Weapon placement
frame by frame (its breathing). Left arm: mt_idle's.

Usage: python 03-build-third-person-idle.py [--preview] [--deploy]
"""
import importlib.util
import json
import math
import os
import shutil
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FP = _load('wand_fp', os.path.join(ROOT, 'src', 'SorceryWand', 'tools', '02-build-first-person.py'))
R10, PR, ADS, R3P, anim_skyrim, HF, _bsa = FP.R10, FP.PR, FP.ADS, FP.R3P, FP.anim_skyrim, FP.HF, FP._bsa
TOOLS, MODS, MOD, WAND = FP.TOOLS, FP.MODS, FP.MOD, FP.WAND
DIST = os.path.join(ROOT, 'dist', 'SorceryWand')
PREVIEW = os.path.join(ROOT, 'dist', 'SorceryWand-preview')
REL = os.path.join('meshes', 'actors', 'character', 'animations', 'OpenAnimationReplacer', 'Zenderal Wand Third Person')
BASE_3P = 'meshes\\actors\\character\\animations\\mt_idle_a_base.hkx'   # the upright standing idle (mt_idle itself is not in the BSA)
EYE = np.array([0.0, 0.0, 120.5])                    # the first-person camera in the player frame (SIGMA's idle, [campos])
ARM = ('NPC R UpperArm [RUar]', 'NPC R Forearm [RLar]', 'NPC R Hand [RHnd]')
HAND_CHAIN_PREFIX = ('NPC R Finger', 'NPC R ForearmTwist', 'NPC R UpperarmTwist', 'Weapon', 'NPC R MagicNode', 'AnimObjectR')
PRIORITY = 2147470000


class Shim:
    """What Retarget.solve_arm reads: .sk1 (the skeleton the locals belong to)."""
    def __init__(self, sk):
        self.sk1 = sk


def world(sk, loc):
    out = [None] * len(sk.parents)
    for i, p in enumerate(sk.parents):
        out[i] = loc[i] if p < 0 else out[p] @ loc[i]
    return out


def build(preview=False):
    fp = FP.Rig()                                      # SIGMA's first-person idle, both skeletons, the BSA
    rt = fp.rt
    sk3 = rt.sk3
    i3 = rt.i3
    data = _bsa.read(fp.bsa[0], fp.bsa[1][BASE_3P])
    with open(fp.tmp, 'wb') as fh:
        fh.write(data)
    base = anim_skyrim.load_skyrim_animation(fp.tmp)
    floats = HF.read(data)
    assert len(base.tracks) == len(sk3.bones), len(base.tracks)
    sigma = fp.idle
    arm = tuple(i3[n] for n in ARM)
    shim = Shim(sk3)
    cam_rot = fp.cam[:3, :3]
    hand1 = fp.hand
    elbow1 = rt.i1['NPC R Forearm [RLar]']
    out = anim_skyrim.load_skyrim_animation(fp.tmp)
    for t in out.tracks:
        t.translations, t.rotations, t.scales = [], [], []
    frames = []
    for f in range(base.num_frames):
        g = f % sigma.num_frames
        loc = rt.locals1(base, f)                      # third-person locals of the base (same helper: a list of 4x4)
        l1 = rt.locals1(sigma, g)
        w1 = rt.world1(l1)
        for i, n in enumerate(sk3.bones):              # SIGMA's hand chain: fingers, twists, the wand placement
            if n.startswith(HAND_CHAIN_PREFIX) and n in rt.i1:
                loc[i] = l1[rt.i1[n]].copy()
        w = world(sk3, loc)
        hand_view = fp.view(w1[hand1][:3, 3])
        elbow_view = fp.view(w1[elbow1][:3, 3])
        target = np.eye(4)
        target[:3, :3] = w1[hand1][:3, :3] / np.linalg.norm(w1[hand1][:3, 0])
        target[:3, 3] = EYE + hand_view
        R10.Retarget.solve_arm(shim, loc, w, arm, target, EYE + elbow_view)
        w = world(sk3, loc)
        frames.append(w)
        for tr, m in zip(out.tracks, loc):
            tt, q, sc = R10.split(m)
            if tr.rotations and sum(x * y for x, y in zip(q, tr.rotations[-1])) < 0:
                q = [-x for x in q]
            tr.translations.append(tt)
            tr.rotations.append(q)
            tr.scales.append([sc, sc, sc])
    out.duration, out.num_frames, out.frame_duration = base.duration, base.num_frames, base.frame_duration
    out.annotations = []
    w = frames[0]
    head = w[i3['NPC Head [Head]']][:3, 3]
    hand = w[i3['NPC R Hand [RHnd]']][:3, 3]
    miss = np.linalg.norm(hand - (EYE + fp.view(fp.w_base[hand1][:3, 3])))
    print('base %s: %d frames %.2f s; head at %s (first-person camera %s), wand hand at %s (SIGMA: %s), miss %.2f'
          % (os.path.basename(BASE_3P), base.num_frames, base.duration, np.round(head, 1), EYE, np.round(hand, 1),
             np.round(EYE + fp.view(fp.w_base[hand1][:3, 3]), 1), miss))
    assert miss < 0.5, miss
    folder = os.path.join(DIST, REL, 'Idle')
    if os.path.isdir(os.path.join(DIST, REL)):
        shutil.rmtree(os.path.join(DIST, REL))
    os.makedirs(folder)
    path = os.path.join(folder, '1hm_idle.hkx')
    PR.write_clip(path, out, floats, reference=True)
    ADS.check_blocks(path)
    back = anim_skyrim.load_skyrim_animation(path)
    assert back.num_frames == out.num_frames and len(back.tracks) == len(out.tracks)
    with open(os.path.join(folder, 'config.json'), 'w', encoding='utf-8') as fh:
        json.dump({'name': 'Idle', 'description': 'Zenderal - Sorcery Wand (03-build-third-person-idle.py): the wand held where SIGMA\'s first-person idle holds it, for the head camera',
                   'priority': PRIORITY, 'overrideAnimationsFolder': '', 'interruptible': False, 'conditions': [WAND]}, fh, indent=1)
    with open(os.path.join(DIST, REL, 'config.json'), 'w', encoding='utf-8') as fh:
        json.dump({'name': 'Zenderal Wand Third Person', 'author': 'Zenderal', 'description': 'Third-person wand idle matched to the first-person one (03-build-third-person-idle.py)'}, fh, indent=1)
    if preview:
        os.makedirs(PREVIEW, exist_ok=True)
        sheet(fp, sk3, frames, out.frame_duration, os.path.join(PREVIEW, 'ThirdPersonIdle.png'))
    os.remove(fp.tmp)
    print('written', path)


def sheet(fp, sk3, frames, fd, path):
    """The third-person pose from the eye (IC's head camera, 10 units back as the profile has it) beside SIGMA's
    first-person idle from its own camera: both at the game's framing."""
    from PIL import Image, ImageDraw
    W, H = 420, 180
    vfov = 2 * math.degrees(math.atan(math.tan(math.radians(50.0)) * 9 / 16))
    fpx = (H / 2) / math.tan(math.radians(vfov / 2))
    picks = [0, len(frames) // 3, 2 * len(frames) // 3]
    img = Image.new('RGB', (W * (len(picks) + 1), H), 'white')
    d = ImageDraw.Draw(img)

    def draw(x0, w, parents, skel_weapon, cam_pos, weapon_axis=1, color=(60, 60, 200)):
        inv = np.eye(4)
        inv[:3, 3] = -(cam_pos - 10.0 * np.array([0, 1.0, 0]))

        def proj(p):
            q = (inv @ np.r_[p, 1.0])[:3]
            return None if q[1] < 1.0 else (x0 + W / 2 + fpx * q[0] / q[1], H / 2 - fpx * q[2] / q[1])
        for i, p in enumerate(parents):
            if p < 0:
                continue
            a, b = proj(w[p][:3, 3]), proj(w[i][:3, 3])
            if a and b:
                d.line([a, b], fill=color, width=2)
        g = w[skel_weapon]
        a, b = proj(g[:3, 3]), proj((g @ np.r_[0, 40.0, 0, 1])[:3])
        if a and b:
            d.line([a, b], fill=(160, 40, 40), width=4)
        d.line([x0 + W / 2 - 6, H / 2, x0 + W / 2 + 6, H / 2], fill=(0, 0, 0))
        d.line([x0 + W / 2, H / 2 - 6, x0 + W / 2, H / 2 + 6], fill=(0, 0, 0))
        d.rectangle([x0, 0, x0 + W - 1, H - 1], outline=(0, 0, 0))
    draw(0, fp.w_base, fp.rt.sk1.parents, fp.weapon, fp.cam[:3, 3])
    d.text((4, 4), 'SIGMA first-person idle', fill=(0, 0, 0))
    for k, f in enumerate(picks):
        x0 = W * (k + 1)
        draw(x0, frames[f], sk3.parents, fp.rt.i3['Weapon'], EYE, color=(40, 140, 60))
        d.text((x0 + 4, 4), 'third person f%d %.2fs from the eye' % (f, f * fd), fill=(0, 0, 0))
    img.save(path)


def deploy():
    src = os.path.join(DIST, REL)
    dst = os.path.join(MODS, MOD, REL)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    print('deployed ->', dst)


if __name__ == '__main__':
    build(preview='--preview' in sys.argv)
    if '--deploy' in sys.argv:
        deploy()
