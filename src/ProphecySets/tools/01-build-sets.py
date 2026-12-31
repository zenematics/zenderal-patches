"""Build `Zenderal - Prophecy Armor Sets.esp`: one unique armor set per Prophecy tree (curator 2026-11-19).

Each set is a third-party armor mod's pieces under new records of our own (the mod's plugin stays unticked; only its
meshes and textures are used), named in Enderal's set style "(Set of the X) Piece", carrying Enderal's own set
system: every counted piece runs `_00E_ArmorSetScript` (the script on every Enderal set piece), which writes the
number of the set's pieces the player wears into the set's counter and adds bonus ability i while >= i+2 are worn.

  * Counted pieces: head, body, hands, feet (alternative head pieces of one set all count as the head; only one can
    be worn). Extra parts (capes, berets, pauldrons, belts, scabbards, plates) are unique cosmetic pieces that do not
    count. The Dust Pit Brawler has three pieces, so two tiers.
  * The counters are Prophecy's globals ZP_SetCount_<Tree> (0xB7B-0xB85, written by Prophecy's tools/01), so
    Prophecy's records and DLLs can test a worn set without a circular master. Tier III of most sets boosts a
    Prophecy talent: its ability carries a visible marker effect; the boost itself is implemented in Prophecy /
    the Prophecy DLLs (see arch-docs/patches/ProphecySets.md for which ones are done).
  * Armor addons are copied byte for byte from the mod's serialization (reference/mods/<Mod>), FormKey and
    EditorID changed, beast-race variants and races/addons Enderal does not define dropped (asserted: no reference
    to a form outside Enderal's 2.1 masters, the mod's own copied records, or our masters survives).
  * Set bonuses reuse Enderal's own set-bonus effects (the vanilla Ench*ConstantSelf effects Enderal's sets use)
    where they exist; the rest are hidden perks applied by an ability effect (PerkToApply, as Zenderal - Traits).
  * Every counted piece can be improved at the armor workbench (0xC00-, see TEMPER; 2026-12-08) and enchanted.

Usage:  python 01-build-sets.py
"""
import os, re, glob, json, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.join(HERE, '..', 'ProphecySetsESP')
PLUGIN = 'Zenderal - Prophecy Armor Sets.esp'
PROPHECY = 'Zenderal - Prophecy.esp'
FLINTLOCK = 'Zenderal - Flintlock Overhaul.esp'
REF = os.path.join(REPO, 'reference')
GENERATED_DIRS = ['ArmorAddons', 'Armors', 'FormLists', 'Spells', 'MagicEffects', 'Perks', 'Globals', 'TextureSets',
                  'ConstructibleObjects']

# ---------- forms we use ----------
ARMOR_SET_LISTENER = '0493BF:Skyrim.esm'
PLAYER = '000014:Skyrim.esm'
DEFAULT_RACE = '000019:Skyrim.esm'
EQUIP_TYPE = '013F44:Skyrim.esm'          # EitherHand, as Enderal's set bonus spells
KW = {
    'ArmorLight': '06BBD3:Skyrim.esm', 'ArmorHeavy': '06BBD2:Skyrim.esm', 'ArmorClothing': '06BBE8:Skyrim.esm',
    'ArmorCuirass': '06C0EC:Skyrim.esm', 'ArmorHelmet': '06C0EE:Skyrim.esm', 'ArmorGauntlets': '06C0EF:Skyrim.esm',
    'ArmorBoots': '06C0ED:Skyrim.esm', 'ClothingBody': '0A8657:Skyrim.esm', 'ClothingHands': '10CD13:Skyrim.esm',
    'ClothingFeet': '10CD12:Skyrim.esm', 'ClothingHead': '10CD11:Skyrim.esm', 'VendorItemArmor': '08F959:Skyrim.esm',
    'VendorItemClothing': '08F95B:Skyrim.esm', 'MagicDisallowEnchanting': '0C27BD:Skyrim.esm',
    'ArmorMaterialSteelPlate': '06BBE7:Skyrim.esm', 'ArmorMaterialLeather': '06BBDB:Skyrim.esm',
    'ArmorMaterialDwarven': '06BBD7:Skyrim.esm',
}
# ---------- tempering (curator 2026-12-08: "the armors can't be upgraded at workbench") ----------
# One temper recipe per counted piece at the armor workbench, in Enderal's own shape (FS's set tempers, copied by
# Knight of the Path): improvable while not enchanted, or with the Arcane Blacksmith perk. The material follows the
# Enderal set of the same armor type and material keyword (EGO's winning recipes, read 2026-12-08). Extras (cloaks,
# belts...) stay untempered: cosmetic, no armor rating.
TEMPER_FIRST, TEMPER_LAST = 0xC00, 0xC7F
WORKBENCH_ARMOR = '0ADB78:Skyrim.esm'     # CraftingSmithingArmorTable
ARCANE_BLACKSMITH = '05218E:Skyrim.esm'
TEMPER_ITEM = {'IngotShadowsteel': '05AD9D:Skyrim.esm', 'IngotStarling': '0DB8A2:Skyrim.esm',
               'Leather02Strong': '13CAEF:Skyrim.esm'}
TEMPER = {   # (armor type, material keyword) -> components of one improvement
    ('heavy', 'ArmorMaterialSteelPlate'): [('IngotShadowsteel', 1)],   # Order Warden plate, Knight of the Path
    ('light', 'ArmorMaterialLeather'): [('Leather02Strong', 3)],       # _50E_LSet_Venturer (light leather, level 50)
    ('light', 'ArmorMaterialDwarven'): [('IngotStarling', 1)],         # Enderal's Starling armor (the dwarven one)
    ('cloth', None): [('Leather02Strong', 2)],                         # _40E_MSet_Wanderer's hood, Selna's Wings
}
TEMPERED = []   # (armor FormKey, armor EditorID, type, material) of every counted piece, filled by build_set

WEAP_TYPE_BOW = '01E715:Skyrim.esm'       # muskets carry it too
WEAP_TYPE_DAGGER = '01E713:Skyrim.esm'
ACTOR_TYPE_DWARVEN = '01397A:Skyrim.esm'  # Enderal's automatons (Prophecy's Chaff tests it)
FLINTLOCK_SHOT = f'00080C:{FLINTLOCK}'   # ZP_FlintlockShot: the pistols' shot spells (LockOnRangedDamage)
# Enderal's own set-bonus effects (vanilla constant-effect enchantments), reused with a magnitude
ENCH = {
    'health': '0493AA:Skyrim.esm', 'magicka': '049504:Skyrim.esm', 'stamina': '049507:Skyrim.esm',
    'resist_magic': '109637:Skyrim.esm', 'magicka_rate': '109630:Skyrim.esm', 'heal_rate': '07A0F8:Skyrim.esm',
    'stamina_rate': '07A105:Skyrim.esm', 'resist_poison': '0FF15E:Skyrim.esm', 'resist_fire': '048C8B:Skyrim.esm',
    'resist_shock': '049295:Skyrim.esm', 'sneak': '07A103:Skyrim.esm', 'unarmed': '0424E2:Skyrim.esm',
}
SET_COUNTER = {t: f'{0xB7B + i:06X}:{PROPHECY}' for i, t in enumerate(
    ('Faith', 'Firearms', 'Gadgets', 'Shadow', 'MartialArts', 'Glory', 'Rage', 'Druidic', 'ArcaneArchery', 'Sorcery',
     'Necromancy'))}

# ---------- stats (EGO's level-30-40 set pieces: Scarlet Night light, Skaragg/Skybreaker heavy) ----------
STATS = {  # type -> slot -> (armor, weight, value)
    'light': {'head': (15.0, 1.5, 1100), 'body': (34.5, 9.0, 1500), 'hands': (13.5, 1.0, 1000), 'feet': (14.5, 2.0, 1000)},
    'heavy': {'head': (38.0, 8.0, 900), 'body': (58.0, 38.0, 1600), 'hands': (32.0, 8.0, 800), 'feet': (31.0, 9.0, 800)},
    'cloth': {'head': (0.0, 1.0, 900), 'body': (0.0, 3.0, 1500), 'hands': (0.0, 0.5, 800), 'feet': (0.0, 1.0, 800)},
}
EXTRA_STATS = (0.0, 1.0, 300)            # cosmetic parts: clothing, no armor
# The Inquisitor's four hats name the WORN hat (skinned, no skeleton) as their male world model and the ground model
# only as the female one, so a hat on the ground drew wrong for everyone but women. Both sexes get the ground model
# (2026-11-19, found laying the sets out: tools/02-place-sets.py)
GROUND_MODEL_FIX = {'Fuse00\\Armor\\Inquisitor\\Inq_Hat.nif': 'Fuse00\\Armor\\Inquisitor\\Inq_Hat_go.nif'}
SLOT_KW = {('light', 'head'): 'ArmorHelmet', ('light', 'body'): 'ArmorCuirass', ('light', 'hands'): 'ArmorGauntlets',
           ('light', 'feet'): 'ArmorBoots', ('cloth', 'head'): 'ClothingHead', ('cloth', 'body'): 'ClothingBody',
           ('cloth', 'hands'): 'ClothingHands', ('cloth', 'feet'): 'ClothingFeet'}
SLOT_KW.update({('heavy', s): SLOT_KW[('light', s)] for s in ('head', 'body', 'hands', 'feet')})
ARMOR_TYPE = {'light': 'LightArmor', 'heavy': 'HeavyArmor', 'cloth': 'Clothing'}


# ---------- conditions / perk entries (Zenderal - Traits' helpers) ----------
def num(v):
    return str(int(v)) if float(v).is_integer() else repr(float(v))


class C:
    def __init__(self, fn, fields=None, op='EqualTo', value=0, or_=False):
        self.fn, self.fields, self.op, self.value, self.or_ = fn, fields or {}, op, value, or_

    def lines(self, indent):
        p = ' ' * indent
        out = [f'{p}- MutagenObjectType: ConditionFloat']
        if self.op != 'EqualTo':
            out.append(f'{p}  CompareOperator: {self.op}')
        if self.or_:
            out += [f'{p}  Flags:', f'{p}  - OR']
        out += [f'{p}  Data:', f'{p}    MutagenObjectType: {self.fn}ConditionData']
        out += [f'{p}    {k}: {v}' for k, v in self.fields.items()]
        if self.value:
            out.append(f'{p}  ComparisonValue: {num(self.value)}')
        return out


def is_spell():
    return C('GetIsObjectType', {'FormType': 'Spell'}, value=1)


def school(av):
    return C('EPMagic_SpellHasSkill', {'ActorValue': av}, value=1)


def has_kw(kw, value=1):
    return C('HasKeyword', {'Keyword': kw}, value=value)


def item_type(t):
    return C('GetEquippedItemType', {'ItemSource': 'Right'}, value=t)


TAB_COUNT = {'ModSpellMagnitude': 3, 'ModSpellCost': 2, 'ModAttackDamage': 3, 'ModIncomingDamage': 3,
             'ModPowerAttackStamina': 2, 'ModSneakAttackMult': 3, 'CalculateMyCriticalHitChance': 3,
             'ModCommandedActorLimit': 2}


class EP:
    def __init__(self, entry, value, tabs=None, mod='Multiply'):
        assert entry in TAB_COUNT, entry
        self.entry, self.value, self.tabs, self.mod = entry, value, tabs or {}, mod
        assert all(t < TAB_COUNT[entry] for t in self.tabs), (entry, self.tabs)

    def lines(self):
        out = ['- MutagenObjectType: PerkEntryPointModifyValue']
        if self.tabs:
            out.append('  Conditions:')
            for t in sorted(self.tabs):
                out += ['  - Conditions:'] if t == 0 else [f'  - RunOnTabIndex: {t}', '    Conditions:']
                for c in self.tabs[t]:
                    out += c.lines(4)
        return out + [f'  EntryPoint: {self.entry}', f'  PerkConditionTabCount: {TAB_COUNT[self.entry]}',
                      f'  Modification: {self.mod}', f'  Value: {num(self.value)}']


# tier effect kinds
def av(key, mag):
    return ('av', ENCH[key], mag)


def perk(*eps):
    return ('perk', list(eps))


def stat(actor_value, mag):
    return ('stat', actor_value, mag)


MARKER = ('marker',)
RALLY = ('rally',)    # Banner-Bearer III: ZPS_BannerRallyEffect sets the set's rally global


def script(name, label, props):
    """A Script-archetype effect (it also carries the tier's text, as a marker does) running `name`, with object
    properties `props` = [(property, FormKey)]. Its EditorID is ZPS_<set>_<label><tier>."""
    return ('script', name, label, props)


# Eclipse III (curator 2026-12-11: "change the Eclipse set to auto Spell Ward (the bubble) when casting with the
# Bladestaff"; then "should only be active during the staff casting, similar to the arcane archers ward"):
# ZPS_EclipseWardEffect is Prophecy's No Distractions for the attuned Arcane Bladestaff: a cast raises Spell Ward
# (Rank IV) on the wearer, and it is dispelled as soon as the combo stops (IsAttacking off: "it drops as soon as
# not attacking"); since "Ward should only be active while left clicking or power attacking" it follows the
# graph's IsAttacking alone (a 0.1 s poll while the staff is drawn), not cast events. Levin's Spell Ward Rework makes that spell the fire-and-forget bubble (see
# arch-docs/patches/NpcBubbleWards.md); the staff's keyword, attunement global and talents are Prophecy's
# (arch-docs/patches/SorceryBladestaff.md). Starlight (4) has no talent gate, as in SorceryBladestaff's overlay.
# A wand (Hogwarts in Skyrim, arch-docs/patches/SorceryWand.md) with the talent Sorcerer's Wand works the same since
# 2026-12-30; the script finds both by GetFormFromFile, so this plugin never masters Dovapotter.esp.
ECLIPSE_WARD = script('ZPS_EclipseWardEffect', 'Ward', [
    ('Ward', '0F858C:Skyrim.esm'),            # _30E_SpellSpellWard, Rank IV: 121 ward + 121 armor, 13 s
    ('MagicWard', '01EA69:Skyrim.esm'),       # any ward already up (the shell ward's own condition keyword)
    ('Bladestaff', f'000B95:{PROPHECY}'),     # ZP_Bladestaff
    ('Attunement', f'000B97:{PROPHECY}'),     # ZP_Prophecy_Bladestaff_Attunement: 0 none, 1 flame .. 4 starlight
    ('FlamePerk', f'000B9E:{PROPHECY}'),      # ZP_Prophecy_FlameAttunement
    ('FrostPerk', f'000B9F:{PROPHECY}'),      # ZP_Prophecy_FrostAttunement
    ('StormPerk', f'000BA0:{PROPHECY}')])     # ZP_Prophecy_StormAttunement

NOT_BOW = {1: [has_kw(WEAP_TYPE_BOW, 0)]}   # tab 1 = the weapon

LIGHT_VARIANT = ('light', 'ArmorMaterialLeather')     # a counted piece's own (armor type, material), 4th element


def set_base(i):
    """First ID of set i's 0x40 block: 0x800.. for the first ten; the eleventh (Necromancy, 2026-11-29) after the
    placed refs (0xA80-0xACF) and the Starling Tinker's look (0xAD0-0xAEF); 0xB40-0xB7F were more placed refs, so the
    twelfth (the Vanguard) starts at 0xB80. The placed refs (0xA80-0xACF, 0xB40-0xB5F) are retired since the sets
    drop from bosses (2026-12-07, 02-boss-loot.py, whose loot lists are 0xBC0-0xBCD): never reuse them."""
    return 0x800 + 0x40 * i if i < 10 else (0xB00, 0xB80)[i - 10]


OWN_COUNTER = 0x38          # a set outside the Prophecy trees: its counter global at base + 0x38 (no rally there)


class MIX(tuple):
    """A piece built from two of the mod's records: the men's addon models from the first, the women's from the
    second (each combined addon = the first's record with the second's Female world / first-person models)."""
    def __new__(cls, male, female):
        return super().__new__(cls, (male, female))


# ---------- the sets ----------
# (key, tree, display, armor type, material, source mod, [(slot, source ARMO EditorID, piece name)], extras,
#  tiers [(description, [effects])])
SETS = [
    # Knight of the Path (ERA Part 1's Righteous Path remaster, our own plugin's records) heavy, and Lifesworn Vestiges
    # as its light variant (curator 2026-12-06: "make our Knight of the Path the Faith set armor for heavy and the
    # current one we have for Faith as the light armor version"; Lifesworn was the heavy set from 2026-11-20, light
    # on 2026-11-19). Lifesworn's piece names are kept, so their EditorIDs stay
    ('LightbornPenitent', 'Faith', 'Lightborn Penitent', 'heavy', 'ArmorMaterialSteelPlate', 'KnightOfThePath',
     [('head', 'ZEN_KnightOfThePathHelmet', 'Plate Helm'), ('body', 'ZEN_KnightOfThePathCuirass', 'Plate Cuirass'),
      ('hands', 'ZEN_KnightOfThePathGauntlets', 'Gauntlets'), ('feet', 'ZEN_KnightOfThePathBoots', 'Sabatons'),
      ('head', 'LifeswornVestiges/gvlt_lifesworn_helmet', 'Helm', LIGHT_VARIANT),
      ('body', 'LifeswornVestiges/gvlt_lifesworn_armor', 'Gambeson', LIGHT_VARIANT),
      ('hands', 'LifeswornVestiges/gvlt_lifesworn_gloves', 'Gloves', LIGHT_VARIANT),
      ('feet', 'LifeswornVestiges/gvlt_lifesworn_boots', 'Boots', LIGHT_VARIANT)],
     [('LifeswornVestiges/gvlt_lifesworn_cape', 'Cloak')],
     [('Increases magic resistance by 10%.', [av('resist_magic', 10)]),
      ('Light Magic spells are 15% stronger.',
       [perk(EP('ModSpellMagnitude', 1.15, {1: [is_spell(), school('Restoration')]}))]),
      ('Smite calls down its pillar of light twice as often, and Consecrate Dead restores 50% more.', [MARKER])]),
    ('BannerBearer', 'Glory', 'Banner-Bearer', 'heavy', 'ArmorMaterialSteelPlate', 'LandsknechtSet',
     [('head', 'ArmorLandsknecht_Helmet', 'Helm'), ('body', 'ArmorLandsknecht_Cuirass', 'Harness'),
      ('hands', 'ArmorLandsknecht_Gauntlets', 'Gauntlets'), ('feet', 'ArmorLandsknecht_Boots', 'Sabatons')],
     [('ArmorLandsknecht_Beret', 'Beret')],
     [('Increases Stamina by 30 points.', [av('stamina', 30)]),
      ('Power attacks cost 20% less Stamina.', [perk(EP('ModPowerAttackStamina', 0.8))]),
      ('While 3 or more enemies are near you in combat, your melee attacks do 10% more damage.', [RALLY])]),
    # Wild Boar Hunter Armor, heavy (curator 2026-11-29: "Change the Rage Heavy set to this"; was Fluted Armor), and
    # Gorm Armor as its light variant ("have the Gorm armor be a light armor variant"): each slot has a heavy and a
    # light piece, both counted (LIGHT_VARIANT: the piece's own armor type and material). One mesh for both sexes
    ('Bloodsworn', 'Rage', 'Bloodsworn', 'heavy', 'ArmorMaterialSteelPlate', 'WildBoarHunter',
     [('head', 'ArmorBoarHunterHelmet', 'Horned Helm'), ('body', 'ArmorBoarhunterCuirass', 'Cuirass'),
      ('hands', 'ArmorBoarHunterGauntlets', 'Gauntlets'), ('feet', 'ArmorBoarHunterBoots', 'Greaves'),
      ('head', 'Gorm/_Fuse00_HelmetOutfitGorm', 'Ram Helm', LIGHT_VARIANT),
      ('body', 'Gorm/_Fuse00_ArmorOutfitGorm', 'Coat', LIGHT_VARIANT),
      ('hands', 'Gorm/_Fuse00_ArmsOutfitGorm', 'Bracers', LIGHT_VARIANT),
      ('feet', 'Gorm/_Fuse00_BootsOutfitGorm', 'Boots', LIGHT_VARIANT)],
     [('ArmorBoarHuntercloak', 'Fur Cloak')],
     [('Increases Health by 30 points.', [av('health', 30)]),
      ('Below half Health, your melee attacks do 15% more damage.',
       [perk(EP('ModAttackDamage', 1.15, {0: [C('GetActorValuePercent', {'ActorValue': 'Health'}, 'LessThan', 0.5)],
                                          **NOT_BOW}))]),
      ('Rage builds 20% faster.', [MARKER])]),
    ('PowderDuelist', 'Firearms', 'Powder Duelist', 'light', 'ArmorMaterialLeather', 'InquisitorArmor',
     [('head', '_Fuse00_HatOutfitInq', 'Hat'), ('head', '_Fuse00_HatHairLongOutfitInq', 'Hat (Long Hair)'),
      ('head', '_Fuse00_HatHairShortOutfitInq', 'Hat (Short Hair)'),
      ('head', '_Fuse00_HatHairPonyOutfitInq', 'Hat (Ponytail)'),
      ('body', '_Fuse00_ArmorOutfitInq', 'Coat'), ('hands', '_Fuse00_ArmsOutfitInq', 'Gloves'),
      ('feet', '_Fuse00_BootsOutfitInq', 'Boots')],
     [('_Fuse00_CapeOutfitInq', 'Cape')],
     [('Musket shots are 10% more likely to be critical strikes.',
       [perk(EP('CalculateMyCriticalHitChance', 10, {0: [item_type(12)]}, mod='Add'))]),
      ('Pistol and musket shots do 10% more damage.',
       [perk(EP('ModAttackDamage', 1.1, {0: [item_type(12)]}),
             EP('ModSpellMagnitude', 1.1, {1: [C('EPMagic_SpellHasKeyword', {'Keyword': FLINTLOCK_SHOT}, value=1)]}))]),
      ('Ricochet Rounds are 20% more likely to ricochet.', [MARKER])]),
    # Spellstrider Armor (curator 2026-12-06: "make this the Arcane archer armor set"; was Scout HDT-SMP): the hooded
    # midnight-blue tunic with SMP, one gauntlet and the glowing mark on the bare hand. The mod's boots and gauntlet
    # are heavy and its tunic light; all four are light here. Its cloak and neck gaiter (slot 44) do not count
    ('StarseerRanger', 'ArcaneArchery', 'Starseer Ranger', 'light', 'ArmorMaterialLeather', 'SpellstriderArmor',
     [('head', 'SpellstriderHoodPlain', 'Hood'), ('body', 'SpellstriderCuirass', 'Tunic'),
      ('hands', 'SpellstriderBracers', 'Gauntlet'), ('feet', 'SpellstriderBoots', 'Boots')],
     [('SpellstriderCloak', 'Cloak'), ('SpellstriderMask', 'Neck Gaiter')],
     [('Increases Mana by 30 points.', [av('magicka', 30)]),
      ('Bows do 10% more damage.', [perk(EP('ModAttackDamage', 1.1, {0: [item_type(7)]}))]),
      ("Arcane Arsenal's elements hit 50% harder, and Andrasta's Owl drains Mana twice as fast.", [MARKER])]),
    # Flora Druid (curator 2026-11-29: "change Druid to" it; was Woodland Wizard Robes). Still cloth: no spell-cost
    # penalty for the tree's casters. The mod's own boots are misnamed "Oaken keeper cuirass"
    ('Grovewarden', 'Druidic', 'Grovewarden', 'cloth', None, 'FloraDruid',
     [('head', 'SummerDruid_helmet', 'Antlered Helm'), ('body', 'SummerDruidClothing', 'Bark Cuirass'),
      ('hands', 'SummerDruid_gloves', 'Gloves'), ('feet', 'SummerDruid_boots', 'Boots')],
     [('SummerDruidTOTEM', 'Totem')],
     [('Mana regenerates 20% faster.', [av('magicka_rate', 20)]),
      ('Health regenerates 25% faster, and you resist 15% of poison.', [av('heal_rate', 25), av('resist_poison', 15)]),
      ('You can command one more summon or totem ally, and melee attackers take 15% of the damage back.',
       [perk(EP('ModCommandedActorLimit', 1, mod='Add')), stat('ReflectDamage', 15)])]),
    ('Veilwalker', 'Shadow', 'Veilwalker', 'light', 'ArmorMaterialLeather', 'MasterThiefArmor',
     [('head', '000_Master_Thief_Hood', 'Hood'), ('body', '000_Master_Thief_Armor', 'Leathers'),
      ('hands', '000_Master_Thief_Gloves', 'Gloves'), ('feet', '000_Master_Thief_Boots', 'Boots')],
     [('000_Master_Thief_Shoulder', 'Mantle'), ('000_Master_Thief_Misc', 'Belt'),
      ('000_Master_Thief_Scabbard', 'Scabbard'), ('000_Master_Thief_Scabbard_Knife', 'Knife Sheath')],
     [('Sneak is 10% more effective.', [av('sneak', 10)]),
      ('Sneak attacks with daggers do 50% more damage.',
       [perk(EP('ModSneakAttackMult', 1.5, {1: [has_kw(WEAP_TYPE_DAGGER)]}))]),
      ('Darkness gathers 50% faster.', [MARKER])]),
    ('DustPitBrawler', 'MartialArts', 'Dust Pit Brawler', 'light', 'ArmorMaterialLeather', 'AdventurersTunic',
     [('body', 'LightAdventurersTunicSleevelessRed', 'Tunic'), ('hands', 'LightAdventurersTunicGloves', 'Wraps'),
      ('feet', 'LightAdventurersTunicBoots', 'Boots')],
     [],
     [('Unarmed attacks do 8 more damage, and Stamina regenerates 25% faster.',
       [av('unarmed', 8), av('stamina_rate', 25)]),
      ('Iron Fist adds 15% of your Stamina instead of 10%, and Invoker strikes every 5th unarmed hit instead of '
       'every 7th.', [MARKER])]),
    # Desert Trader (curator 2026-11-29: "Change Sorcery to these" with the mod's picture; was Eclipse Mage Outfit),
    # in the picture's mix of its two palettes, per sex (MIX: men's piece, women's piece): men the dark star-pattern
    # scarf, the light top (blue vest, white shirt) and dark trousers/gloves/boots; women the dark corset top under
    # the light mantle, light trousers/gloves/heels and the light scarf. The two scarves are alternative heads (the
    # second leaves the hair out); the trousers and the mantle (women only) do not count
    ('Eclipse', 'Sorcery', 'Eclipse', 'cloth', None, 'DesertTrader',
     [('head', MIX('000_DeTr_Dark_Scarf', '000_DeTr_Light_Scarf'), 'Hooded Scarf'),
      ('head', MIX('000_DeTr_Dark_ScarfforHair', '000_DeTr_Light_ScarfforHair'), 'Scarf'),
      ('body', MIX('000_DeTr_Light_Top', '000_DeTr_Dark_Top'), 'Garb'),
      ('hands', MIX('000_DeTr_Dark_Gloves', '000_DeTr_Light_Gloves'), 'Gloves'),
      ('feet', MIX('000_DeTr_Dark_Boots', '000_DeTr_Light_Boots'), 'Boots')],
     [(MIX('000_DeTr_Dark_Pants', '000_DeTr_Light_Pants'), 'Trousers'), ('000_DeTr_Light_Mantle', 'Mantle')],
     [('Increases Mana by 40 points.', [av('magicka', 40)]),
      ('Elementalism spells are 10% stronger.',
       [perk(EP('ModSpellMagnitude', 1.1, {1: [is_spell(), school('Destruction')]}))]),
      ('While you attack or power attack with the attuned Arcane Bladestaff or a wand, a Spell Ward (Rank IV) surrounds '
       'you. It fades as soon as you stop attacking. While your Arcane Fever is 50% or higher, all spells cost 15% less.',
       [perk(EP('ModSpellCost', 0.85, {0: [C('GetActorValue', {'ActorValue': 'LastFlattered'},
                                             'LessThanOrEqualTo', -50)]})), ECLIPSE_WARD])]),
    ('StarlingTinker', 'Gadgets', 'Starling Tinker', 'light', 'ArmorMaterialDwarven', 'HomebrewDwemerArmor',
     [('head', '0HBRDweHelm', 'Visor'), ('head', '0HBRDweHelmB', 'Mask'), ('body', '0HBRDweCuir', 'Rig'),
      ('hands', '0HBRDweGaun', 'Gauntlets'), ('feet', '0HBRDweBoots', 'Boots')],
     [],
     [('You resist 20% of fire and shock damage.', [av('resist_fire', 20), av('resist_shock', 20)]),
      ('Automatons do 25% less damage to you.',
       [perk(EP('ModIncomingDamage', 0.75, {1: [has_kw(ACTOR_TYPE_DWARVEN)]}))]),
      ('The Utility Droid heals twice as much, and Clockwork Turrets fire 25% faster.', [MARKER])]),
    # Ebonwraith - Dark Knight Armors 2.0, its robes (curator 2026-11-29, the mod's picture: "install this one for
    # Necromancy"). Light; the crowned hood and the mask (hood, crown and face plate) are alternative heads. Its belt
    # names a paid Creation Club texture Enderal lacks (BGSSSE050, Daedric Mail): NECRO_BELT gives it ours
    ('Deathbinder', 'Necromancy', 'Deathbinder', 'light', 'ArmorMaterialLeather', 'Ebonwraith',
     [('head', 'LEITECrownedDarkKnightHood', 'Crowned Hood'), ('head', 'LEITECrownedDarkKnightHelmetHooded', 'Mask'),
      ('body', 'LEITEArmorDarkKnightRobes', 'Robes'), ('hands', 'LEITEArmorDarkKnightGloves', 'Gloves'),
      ('feet', 'LEITEArmorDarkKnightLightBoots', 'Boots')],
     [],
     [('Increases Health and Mana by 20 points.', [av('health', 20), av('magicka', 20)]),
      ('Entropy spells are 10% stronger.',
       [perk(EP('ModSpellMagnitude', 1.1, {1: [is_spell(), school('Conjuration')]}))]),
      ("A Willing Sacrifice's blasts deal 50% more damage.", [MARKER])]),
    # Fluted Armor on its own (curator 2026-11-29: "another unique set for the Fluted armor not related to rage but
    # stamina / damage focused"): no Prophecy tree (tree None), so its counter is its own global (OWN_COUNTER) and
    # every tier lives in this plugin
    ('Vanguard', None, 'Vanguard', 'heavy', 'ArmorMaterialSteelPlate', 'FlutedArmor',
     [('head', '1FlutedHelmet', 'Helm'), ('body', '1FlutedCuirass', 'Fluted Plate'),
      ('hands', '1FlutedGauntlets', 'Gauntlets'), ('feet', '1FlutedBoots', 'Sabatons')],
     [('1FlutedPauldron', 'Pauldron'), ('1FlutedScarf', 'Scarf')],
     [('Increases Stamina by 40 points.', [av('stamina', 40)]),
      ('Stamina regenerates 30% faster, and power attacks cost 15% less Stamina.',
       [av('stamina_rate', 30), perk(EP('ModPowerAttackStamina', 0.85))]),
      ('While your Stamina is above half, your melee attacks do 15% more damage.',
       [perk(EP('ModAttackDamage', 1.15, {0: [C('GetActorValuePercent', {'ActorValue': 'Stamina'}, 'GreaterThan', 0.5)],
                                          **NOT_BOW}))])]),
]
TIER = ['I', 'II', 'III']
BEAST = re.compile(r'(?i)argonian|khajiit|beast|arg_?AA|kha_?AA|ArgAA|KhaAA|_Argo_|_Kh_|(?:AA)?(?:ARG|KHA|ORC)(?:AA)?$')


# ---------- reference indexes ----------
def index_forms():
    defined = set()
    for r in ['base-2.1.4.4/Skyrim', 'base-2.1.4.4/Update', 'base-2.1.4.4/EnderalFS']:
        for f in glob.glob(os.path.join(REF, r, '**', '*.yaml'), recursive=True):
            m = re.search(r' - ([0-9A-F]{6})_(.+?)\.yaml$', os.path.basename(f))
            if m:
                defined.add(f'{m.group(1)}:{m.group(2)}')
    return defined


# a source that is one of our own plugins: read from its Spriggit folder, not reference/mods (the Faith set's heavy
# pieces are the Knight of the Path's, curator 2026-12-06; its meshes ship in MO2 mod `Zenderal - Knight of the Path`)
SOURCE_DIRS = {'KnightOfThePath': os.path.join(REPO, 'src', 'KnightOfThePath', 'KnightOfThePathESP')}


def mod_records(mod, folder):
    out = {}
    for f in glob.glob(os.path.join(SOURCE_DIRS.get(mod, os.path.join(REF, 'mods', mod)), folder, '*.yaml')):
        m = re.match(r'(.+) - ([0-9A-F]{6})_(.+)\.yaml$', os.path.basename(f))
        out[m.group(1)] = (f'{m.group(2)}:{m.group(3)}', f)
    return out


def read(f):
    return open(f, encoding='utf-8').read().replace('\r\n', '\n')


def refs(t):
    return set(re.findall(r'([0-9A-F]{6}:[^\n"]+?\.es[mpl])\b', t))     # plugin names can hold spaces and '


def write(folder, edid, fid, text):
    d = os.path.join(ROOT, folder)
    os.makedirs(d, exist_ok=True)
    fk = f'{fid:06X}:{PLUGIN}'
    with open(os.path.join(d, f'{edid} - {fk.replace(":", "_")}.yaml'), 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text.rstrip('\n') + '\n')
    return fk


def name_block(value):
    v = value.replace("'", "''")
    return f"Name:\n  TargetLanguage: English\n  Value: '{v}'\n"


def desc_block(value):
    v = value.replace("'", "''")
    return f"Description:\n  TargetLanguage: English\n  Value: '{v}'\n"


def top_block(t, key):
    """The text of a top-level YAML key (its line and every indented/list line after it)."""
    m = re.search(rf'^{key}:.*\n(?:(?:  |- ).*\n)*', t, re.M)
    return m.group(0) if m else ''


# ---------- builders ----------
def copy_arma(src_text, fid, edid, own_plugin, defined, own_dep):
    t = src_text
    t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
    # the mod's own records an addon names (alternate-texture sets): copied, repointed
    for r in sorted(r for r in refs(t) if r.endswith(own_plugin)):
        t = t.replace(r, own_dep(r))
    # drop AdditionalRaces entries Enderal does not define (Dawnguard/Dragonborn vampire/beast races)
    blk = top_block(t, 'AdditionalRaces')
    if blk:
        keep = [l for l in blk.splitlines()[1:] if l[2:] in defined]
        t = t.replace(blk, ('AdditionalRaces:\n' + ''.join(l + '\n' for l in keep)) if keep else '')
    bad = sorted(r for r in refs(t) if r not in defined and not r.endswith(PLUGIN))
    assert not bad, (edid, bad)
    assert own_plugin not in t, (edid, 'still references', own_plugin)
    return t


def build_set(i, spec, defined, counts):
    key, tree, display, atype, material, mod, pieces, extras, tiers = spec
    base = set_base(i)
    nxt = {'arma': base, 'armo': base + 0x10, 'mgef': base + 0x25, 'perk': base + 0x30, 'txst': base + 0x39}
    # a piece may come from another mod: 'Mod/EditorID' (the Bloodsworn's Gorm light variant)
    srcs = [e for p in pieces for e in (p[1] if isinstance(p[1], MIX) else [p[1]])] + [e[0] for e in extras]
    mods = [mod] + sorted({e.split('/', 1)[0] for e in srcs if '/' in e})
    armos, arma_by_fk, txsts = {}, {}, {}
    for m in mods:
        for e, v in mod_records(m, 'Armors').items():
            armos[e if m == mod else f'{m}/{e}'] = v
        arma_by_fk.update({fk: (e, f) for e, (fk, f) in mod_records(m, 'ArmorAddons').items()})
        txsts.update({fk: (e, f) for e, (fk, f) in mod_records(m, 'TextureSets').items()})
    txst_new = {}

    def own_dep(fk_src):
        assert fk_src in txsts, (key, 'addon names an own record that is not a texture set', fk_src)
        if fk_src not in txst_new:
            te, tf = txsts[fk_src]
            fid = take('txst', base + 0x40)
            t = read(tf)
            t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', t, count=1, flags=re.M)
            t = re.sub(r'^EditorID: .*$', f'EditorID: ZPS_{key}_{te}', t, count=1, flags=re.M)
            assert not [r for r in refs(t) if not r.endswith(PLUGIN)], (te, refs(t))
            txst_new[fk_src] = write('TextureSets', f'ZPS_{key}_{te}', fid, t)
            counts['TXST'] += 1
        return txst_new[fk_src]

    def plugin_of(fk):
        return fk.split(':', 1)[1]
    pieces_fl, bonuses_fl = base + 0x20, base + 0x21
    if tree:
        counter = SET_COUNTER[tree]
    else:
        assert not any(e[0] == 'rally' for _, effs in tiers for e in effs), (key, 'the rally global shares the slot')
        cid = base + OWN_COUNTER
        counter = write('Globals', f'ZPS_{key}_SetCount', cid,
                        f'MutagenObjectType: GlobalShort\nFormKey: {cid:06X}:{PLUGIN}\nEditorID: ZPS_{key}_SetCount\nData: 0\n')
        counts['GLOB'] += 1
    tier_spells = [base + 0x22 + t for t in range(len(tiers))]
    prefix = f'(Set of the {display}) '
    arma_new = {}

    def take(counter, limit):
        v = nxt[counter]
        assert v < limit, (key, counter, hex(v))
        nxt[counter] += 1
        return v

    def own_addons(src_t):
        out = []
        for a in re.findall(r'^- (.+?)\s*$', top_block(src_t, 'Armature'), re.M):
            if a not in arma_by_fk:
                assert a not in defined or True
                continue                                  # a Skyrim beast-helmet addon Enderal lacks
            if not BEAST.search(arma_by_fk[a][0]):
                out.append(a)
        return out

    def addons(src_t, female_t=None):
        out = []
        males = own_addons(src_t)
        females = own_addons(female_t) if female_t is not None else [None] * len(males)
        assert len(males) == len(females), (key, 'MIX records with different addon counts')
        for a, fa in zip(males, females):
            ae, af = arma_by_fk[a]
            src = read(af)
            edid = f'ZPS_{key}_{ae}'
            if fa is not None and fa != a:
                fe, ff = arma_by_fk[fa]
                edid += f'_F_{fe}'
                ft = read(ff)
                for blk in ('WorldModel', 'FirstPersonModel'):
                    fm = re.search(r'^  Female:\n(?:    .*\n)*', top_block(ft, blk), re.M)
                    mb = top_block(src, blk)
                    mm = re.search(r'^  Female:\n(?:    .*\n)*', mb, re.M)
                    if not fm and not mm:
                        continue                          # neither has one (a scarf: no first-person model)
                    assert fm and mm, (edid, blk)
                    src = src.replace(mb, mb.replace(mm.group(0), fm.group(0)))
            k = (a, fa)
            if k not in arma_new:
                fid = take('arma', base + 0x10)
                arma_new[k] = write('ArmorAddons', edid, fid,
                                    copy_arma(src, fid, edid, plugin_of(a), defined, own_dep))
                counts['ARMA'] += 1
            out.append(arma_new[k])
        assert out, (key, 'no armor addon left')
        return out

    def armo(src_edid, piece_name, slot, counted, own=None):
        female_t = None
        if isinstance(src_edid, MIX):
            src_edid, fem = src_edid
            female_t = read(armos[fem][1])
        fk_src, f = armos[src_edid]
        st = read(f)
        fid = take('armo', base + 0x20)
        edid = f'ZPS_{key}_{re.sub(r"[^A-Za-z]", "", piece_name)}'
        ptype, pmat = own or (atype, material)
        typ = ptype if counted else 'cloth'
        arm, wt, val = STATS[typ][slot] if counted else EXTRA_STATS
        kws = []
        if counted:
            kws.append({'light': 'ArmorLight', 'heavy': 'ArmorHeavy', 'cloth': 'ArmorClothing'}[ptype])
            kws.append(SLOT_KW[(ptype, slot)])
            if pmat:
                kws.append(pmat)
            kws.append('VendorItemClothing' if ptype == 'cloth' else 'VendorItemArmor')
        else:
            # extras carry no slot keyword any enchantment's WornRestrictions list names: at the table they would show
            # with every enchantment greyed out, so they stay unenchantable
            kws += ['ArmorClothing', 'VendorItemClothing', 'MagicDisallowEnchanting']
        # counted pieces are enchantable (curator 2026-12-07: "aren't enchantable but look to be so"). Enderal's own
        # set pieces carry MagicDisallowEnchanting because each also has an enchantment of its own; ours have none
        # (the set bonus comes from _00E_ArmorSetScript), so the keyword left a plain-looking piece the table refused
        lines = [f'FormKey: {fid:06X}:{PLUGIN}', f'EditorID: {edid}']
        if counted:
            props = [('__Config_SetBonusesList', f'{bonuses_fl:06X}:{PLUGIN}'), ('__Config_SetGlobal', counter),
                     ('__Config_SetList', f'{pieces_fl:06X}:{PLUGIN}'), ('ArmorSetListener', ARMOR_SET_LISTENER),
                     ('PlayerRef', PLAYER)]
            lines += ['VirtualMachineAdapter:', '  Scripts:', '  - Name: _00E_ArmorSetScript', '    Properties:']
            for n, o in props:
                lines += ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {n}', f'      Object: {o}']
        text = '\n'.join(lines) + '\n'
        text += top_block(st, 'ObjectBounds')
        text += name_block(prefix + f'{piece_name} of the {display}' if counted else prefix + f'{piece_name} of the {display}')
        wm = top_block(st, 'WorldModel')
        for worn, ground in GROUND_MODEL_FIX.items():
            wm = wm.replace(f'File: {worn}\n', f'File: {ground}\n')
        text += wm
        bt = top_block(st, 'BodyTemplate')
        assert bt, (edid, 'no BodyTemplate')
        bt = re.sub(r'^  ArmorType: .*\n', '', bt, flags=re.M)
        bt = bt.rstrip('\n') + f'\n  ArmorType: {ARMOR_TYPE[typ]}\n'
        text += bt
        for sk in ('PickUpSound', 'PutDownSound'):
            m = re.search(rf'^{sk}: (\S+)$', st, re.M)
            if m and m.group(1) in defined:
                text += f'{sk}: {m.group(1)}\n'
        text += f'Race: {DEFAULT_RACE}\nKeywords:\n' + ''.join(f'- {KW[k]}\n' for k in kws)
        text += 'Description:\n  TargetLanguage: English\n'
        text += 'Armature:\n' + ''.join(f'- {a}\n' for a in addons(st, female_t))
        text += f'Value: {val}\nWeight: {num(wt)}\nArmorRating: {num(arm)}\n'
        for r in sorted(r for r in refs(text) if r.endswith(plugin_of(fk_src))):     # the ground model's texture sets
            text = text.replace(r, own_dep(r))
        bad = sorted(r for r in refs(text) if r not in defined and not r.endswith(PLUGIN)
                     and not r.endswith(PROPHECY))
        assert not bad, (edid, bad)
        counts['ARMO'] += 1
        fk = write('Armors', edid, fid, text)
        if counted:
            TEMPERED.append((fk, edid, ptype, pmat))
        return fk

    counted = [armo(p[1], p[2], p[0], True, p[3] if len(p) > 3 else None) for p in pieces]
    for e, n in extras:
        armo(e, n, None, False)
    slots_present = {p[0] for p in pieces}
    assert slots_present == ({'head', 'body', 'hands', 'feet'} if key != 'DustPitBrawler' else {'body', 'hands', 'feet'}), key
    n_slots = len(slots_present)
    assert len(tiers) == n_slots - 1, (key, 'one tier per piece beyond the first')
    write('FormLists', f'ZPS_{key}_Pieces', pieces_fl,
          f'FormKey: {pieces_fl:06X}:{PLUGIN}\nEditorID: ZPS_{key}_Pieces\nItems:\n' + ''.join(f'- {a}\n' for a in counted))

    # tiers
    for t, (desc, effects) in enumerate(tiers):
        title = f'{display}: Set Bonus ({TIER[t]})'
        eff_lines = []
        for e in effects:
            if e[0] == 'av':
                eff_lines += [f'- BaseEffect: {e[1]}', '  Data:', f'    Magnitude: {num(e[2])}']
            elif e[0] == 'stat':
                mid = take('mgef', base + 0x30)
                fk = write('MagicEffects', f'ZPS_{key}_{e[1]}', mid, '\n'.join([
                    f'FormKey: {mid:06X}:{PLUGIN}', f'EditorID: ZPS_{key}_{e[1]}']) + '\n' + name_block(title) + '\n'.join([
                    'Flags:', '- Recover', '- NoDuration', '- NoArea', '- HideInUI', 'Archetype:',
                    '  MutagenObjectType: MagicEffectArchetype', f'  ActorValue: {e[1]}', 'DualCastScale: 1',
                    'CastingSoundLevel: Normal', 'Sounds: []']) + '\n' + desc_block(''))
                eff_lines += [f'- BaseEffect: {fk}', '  Data:', f'    Magnitude: {num(e[2])}']
                counts['MGEF'] += 1
            elif e[0] in ('perk', 'marker', 'rally', 'script'):
                mid = take('mgef', base + 0x30)
                extra = []
                if e[0] == 'perk':
                    pid = take('perk', base + 0x38)
                    plines = [f'FormKey: {pid:06X}:{PLUGIN}', f'EditorID: ZPS_{key}_Perk{TIER[t]}', 'Description:',
                              '  TargetLanguage: English', "  Value: ''", 'NumRanks: 1', 'Hidden: True',
                              'Effects:']
                    for ep in e[1]:
                        plines += ep.lines()
                    write('Perks', f'ZPS_{key}_Perk{TIER[t]}', pid, '\n'.join(plines))
                    extra = [f'PerkToApply: {pid:06X}:{PLUGIN}']
                    counts['PERK'] += 1
                    counts['EP'] += len(e[1])
                vmad = []
                if e[0] == 'rally':
                    gid = base + 0x38
                    write('Globals', f'ZPS_{key}_RallyActive', gid,
                          f'MutagenObjectType: GlobalShort\nFormKey: {gid:06X}:{PLUGIN}\nEditorID: ZPS_{key}_RallyActive\nData: 0\n')
                    vmad = ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZPS_BannerRallyEffect', '    Properties:',
                            '    - MutagenObjectType: ScriptObjectProperty', '      Name: RallyActive',
                            f'      Object: {gid:06X}:{PLUGIN}']
                    pid = take('perk', base + 0x38)
                    plines = [f'FormKey: {pid:06X}:{PLUGIN}', f'EditorID: ZPS_{key}_Perk{TIER[t]}', 'Description:',
                              '  TargetLanguage: English', "  Value: ''", 'NumRanks: 1', 'Hidden: True',
                              'Effects:']
                    plines += EP('ModAttackDamage', 1.1, {0: [C('GetGlobalValue', {'Global': f'{gid:06X}:{PLUGIN}'},
                                                                value=1)], **NOT_BOW}).lines()
                    write('Perks', f'ZPS_{key}_Perk{TIER[t]}', pid, '\n'.join(plines))
                    extra = [f'PerkToApply: {pid:06X}:{PLUGIN}']
                    counts['PERK'] += 1
                    counts['EP'] += 1
                    counts['GLOB'] += 1
                if e[0] == 'script':
                    vmad = ['VirtualMachineAdapter:', '  Scripts:', f'  - Name: {e[1]}', '    Properties:']
                    for pname, pfk in e[3]:
                        vmad += ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {pname}',
                                 f'      Object: {pfk}']
                kind = e[2] if e[0] == 'script' else {'perk': 'Perk', 'marker': 'Marker', 'rally': 'Rally'}[e[0]]
                fk = write('MagicEffects', f'ZPS_{key}_{kind}{TIER[t]}', mid, '\n'.join(
                    [f'FormKey: {mid:06X}:{PLUGIN}', f'EditorID: ZPS_{key}_{kind}{TIER[t]}'] + vmad) + '\n' +
                    name_block(title) + '\n'.join(
                    ['Flags:', '- Recover', '- NoDuration', '- NoMagnitude', '- NoArea', 'Archetype:',
                     '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'DualCastScale: 1'] + extra +
                    ['CastingSoundLevel: Normal', 'Sounds: []']) + '\n' + desc_block(desc))
                eff_lines += [f'- BaseEffect: {fk}', '  Data: {}']
                counts['MGEF'] += 1
            else:
                raise ValueError(e)
        sid = tier_spells[t]
        write('Spells', f'ZPS_{key}_Bonus{TIER[t]}', sid, '\n'.join(
            [f'FormKey: {sid:06X}:{PLUGIN}', f'EditorID: ZPS_{key}_Bonus{TIER[t]}']) + '\n' + name_block(title) +
            f'EquipmentType: {EQUIP_TYPE}\n' + desc_block(desc) + '\n'.join(
            ['Flags:', '- IgnoreResistance', '- NoAbsorbOrReflect', 'Type: Ability', 'CastType: ConstantEffect',
             'Effects:'] + eff_lines))
        counts['SPEL'] += 1
    write('FormLists', f'ZPS_{key}_Bonuses', bonuses_fl,
          f'FormKey: {bonuses_fl:06X}:{PLUGIN}\nEditorID: ZPS_{key}_Bonuses\nItems:\n' +
          ''.join(f'- {s:06X}:{PLUGIN}\n' for s in tier_spells))
    counts['FLST'] += 2
    print(f'  {display:20s} {str(tree):14s} pieces={len(counted)} extras={len(extras)} tiers={len(tiers)} '
          f'ids 0x{base:03X}-0x{base + 0x3F:03X}')


# ---------- the Starling Tinker's own look (tools/03-build-tinker.py -> tinker.json, curator 2026-11-20) ----------
TINKER_JSON = os.path.join(HERE, 'tinker.json')
TINKER_FIRST, TINKER_LAST = 0xAD0, 0xAEF   # 0xAD0 the boot trim's armor addon, then the texture sets


def apply_tinker(counts):
    """Texture sets from tinker.json, swapped onto the Starling Tinker's shapes as model alternate textures (every
    world, first-person and ground model the set's records name), and the boots' gold trim as a second armor addon
    of the boots (the fur cuff it replaces is hidden by a transparent texture set). The mod's meshes stay untouched."""
    if not os.path.isfile(TINKER_JSON):
        print('  no tinker.json: the Starling Tinker keeps its mod textures (run tools/03-build-tinker.py)')
        return
    j = json.load(open(TINKER_JSON, encoding='utf-8'))
    assert TINKER_FIRST + len(j['txst']) <= TINKER_LAST, 'the Starling Tinker block is full'
    # the trim's addon: the boots' addon (as 01 just wrote it) on the trim meshes, without its footsteps
    tr = j['trim']
    src = glob.glob(os.path.join(ROOT, 'ArmorAddons', f"{tr['copy_arma']} - *.yaml"))
    assert len(src) == 1, tr['copy_arma']
    t = read(src[0])
    t = re.sub(r'^FormKey: .*$', f'FormKey: {TINKER_FIRST:06X}:{PLUGIN}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZPS_StarlingTinker_BootTrimAA', t, count=1, flags=re.M)
    wm = top_block(t, 'WorldModel')
    assert wm and 'FirstPersonModel' not in t, 'boots addon shape changed'
    t = t.replace(wm, 'WorldModel:\n  Male:\n    File: ' + tr['male'] + '\n  Female:\n    File: ' + tr['female'] + '\n')
    t = re.sub(r'^FootstepSound: .*\n', '', t, flags=re.M)
    trim_fk = write('ArmorAddons', 'ZPS_StarlingTinker_BootTrimAA', TINKER_FIRST, t)
    counts['ARMA'] += 1
    boots = glob.glob(os.path.join(ROOT, 'Armors', f"{tr['armo']} - *.yaml"))
    assert len(boots) == 1, tr['armo']
    b = read(boots[0])
    b, n = re.subn(r'^(Armature:\n(?:- .*\n)+)', lambda m: m.group(1) + f'- {trim_fk}\n', b, count=1, flags=re.M)
    assert n == 1, 'boots armature'
    open(boots[0], 'w', encoding='utf-8', newline='\r\n').write(b)
    # the texture sets
    fk = {}
    for i, x in enumerate(j['txst']):
        lines = [f'FormKey: {TINKER_FIRST + 1 + i:06X}:{PLUGIN}', f"EditorID: {x['edid']}", f"Diffuse: {x['diffuse']}",
                 f"NormalOrGloss: {x['normal']}"]
        if 'envmask' in x:
            lines += [f"EnvironmentMaskOrSubsurfaceTint: {x['envmask']}", f"Environment: {x['env']}"]
        lines.append('Flags: []')
        fk[x['edid']] = write('TextureSets', x['edid'], TINKER_FIRST + 1 + i, '\n'.join(lines))
        counts['TXST'] += 1
    # the swaps: after each named model's File (and Data) line, at its indent
    used = set()

    def swap(m):
        pad, model = m.group(1), m.group(2).strip()
        es = j['models'].get(model.lower())
        if not es:
            return m.group(0)
        used.add(model.lower())
        out = [f'{pad}AlternateTextures:']
        for e in es:
            out += [f"{pad}- Name: {e['name']}", f"{pad}  NewTexture: {fk[e['txst']]}"]
            if e['index']:
                out.append(f"{pad}  Index: {e['index']}")       # Spriggit writes no Index when it is 0
        return m.group(0) + '\n'.join(out) + '\n'
    nfiles = 0
    for p in sorted(glob.glob(os.path.join(ROOT, 'ArmorAddons', 'ZPS_StarlingTinker_*.yaml')) +
                    glob.glob(os.path.join(ROOT, 'Armors', 'ZPS_StarlingTinker_*.yaml'))):
        t = read(p)
        t2 = re.sub(r'^( +)File: (.+)\n(?:\1Data: .*\n)?', swap, t, flags=re.M)
        if t2 != t:
            open(p, 'w', encoding='utf-8', newline='\r\n').write(t2)
            nfiles += 1
    missing = sorted(set(j['models']) - used)
    assert not missing, ('tinker.json swaps models no record names', missing)
    print(f'  Starling Tinker: {len(fk)} texture sets, {len(used)} models swapped in {nfiles} records, boot trim {trim_fk}')


BELT_JSON = os.path.join(HERE, 'belt.json')
BELT_TXST = 0xAF0          # the Deathbinder's belt texture set (tools/04-build-belt.py, 2026-11-29)


def apply_belt(counts):
    """The Deathbinder's belt: Ebonwraith 2.0 names a paid Creation Club texture Enderal lacks; our own texture set
    (tools/04) goes on that shape of each model the set's records name, as model alternate textures."""
    if not os.path.isfile(BELT_JSON):
        raise SystemExit('no belt.json: run tools/04-build-belt.py first (the belt would draw purple)')
    j = json.load(open(BELT_JSON, encoding='utf-8'))
    x = j['txst']
    fk = write('TextureSets', x['edid'], BELT_TXST, '\n'.join([
        f'FormKey: {BELT_TXST:06X}:{PLUGIN}', f"EditorID: {x['edid']}", f"Diffuse: {x['diffuse']}",
        f"NormalOrGloss: {x['normal']}", f"EnvironmentMaskOrSubsurfaceTint: {x['envmask']}",
        f"Environment: {x['env']}", 'Flags: []']))
    counts['TXST'] += 1
    used = set()

    def swap(m):
        pad, model = m.group(1), m.group(2).strip()
        es = j['models'].get(model.lower())
        if not es:
            return m.group(0)
        used.add(model.lower())
        out = [f'{pad}AlternateTextures:']
        for e in es:
            out += [f"{pad}- Name: {e['name']}", f"{pad}  NewTexture: {fk}"]
            if e['index']:
                out.append(f"{pad}  Index: {e['index']}")       # Spriggit writes no Index when it is 0
        return m.group(0) + '\n'.join(out) + '\n'
    for p in sorted(glob.glob(os.path.join(ROOT, 'ArmorAddons', 'ZPS_Deathbinder_*.yaml')) +
                    glob.glob(os.path.join(ROOT, 'Armors', 'ZPS_Deathbinder_*.yaml'))):
        t = read(p)
        t2 = re.sub(r'^( +)File: (.+)\n(?:\1Data: .*\n)?', swap, t, flags=re.M)
        if t2 != t:
            open(p, 'w', encoding='utf-8', newline='\r\n').write(t2)
    missing = sorted(set(j['models']) - used)
    assert not missing, ('belt.json swaps models no record names', missing)
    print(f'  Deathbinder belt: {len(used)} models swapped to {fk}')


def write_tempers(counts):
    """One armor-workbench temper recipe per counted piece (see TEMPER), IDs from TEMPER_FIRST in set order."""
    assert TEMPER_FIRST + len(TEMPERED) - 1 <= TEMPER_LAST, 'the temper block is full'
    for i, (fk, edid, ptype, pmat) in enumerate(TEMPERED):
        fid = TEMPER_FIRST + i
        tedid = 'ZPS_Temper_' + edid[len('ZPS_'):]
        items = TEMPER[(ptype, pmat)]
        lines = [f'FormKey: {fid:06X}:{PLUGIN}', f'EditorID: {tedid}', 'Version2: 1', 'Items:']
        for name, n in items:
            lines += ['- Item:', f'    Item: {TEMPER_ITEM[name]}', f'    Count: {n}']
        lines += ['Conditions:',
                  '- MutagenObjectType: ConditionFloat', '  CompareOperator: NotEqualTo', '  Flags:', '  - OR',
                  '  Data:', '    MutagenObjectType: EPTemperingItemIsEnchantedConditionData', '  ComparisonValue: 1',
                  '- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: HasPerkConditionData',
                  f'    Perk: {ARCANE_BLACKSMITH}', '  ComparisonValue: 1',
                  f'CreatedObject: {fk}', f'WorkbenchKeyword: {WORKBENCH_ARMOR}', 'CreatedObjectCount: 1']
        write('ConstructibleObjects', tedid, fid, '\n'.join(lines))
        counts['COBJ'] += 1
    assert len({e for _, e, _, _ in TEMPERED}) == len(TEMPERED), 'two counted pieces share an EditorID'
    print(f'  tempers: {len(TEMPERED)} recipes 0x{TEMPER_FIRST:03X}-0x{TEMPER_FIRST + len(TEMPERED) - 1:03X}')


def main():
    trees = [s[1] for s in SETS if s[1]]
    assert len(SETS) == 12 and len(trees) == len(set(trees)) == 11
    for d in GENERATED_DIRS:
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    # PlayerRef is valid but absent from the serialized masters (CLAUDE.md guardrail 11): allow-listed
    defined = index_forms() | {SET_COUNTER[t] for t in SET_COUNTER} | {FLINTLOCK_SHOT, PLAYER}
    counts = dict.fromkeys(['ARMA', 'ARMO', 'TXST', 'FLST', 'SPEL', 'MGEF', 'PERK', 'EP', 'GLOB', 'COBJ'], 0)
    for i, spec in enumerate(SETS):
        build_set(i, spec, defined, counts)
    apply_tinker(counts)
    apply_belt(counts)
    write_tempers(counts)
    print(' '.join(f'{k}={v}' for k, v in counts.items()))


if __name__ == '__main__':
    sys.exit(main())
