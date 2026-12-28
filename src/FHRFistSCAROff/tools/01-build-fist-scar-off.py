"""Switch off For Honor Reforged's SCAR data for unarmed NPCs: one OAR user.json in Zenderal - Patch Collection.

Curator (2026-12-04): "other NPCs with raised unarmed fists don't actually attack at all". SCAR (Skyrim Combos AI
Revolution) hooks the combat AI's attack start; when the NPC's active graph holds a clip with SCAR_ActionData
annotations it returns its own result and never calls the game's attack start (max-su-2019/SCAR main,
Hook_AttackStart.cpp). For every NPC with a bare right hand that clip is FHR's
`Brawler - NPC Addon/SCAR Data/SCAR_1hmReadyDummy.hkx`, which offers only:
  - ADXP_NPCPowerAttack (tried first: SCAR sorts by annotation time), event attackPowerStartInPlace, which Attack
    MCO-DXP's graph takes only with a weapon in the right hand (amco/1hm_behavior/#4787: iRightHandType > 0);
  - ADXP_NPCNormalAttack (attackStart), only within 35.89 + reach + the target's bound radius (horizontal).
Every other attack request returns false, so fist NPCs raised their fists and never attacked.

OAR reads a submod folder's user.json in place of its config.json. The user.json written here is FHR's config.json
with only "disabled" set to true: fist NPCs carry no SCAR data, and the game's own attack start runs again (the fist
idles AttackRightH2H 0870D6 / H2HRightHandPowerAttack 0E3F3D, see MCODirectionalPowerAttacks). FHR's files are not
touched. Patch Collection must outrank For Honor Reforged (it does: FHRDirectionalFrequency's user.json live there).

The script stops if FHR's clip no longer carries the data described above (an FHR update may have fixed it: look
before forcing), or if another enabled mod ships that folder's config/user.json above Patch Collection.
Usage: python 01-build-fist-scar-off.py [--check] [--force]
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'FHRFirstPerson', 'tools'))
import hkx_annotate  # noqa: E402

MODS = 'E:/Zenderal/mods'
PROFILE = 'E:/Zenderal/profiles/Ultra/modlist.txt'
SOURCE = 'For Honor Reforged'
MOD = 'Zenderal - Patch Collection'
REL = 'meshes/actors/character/animations/OpenAnimationReplacer/Brawler - NPC Addon/SCAR Data'
CLIP = 'SCAR_1hmReadyDummy.hkx'
EXPECT = {'ADXP_NPCNormalAttack': 35.89, 'ADXP_NPCPowerAttack': 188.46}   # idle -> MaxDistance, as found 2026-12-04

check = '--check' in sys.argv
force = '--force' in sys.argv

# ---- load order: modlist.txt lists the highest priority first
order = [line[1:].strip() for line in open(PROFILE, encoding='utf-8') if line.startswith('+')]
if MOD not in order or SOURCE not in order:
    raise SystemExit(f'{MOD} or {SOURCE} not enabled in {PROFILE}')
carriers = [m for m in order if m != MOD and any(
    os.path.isfile(os.path.join(MODS, m, REL, f)) for f in ('config.json', 'user.json'))]
if carriers != [SOURCE]:
    raise SystemExit(f'expected only {SOURCE} to ship {REL}, found {carriers}')
if order.index(MOD) > order.index(SOURCE):
    raise SystemExit(f'{MOD} does not outrank {SOURCE} in MO2: the user.json would lose')

# ---- FHR's clip still carries the data this fixes
_, notes = hkx_annotate.read(os.path.join(MODS, SOURCE, REL, CLIP))
found = {}
for _, text in notes:
    if text.startswith('SCAR_ActionData'):
        d = json.loads(text[len('SCAR_ActionData'):])
        found[d['IdleAnimation']] = d['MaxDistance']
print('FHR fist SCAR data:', found)
if found != EXPECT and not force:
    raise SystemExit(f'FHR\'s SCAR data changed (expected {EXPECT}): read it before forcing')

# ---- the user.json: FHR's config, disabled
cfg = json.load(open(os.path.join(MODS, SOURCE, REL, 'config.json'), encoding='utf-8'))
if cfg.get('name') != 'SCAR Data' or 'conditions' not in cfg:
    raise SystemExit('not the SCAR Data submod config')
cfg['disabled'] = True
text = json.dumps(cfg, indent=4) + '\n'
dst = os.path.join(MODS, MOD, REL, 'user.json')
if check:
    ok = os.path.isfile(dst) and open(dst, encoding='utf-8').read() == text
    print('deployed user.json', 'matches' if ok else 'MISSING OR DIFFERENT')
    raise SystemExit(0 if ok else 1)
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)
print('wrote', dst)
