"""Barrel lines for ZenMusketHandling's crosshair (section 5): where each gun aims, in its attach node's frame.

Curator, 2026-12-06: the crosshair stays still while the raised gun bobs with the walk (1P recording: the Clockwork
Thunder's scope ±140 px around it at 1440p), and in third person a pistol points off the crosshair. Wanted: "the
crosshair follows the barrel", the shot going where it shows. The DLL turns each line below into the world through
the equipped weapon's attach node every frame, casts it into the world and puts the HUD crosshair (and the shot) on
the hit. A line is (origin, direction) in the frame of the node the weapon mesh hangs from (`Weapon` / `Shield` /
`WEAPON` / `SHIELD`), the frame tools/06 and the pistol tools measure meshes in (ADS.mesh_surface: the nif root's
own transform applied).

  - musket: the eye line of the aim-down-sights hold, the camera's forward ray in the deployed first-person hold
    (`ADS <mesh>` crossbow_idledrawn, frame 0): front sight 1 deg under it, the eye 3 units above the rear sight. At
    rest in first person the crosshair therefore stays exactly where it is now (on the sights/scope); it moves only
    as far as the gun moves. Its origin is moved along the line to beside the muzzle, so a third-person cast starts
    at the gun, not behind it.
  - pistol: the bore, from the muzzle centre along the barrel (pistol_bore, as the reload and 1P aim tools use).
    The 1P aim converges the bores on the view axis 1000 units out, so at rest the crosshair sits on the centre for
    a target at 1000 and a little beside it nearer or farther (printed below).

Keys: the model path the weapon's 3D is loaded from, lowercase, '\\', without 'meshes\\' (TESModel::GetModel()).
Rerun after a musket/pistol mesh, the ADS set (FlintlockOverhaul tools/06) or the pistol tools change.
Usage:  python src/MusketHandling/tools/01-build-barrel-lines.py [<modlist root>]
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'src', 'MusketHandling', 'data', 'SKSE', 'Plugins', 'ZenMusketHandling_Barrels.txt')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PR = _load('pistol_reload', os.path.join(ROOT, 'src', 'PistolRamrodReload', 'tools', '01-build-pistol-reload.py'))
ADS = PR.ADS
anim_skyrim, QRS, _bsa = ADS.anim_skyrim, ADS.QRS, ADS._bsa

PC_1P_OAR = ['Zenderal - Patch Collection'] + ADS.ANIMS_1P + ['OpenAnimationReplacer']
ADS_SET = 'Zenderal - Musket Aim Fix'
PISTOL_AIM_SET = 'Zenderal - Pistol Aim 1P'
CLOCKWORK = ('olm/ol_musket/ol_musket_rifle_animated.nif', 'zenderal/clockworkthunder/clockworkthunder.nif')
CHECK_HOLD_AT = 1.0       # s into the 1P pistol ready loop: the raise (RAISE 0.25 s) is over


def key(model):
    k = model.replace('/', '\\').lower()
    return k[len('meshes\\'):] if k.startswith('meshes\\') else k


def line_text(k, kind, o, d):
    return '%s|%s|%.4f %.4f %.4f|%.6f %.6f %.6f' % (k, kind, o[0], o[1], o[2], d[0], d[1], d[2])


def camera_line(rig, anim, f):
    """The camera's forward ray at frame f in the Weapon node's frame (origin, unit direction)."""
    inv = np.linalg.inv(rig.weapon_in_camera(anim, f))
    o = (inv @ np.r_[0.0, 0.0, 0.0, 1.0])[:3]
    d = inv[:3, :3] @ np.array([0.0, 1.0, 0.0])
    return o, d / np.linalg.norm(d)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else 'E:/Zenderal'
    mods_dir = os.path.join(root, 'mods')
    _profile, mods = QRS.profile_mods(root)
    bsa = _bsa.listing(os.path.join(root, 'Stock Game', 'Data', 'Skyrim - Animations.bsa'))
    tmp = os.path.join(os.environ.get('TEMP', '.'), '_barrel_skeleton.hkx')
    with open(tmp, 'wb') as fh:
        fh.write(_bsa.read(bsa[0], bsa[1][ADS.SKELETON]))
    rig = ADS.Rig(anim_skyrim.load_skyrim_skeleton(tmp))
    oar = os.path.join(mods_dir, *PC_1P_OAR)
    lines = {}

    # ---- muskets: the ADS hold's eye line ---------------------------------------------------------------------
    for mesh_rel in sorted(ADS.muskets()):
        label = os.path.splitext(os.path.basename(mesh_rel))[0].replace('_animated', '')
        hold_path = os.path.join(oar, ADS_SET, 'ADS ' + label, 'dlc01', 'crossbow_idledrawn.hkx')
        sneak_path = os.path.join(oar, ADS_SET, 'ADS ' + label, 'dlc01', 'sneakcrossbow_idledrawn.hkx')
        if not os.path.isfile(hold_path):
            sys.exit('no deployed ADS hold for %s: %s' % (mesh_rel, hold_path))
        _, path = ADS.winning_loose(mods_dir, mods, mesh_rel)
        V = ADS.mesh_surface(path)
        rear, front, _blade = ADS.sight_line(V)
        hold = anim_skyrim.load_skyrim_animation(hold_path)
        o, d = camera_line(rig, hold, 0)
        r_ang, f_ang, roll, _blocking, _, _ = ADS.measure(rig, hold, rear, front, V)
        # the sights must be where tools/06 put them, or this hold is not the ADS one
        if abs(f_ang[1] + ADS.SIGHT_DROP_DEG) > 0.3 or abs(f_ang[0]) > 0.3 or abs(roll) > 0.3:
            sys.exit('%s: front sight %.2f/%.2f deg, roll %.2f: not the ADS hold' % (label, f_ang[0], f_ang[1], roll))
        t = float((front - o) @ d)
        origin = o + d * t                       # on the eye line, level with the front sight
        sneak = ''
        if os.path.isfile(sneak_path):
            so, sd = camera_line(rig, anim_skyrim.load_skyrim_animation(sneak_path), 0)
            ang = math.degrees(math.acos(max(-1.0, min(1.0, float(sd @ d)))))
            off = float(np.linalg.norm((so + sd * float((origin - so) @ sd)) - origin))
            sneak = ', sneak hold\'s line %.2f deg / %.2f units off it' % (ang, off)
        bore_dir = ADS.unit(front - rear)
        print('%-28s eye line: front sight %+.2f deg, roll %+.2f, origin %.1f units ahead of the eye, %.2f deg off '
              'the sight line%s' % (label, f_ang[1], roll, t, math.degrees(math.acos(min(1.0, float(bore_dir @ d)))),
                                     sneak))
        lines[key(mesh_rel)] = ('musket', origin, d)

    # Clockwork Thunder: OL_Musket_Rifle's barrel, sights and grip in its own mesh (FlintlockOverhaul EXTRA_MUSKETS);
    # its line is the rifle's. Checked on the barrel itself (sight_line is not comparable: it lifts the rear sight
    # over the ring scope): the barrel's top and lateral centre slab by slab over its front 30%.
    rifle, clock = CLOCKWORK
    Vr = ADS.mesh_surface(ADS.winning_loose(mods_dir, mods, rifle)[1])
    Vc = ADS.mesh_surface(ADS.winning_loose(mods_dir, mods, clock)[1])
    dev = 0.0
    ymax, ymin = Vr[:, 1].max(), Vr[:, 1].min()
    for y in np.linspace(ymax - 3.0, ymax - 0.3 * (ymax - ymin), 8):
        tops = []
        for V in (Vr, Vc):
            s = V[(V[:, 1] > y - 0.5) & (V[:, 1] <= y + 0.5)]
            top = s[:, 2].min()
            up = s[s[:, 2] < top + 1.0]
            tops.append((top, (up[:, 0].min() + up[:, 0].max()) / 2))
        dev = max(dev, abs(tops[0][0] - tops[1][0]), abs(tops[0][1] - tops[1][1]))
    if dev > 0.3:
        sys.exit('Clockwork Thunder\'s barrel is %.2f units off the rifle\'s: not the same barrel' % dev)
    lines[key(clock)] = lines[key(rifle)]
    print('%-28s = ol_musket_rifle\'s line (its barrel within %.2f units of the rifle\'s)' % ('clockworkthunder', dev))

    # ---- pistols: the bore ------------------------------------------------------------------------------------
    want = {(PR.FLINTLOCK_ESP, f) for f in PR.LOOP.PISTOLS} | {(p, f) for p, f in PR.LOOP.EXTRA_PISTOLS}
    import glob
    import re
    statics, weapons = {}, []
    for dd in PR.ESP_DIRS:
        for p in glob.glob(os.path.join(dd, 'Statics', '*.yaml')):
            t = open(p, encoding='utf-8').read()
            m = re.search(r'^Model:\s*\r?\n\s+File:\s*(.+?)\s*$', t, re.M)
            statics[re.search(r'^FormKey:\s*(\S+)', t, re.M).group(1)] = m.group(1) if m else None
        for p in glob.glob(os.path.join(dd, 'Weapons', '*.yaml')):
            t = open(p, encoding='utf-8').read()
            fk = re.search(r'^FormKey:\s*(\w+):(.+?)\s*$', t, re.M)
            fp = re.search(r'^FirstPersonModel:\s*(\S+)', t, re.M)
            if fp and (fk.group(2), '%X' % int(fk.group(1), 16)) in want:
                weapons.append(statics.get(fp.group(1)))
    if None in weapons or len(weapons) < len(want):
        sys.exit('pistols without an equipped model: %d of %d found' % (len([w for w in weapons if w]), len(want)))
    aim_dir = os.path.join(oar, PISTOL_AIM_SET)
    for model in sorted(set(weapons)):
        mesh_rel = model.replace('\\', '/').lower()
        _, path = ADS.winning_loose(mods_dir, mods, mesh_rel)
        c, axis, _r = PR.pistol_bore(ADS.mesh_surface(path))
        label = os.path.splitext(os.path.basename(mesh_rel))[0]
        lines[key(mesh_rel)] = ('pistol', c, axis)
        # where the bore points relative to the 1P view at rest (right hand's hold), for the log
        hold = os.path.join(aim_dir, 'Aim 1P %s (right hand)' % label, 'stfmagicright_readyloop.hkx')
        note = 'no 1P hold to check'
        if os.path.isfile(hold):
            a = anim_skyrim.load_skyrim_animation(hold)
            f = min(a.num_frames - 1, int(round(CHECK_HOLD_AT * ADS.FPS)))
            wc = rig.weapon_in_camera(a, f)
            oc = (wc @ np.r_[c, 1.0])[:3]
            dc = wc[:3, :3] @ axis
            dc = dc / np.linalg.norm(dc)
            parts = []
            for dist in (300.0, 1000.0, 3000.0):
                p = oc + dc * ((dist - oc[1]) / dc[1])
                parts.append('%d: %+.2f/%+.2f deg' % (dist, math.degrees(math.atan2(p[0], p[1])),
                                                      math.degrees(math.atan2(p[2], p[1]))))
            note = 'at rest in 1P the bore hits (right/up of the crosshair) at ' + ', '.join(parts)
        print('%-28s bore from the muzzle; %s' % (label, note))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    text = ['; Generated by src/MusketHandling/tools/01-build-barrel-lines.py - do not edit, rerun it.',
            '; model path (lowercase, under meshes\\) | musket or pistol | origin x y z | unit direction x y z',
            '; in the frame of the node the weapon mesh hangs from (Weapon/Shield), game units']
    text += [line_text(k, kind, o, d) for k, (kind, o, d) in sorted(lines.items())]
    with open(OUT, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write('\n'.join(text) + '\n')
    print('%d lines -> %s' % (len(lines), OUT))


if __name__ == '__main__':
    main()
