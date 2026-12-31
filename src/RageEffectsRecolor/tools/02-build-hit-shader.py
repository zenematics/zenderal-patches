r"""Zenderal - Rage Effects.esp: A Dark Warrior's Tale's hit shader without its cloud (curator 2026-10-27).

_CDW_DarknessDamageFXS 00151E is the hit shader Shadow Carve, Shadowbringer, Bloodletter and Soulrender play on what
they hit. Its particles (Effects\SmokeInky01.dds through the vanilla palette GradDisguiseShader02, growing to scale 96,
birth ratio 100) were the big magenta cloud on the target - the side power attack in the curator's screenshot. This
writes the pack's record verbatim (from the cleaned plugin's serialization in reference/mods/DarkWarriorsTale) with
ParticleFullBirthRatio 0: no particles; the membrane (a dark-red glow on the target's surface) stays.

Writes the YAML into src/RageEffectsRecolor/RageEffectsRecolorESP and, with --build, the plugin into the MO2 mod
"Zenderal - Rage Effects Recolor". Load it after KittyClass_DarkWarrior.esp.

Usage: python 02-build-hit-shader.py [--build] [--modlist E:\Zenderal]
"""
import argparse
import colorsys
import glob
import json
import os
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP_DIR = os.path.join(REPO, 'src', 'RageEffectsRecolor', 'RageEffectsRecolorESP')
MOD = 'Zenderal - Rage Effects.esp'
PACK = 'KittyClass_DarkWarrior.esp'
SRC = os.path.join(REPO, 'reference', 'mods', 'DarkWarriorsTale', 'EffectShaders',
                   f'_CDW_DarknessDamageFXS - 00151E_{PACK}.yaml')
OUT_MOD = 'Zenderal - Rage Effects Recolor'

HEADER = f"""SpriggitSource:
  PackageName: Spriggit.Yaml.Skyrim
  Version: 0.40
ModKey: {MOD}
GameRelease: EnderalSE
ModHeader:
  Flags:
  - Small
  Stats:
    Version: 1.7
  Author: Zenderal
  Description: >-
    A Dark Warrior's Tale's hit shader without its smoke cloud, for Prophecy's Rage (src/RageEffectsRecolor).
  MasterReferences:
  - Master: Skyrim.esm
    FileSize: 0
  - Master: {PACK}
    FileSize: 0
  INTV: 1
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--build', action='store_true')
    ap.add_argument('--modlist', default=r'E:\Zenderal')
    a = ap.parse_args()
    assert os.path.isfile(SRC), f'{SRC}: serialize the cleaned KittyClass_DarkWarrior.esp into reference/mods/DarkWarriorsTale'
    t = open(SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t, n = re.subn(r'^ParticleFullBirthRatio: .*$', 'ParticleFullBirthRatio: 0', t, flags=re.M)
    assert n == 1, 'ParticleFullBirthRatio'
    # _CDW_AbsorbImod 000890: the screen tint Bloodletter's/Soulrender's magicAbsorbFXScript plays (its TrapImod) -
    # tint keys magenta BF007F and purple 8000FF. Every cool '#AARRGGBB' key warmed (alpha and times kept).
    imad_src = os.path.join(os.path.dirname(os.path.dirname(SRC)), 'ImageSpaceAdapters', f'_CDW_AbsorbImod - 000890_{PACK}.yaml')
    imad = open(imad_src, encoding='utf-8').read().replace('\r\n', '\n')
    warmed = 0

    def warm_key(m):
        nonlocal warmed
        a, r, g, b = (int(m.group(i), 16) for i in range(1, 5))
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.12 or not (195 <= h * 360 <= 345):
            return m.group(0)
        warmed += 1
        r2, g2, b2 = colorsys.hsv_to_rgb((20.0 * v) / 360.0, s, v)   # tools/01 HUE_BRIGHT (curator: 32 was too light)
        return f"'#{a:02X}{round(r2 * 255):02X}{round(g2 * 255):02X}{round(b2 * 255):02X}'"
    imad = re.sub(r"'#([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})'", warm_key, imad)
    assert warmed >= 2, f'AbsorbImod: {warmed} keys warmed'
    shutil.rmtree(ESP_DIR, ignore_errors=True)
    os.makedirs(os.path.join(ESP_DIR, 'EffectShaders'))
    os.makedirs(os.path.join(ESP_DIR, 'ImageSpaceAdapters'))
    open(os.path.join(ESP_DIR, 'ImageSpaceAdapters', os.path.basename(imad_src)), 'w', encoding='utf-8', newline='\r\n').write(imad)
    print(f'AbsorbImod: {warmed} colour keys warmed')
    # the drain's absorb visuals (curator: the side power attack's purple cloud was still there after the hit shader):
    # the pack's four VisualEffects, which magicAbsorbFXScript plays on caster and target, each with a vanilla absorb
    # mesh and a vanilla particle shader (AbsorbHealthFXS red, AbsorbBlueFXS blue: MagicCaustic01 particles). Vanilla
    # Absorb spells share those, so the pack's VFX records are emptied here instead - no art, no shader.
    os.makedirs(os.path.join(ESP_DIR, 'VisualEffects'))
    vfx_dir = os.path.join(os.path.dirname(os.path.dirname(SRC)), 'VisualEffects')
    for vid in ('001523', '001525', '00151D', '001522'):
        p = glob.glob(os.path.join(vfx_dir, f'* - {vid}_{PACK}.yaml'))
        assert len(p) == 1, vid
        v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n = re.subn(r'^(?:EffectArt|Shader): .*\n', '', v, flags=re.M)
        assert n >= 1, f'{vid}: no art or shader'   # the cast VFX have both, the target VFX art only
        open(os.path.join(ESP_DIR, 'VisualEffects', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('absorb visual effects emptied: 4')
    # the "fake absorb" restores (the drain's heal on the player): their effects play vanilla particle shaders on the
    # player - AbsorbHealthFXS (001587) and AbsorbBlueFXS (001588, blue MagicCaustic01 particles: the purple cloud the
    # curator still saw on side power attacks once the meshes' Vapor01 was gone). HitShader dropped; the restore stays.
    os.makedirs(os.path.join(ESP_DIR, 'MagicEffects'))
    mgef_dir = os.path.join(os.path.dirname(os.path.dirname(SRC)), 'MagicEffects')
    # and every pack effect that puts _CDW_DarknessDamageFXS on the target (the curator's magenta sheet over a Lost One's
    # corpse after a side power attack, with the shader's particles already off: its membrane - ShockTile01 through
    # Dawnguard's GradVampireTrans01 palette, which Glorious Gradients colours): Shadowbringer, Shadow Carve, Bloodletter,
    # Soulrender, the spikes, and their aiming-fix twins. Damage and drain unchanged.
    DARKNESS_SHADER_USERS = ('000FA2', '001584', '000807', '001585', '000806', '001586', '000809', '0008AF', '000805',
                             '000AE3', '0008AA')
    for mid in ('001587', '001588') + DARKNESS_SHADER_USERS:
        p = glob.glob(os.path.join(mgef_dir, f'* - {mid}_{PACK}.yaml'))
        assert len(p) == 1, mid
        v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n = re.subn(r'^HitShader: .*\n', '', v, flags=re.M)
        assert n == 1, f'{mid}: hit shader'
        open(os.path.join(ESP_DIR, 'MagicEffects', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print(f'effects without hit shader: {2 + len(DARKNESS_SHADER_USERS)}')
    # the pack's own class ability, _CDW_ClassMGEF 00080B ("Vehemence: assumes the mantle of the Dark Warrior"), active on
    # the curator's character (the cloud kept coming on a side power attack where the Rage DLL fired nothing, 2026-10-27):
    # it applies the class perk 000892, whose ApplyCombatHitSpell entries fire the pack's own actions through its wrapper
    # spells (ClassProgression defaults to 1 = the in-place Soulrender, and MCO reports every power attack as standing),
    # its _CDW_ClassAbMonitorScript casts more on hits taken, and it carries its own hit shader 00088A and art 00089F.
    # Rage replaces all of it, so the ability is made inert here: no script, perk, shader or art.
    p = glob.glob(os.path.join(mgef_dir, f'* - 00080B_{PACK}.yaml'))
    assert len(p) == 1, '00080B'
    v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    v, n1 = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', v, count=1, flags=re.M)
    v, n2 = re.subn(r'^(?:HitShader|HitEffectArt|PerkToApply): .*\n', '', v, flags=re.M)
    assert (n1, n2) == (1, 3), f'class ability: script {n1}, fields {n2}'
    open(os.path.join(ESP_DIR, 'MagicEffects', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('class ability 00080B made inert')
    # Blood splatters on the struck enemy instead of the pack's body swirls (curator 2026-12-08: "a Red illusion swirl
    # effect on hit enemies which has gone unchanged the entire time"; Dark Deluge: "just triggering blood splatters
    # from enemies"): Heavenfall's damage over time 000816 loses its HitEffectArt 074795 (IllusionNegFXBody01, red under
    # Glorious Gradients) and Dark Deluge's 000829 its 0506D6 (SoulTrapTargetEffects, the same red swirl); both play
    # Enderal's _00E_BloodyFXShader 144758 on the hit instead. Nothing else of either record changes (Heavenfall's
    # 16:50 Burning rework and its fissure were reverted the same evening: "Revert Heavensfall back to how it was").
    for mid, art, shader in (('000816', '074795:Skyrim.esm', '021734:Dragonborn.esm'), ('000829', '0506D6:Skyrim.esm', f'00088C:{PACK}')):
        p = glob.glob(os.path.join(mgef_dir, f'* - {mid}_{PACK}.yaml'))
        assert len(p) == 1, mid
        v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n1 = re.subn('^HitShader: ' + re.escape(shader) + '\n', 'HitShader: 144758:Skyrim.esm\n', v, flags=re.M)
        v, n2 = re.subn('^HitEffectArt: ' + re.escape(art) + '\n', '', v, flags=re.M)
        assert (n1, n2) == (1, 1), f'{mid}: shader {n1}, art {n2}'
        open(os.path.join(ESP_DIR, 'MagicEffects', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('Heavenfall DoT 000816 + Dark Deluge 000829: bloody hit shader, no body swirl')
    # Dark Deluge's pillar (curator: "remove the large column of fire"): its VFX effect 00082D's explosion 00088F places
    # hazard 000881 (DarkWarriorPierceHazard.nif, the column). The explosion verbatim minus the placed object; its
    # sound stays.
    ref = os.path.dirname(os.path.dirname(SRC))
    os.makedirs(os.path.join(ESP_DIR, 'Explosions'))
    p = glob.glob(os.path.join(ref, 'Explosions', f'* - 00088F_{PACK}.yaml'))
    assert len(p) == 1, '00088F'
    v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    v, n = re.subn('^PlacedObject: 000881:' + re.escape(PACK) + '\n', '', v, flags=re.M)
    assert n == 1, 'Dark Deluge hazard explosion'
    open(os.path.join(ESP_DIR, 'Explosions', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('Dark Deluge explosion 00088F: no pillar hazard')
    # 19:10: the pillar still came (solid red quads round the target: the hazard's own `spatial` sheets): impact 000894
    # (impact set 000897) spawns hazard 000881 as well. The hazard itself on an empty model, so every path is covered.
    os.makedirs(os.path.join(ESP_DIR, 'Hazards'))
    p = glob.glob(os.path.join(ref, 'Hazards', f'* - 000881_{PACK}.yaml'))
    assert len(p) == 1, '000881'
    v = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    v, n = re.subn(r'^  File: KittyClass_DarkWarrior\\DarkWarriorPierceHazard\.nif\n', lambda m: '  File: Effects' + chr(92) + 'FXEmptyObject.nif\n', v, flags=re.M)
    assert n == 1, 'Dark Deluge hazard model'
    open(os.path.join(ESP_DIR, 'Hazards', os.path.basename(p[0])), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('Dark Deluge hazard 000881: empty model')
    # Bloodletter as one blood stroke by strafe direction (curator 18:20): the pack's VFX chain (spell 00083F -> effect
    # 000810 -> projectile 00087C on DarkWarriorSlashProj.nif, the X) copied twice under our own IDs with tools/03's
    # one-stroke meshes; the Rage DLL casts 000804 (strafing left) or 000805 (right) instead of 00083F.
    os.makedirs(os.path.join(ESP_DIR, 'Projectiles'))
    os.makedirs(os.path.join(ESP_DIR, 'Spells'))
    for side, pid, mid, sid in (('Left', '000800', '000802', '000804'), ('Right', '000801', '000803', '000805')):
        v = open(glob.glob(os.path.join(ref, 'Projectiles', f'* - 00087C_{PACK}.yaml'))[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n1 = re.subn('^FormKey: 00087C:' + re.escape(PACK) + '\n', f'FormKey: {pid}:{MOD}\n', v, flags=re.M)
        v, n2 = re.subn('^EditorID: _CDW_DarkWarriorSlashProj_VFX\n', f'EditorID: ZP_BloodletterProj_{side}\n', v, flags=re.M)
        v, n3 = re.subn(r'^  File: KittyClass_DarkWarrior\\DarkWarriorSlashProj\.nif\n',
                        lambda m: '  File: KittyClass_DarkWarrior' + chr(92) + f'DarkWarriorSlashProj_{side}.nif\n', v, flags=re.M)
        assert (n1, n2, n3) == (1, 1, 1), f'Bloodletter projectile {side}: {(n1, n2, n3)}'
        open(os.path.join(ESP_DIR, 'Projectiles', f'ZP_BloodletterProj_{side} - {pid}_{MOD}.yaml'), 'w', encoding='utf-8', newline='\r\n').write(v)
        v = open(glob.glob(os.path.join(mgef_dir, f'* - 000810_{PACK}.yaml'))[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n1 = re.subn('^FormKey: 000810:' + re.escape(PACK) + '\n', f'FormKey: {mid}:{MOD}\n', v, flags=re.M)
        v, n2 = re.subn('^EditorID: _CDW_DarkWarriorSlash_VFXMGEF\n', f'EditorID: ZP_BloodletterVFX_{side}MGEF\n', v, flags=re.M)
        v, n3 = re.subn('^Projectile: 00087C:' + re.escape(PACK) + '\n', f'Projectile: {pid}:{MOD}\n', v, flags=re.M)
        assert (n1, n2, n3) == (1, 1, 1), f'Bloodletter effect {side}: {(n1, n2, n3)}'
        open(os.path.join(ESP_DIR, 'MagicEffects', f'ZP_BloodletterVFX_{side}MGEF - {mid}_{MOD}.yaml'), 'w', encoding='utf-8', newline='\r\n').write(v)
        v = open(glob.glob(os.path.join(ref, 'Spells', f'* - 00083F_{PACK}.yaml'))[0], encoding='utf-8').read().replace('\r\n', '\n')
        v, n1 = re.subn('^FormKey: 00083F:' + re.escape(PACK) + '\n', f'FormKey: {sid}:{MOD}\n', v, flags=re.M)
        v, n2 = re.subn('^EditorID: _CDW_DarkWarriorSlash_VFX\n', f'EditorID: ZP_BloodletterVFX_{side}\n', v, flags=re.M)
        v, n3 = re.subn('^- BaseEffect: 000810:' + re.escape(PACK) + '\n', f'- BaseEffect: {mid}:{MOD}\n', v, flags=re.M)
        assert (n1, n2, n3) == (1, 1, 1), f'Bloodletter spell {side}: {(n1, n2, n3)}'
        open(os.path.join(ESP_DIR, 'Spells', f'ZP_BloodletterVFX_{side} - {sid}_{MOD}.yaml'), 'w', encoding='utf-8', newline='\r\n').write(v)
    print('Bloodletter one-stroke VFX: projectiles 000800/000801, effects 000802/000803, spells 000804/000805')
    # Soulrender's soul-trap look (curator 19:40: "use the soultrap effect (similar to Whisper axe) but instead of
    # purple make it the dark blood textures"): art records on tools/08's dark-blood copies of vanilla's soul trap meshes
    # (SoulTrapTargetEffects 0506D6 -> 000806, SoulTrapTargetPointFX 0531AE -> 000807, the stream Whisper plays) and
    # SoulTrapFXShader 0506D7 -> 000808 with its violet keys turned dark blood and its additive blends made normal. The
    # Rage DLL (1.18.0) applies them on the struck enemy briefly (`targetArts` / `targetShaders` in the action's JSON);
    # no magic effect record carries them.
    base = os.path.join(REPO, 'reference', 'base', 'Skyrim')
    os.makedirs(os.path.join(ESP_DIR, 'ArtObjects'))
    for vid, aid, name, model in (('0506D6', '000806', 'ZP_SoulrenderSoulArt', 'SoulrenderSoul.nif'),
                                  ('0531AE', '000807', 'ZP_SoulrenderStreamArt', 'SoulrenderStream.nif')):
        p = glob.glob(os.path.join(base, 'ArtObjects', f'* - {vid}_Skyrim.esm.yaml'))
        assert len(p) == 1, vid
        v = open(p[0], encoding='utf-8').read().replace(chr(13) + chr(10), chr(10))
        v, n1 = re.subn('^FormKey: ' + vid + r':Skyrim\.esm' + chr(10), f'FormKey: {aid}:{MOD}' + chr(10), v, flags=re.M)
        v, n2 = re.subn('^EditorID: .*' + chr(10), f'EditorID: {name}' + chr(10), v, flags=re.M)
        v, n3 = re.subn(r'^  File: Magic\\.*' + chr(10), lambda m: '  File: ' + chr(92).join(['Zenderal', 'Rage', model]) + chr(10), v, flags=re.M)
        v, n4 = re.subn(r'^  Data: 0x.*' + chr(10), '  Data: 0x020000000000000000000000' + chr(10), v, flags=re.M)
        assert (n1, n2, n3, n4) == (1, 1, 1, 1), f'art {vid}: {(n1, n2, n3, n4)}'
        open(os.path.join(ESP_DIR, 'ArtObjects', f'{name} - {aid}_{MOD}.yaml'), 'w', encoding='utf-8', newline=chr(13) + chr(10)).write(v)
    p = glob.glob(os.path.join(base, 'EffectShaders', '* - 0506D7_Skyrim.esm.yaml'))
    assert len(p) == 1, '0506D7'
    v = open(p[0], encoding='utf-8').read().replace(chr(13) + chr(10), chr(10))
    subs = [(r'^FormKey: 0506D7:Skyrim\.esm$', f'FormKey: 000808:{MOD}'), (r'^EditorID: SoulTrapFXShader$', 'EditorID: ZP_SoulrenderFXShader'),
            (r"^ColorKey1: '#00C76FFB'$", "ColorKey1: '#00700E0A'"), (r"^ColorKey2: '#00301B94'$", "ColorKey2: '#00380606'"),
            (r"^ColorKey3: '#00030F43'$", "ColorKey3: '#00120202'"), (r"^EdgeEffectColor: '#00070725'$", "EdgeEffectColor: '#00300505'"),
            (r"^FillColorKey3: '#00090718'$", "FillColorKey3: '#00200404'"),
            (r'^MembraneDestBlendMode: One$', 'MembraneDestBlendMode: SourceInvertedAlpha'),
            (r'^ParticleDestBlendMode: One$', 'ParticleDestBlendMode: SourceInvertedAlpha'),
            # 20:05, "dark red opacity 50%": the particle colour-key alphas and the full-alpha ratios halved
            (r'^ColorKey1Alpha: 2$', 'ColorKey1Alpha: 1'), (r'^ColorKey2Alpha: 1$', 'ColorKey2Alpha: 0.5'),
            (r'^FillFullAlphaRatio: 1$', 'FillFullAlphaRatio: 0.5'), (r'^EdgeEffectFullAlphaRatio: 1$', 'EdgeEffectFullAlphaRatio: 0.5')]
    for pat, rep in subs:
        v, n = re.subn(pat, rep, v, flags=re.M)
        assert n == 1, f'shader 0506D7: {pat}'
    open(os.path.join(ESP_DIR, 'EffectShaders', f'ZP_SoulrenderFXShader - 000808_{MOD}.yaml'), 'w', encoding='utf-8', newline=chr(13) + chr(10)).write(v)
    print('Soulrender soul trap: arts 000806/000807, shader 000808 (dark blood)')
    # Soulrender's sound (curator 20:00: Sword9, tools/05): the pack plays _CDW_DarkWarriorFlash_SFX 0008A5 from its VFX
    # projectile 00087D, and that VFX spell is no longer cast, so the damage spell's own projectile 000879 (FXEmptyObject,
    # no sound) carries the descriptor now - verbatim otherwise.
    p = glob.glob(os.path.join(ref, 'Projectiles', f'* - 000879_{PACK}.yaml'))
    assert len(p) == 1, '000879'
    v = open(p[0], encoding='utf-8').read().replace(chr(13) + chr(10), chr(10))
    assert 'Sound:' not in v, 'the pack now gives 000879 a sound: re-read'
    v, n = re.subn('^MuzzleFlashDuration: ', 'Sound: 0008A5:' + PACK + chr(10) + 'MuzzleFlashDuration: ', v, flags=re.M)
    assert n == 1, 'Soulrender projectile sound'
    open(os.path.join(ESP_DIR, 'Projectiles', os.path.basename(p[0])), 'w', encoding='utf-8', newline=chr(13) + chr(10)).write(v)
    print('Soulrender projectile 000879: plays the Flash SFX (its VFX projectile is no longer cast)')
    # Heavenfall's second sound layer (curator 20:15): the pack's _CDW_DarkWarriorBeamSlashProj_Upgraded_LayerB_SFX 0008A4
    # (tools/05 puts the gory knife impact there) is referenced by nothing, so the damage projectile 000878 (no sound)
    # carries it; the VFX projectile 00087E keeps the slash (0008A3). Verbatim otherwise.
    p = glob.glob(os.path.join(ref, 'Projectiles', f'* - 000878_{PACK}.yaml'))
    assert len(p) == 1, '000878'
    v = open(p[0], encoding='utf-8').read().replace(chr(13) + chr(10), chr(10))
    assert 'Sound:' not in v, 'the pack now gives 000878 a sound: re-read'
    v, n = re.subn('^MuzzleFlashDuration: ', 'Sound: 0008A4:' + PACK + chr(10) + 'MuzzleFlashDuration: ', v, flags=re.M)
    assert n == 1, 'Heavenfall projectile sound'
    open(os.path.join(ESP_DIR, 'Projectiles', os.path.basename(p[0])), 'w', encoding='utf-8', newline=chr(13) + chr(10)).write(v)
    print('Heavenfall projectile 000878: plays the LayerB SFX (the gory impact)')
    open(os.path.join(ESP_DIR, 'RecordData.yaml'), 'w', encoding='utf-8', newline='\r\n').write(HEADER)
    open(os.path.join(ESP_DIR, 'spriggit-meta.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(
        {'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': MOD}, indent=2) + '\n')
    open(os.path.join(ESP_DIR, 'EffectShaders', os.path.basename(SRC)), 'w', encoding='utf-8', newline='\r\n').write(t)
    print(f'wrote {ESP_DIR}')
    if a.build:
        tools = json.load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
        dst = os.path.join(a.modlist, 'mods', OUT_MOD, MOD)
        r = subprocess.run([tools['spriggitCli'], 'deserialize', '-i', ESP_DIR, '-o', dst], capture_output=True, text=True)
        assert r.returncode == 0 and os.path.isfile(dst), f'Spriggit failed: {r.stdout[-800:]}{r.stderr[-800:]}'
        print(f'built {dst}')


if __name__ == '__main__':
    main()
