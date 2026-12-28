"""The Unsent's roster: roles, tiers, camp line-ups and layouts. The only place these live: change them here,
rerun 01-build-records.py (NPC records) and 02-plan-camps.py -> 03-build-camps.py (camps).

Lore (curator 2026-12-03, "the anti-emissaries"): Phasmalists who spoke with the souls of the last Cycle's chosen
ones, their dead predecessors, and so learned of the Cycle and the roles it hands out. They mean to stop the player
and the Keepers from making the same mistake. No one sent them: the High Ones call themselves "the envoys of
determination" (MQ09, 0EAA89:Skyrim.esm); the Unsent are the envoys nobody chose. The dead they raise are those
predecessors and their followers. Phasmalists in robes raise and summon the dead; wardens in full Ebonwraith plate
fight beside them. Allied with the undead: every member is also in
UndeadFaction 005104 (Ally to itself, Enemy to the player and the town factions, Neutral to bandits), as Enderal's
bandit-friendly undead are in BanditFriendFaction. The cult was the Ebon Covenant (working name) until 2026-12-03;
the role keys and EditorIDs keep their working names (Necromancer, DeathKnight, Lord...). The Lord role is the
Second of the Unsent since 2026-12-04 (it was the First): the First is Zen, the curator's boss (zen.py).
"""
import math

CULT = 'The Unsent'

# Enderal has no leveled NPCs: a camp takes the median level of the hostiles around it (02-plan-camps.py).
TIER_LEVELS = [(13, 1), (25, 2), (38, 3), (999, 4)]          # local level below X -> tier
TIER_NPC_LEVEL = {1: 8, 2: 18, 3: 30, 4: 44}                # the level of a tier's member records
MIN_LEVEL = 6                  # no camp where the surroundings are below this: tier I's casters are level 12
LORD_LEVEL = 50


def tier_for(level):
    for cap, t in TIER_LEVELS:
        if level < cap:
            return t
    return 4


# role: in-game name, kind (necro / knight), tiers it appears in, outfit gear keys (gear.py) with alternatives as
# tuples (one picked per NPC record), weapons ('1H+shield', '2H', 'staff' or None)
ROLES = {
    'Acolyte':     dict(name='Unsent Initiate', kind='necro', tiers=(1, 2),
                        outfit=['NecroTunic', 'NecroHood', 'EclipseGloves', 'EclipseBoots']),
    'Necromancer': dict(name='Unsent Phasmalist', kind='necro', tiers=(2, 3),
                        outfit=['EclipseRobes', 'EclipseHood', 'EclipseGloves', 'EclipseBoots']),
    'Soulbinder':  dict(name='Unsent Soulspeaker', kind='necro', tiers=(3, 4),
                        outfit=['EclipseRobes', 'EclipseCloak', 'EclipseGloves', 'EclipseBoots', 'EclipsePauldron',
                                'EclipseVambraces', 'EclipseGreaves']),
    'Squire':      dict(name='Unsent Squire', kind='knight', tiers=(1, 2),
                        outfit=['DKMail', 'DKHelmet', 'DKGreaves'], steel=True),
    'DeathKnight': dict(name='Unsent Warden', kind='knight', tiers=(2, 3, 4),
                        outfit=['DKHalfPlate', ('DKGreathelm', 'DKHelmet'), 'DKGauntlets', 'DKGreaves']),
    'Champion':    dict(name='Warden-Captain', kind='knight', tiers=(3, 4),
                        outfit=['DKPlate', 'DKGreathelm', 'DKGauntlets', 'DKSabatons']),
    'Lord':        dict(name='Second of the Unsent', kind='lord', tiers=(4,),
                        outfit=['DKPlate', 'DKCrownedHelmet', 'DKGauntlets', 'DKSabatons'], loot=['LordCrown']),
}
# Ebonwraith's robes, gloves, light boots, crowned hood, mask and hooded helmet (that crowned hood over a helmet) are
# the Deathbinder's look (Prophecy Armor Sets): never give them to the Covenant (curator 2026-11-29). The casters wear
# the Eclipse Mage Outfit (gear.py).

# (role, tier) -> the Enderal enemy whose winning record (EGO's, mostly) the NPC is copied from (build_npcs.py): its
# level, stats, skills, class, perks and EP reward. Casters are Enderal's own Entropy Mages / Entropists (class
# CombatMageNecro or Conjurer, combat style csWarlock); knights are EGO's bandits, marauders and Sunborn warriors.
DONORS = {
    ('Acolyte', 1): '_12E_Hexe04',                  # 12, Entropy Mage
    ('Acolyte', 2): '_12E_Hexe01',                  # 12
    ('Necromancer', 2): '_19E_UniEntropieschuelerin',   # 19, Entropist
    ('Necromancer', 3): '_28E_UniEntropiemagier',   # 33
    ('Soulbinder', 3): '_33E_UniEntropiemagier',    # 33
    ('Soulbinder', 4): '_45E_Sunborn01Mage',        # 40, conjurer
    ('Squire', 1): '_10E_Bandit04',                 # 10, Vagrant
    ('Squire', 2): '_20E_BanditDUPLICATE002',       # 20, Marauder (EGO's)
    ('DeathKnight', 2): '_20E_Bandit06Heavy',       # 20, heavy Marauder
    ('DeathKnight', 3): '_30E_BanditDessert01',     # 30
    ('DeathKnight', 4): '_45E_Sunborn03',           # 40
    ('Champion', 3): '_30E_BanditDessert03',        # 30 (Kartis is a Flintlock Overhaul gunman)
    ('Champion', 4): '_45E_Sunborn02',              # 40
    ('Lord', 4): '_45E_Sunborn04',                  # 40, raised to LORD_LEVEL with LORD_HEALTH_MULT
}
LORD_HEALTH_MULT = 1.6
CASTER_COMBAT_STYLE = '044CD0:Skyrim.esm'          # csWarlock, every Entropist's

# Spells replace the donor's (winning values: arch-docs/magic, 2026-11-29). E = EGO, F = Forgotten Stories, K = Kata's
# KataPUMB_SpellPackage.esp (its Lost One summons: Warrior 20, Mage 30, Knight 35, Lich 45; no conditions).
E, F, S, K = ('Enderal SE - Gameplay Overhaul.esp', 'Enderal - Forgotten Stories.esm', 'Skyrim.esm',
              'KataPUMB_SpellPackage.esp')
CONJURE_SKELETON = f'000844:{E}'          # Fleshless Lost One, level 8
CONJURE_SKELETON_DARKHAND = f'001EBE:{E}' # level 10, either hand (Krustis Darkhand's)
SUMMON_WARRIOR, SUMMON_MAGE, SUMMON_KNIGHT, SUMMON_LICH = (f'010F56:{K}', f'010F52:{K}', f'010F50:{K}', f'00F4E9:{K}')
RESIST_MAGIC_10 = f'13CB1D:{S}'           # _00E_AbMagieres10, on every Entropy mage
SPELLS = {
    ('Acolyte', 1): [CONJURE_SKELETON, f'048030:{S}', f'001D75:{E}', f'013018:{S}', RESIST_MAGIC_10],
    ('Acolyte', 2): [CONJURE_SKELETON, f'048010:{S}', f'001E19:{E}', f'072319:{S}', RESIST_MAGIC_10],
    ('Necromancer', 2): [SUMMON_WARRIOR, f'0CAB65:{S}', f'00DB92:{F}', f'001D76:{E}', f'072319:{S}', RESIST_MAGIC_10],
    ('Necromancer', 3): [SUMMON_MAGE, f'10105F:{S}', f'00DB94:{F}', f'001E23:{E}', f'0211F0:{S}', f'051B16:{S}',
                         RESIST_MAGIC_10],
    ('Soulbinder', 3): [SUMMON_KNIGHT, f'10105F:{S}', f'06A0ED:{S}', f'001D74:{E}', f'0211F0:{S}', RESIST_MAGIC_10],
    ('Soulbinder', 4): [SUMMON_LICH, f'101060:{S}', f'001E3F:{E}', f'048011:{S}', f'07231B:{S}', f'05AD5E:{S}',
                        RESIST_MAGIC_10],
    ('DeathKnight', 3): [f'0101A7:{F}'],                                   # Winter Skin (frost cloak), NPC
    ('DeathKnight', 4): [f'0101A7:{F}'],
    ('Champion', 3): [f'0101A7:{F}', CONJURE_SKELETON_DARKHAND],
    ('Champion', 4): [f'0101A9:{F}', CONJURE_SKELETON_DARKHAND],
    ('Lord', 4): [f'0101A9:{F}', SUMMON_KNIGHT, f'10105F:{S}'],
}

# Faces (Traits templates): generic Enderal bandits and mages, as many races and both sexes; a template lends race,
# sex, face (and its facegen), voice, height and weight. Each (role, tier) gets FACES_PER_RECORD records.
FACES_M = ['_05E_Bandit04_Aggressive', '_10E_Bandit06_Aggressive', '_10E_Bandit03_Range1800',
           '_20E_Bandit02_Aggressive', '_20E_Bandit08_Aggressive', '_26E_Magier00_Aggressive',
           '_30E_BanditDessert03_Aggressive', '_33E_Magier03_Range1200', '_12E_Magier02_Aggressive',
           '_08E_Magier04_Aggressive']
FACES_F = ['_10E_Bandit02_Aggressive', '_10E_Bandit07_Aggressive', '_05E_Bandit05_Range0800',
           '_12E_Magier04_Aggressive', '_20E_Bandit05_Aggressive', '_25E_Soeldner05', '_10E_Bandit03ranged_Range0800']
FACES = {'necro': ('MF', 4), 'knight': ('MMMF', 4), 'lord': ('MM', 2)}   # sex pattern, records per (role, tier)

# camp line-ups: (role, (min, max)); 'undead' = the tier's raised dead (UNDEAD below)
LINEUP = {
    1: [('Acolyte', (1, 2)), ('Squire', (2, 3)), ('undead', (1, 2))],
    2: [('Necromancer', (1, 1)), ('Acolyte', (0, 1)), ('DeathKnight', (2, 2)), ('Squire', (0, 1)), ('undead', (2, 2))],
    3: [('Soulbinder', (1, 1)), ('Necromancer', (1, 1)), ('DeathKnight', (1, 2)), ('Champion', (1, 1)),
        ('undead', (2, 2))],
    4: [('Lord', (1, 1)), ('Soulbinder', (1, 1)), ('Champion', (1, 2)), ('DeathKnight', (1, 1)), ('undead', (2, 3))],
}
CAMP_TARGET = {1: 8, 2: 10, 3: 9, 4: 7}

# The tier's raised dead: Enderal's own undead on vanilla/UCR races (EGO / Lost Ones Revised winners; never Mihail's
# skeleton race: Enemy Density's crash postmortems). Resolved and checked by 01-build-records.py.
UNDEAD = {
    1: ['_08E_LostOne_Range1200', '_14E_LostOne_Range1200'],
    2: ['_16E_LostOneBlackVer1_Range1200', '_20E_Skelett_Range1500', '_20E_LostOne01Bow_Range1200'],
    3: ['_25E_Skelett02_Aggressive', '_25E_Skelett03_Aggressive', '_26E_LostOne01_Range1200'],
    4: ['_38E_LostOneLord01_Aggressive', '_30E_LostOneDesert05', '_25E_Skelett03_Aggressive'],   # 2026-11-29: the
       # 40E skeleton ghost wins on Mihail's race in the full load order (Lost Ones Revised); 01 refuses those
}

# Zen's raised dead in his stages 2 and 4 (zen.py ID_SUMMONS): the tier-4 dead plus undead mages and archers (curator
# 2026-12-07: "for the undead waves on stage 2 and 4 add some variety, some undead mages and archers"). Enderal's
# own, all in UndeadFaction like the rest (none turns on the others), levels 25-30 like the tier-4 three: the desert
# Lost One mage (two records of one look, so mages come as often as archers: RaiseDead picks evenly), the Lost One
# archer (30 arrows) and the skeleton archer (15, vanilla SkeletonRace). Uniques (the Lost Fire Mage, 07E's mage) and
# the Apothecarius ghosts (a faction more) left out.
# Our own copies of undead that carry a unique (undead_copies.py; curator 2026-12-07 night: "the Unsent Skeletons are
# dropping Selna armor set pieces. stop this."): EditorID -> (the copy's FormID, its EditorID, items left out). The
# Lost One Lord's template carries Selna's Vizor 034920, one Lord's loot in Enderal.
UNDEAD_COPIES = {'_38E_LostOneLord01_Aggressive': (0xE8E, 'ZNC_LostOneLord', ['034920:Skyrim.esm'])}

ZEN_UNDEAD = UNDEAD[4] + ['_30E_LostOneMageDesert_Aggressive', '_30E_LostOneMageDesert_Range1500',
                          '_28E_LostOne01Bow_Aggressive', '_25E_SkelettBogen_Aggressive']


def camp_lineup(rng, tier):
    out = []
    for role, (lo, hi) in LINEUP[tier]:
        out += [role] * rng.randint(lo, hi)
    return out


# ---- camp layout (02-plan-camps.py) ----
# Built from Enderal's own camps (2.1 Vyn): "Bandit Camp" (cell -36,-6: Campfire01LandBurning at scale 0.78 with
# LightCampFire01 115 above it), the Wild Mage Camp and the sit-marker camps; the ritual half from the dressing
# Enderal places outdoors. Local frame: the ritual circle at the origin, the fire on +x; the whole layout is turned to
# a random heading and every prop must stand on walkable navmesh within its height tolerance at every footprint
# sample (02 tries several headings before it gives up on a site).
# (kind, base FormKey, dx, dy, dz above ground, scale, footprint radius, height tolerance, facing)
# facing: 'circle' / 'fire' = turned towards that point, a number = degrees in the local frame
S_ = 'Skyrim.esm'
FIRE = (360, 0)
PROPS = [
    ('circle',  f'14F4AE:{S_}', 0, 0, -3, 1.0, 140, 20, 0),          # _00E_Beacon_SphereCircle_Ruined (flat ring)
    ('coffin',  f'0EB094:{S_}', 0, 0, 0, 1.0, 90, 14, 90),           # CommonCoffinOpen01, in the ring
    ('candlelight', f'088238:{S_}', 0, 0, 60, 1.0, 0, 999, 0),       # DefaultCandleLight01NS (r256)
] + [
    ('candle',  f'0368B8:{S_}', round(165 * math.cos(a)), round(165 * math.sin(a)), 0,
     1.0, 12, 8, 0) for a in [i * math.pi / 3 for i in range(6)]  # RuinsFloorCandleLampSmallOn on the ring
] + [
    ('skull',   f'0C49EF:{S_}', 95, 45, 0, 1.0, 12, 8, 200),         # BoneHumanSkullFullStatic
    ('skull',   f'0C49EF:{S_}', -90, -50, 0, 1.0, 12, 8, 30),
    ('ribcage', f'0C49ED:{S_}', -105, 70, 0, 1.0, 25, 10, 120),      # BoneHumanRibcageFullStatic
    ('corpse',  f'14DA95:{S_}', -280, 0, -6, 1.0, 60, 24, 'circle'), # _00E_Crucified_BurntCorpse_01
    ('fire',    f'035F47:{S_}', FIRE[0], FIRE[1], 0, 0.78, 100, 30, 0),   # Campfire01LandBurning
    ('firelight', f'0AF8BA:{S_}', FIRE[0] + 2, FIRE[1] - 10, 115, 1.0, 0, 999, 0),   # LightCampFire01
    ('sit',     f'0C4EFD:{S_}', FIRE[0], FIRE[1] + 140, 0, 1.0, 30, 12, 'fire'),     # SitCrossLeggedMarker
    ('sit',     f'0C4EFD:{S_}', FIRE[0], FIRE[1] - 140, 0, 1.0, 30, 12, 'fire'),
    ('bedroll', f'0B8371:{S_}', FIRE[0] + 190, FIRE[1] + 140, 0, 1.0, 65, 16, 'fire'),   # BedrollGround
    ('bedroll', f'0B8371:{S_}', FIRE[0] + 230, FIRE[1] - 30, 0, 1.0, 65, 16, 'fire'),
    ('bedroll', f'0B8371:{S_}', FIRE[0] + 160, FIRE[1] - 190, 0, 1.0, 65, 16, 'fire'),
    ('firewood', f'0185B6:{S_}', FIRE[0] + 90, FIRE[1] + 190, 0, 1.0, 30, 10, 60),       # FirewoodPileSmall01
    ('chest',   None, FIRE[0] - 110, FIRE[1] - 230, 0, 1.0, 40, 10, 'fire'),             # the tier's chest
]
CHEST = {1: f'0028F6:{S_}', 2: f'005214:{S_}', 3: f'08F3B9:{S_}', 4: f'12DA80:{S_}'}   # 0?E_ChestSmall02Beute01*
CAMP_FLAT = 0.95               # the camp's centre triangle
MEMBER_RING = 300              # members stand between the circle and the fire, inside their 512 sandbox
UNDEAD_RING = 220
TILT = {'circle', 'coffin', 'bedroll', 'chest', 'firewood', 'skull', 'ribcage'}   # lie on the ground's plane
MAX_TILT = 15                  # degrees
TILT_RESIDUAL = 9              # the footprint's farthest sample from that plane
FOOT_MISS = 1                  # a prop with a footprint >= 60 may miss this many of its 7 ground samples (a trunk hole)
MIN_SPACING = 80
HEADINGS = 12                  # layout headings 02 tries per site
RING_SCALES = [1.0, 0.75, 0.55, None]   # the ritual ring shrinks before it is dropped (Vyn's forests leave few 300-unit
RING_NONE_CANDLES = 0.6                 # clearings); with no ring the candles stand closer round the coffin
# ---- the ritual circle as built (02's relay_ritual, after planning: PROPS above only reserve its space, so the
# planning and every camp's place stay as they were). Curator 2026-12-04: attached to the ground, candles round it, a
# skeleton levitating in the middle with magical effects. Records: build_ritual.py.
RITE_CANDLES = 10              # 36 degrees apart: the five star points and the five between
RITE_CANDLE_R = 165            # x the ring scale: just outside the painted ring (r 136)
RITE_DECAL_TOL = 52            # every ground sample under the decal within this of its centre (its box reaches +-56)
RITE_LEVITATE = 95             # the skeleton's origin (its feet) above the circle's ground: clear of the decal's box
RITE_LIGHT_Z = 120             # the violet light, at the skeleton's chest
RITE_COFFIN = [(r, a) for r in (270, 300, 330, 370, 420) for a in (150, 210, 180, 120, 240, 90, 270, 60, 300, 30, 330)]
                               # (radius, degrees) in the local frame (fire on +x): the open coffin the dead was taken
                               # from, outside the circle, the side away from the fire first
RITE_COFFIN_CLEAR = 100        # the coffin's centre from every member and every other prop
RITE_BONES = [198, 162, 234, 126, 270, 90, 306, 54]   # degrees: between two candles, away from the fire
RITE_BONES_OUT = 40            # beyond the candles' radius
RITE_BONES_CLEAR = 60
PLACE_ORDER = [4, 2, 1, 3]              # scarcest tier first, so the rare high ground goes to the Seconds

# The AI package every member runs: Enderal's camp bandits' (_DefaultSandboxEditorLocation512, Sandbox template
# 01C254: eat, sleep, sit, idle markers within 512 of the editor position; used by 108 bandit/mage/witch records).
# It is what sits them at the sit markers and sleeps them in the bedrolls.
CAMP_PACKAGE = '01B217:Skyrim.esm'
LORD_EP = 400                  # Enderal's curve at level 50 (190 + 6.5 x (L - 20)); camp leaders sit a little above
