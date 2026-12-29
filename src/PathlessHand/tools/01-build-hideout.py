"""The Pathless Hand, phase 2: The Honest Penny (the guild's hideout bar) and its cast.

Writes src/PathlessHand/PathlessHandESP/ from scratch (every record folder it owns is wiped first):

  - the hideout: a NEW interior cell PH_HonestPenny (0x806) holding a copy of The Drunken Bee (Riverville's tavern:
    every object and its navmesh, tools/penny.py), re-dressed for the guild: Halfcrown's booth, two vendor chests,
    the gates and the cast are added (curator 2026-11-20: the first build, SureAI's unused Apothecarii wing
    0D8E1B dressed by hand, "makes no sense"; that wing is untouched again).
  - the way in (curator 2026-12-27): the dead load door 002C83 in Undercity Cut Content's Old Marketplace, at the
    bottom of the steps behind its archway, and the Penny's copy of the Bee's door get teleports to each other. Brakk
    stands in the archway. Until then it was the Marketplace's 0CC545, the back door of a drinks stall this plugin
    opened; that cell is no longer touched.
  - the guild faction (ranks), the fence's and the bar's vendor factions, the Penny's location, quest PH00_Hideout
    (daily fence restock, gates, the standing dialogue from dialogue/lines.csv rows PH00), six NPCs (Traits templates
    on Enderal NPCs as placeholder faces), and their outfits: our own records on Master Thief Armor's files (FafnyB,
    used unchanged: brown for members, green for Halfcrown).

Reads Enderal 2.1.4.4's masters from reference/base-2.1.4.4 and list mods from reference/mods. Asserts every door
arrival lands on navmesh and every FormKey it emits resolves.

    python 01-build-hideout.py
"""
import csv
import glob
import json
import math
import os
import re
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import penny  # noqa: E402  (tools/penny.py: the Drunken Bee copy)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP = os.path.normpath(os.path.join(HERE, '..', 'PathlessHandESP'))
LINES = os.path.join(HERE, '..', 'dialogue', 'lines.csv')
BASE = os.path.join(REPO, 'reference', 'base-2.1.4.4')
MODS = os.path.join(REPO, 'reference', 'mods')
PLUGIN = 'Zenderal - Pathless Hand.esp'
RAO = 'Reverb and Ambiance Overhaul - Enderal.esp'
UCC = 'UndercityCutContent.esp'             # Undercity Cut Content (Enderal Nexus 542, dnn00): the Old Marketplace
MASTERS = ['Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm', RAO, UCC]
GENERATED = ['SoundMarkers', 'Cells', 'DialogBranches', 'DialogTopics', 'Factions', 'Globals', 'Locations', 'Npcs', 'Outfits', 'Quests',
             'Packages', 'Scenes', 'MiscItems', 'FormLists', 'Spells', 'MagicEffects', 'NavigationMeshInfoMaps',
             'ArmorAddons', 'Armors', 'TextureSets', 'Containers', 'Keys', 'Scrolls', 'ObjectEffects', 'LeveledItems',
             'CombatStyles']
SEQ = os.path.normpath(os.path.join(HERE, '..', 'seq', 'Zenderal - Pathless Hand.seq'))   # shipped as SEQ/<plugin>.seq
FS = 'Enderal - Forgotten Stories.esm'
SK = ':Skyrim.esm'

# ---------------------------------------------------------------- FormIDs (ESL block 0x800-0xFFF)
ID = {
    'GuildFaction': 0x800, 'FenceVendor': 0x801, 'BarVendor': 0x802, 'Location': 0x803, 'Quest': 0x804,
    'TrialDone': 0x805,
    'PennyCell': 0x806, 'PennyNavmesh': 0x807, 'PkgTilda': 0x808, 'PkgGuard': 0x809,
    'PkgBrakkAside': 0x80A,     # 2026-11-21: Brakk holds beside the way in once the player is expected or a member
    # 2026-12-27, the way in moved to the Old Marketplace: everything placed there has new IDs (a save keeps a placed ref
    # where an earlier build had it). Retired, never reuse: 0x8A6 (his old aside marker), 0x8A7 (the stall's navmesh),
    # 0x8A8 (the old ambush marker), 0x8C8-0x8CA (the old gang)
    'PkgBrakkFront': 0x8F4,     # he holds at BrakkFront (a marker: his "editor location" in an old save is the stall)
    'BrakkFront': 0x8EA, 'BrakkAside': 0x8EB,          # XMarkerHeadings: in the archway, and beside it
    'DoorLantern': 0x8F0, 'DoorLight': 0x8F1, 'StepsLantern': 0x8F2, 'StepsLight': 0x8F3,
    'OdoChest': 0x8CB, 'TildaChest': 0x8CC,   # 2026-11-28: the shops' own containers (PH_MerchantOdo / Tilda)
    'OdoStockList': 0x8E6, 'TildaStockList': 0x8E7,   # and their daily restock, use-all leveled lists
    'AmbushMarker': 0x8EC,      # XMarkerHeading where the thug steps out
    # the gang waiting there (initially disabled); every move of the spot takes new IDs (0x8A9-0x8AB, 0x8C8-0x8CA
    # retired, never reuse): they had been enabled and had walked about in saves, which keep an actor where it last stood
    'ThugRef1': 0x8ED, 'ThugRef2': 0x8EE, 'ThugRef3': 0x8EF,
    'Appointment': 0x985,       # written by phase3_intro (the intro's visit opens the gates)
    # 2026-12-08: the cast's sit and sandbox packages without ObserveCombatBehavior (see no_spectate)
    'PkgCastSit': 0x9DD, 'PkgCastSandbox': 0x9DE,
}
# the copied objects of the Penny (The False Dog: 0xC00-0xDC1 on 2026-11-21); 0xE00-0xE7F is the Penny Ring's
# (tools/fightclub.py, 2026-11-30), 0xE80+ phase 5's, 0xF00-0xF7F the Penny Ring's room (tools/ringroom.py and
# fightclub.py, 2026-12-04)
COPY_BASE, COPY_LIMIT = 0xC00, 0xE00
NPC_IDS = {'Halfcrown': 0x810, 'Odo': 0x811, 'Benno': 0x812, 'Brakk': 0x813, 'Bram': 0x814, 'Tilda': 0x815}
OUTFIT_IDS = {'member': 0x820, 'leader': 0x821, 'twins': 0x822, 'ostric': 0x823}
ARMOR_BASE = 0x830          # TXST, ARMA, ARMO copies of Master Thief: 0x830-0x86F
REF_BASE = 0x880            # placed refs: 0x880-0x8FF
DIALOG_BASE = 0x900         # branches, topics, infos: 0x900-0x9FF
# lines added after the hideout was voiced take fixed IDs from the block's free end: every other line's ID is its
# place in the sheet, and the .fuz names carry it, so a new row in the middle would rename 80 voice files
LATE_INFO_IDS = {'PH00_ODO_002_1': 0x969, 'PH00_BRK_003_1': 0x96A, 'PH00_BRM_003_1': 0x96B}   # 2026-11-21

# ---------------------------------------------------------------- Enderal forms (2.1.4.4)
PLAYER_REF = '000014' + SK
XMARKER = '00003B' + SK
COLLISION = '000021' + SK                  # CollisionMarker: NQG07Dijaam_SC4_EscapeCollision's base (Ark Prison)
UC_MASTER_FACTION = '103476' + SK          # UC_MasterFaction: every Undercity resident
UC_CRIME = '137A04' + SK                   # UCCrimeFaction
UE_LOCATION = '103392' + SK                # _00E_UEMasterLocation (the Undercity)
FENCE_FACTION_SRC = 'UCHehler01MVendorFaction - 138267_Skyrim.esm.yaml'   # buys only stolen goods
BAR_FACTION_SRC = 'UC0_FalseDogFaction - 10D307_Skyrim.esm.yaml'
FENCE_CHEST_BASE = '138266' + SK           # _00E_Merchant_UCHehler01
BAR_CHEST_BASE = '10D305' + SK             # _00E_Merchant_UC_FalseDog
# The shops (2026-11-28, curator: Odo's and Tilda's stock "isn't populated with items suited to them"). Until then Odo's
# daily restock re-added base Enderal's Undercity fence list (learning books, blueprints, a few lockpicks) and Tilda sold
# the False Dog innkeeper's chest (EGO's: food and drink, no potions), never restocked. Each now has its own container
# (PH_MerchantOdo / PH_MerchantTilda) and PH_HideoutQuest restocks both daily. SHOP_EXTRAS are items from plugins this
# one does not master: the script adds them by Game.GetFormFromFile, and shop_stock() checks every one exists.
ODO_KEEP = re.compile(r'^_00E_(LehrbuchSneak|HandwerksbuchLockpicking|HandwerksbuchPickpocket)')   # EGO's fence: thief books
ODO_STOCK = [  # (FormKey, count): lockpicks, scrolls of Magic Key, teleport scrolls, thief potions, the guild's armor
    ('00000F' + SK, 1200),                                       # pennies: the fence buys stolen goods (EGO's fence 920)
    ('00000A' + SK, 25),                                         # Lockpick
    ('0905A8' + SK, 4), ('0905AA' + SK, 3), ('0F857B' + SK, 2), ('0F857A' + SK, 1),     # Magic Key: Apprentice-Master
    ('0EAB75' + SK, 2), ('07B2F8' + SK, 1), ('10A860' + SK, 1), ('12970F' + SK, 1),     # Teleport: Ark, Riverville,
    ('129710' + SK, 1), ('129711' + SK, 1), ('136D1E' + SK, 1), ('0375D2' + SK, 1),     # Fogville, Farmers Coast, N./
    ('0375D6' + SK, 1), (f'01E8FC:{FS}', 2),                     # Border Heartland, Duneville, Northwind, Frostcliff, Undercity
    ('033A65' + SK, 3), ('11A52A' + SK, 1),                      # Invisibility Potion (Cheap, Standard)
    ('084E64' + SK, 2), ('04C478' + SK, 2),                      # Potion of the Fingersmith (Rancid, Cheap)
    ('019E3E' + SK, 2), ('11A52C' + SK, 1),                      # Poison of Paralysis (Cheap), Poison of Woe (Standard)
]
TILDA_DROP = re.compile(r'^_00E_ExplosiveBarrel$')               # the False Dog's powder barrels are no bar stock
TILDA_STOCK = [  # added to EGO's False Dog chest: more drink, and restoratives
    ('015A74' + SK, 4), ('03133B' + SK, 3), ('03133C' + SK, 3),  # Riverville's Mead, Wine x2
    ('0028C8' + SK, 3), ('0028C5' + SK, 4), ('0028C6' + SK, 2),  # Health Potion (Rancid, Cheap, Standard)
    ('0028DB' + SK, 3), ('019E3B' + SK, 3), ('090892' + SK, 1),  # Mana Potion
    ('0028DE' + SK, 3), ('085668' + SK, 3), ('09B6CA' + SK, 1),  # Morning Air Potion (Enderal's stamina)
    ('0672D6' + SK, 2),                                          # Cure Disease Potion
]
# (shop 0 Odo / 1 Tilda, plugin file, its local FormID, count, where it is serialized for the check)
SHOP_EXTRAS = [
    (0, 'Zenderal - Flintlock Overhaul.esp', 0x800, 30, 'src/FlintlockOverhaul/FlintlockOverhaulESP'),   # Flintlock Bullets
    (0, 'Zenderal - Flintlock Overhaul.esp', 0x815, 10, 'src/FlintlockOverhaul/FlintlockOverhaulESP'),   # Silver Musket Balls
    (0, 'OrdoLegionisMuskets.esp', 0x002F9D, 30, 'reference/mods/OrdoEnderal'),                          # Musket Balls
    (0, 'OrdoLegionisMuskets.esp', 0x00F5E1, 15, 'reference/mods/OrdoEnderal'),                          # Minie Balls
    (0, 'OrdoLegionisMuskets.esp', 0x00F5BE, 10, 'reference/mods/OrdoEnderal'),                          # Blunderbuss Scrapnel
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x085B0F, 2, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Pale Shadow
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x0388F2, 2, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Ghostwalk
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x038909, 1, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Shadowbond
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x1A7928, 1, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Veil of Misdirection
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x038915, 1, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Vanish
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x038E81, 1, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Shroudwalk
    (0, 'Apocalypse - Magic of Skyrim.esp', 0x03A9C1, 1, 'reference/mods/Apocalypse - Magic of Skyrim'),  # Detonate Lock
]
# the guild's armor for sale: playable copies of the members' brown Master Thief set, on base Enderal's Thief set stats
# and keywords per slot (EGO leaves those four as they are); the Gear piece (belts and pouches) keeps Master Thief's own
THIEF_PIECES = {'Armor': '0865A1', 'Boots': '0865A2', 'Gloves': '0865A0', 'Hood': '08659F'}   # _02E_14_Thief*
# The set's enchantments and set bonus (2026-11-28, curator: "needs a set bonus and enchantment too"), Enderal's own
# mechanism as on Set of the Tracker (_25E_LSet_Pathfinders*, base 2.1): every piece has a constant enchantment and
# runs _00E_ArmorSetScript (2.1's ArmorSetListener version; its VMAD block copied from the Tracker's cuirass), which
# counts the worn pieces into PH_SetCount and holds bonus spell i while i + 2 pieces are worn. Effects: base Enderal's
# constant-self enchantment effects (EGO's records where it overrides them). Block 0x8DA-0x8E5.
SET_NAME = 'Set of the Pathless Hand'
SET_SRC_ARMOR = '_25E_LSet_PathfindersCuirass - 0508C6_Skyrim.esm.yaml'
SET_SRC_ENCH = '_03E_25_LSet_PathfindersCuirass_Ench - 13F4E9_Skyrim.esm.yaml'
SET_SRC_BONUS = '_25E_LSet_2Pieces - 13F4EE_Skyrim.esm.yaml'
SET_SRC_IDS = ('13F4ED:Skyrim.esm', '13F4EC:Skyrim.esm', '046E07:Skyrim.esm')   # the Tracker's bonus list, global, set list
SNEAK, LOCK, POCKET, STAMINA, STAMRATE, CARRY, PRICES, MUFFLE = (
    x + SK for x in ('07A103', '07A0FC', '07A100', '049507', '07A105', '07A0F4', '07A104', '092A57'))
SET_ENCH = {  # piece -> (ENCH, [(effect, magnitude)]); the Tracker's cuirass: 4 effects at 8-11, cost 772
    'Armor': (0x8DA, [(SNEAK, 8), (STAMINA, 15)]),
    'Boots': (0x8DB, [(SNEAK, 8), (STAMRATE, 15)]),
    'Gloves': (0x8DC, [(LOCK, 12), (POCKET, 10)]),
    'Hood': (0x8DD, [(SNEAK, 8), (POCKET, 10)]),
    'Gear': (0x8DE, [(CARRY, 25), (PRICES, 5)]),
}
SET_BONUS = [  # (SPEL, description, effects), held while 2, 3, 4, 5 pieces are worn; muffle 0.5 = EnchArmorMuffle's
    (0x8DF, 'Lockpicking is <10>% easier.', [(LOCK, 10)]),
    (0x8E0, 'Sleight of Hand is <15>% more effective.', [(POCKET, 15)]),
    (0x8E1, 'Sneak is <8>% better.', [(SNEAK, 8)]),
    (0x8E2, 'You move more quietly. Prices are <10>% better.', [(MUFFLE, 0.5), (PRICES, 10)]),
]
SET_LIST, SET_BONUS_LIST, SET_COUNT = 0x8E3, 0x8E4, 0x8E5
# What Odo asks per piece (curator 2026-12-08: "250 per piece"). An enchanted item's gold value is its own Value plus
# its enchantment's cost (SkyrimSE.exe 1.7.104, InventoryEntryData::GetValue ID 15995: constant-effect enchantments
# add MagicItem::CalculateCost ID 11321, which returns the stored cost when NoAutoCalc is set and the effects' summed
# cost otherwise). So the enchantments carry NoAutoCalc at cost 0 and each piece's Value is the price divided by the
# barter factor fBarterMax - (fBarterMax - fBarterMin) * Speech / 100 (EGO's GMSTs) at the player's starting Speech
# (5, EGO's Player 000007): the asking price at the start, lower with Speech, barter perks and the set's own bonuses.
SHOP_PRICE, START_SPEECH = 250, 5


def shop_value():
    def gmst(edid, local):
        s = read(os.path.join(MODS, 'EGO', 'GameSettings', f'{edid} - {local}_Skyrim.esm.yaml'))
        return float(re.search(r'^Data: ([0-9.]+)', s, re.M).group(1))
    hi, lo = gmst('fBarterMax', '0C27BF'), gmst('fBarterMin', '0C27C0')
    factor = hi - (hi - lo) * START_SPEECH / 100
    value = round(SHOP_PRICE / factor)
    assert abs(value * factor - SHOP_PRICE) < factor, (value, factor)
    return value
PKG_SIT = '0DD723' + SK                    # _DefaultSitLinkedRef
# Ambient packages only. Until 2026-11-20 the cast stood on _DefaultHoldPositionEditorLoc128 0B8178, a combat
# override package (Weapon Drawn, no interrupt flags: no hellos, no idle chatter); Tilda, Odo and Benno offered no
# dialogue in the first test. Enderal's tavern NPCs run packages with the full interrupt-flag set, like these.
PKG_SANDBOX = '09361E' + SK                # _DefaultSandboxEditorLocation256
# Tilda works the bar as The False Dog's innkeeper Samuu does: his package on our copy of his marker, all day
TILDA_PKG_SRC = '_00E_UC0_SaamuLeaning10x23 - 10D2F9_Skyrim.esm.yaml'
# the twins stand guard: _DefaultHoldPositionEditorLoc128 made ambient (no Weapon Drawn, no Combat override, the
# sandbox's interrupt flags), so they stay on their spot and still greet and talk
GUARD_PKG_SRC = '_DefaultHoldPositionEditorLoc128 - 0B8178_Skyrim.esm.yaml'

MARKET = 'dnnUndercityMarket'                       # 0029C9, Undercity Cut Content's Undercity, Old Marketplace
MARKET_FK = '0029C9:' + UCC
MARKET_ROOT = os.path.join(MODS, 'UndercityCutContent')
MARKET_DOOR = '002C83:' + UCC                       # RiftenRWDoorLoad01 without a teleport, flagged Inaccessible
ARRIVAL = 64                                        # units in front of a load door (Enderal's: 40-55, local +Y)

# placeholder faces (Traits templates), voice types come with them; replaced by RaceMenu presets later
CAST = {
    # name: (template, display name, rank, outfit, packages, AI confidence, vendor faction)
    'Halfcrown': ('095DA9' + SK, 'Maren Vosk', 4, 'leader', ['PkgCastSit', 'PkgCastSandbox'], 'Brave', None),
    'Odo': ('0DD714' + SK, 'Odo Scales', 2, 'member', ['PkgCastSit', 'PkgCastSandbox'], 'Cowardly', 'FenceVendor'),
    'Benno': ('0E03EF' + SK, 'Old Benno Greywick', 3, 'member', ['PkgCastSit', 'PkgCastSandbox'], 'Cautious', None),
    'Brakk': ('0A1552' + SK, 'Brakk Ironjaw', 1, 'twins', ['PkgBrakkAside', 'PkgBrakkFront'], 'Foolhardy', None),
    'Bram': ('0A1552' + SK, 'Bram Ironjaw', 1, 'twins', ['PkgGuard'], 'Foolhardy', None),
    'Tilda': ('103256' + SK, 'Tilda Tapwell', 2, 'member', ['PkgTilda', 'PkgCastSandbox'], 'Cautious', 'BarVendor'),
}
RANKS = ['Footpad', 'Cutpurse', 'Shadow', 'Fingers', 'Ghost']

# Armor sets worn by the cast: our own records pointing at the source mods' meshes and textures, which stay unchanged
# (curator 2026-11-20: a visual replacer for our armor). outfit -> (reference/mods folder, [(source ARMO EditorID,
# our piece name)]). Master Thief Armor (Nexus 141700, FafnyB): brown for members, green for Halfcrown (with its
# hood since 2026-11-21, 'leader_hood'). Gorm Armor (Nexus 119257, Fuse00; FSMP on body and boots): the twins, without the helmet (their faces).
MT_PIECES = ['Armor', 'Boots', 'Gloves', 'Misc']
ARMOR_SETS = {
    'member': ('MasterThiefArmor', [(f'000_Master_Thief_{p}_Brown', p) for p in MT_PIECES]),
    'leader': ('MasterThiefArmor', [(f'000_Master_Thief_{p}_Green', p) for p in MT_PIECES + ['Shoulder']]),
    # Wayrest Sellsword Set (Nexus 103601, Pulcharm; asset use with credit): Ostric's own armor, no helmet indoors
    'ostric': ('Wayrest', [('ArmorBKNArmorCuirass', 'Cuirass'), ('ArmorBKNArmorBoots', 'Boots'),
                           ('ArmorBKNArmorGauntlets', 'Gauntlets')]),
    'twins': ('Gorm', [('_Fuse00_ArmorOutfitGorm', 'Armor'), ('_Fuse00_ArmsOutfitGorm', 'Arms'),
                       ('_Fuse00_BootsOutfitGorm', 'Boots')]),
    # curator 2026-11-21: Halfcrown wears the set's green hood (Master Thief has hoods after all). Last in this table,
    # so its IDs follow everything else's and no earlier copy shifts (saves hold worn items by FormID)
    'leader_hood': ('MasterThiefArmor', [('000_Master_Thief_Hood_Green', 'Hood')]),
    # 2026-11-28: the set Odo sells (playable; SHOP_SETS). Last again, so no earlier copy's ID moves
    'shop': ('MasterThiefArmor', [('000_Master_Thief_Armor_Brown', 'Armor'), ('000_Master_Thief_Boots_Brown', 'Boots'),
                                  ('000_Master_Thief_Gloves_Brown', 'Gloves'), ('000_Master_Thief_Hood_Brown', 'Hood'),
                                  ('000_Master_Thief_Misc_Brown', 'Gear')]),
}
SHOP_SETS = {'shop'}                       # playable sets (no NonPlayable, keywords, Thief stats), never an outfit
OUTFIT_EXTRAS = {'leader': ['leader_hood']}      # outfit -> ARMOR_SETS entries merged into it

# ---------------------------------------------------------------- the layout (world units, the False Dog's coordinates)
# The False Dog, as copied (tools/penny.py): the door west (-556, 342), an entry hall east to the common room
# (x -100..400), the bar room north-east (Samuu's bar island, his marker at 917, -3), the fence's corner (the Undercity
# Hehler at his wall-lean marker, 432, -66), tables and the book stack south, a corridor south-east (x 1115..1350) to an
# antechamber and, behind the locked door 0E5E3E (1357, -952), the inner room with bed, dresser and book stacks.
FLOOR = -200.0
# Our own refs keep the FormIDs they had in the first build (0x880-0x8A5), so saves keep their actors and props.
# The gates (0x89B-0x89C) are retired since 2026-11-21: the curator found the invisible walls confusing; the
# Marketplace door and Halfcrown's door are locked by script instead (PH_HideoutQuest.UpdateGates).
# The booth set moved to 0x8B0-0x8B6 on 2026-11-21 (was 0x892-0x898, now retired, never reuse): saves from the first
# build kept those refs where that build had them (in game Ostric's seat 0x897 stood at 740, 2211, 252, the plugin
# says 1471, -925, -200), so his sit package aimed at a chair outside the False Dog's rooms and he never walked, and
# the stuck watchdog's MoveTo onto it made him vanish (seventh test). New IDs carry no saved state.
# Ninth round: the booth moved 120 east, so the set moved again, to 0x8BA-0x8C0 (0x8B0-0x8B6 retired, never reuse).
# 2026-11-28 (curator): the lantern and its light moved to the table's end, so new IDs 0x8E8-0x8E9 (0x8BC-0x8BD retired).
REF_IDS = {'boothrug': 0x8BA, 'boothtable': 0x8BB, 'boothcandle': 0x8E8, 'boothlight': 0x8E9, 'halfchair': 0x8BE,
           'guestchair1': 0x8BF, 'guestchair2': 0x8C0, 'gatemarker': 0x89D, 'fencechest': 0x89E, 'barchest': 0x89F,
           'brammeet': 0x8B7, 'pennysetdown': 0x8B8, 'boothstand': 0x8B9,
           'bard': 0x8C1, 'bardmarker': 0x8C2, 'dancer1': 0x8C3, 'dance1': 0x8C4, 'dancer2': 0x8C5, 'dance2': 0x8C6,
           'bardmusic': 0x8C7}
NPC_REF_IDS = {'Halfcrown': 0x8A0, 'Odo': 0x8A1, 'Benno': 0x8A2, 'Brakk': 0x8A3, 'Bram': 0x8A4, 'Tilda': 0x8A5}
# Halfcrown's booth in the inner room behind the locked door (door x 1360, east wall x 1856). Ninth round (curator):
# 120 further back (was 1560), so her chair is 80 from the wall and there is open floor inside the door for Ostric to
# walk into and stand (he sits only after her "Sit, both of you")
BOOTH = (1680.0, -975.0)
# the lantern on her table, at the table's south end (curator 2026-11-28: it stood in the middle). CommonTable02 turned
# 90 degrees runs 85 each way along Y; the lantern is 9 wide, so 68 leaves it 8 from the edge. Its light moves with it.
BOOTH_LANTERN_Y = -68.0
# Getting up from the booth (curator 2026-12-27: "he struggles to walk out without getting stuck on the chair"). His
# chair, CommonChair01L, only opens on the sitter's left (its record disables Front and Right), and Chair_LeftExit's root
# motion puts him 52 to that side: at y -873, between the chair (its edge at y -906) and the False Dog's wall shelf, whose
# board and books stand out to y -864 at chest height. 44 units, and a character is 44 wide (skeleton BBX 22). So the
# two shelves and what is on them stand SHELF_SHIFT along the same wall, by the door: 68 clear to the wall there.
# (base EditorID, exact source position); order = new FormIDs SHELF_REFS + index, never reorder.
SHELF_SHIFT = -110.0
SHELF_REFS = 0x8F5          # 0x8F5-0x8FA
SHELF = [('RTWallShelf01', (1558.4302, -830.3149, -115.05898)), ('RTWallShelf01', (1558.4302, -830.3149, -62.779926)),
         ('_00E_BookStackTowerSmall', (1519.3871, -846.695, -58.523678)),
         ('_00E_BookStack13', (1562.1427, -853.3316, -128.60568)),
         ('_00E_BookStack12', (1569.9797, -844.2675, -76.27119)),
         ('_00E_BitterbrandWine', (1542.4896, -847.49945, -113.17163))]
SHELF_HALF, SHELF_FRONT, WALL_FACE = 65.0, -864.0, -838.0       # measured on the winning meshes at body height
CHAIR_EXIT, CHAIR_HALF, BODY_HALF = 52.09, 19.0, 22.0
PENNY_SETDOWN = (40.0, -45.0)        # (forward, right) from the Penny arrival, on the landing: where Ostric is set down
# The show (ninth round, curator: a bard and dancing girls). The False Dog's dance floor is still fenced by its four
# avoid walls (collision layer 34, x 168-414, y -404 to -241, so others walk round it): the two dancers take its own
# two dance spots and rotations (its folk-dance markers 137886/137887, which the copy leaves out), on gypsy-dance
# markers; the bard plays just west of it, facing the dancers. (ref, marker, phase3 NPC, marker base, x, y, facing deg)
PENNY_SHOW = [('bard', 'bardmarker', 'Bard', '097536' + SK, 110.0, -330.0, 90.0),                 # PlayLuteMarker
              ('dancer1', 'dance1', 'DancerA', '137017' + SK, 239.85, -310.31, math.degrees(1.42)),   # _00E_Dance_GypsyMarker
              ('dancer2', 'dance2', 'DancerB', '137017' + SK, 288.94, -241.21, math.degrees(5.22))]
# Enderal's tavern dance music (Ark's Common Tavern band's), the copy already turned down 13 dB, looping; over the bard
PENNY_MUSIC = ('1466BD' + SK, (110.0, -330.0, FLOOR + 110))     # _00E_MUSBard_Dance_AllDanceAttenuatedM
# (key, base, x, y, z, rot_z_degrees, persistent)
PLACED = [
    ('boothrug', '093D45' + SK, BOOTH[0], BOOTH[1], FLOOR + 1, 0, False),      # Rug07
    ('boothtable', '0E2604' + SK, BOOTH[0], BOOTH[1], FLOOR, 90, False),       # CommonTable02
    ('boothcandle', '02D847' + SK, BOOTH[0], BOOTH[1] + BOOTH_LANTERN_Y, FLOOR + 63, 0, False),  # CandleLanternwithCandle01
    ('boothlight', '07B8C5' + SK, BOOTH[0], BOOTH[1] + BOOTH_LANTERN_Y, FLOOR + 170, 0, False),  # _00E_CandleWarmFlickerNS
    ('halfchair', '03B4B3' + SK, BOOTH[0] + 89, BOOTH[1], FLOOR, 270, True),   # UpperChair01L: Halfcrown's, faces the door
    ('guestchair1', '06D911' + SK, BOOTH[0] - 89, BOOTH[1] + 50, FLOOR, 90, True),  # Ostric's booth seat (package target)
    ('guestchair2', '06D911' + SK, BOOTH[0] - 89, BOOTH[1] - 50, FLOOR, 90, False),
    # where Ostric stands behind his chair until Halfcrown says "Sit, both of you" (ninth round), facing the table
    ('boothstand', '000034' + SK, BOOTH[0] - 89 - 75, BOOTH[1] + 50, FLOOR, 90, True),     # XMarkerHeading
    # where Ostric stops to speak to Bram before the booth (curator 2026-11-21: he walked past him into his seat while
    # their lines played): in front of Bram (1270, -930, facing +Y), turned to him
    ('brammeet', '000034' + SK, 1270, -930 + 85, FLOOR, 180, True),        # XMarkerHeading
]
# copied source refs given a role, by the source's FormID
BEE_ROLES = {
    'table1': '0E5D67' + SK,        # CommonChair01L in the common room: Ostric's seat while the trial is on
    'bennobench': '0E5CCE' + SK,    # CommonChair02R by the book stack: Benno's corner
    'tildalean': '0E5DA5' + SK,     # IdleHandsBehindBackIdleMarker at the bar: Samuu's work spot, now Tilda's
    'odolean': '138269' + SK,       # WallLeanMarker in the fence's corner: the Undercity Hehler's, now Odo's
    'boothdoor': '0E5E3E' + SK,     # the inner room's door: locked by script (its Adept lock dropped)
}

# cast positions: (x, y, z, facing degrees, linked ref key). Brakk stands OUTSIDE (curator 2026-11-21): placed by
# cells() in the Old Marketplace's archway.
CAST_AT = {
    'Bram': (1270, -930, FLOOR, 0, None),              # the antechamber, before Halfcrown's door; faces the corridor
    'Halfcrown': (BOOTH[0] + 50, BOOTH[1], FLOOR, 270, 'halfchair'),
    'Benno': (768, -440, FLOOR, 180, 'bennobench'),
    'Tilda': (917.5, -3.1, FLOOR, 0, None),            # at Samuu's marker by the bar
    'Odo': (396.7, -63.4, FLOOR, 90, 'odolean'),       # the fence's corner
}
# The way in, in door coordinates (a = out from door 002C83 along its facing, b = across, + to the left of someone
# walking in). Measured on the winning meshes (RTMausoleum01, RTSouthGate01) and the mod's navmesh, which runs unbroken
# from the market through the archway and down to the door: a landing at the door (z -1107, a 30-180, walls at b -150
# and +150), steps up to z -775 (a 180-500), a dark room (a 500-640, b -230 to +200), and the archway's alcove
# (a 700-910) with a candle table (777, -120), a Rhalaim leaning at (840, -177) and a Dust Pit poster (794, 134).
# Brakk (curator 2026-12-27: "stand out front here") blocks the archway's mouth, then steps out beside its pillar on
# the poster's side once the player is expected.
BRAKK_AT = (900.0, 0.0)
BRAKK_ASIDE = (980.0, 150.0)
# a lantern on the floor by the door and one at the head of the steps, off the navmesh, against the wall: everything
# behind the archway was black in the curator's screenshot. (key, light key, a, b, floor z, the light's a, b)
LANTERN, LANTERN_LIGHT = '02D847' + SK, '07B8C5' + SK          # CandleLanternwithCandle01, _00E_CandleWarmFlickerNS (r 256)
LANTERNS = [('DoorLantern', 'DoorLight', 85.0, -134.0, -1103.6, 95.0, -95.0),
            ('StepsLantern', 'StepsLight', 600.0, -140.0, -775.0, 590.0, -100.0)]
LANTERN_LIGHT_UP = 75.0
# the thugs' spot on the way from the Town Hall Square's door (arriving at -1725, -2024) to the archway: the open floor
# before the slope down to it, 171 clear on all sides, 1040 from the arrival and 1100 from the archway, so the leader's
# scene (within 700) starts neither at the load door nor under Brakk's nose. (Until 2026-12-27 the curator's spot in the
# Marketplace, -532.56, -850.68.) The gang's leader stands on it; they face the way the player comes.
AMBUSH_SPOT = (-1451.0, -3024.0, -551.0)
AMBUSH_FACING = (-1724.8, -2023.6)
# the gang (ninth round, curator: "make him already be there", and more than one): placed, initially disabled, enabled by
# PH_IntroQuest when the escort starts. (forward, right) from AMBUSH_SPOT along the marker's facing: the clear spots
# nearest the leader (navmesh all round within 40)
THUG_SPOTS = [('ThugRef1', 'Thug', (0.0, 0.0)), ('ThugRef2', 'Thug2', (-40.0, -90.0)),
              ('ThugRef3', 'Thug3', (40.0, 90.0))]
GATE_MARKER = ('gatemarker', 0, 300, FLOOR)             # the old gates' enable parent; kept for the script property
# merchant chests, under the floor; bases = our shop containers since 2026-11-28 (were Enderal's fence/False Dog chests)
CHESTS = {'FenceVendor': ('fencechest', 'OdoChest', 300, 0, FLOOR - 300),
          'BarVendor': ('barchest', 'TildaChest', 400, 0, FLOOR - 300)}
PENNY_NAME = 'The Honest Penny'
PENNY_EDID = 'PH_HonestPenny'


# ---------------------------------------------------------------- helpers
def fk(local):
    return '%06X:%s' % (local, PLUGIN)


def read(path):
    return open(path, encoding='utf-8').read().replace('\r\n', '\n')


def write(rel, text):
    path = os.path.join(ESP, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text.rstrip('\n') + '\n')


def quoted(text):
    return "'" + text.replace("'", "''") + "'"


def name_block(text, key='Name', indent=''):
    return f'{indent}{key}:\n{indent}  TargetLanguage: English\n{indent}  Value: {quoted(text)}\n'


def fname(edid, key):
    return f'{edid} - {key.replace(":", "_")}'


def vec(s):
    return [float(v) for v in str(s).split(',')]


def top_block(t, key):
    m = re.search(rf'^{key}:.*\n(?:(?:  |- ).*\n)*', t, re.M)
    return m.group(0) if m else ''


def find(tree_glob):
    hits = glob.glob(tree_glob)
    assert len(hits) == 1, (tree_glob, hits)
    return hits[0]


def cell_file(root, edid):
    hits = glob.glob(os.path.join(root, 'Cells', '*', '*', f'{edid} - *', 'RecordData.yaml'))
    return hits[0] if hits else None


def ref_block(text, key):
    """The YAML list item (a placed ref) whose FormKey is key, as text."""
    m = re.search(r'^- MutagenObjectType: \w+\n  FormKey: ' + re.escape(key) + r'\n(?:  .*\n)*', text, re.M)
    assert m, ('ref not found', key)
    return m.group(0)


class Ids:
    def __init__(self, start, limit):
        self.n, self.limit = start, limit

    def take(self):
        v = self.n
        assert v < self.limit, hex(v)
        self.n += 1
        return v


# ---------------------------------------------------------------- navmesh
def navmesh(cell_text):
    out = []
    for nm in re.finditer(r'^- FormKey: .+\n(?:  .*\n)+', cell_text.split('\nPersistent:')[0].split('\nTemporary:')[0], re.M):
        blk = nm.group(0)
        verts = [vec(v) for v in re.findall(r'^    - (-?[\d.]+, -?[\d.]+, -?[\d.]+)$', blk, re.M)]
        tris = [[int(i) for i in t.split(',')] for t in re.findall(r'^    - Vertices: (\d+, \d+, \d+)$', blk, re.M)]
        out.append((verts, tris))
    return out


def on_navmesh(nav, x, y, z, dz=60):
    for verts, tris in nav:
        for t in tris:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (verts[i] for i in t)
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9:
                continue
            l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            l3 = 1 - l1 - l2
            if min(l1, l2, l3) >= -1e-6 and abs(l1 * az + l2 * bz + l3 * cz - z) <= dz:
                return True
    return False


def nav_height(nav, x, y, z, dz=60):
    """The navmesh's height at (x, y): the triangle containing it closest to z (within dz), else None."""
    best = None
    for verts, tris in nav:
        for t in tris:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (verts[i] for i in t)
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9:
                continue
            l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            l3 = 1 - l1 - l2
            h = l1 * az + l2 * bz + l3 * cz
            if min(l1, l2, l3) >= -1e-6 and abs(h - z) <= dz and (best is None or abs(h - z) < abs(best - z)):
                best = h
    return best


def arrival(door_text, nav, require_nav=True):
    """Where the player appears when coming out of this door: ARRIVAL units along its local +Y, facing the same way,
    at the navmesh's height there (a door's origin need not be at floor level: the False Dog's is 23 units under its
    landing, and an arrival at the door's height left Ostric below the navmesh, unable to walk, 2026-11-21).
    require_nav=False: a door with no navmesh in front of it (none now; the old way in, a stall's back door, was one)."""
    pos = vec(re.search(r'^    Position: (.*)$', door_text, re.M).group(1))
    rot = re.search(r'^    Rotation: (.*)$', door_text, re.M)
    rz = vec(rot.group(1))[2] if rot else 0.0
    x, y = pos[0] + ARRIVAL * math.sin(rz), pos[1] + ARRIVAL * math.cos(rz)
    h = nav_height(nav, x, y, pos[2])
    assert h is not None or not require_nav, ('arrival off the navmesh', door_text.splitlines()[1], x, y)
    z = h if h is not None else pos[2]
    return f'{x:.4f}, {y:.4f}, {z:.4f}', f'0, 0, {rz:.6f}'


# ---------------------------------------------------------------- records
def header():
    lines = ['SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', f'ModKey: {PLUGIN}',
             'GameRelease: EnderalSE', 'ModHeader:', '  Flags:', '  - Small', '  Stats:', '    Version: 1.7',
             '  Author: Zenderal',
             '  Description: "The Pathless Hand: a thieves\' guild in Ark\'s Undercity. Its hideout, The Honest Penny, '
             'its cast, fence and bar. Requires Master Thief Armor (FafnyB) for the guild\'s clothes."',
             '  MasterReferences:']
    for m in MASTERS:
        lines += [f'  - Master: {m}', '    FileSize: 0']
    lines += ['  INTV: 1']
    write('RecordData.yaml', '\n'.join(lines))
    with open(os.path.join(ESP, 'spriggit-meta.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': PLUGIN},
                  f, indent=2)
        f.write('\n')


def factions(refs):
    # the guild
    t = [f'FormKey: {fk(ID["GuildFaction"])}', 'EditorID: PH_GuildFaction', name_block('The Pathless Hand').rstrip('\n'),
         'Relations:', f'- Target: {UC_MASTER_FACTION}', '  Reaction: Friend', 'Flags:', '- CanBeOwner',
         'CrimeValues:', '  Arrest: True', '  AttackOnSight: True', 'Ranks:']
    for i, r in enumerate(RANKS):
        t += [f'- Number: {i}', '  Title:', '    Male:', '      TargetLanguage: English', f'      Value: {r}',
              '    Female:', '      TargetLanguage: English', f'      Value: {r}']
    t += ['VendorValues: {}']
    write(f'Factions/{fname("PH_GuildFaction", fk(ID["GuildFaction"]))}.yaml', '\n'.join(t))
    # vendors: Enderal's own Undercity fence and False Dog factions with our chest and location
    for key, src, edid in (('FenceVendor', FENCE_FACTION_SRC, 'PH_FenceVendorFaction'),
                           ('BarVendor', BAR_FACTION_SRC, 'PH_BarVendorFaction')):
        s = read(os.path.join(BASE, 'Skyrim', 'Factions', src))
        s = re.sub(r'^FormKey: .*$', f'FormKey: {fk(ID[key])}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
        s, n = re.subn(r'^MerchantContainer: .*$', f'MerchantContainer: {refs[CHESTS[key][0]]}', s, flags=re.M)
        assert n == 1
        # the vendor's place: IN the Penny cell. Until 2026-11-29 this kept the source's LocationTarget ("near
        # reference") and pointed it at our Location record, which is no reference: the engine found the vendor out of
        # place, so the barter window showed only what Odo and Tilda carried (her one SPID potion) and never their
        # chests (curator's report). Enderal's 52 LocationTarget vendors all link a placed ref; its 10 LocationCell
        # vendors name a cell, as here.
        s, n = re.subn(r'^(VendorLocation:\n  Target:\n)    MutagenObjectType: LocationTarget\n    Link: .*$',
                       rf'\1    MutagenObjectType: LocationCell\n    Link: {fk(ID["PennyCell"])}', s, flags=re.M)
        assert n == 1, (edid, 'vendor location')
        write(f'Factions/{fname(edid, fk(ID[key]))}.yaml', s)


def location():
    t = [f'FormKey: {fk(ID["Location"])}', 'EditorID: PH_HonestPennyLocation', name_block(PENNY_NAME).rstrip('\n'),
         f'ParentLocation: {UE_LOCATION}']
    write(f'Locations/{fname("PH_HonestPennyLocation", fk(ID["Location"]))}.yaml', '\n'.join(t))


def globals_():
    t = ['MutagenObjectType: GlobalShort', f'FormKey: {fk(ID["TrialDone"])}', 'EditorID: PH_TrialDone', 'Data: 0']
    write(f'Globals/{fname("PH_TrialDone", fk(ID["TrialDone"]))}.yaml', '\n'.join(t))


def armor_sets(ids, defined):
    """Our ARMO/ARMA/TXST copies for every ARMOR_SETS outfit, pointing at the source mods' files (unchanged);
    returns outfit -> [our ARMO FormKeys]."""
    outfits = {}
    copied = {}                                   # source FormKey -> ours, shared across outfits of one mod
    for outfit, (mod, pieces) in ARMOR_SETS.items():
        outfits[outfit] = armor_set(ids, defined, mod, pieces, copied, playable=outfit in SHOP_SETS)
    print(f'  Outfits: {len(SWAPS["moved"])} texture swaps moved onto the part they name, {len(SWAPS["dropped"])} dropped '
          f'({", ".join(sorted({n for _, n in SWAPS["dropped"]})) or "-"}: not in the installed mesh)')
    return outfits


# the installed mods the outfits' meshes come from (MO2 folder names)
ARMOR_MODS = ['Master Thief Armor', 'Gorm HDT-SMP Armor', 'Wayrest Sellsword Set']
_PARTS, SWAPS = {}, {'moved': [], 'dropped': []}


def mesh_parts(rel):
    """The part names of an installed mesh in the order a texture swap counts them, or None if no list mod ships it.
    Asserts that scene order and block order agree (then there is no doubt about the count)."""
    if rel not in _PARTS:
        with open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8') as f:
            list_mods = json.load(f)['modsDir']
        sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
        import nifse
        hits = [p for p in (os.path.join(list_mods, m, 'meshes', *rel.split('\\')) for m in ARMOR_MODS) if os.path.exists(p)]
        assert len(hits) < 2, hits
        if not hits:
            _PARTS[rel] = None
            return None
        with open(hits[0], 'rb') as f:
            n = nifse.Nif(f.read())
        shapes = ('BSTriShape', 'BSDynamicTriShape', 'BSSubIndexTriShape')
        scene = []

        def walk(i):
            t = n.btype(i)
            if t in shapes:
                scene.append(i)
            elif 'Node' in t and not t.startswith('bhk'):
                for c in nifse.node_children(n.blocks[i])[1]:
                    if c >= 0:
                        walk(c)
        walk(0)
        assert scene == [i for i in range(len(n.blocks)) if n.btype(i) in shapes], rel
        _PARTS[rel] = [n.string(struct.unpack_from('<I', n.blocks[i], 0)[0]) for i in scene]
        assert len({p.lower() for p in _PARTS[rel]}) == len(_PARTS[rel]), rel
    return _PARTS[rel]


def number_swaps(text, what):
    """Every texture swap of the record on the part it NAMES in the installed mesh. The engine goes by the number, and
    Master Thief's plugin counts for a build of its male jacket with one more part ("Bag Belt"): sleeves and trousers
    stayed black, the leg knife and a buckle got the leather (found by FatLeoranSignFix's tools/00, 2026-12-27). A swap
    whose part the mesh does not have is dropped."""
    def model(m):
        ind, rel, body = m.group(1), m.group(2), m.group(3)
        if 'AlternateTextures:' not in body:
            return m.group(0)
        parts = mesh_parts(rel)
        assert parts, (what, rel, 'texture swaps on a mesh that is not installed')
        lower = [p.lower() for p in parts]             # the plugin writes "boots", the mesh "Boots"

        def swap(q):
            name, tex, old = q.group(1).strip(), q.group(2), int(q.group(3) or 0)
            if name.lower() not in lower:
                SWAPS['dropped'].append((what, name))
                return ''
            at = lower.index(name.lower())
            if at != old:
                SWAPS['moved'].append((what, name, old, at))
            return f'{ind}- Name: {name}\n{ind}  NewTexture: {tex}\n' + (f'{ind}  Index: {at}\n' if at else '')
        items = re.compile(rf'^{ind}- Name: (.+)\n{ind}  NewTexture: (.+)\n(?:{ind}  Index: (\d+)\n)?', re.M)
        assert len(items.findall(body)) == body.count(f'{ind}- Name: '), (what, rel)
        return f'{ind}File: {rel}\n' + items.sub(swap, body)
    return re.sub(r'^( +)File: (.+?\.nif)\n((?:\1.*\n)*)', model, text, flags=re.M | re.I)


def thief_piece(local):
    """Base Enderal's Thief armor piece (EGO's record if it overrides it): its stats and keyword block."""
    hits = glob.glob(os.path.join(MODS, 'EGO', 'Armors', f'* - {local}_Skyrim.esm.yaml')) or \
        glob.glob(os.path.join(BASE, 'Skyrim', 'Armors', f'* - {local}_Skyrim.esm.yaml'))
    assert len(hits) == 1, (local, hits)
    s = read(hits[0])
    out = {k: top_block(s, k) for k in ('Value', 'Weight', 'ArmorRating', 'Keywords')}
    assert all(out.values()), (local, out)
    return out


def armor_set(ids, defined, mod, pieces, new, playable=False):
    root = os.path.join(MODS, mod)
    prefix = {'MasterThiefArmor': 'PH_MT_', 'Gorm': 'PH_Gorm_', 'Wayrest': 'PH_Wayrest_'}[mod]
    if playable:
        assert mod == 'MasterThiefArmor'
        prefix = 'PH_MT_Shop_'
    shown = "Sellsword's" if mod == 'Wayrest' else 'Pathless Hand'

    def records(folder):
        out = {}
        for f in glob.glob(os.path.join(root, folder, '*.yaml')):
            m = re.match(r'(.+) - ([0-9A-F]{6})_(.+)\.yaml$', os.path.basename(f))
            out[m.group(1)] = (f'{m.group(2)}:{m.group(3)}', f)
        return out
    armos, armas, txsts = records('Armors'), records('ArmorAddons'), records('TextureSets')
    own = next(iter(armos.values()))[0].split(':', 1)[1]
    by_fk = {}
    for d in (armas, txsts):
        for e, (k, f) in d.items():
            by_fk[k] = (e, f)

    def short(e):
        return re.sub(r'^(000_Master_Thief_|_Fuse00_|ArmorBKNArmor|BKNArmor)', '', e)

    def copy(src_key, kind):
        if src_key in new:
            return new[src_key]
        e, f = by_fk[src_key]
        t = read(f)
        local = ids.take()
        edid = prefix + short(e)
        t = re.sub(r'^FormKey: .*$', f'FormKey: {fk(local)}', t, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        for r in sorted(set(re.findall(r'[0-9A-F]{6}:' + re.escape(own), t))):
            t = t.replace(r, copy(r, 'TextureSets'))
        blk = top_block(t, 'AdditionalRaces')
        if blk:
            keep = [ln for ln in blk.splitlines()[1:] if ln[2:] in defined]
            t = t.replace(blk, ('AdditionalRaces:\n' + ''.join(ln + '\n' for ln in keep)) if keep else '')
        new[src_key] = fk(local)
        write(f'{kind}/{fname(edid, fk(local))}.yaml', number_swaps(t, edid))
        return fk(local)

    items = []
    for src_edid, piece in pieces:
        src_key, f = armos[src_edid]
        s = read(f)
        local = ids.take()
        edid = prefix + short(src_edid)
        arms = [copy(a, 'ArmorAddons') for a in re.findall(r'^- (.+?)\s*$', top_block(s, 'Armature'), re.M)
                if a in by_fk and not re.search(r'(?i)argonian|khajiit', by_fk[a][0])]
        assert arms, (src_edid, 'no armor addon')
        for r in sorted(set(re.findall(r'[0-9A-F]{6}:' + re.escape(own), top_block(s, 'WorldModel')))):
            s = s.replace(r, copy(r, 'TextureSets'))
        if playable:
            # the shop set: playable, light armor (Master Thief's hood is clothing), base Enderal's Thief stats and
            # keywords per slot, so EGO's light armor / leather perks and vendors treat it as the Thief set; the Gear
            # piece (belts and pouches, its own slot) keeps Master Thief's values and keywords
            stats = thief_piece(THIEF_PIECES[piece]) if piece in THIEF_PIECES else \
                {k: top_block(s, k) for k in ('Value', 'Weight', 'ArmorRating', 'Keywords')}
            body = top_block(s, 'BodyTemplate').replace('  ArmorType: Clothing\n', '')
            # and Enderal's set: the piece's enchantment and the set script (see SET_ENCH)
            text = (f'FormKey: {fk(local)}\nEditorID: {edid}\n' + set_vmad()
                    + top_block(s, 'ObjectBounds') + name_block(f'({SET_NAME}) {shown} {piece}')
                    + f'ObjectEffect: {fk(SET_ENCH[piece][0])}\n' + top_block(s, 'WorldModel')
                    + body + top_block(s, 'Race') + stats['Keywords']
                    + 'Armature:\n' + ''.join(f'- {a}\n' for a in arms)
                    + f'Value: {shop_value()}\n' + stats['Weight'] + stats['ArmorRating'])     # SHOP_PRICE at Odo's
            assert stats['Value'].startswith('Value: ')
            assert 'NonPlayable' not in text and 'Clothing' not in text and stats['Keywords'], (src_edid, text)
        else:
            text = (f'FormKey: {fk(local)}\nEditorID: {edid}\nMajorFlags:\n- NonPlayable\n'
                    + top_block(s, 'ObjectBounds') + name_block(f'{shown} {piece}') + top_block(s, 'WorldModel')
                    + top_block(s, 'BodyTemplate') + top_block(s, 'Race')
                    + 'Armature:\n' + ''.join(f'- {a}\n' for a in arms)
                    + top_block(s, 'Value') + top_block(s, 'Weight') + top_block(s, 'ArmorRating'))
        assert own not in text, (src_edid, 'still references', own)
        write(f'Armors/{fname(edid, fk(local))}.yaml', number_swaps(text, edid))
        items.append(fk(local))
    return items


def set_vmad():
    """The Tracker cuirass's _00E_ArmorSetScript block, verbatim, on our bonus list, global and set list."""
    t = top_block(read(os.path.join(BASE, 'Skyrim', 'Armors', SET_SRC_ARMOR)), 'VirtualMachineAdapter')
    assert '_00E_ArmorSetScript' in t and 'ArmorSetListener' in t, 'not 2.1\'s set script'
    for src, ours in zip(SET_SRC_IDS, (SET_BONUS_LIST, SET_COUNT, SET_LIST)):
        assert t.count(src) == 1, src
        t = t.replace(src, fk(ours))
    return t


def shop_set(pieces):
    """The guild set's enchantments, set bonus spells, lists and counter (see SET_ENCH). pieces: our ARMO FormKeys in
    ARMOR_SETS['shop'] order."""
    names = [p for _, p in ARMOR_SETS['shop'][1]]
    assert len(pieces) == len(names) == len(SET_ENCH) == len(SET_BONUS) + 1, (pieces, names)

    def effects(fx):
        return 'Effects:\n' + ''.join(f'- BaseEffect: {e}\n  Data:\n    Magnitude: {m}\n' for e, m in fx)

    def swap(t, key, new):
        blk = top_block(t, key)
        assert blk, key
        return t.replace(blk, new, 1)
    ench = read(os.path.join(BASE, 'Skyrim', 'ObjectEffects', SET_SRC_ENCH))
    ench = re.sub(r'^Version2: .*\n', '', ench, flags=re.M).rstrip('\n') + '\n'    # top_block needs a last newline
    for piece in names:
        local, fx = SET_ENCH[piece]
        edid = f'PH_SetPathlessHand{piece}_Ench'
        t = re.sub(r'^FormKey: .*$', f'FormKey: {fk(local)}', ench, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        t = swap(t, 'Name', name_block('The Pathless Hand'))
        cost = 772 * len(fx) // 4                       # the Tracker's 772 for four effects
        t = re.sub(r'^Enchantment(Cost|Amount): \d+$', lambda m: f'Enchantment{m.group(1)}: {cost}', t, flags=re.M)
        # 2026-12-08: no gold value of its own (SHOP_PRICE): cost fixed at 0, so the piece's Value is its whole value
        t, n = re.subn(r'^EnchantmentCost: \d+\n', 'Flags:\n- NoAutoCalc\n', t, flags=re.M)     # cost 0 = omitted
        assert n == 1 and 'Flags:' not in t.replace('Flags:\n- NoAutoCalc', ''), edid
        t = swap(t, 'Effects', effects(fx))
        assert t.count('BaseEffect') == len(fx)
        write(f'ObjectEffects/{fname(edid, fk(local))}.yaml', t)
    bonus = read(os.path.join(BASE, 'Skyrim', 'Spells', SET_SRC_BONUS))
    bonus = re.sub(r'^Version2: .*\n', '', bonus, flags=re.M).rstrip('\n') + '\n'
    for i, (local, text, fx) in enumerate(SET_BONUS):
        edid = f'PH_SetPathlessHand_{i + 2}Pieces'
        t = re.sub(r'^FormKey: .*$', f'FormKey: {fk(local)}', bonus, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        t = swap(t, 'Name', name_block(f'{SET_NAME}: Set Bonus ({"I" * (i + 1) if i < 3 else "IV"})'))
        t = swap(t, 'Description', name_block(text, 'Description'))
        t = swap(t, 'Effects', effects(fx))
        assert 'Type: Ability' in t and t.count('BaseEffect') == len(fx)
        write(f'Spells/{fname(edid, fk(local))}.yaml', t)
    for local, edid, items in ((SET_LIST, 'PH_SetPathlessHand_SetList', pieces),
                               (SET_BONUS_LIST, 'PH_SetPathlessHand_Bonuses', [fk(b[0]) for b in SET_BONUS])):
        write(f'FormLists/{fname(edid, fk(local))}.yaml',
              '\n'.join([f'FormKey: {fk(local)}', f'EditorID: {edid}', 'Items:'] + [f'- {x}' for x in items]))
    write(f'Globals/{fname("PH_SetPathlessHand", fk(SET_COUNT))}.yaml', '\n'.join([
        'MutagenObjectType: GlobalShort', f'FormKey: {fk(SET_COUNT)}', 'EditorID: PH_SetPathlessHand', 'Data: 0']))


def outfits(sets):
    for key, local in OUTFIT_IDS.items():
        items = sets[key] + [i for extra in OUTFIT_EXTRAS.get(key, []) for i in sets[extra]]
        edid = f'PH_Outfit_{key.capitalize()}'
        write(f'Outfits/{fname(edid, fk(local))}.yaml', '\n'.join([f'FormKey: {fk(local)}', f'EditorID: {edid}', 'Items:']
                                                                  + [f'- {i}' for i in items]))


def npc(key):
    template, display, rank, outfit, packages, confidence, vendor = CAST[key]
    src = find(os.path.join(BASE, 'Skyrim', 'Npcs', f'* - {template.replace(":", "_")}.yaml'))
    s = read(src)

    def sub(pattern, repl, count=1, required=True):
        nonlocal s
        s2, n = re.subn(pattern, repl, s, count=count, flags=re.M)
        assert n or not required, (key, pattern)
        s = s2
    local = NPC_IDS[key]
    edid = f'PH_{key}'
    sub(r'^FormKey: .*$', f'FormKey: {fk(local)}')
    sub(r'^EditorID: .*$', f'EditorID: {edid}')
    sub(r'^Version2: .*\n', '', required=False)
    sub(r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', required=False)
    sub(r'^  TemplateFlags:\n(?:  - .*\n)+', '', required=False)
    sub(r'^Template: .*\n', '', required=False)
    if re.search(r'^Configuration:\n  Flags:\n', s, re.M):
        sub(r'^Configuration:\n  Flags:\n', 'Configuration:\n  Flags:\n  - Essential\n  - Unique\n')
    else:
        sub(r'^Configuration:\n', 'Configuration:\n  Flags:\n  - Essential\n  - Unique\n')
    sub(r'^Configuration:\n((?:  .*\n)+)', lambda m: 'Configuration:\n' + m.group(1) + '  TemplateFlags:\n  - Traits\n')
    facs = [(fk(ID['GuildFaction']), rank), (UC_MASTER_FACTION, 0)] + ([(fk(ID[vendor]), 0)] if vendor else [])
    fac_text = 'Factions:\n' + ''.join(f'- Faction: {f}\n' + (f'  Rank: {r}\n' if r else '') + '  Fluff: 0x000000\n'
                                       for f, r in facs)
    if re.search(r'^Factions:\n', s, re.M):
        sub(r'^Factions:\n(?:- .*\n|  .*\n)*', fac_text)
    else:
        sub(r'^Voice: ', fac_text + 'Voice: ')
    sub(r'^CrimeFaction: .*\n', '', required=False)
    sub(r'^Voice: ', f'CrimeFaction: {UC_CRIME}\nVoice: ')
    sub(r'^DeathItem: .*\n', '', required=False)
    sub(r'^Items:\n(?:- .*\n|  .*\n)+', '', required=False)
    sub(r'^AIData:\n(?:  .*\n)+', 'AIData:\n  Aggression: Unaggressive\n  Confidence: ' + confidence + '\n'
        '  EnergyLevel: 50\n  Mood: Neutral\n  Assistance: HelpsAllies\n  AggroRadiusBehavior: False\n'
        '  Warn: 1300\n  WarnOrAttack: 800\n  Attack: 800\n')
    pk = 'Packages:\n' + ''.join(f'- {p if ":" in p else fk(ID[p])}\n' for p in packages)
    if re.search(r'^Packages:', s, re.M):
        sub(r'^Packages:.*\n(?:- .*\n)*', pk)
    else:
        sub(r'^Class: ', pk + 'Class: ')
    blk = re.search(r'^Configuration:\n  Flags:\n((?:  - .*\n)+)', s, re.M)
    uniq = ''.join(dict.fromkeys(blk.group(1).splitlines(keepends=True)))
    s = s.replace(blk.group(0), 'Configuration:\n  Flags:\n' + uniq, 1)
    sub(r'^Name:\n  TargetLanguage: English\n(?:  Value: .*\n|  Values:\n(?:  - .*\n|    .*\n)+)', name_block(display))
    sub(r'^DefaultOutfit: .*$', f'DefaultOutfit: {fk(OUTFIT_IDS[outfit])}')
    sub(r'^Template: .*\n', '', required=False)
    sub(r'^Race: ', f'Template: {template}\nRace: ')
    assert display in s, (key, 'name not set')
    write(f'Npcs/{fname(edid, fk(local))}.yaml', s)
    return fk(local)


# ---------------------------------------------------------------- cells
def placed(local, base, x, y, z, rz_deg, persistent, extra=''):
    flags = '  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n' if persistent else ''
    return (f'- MutagenObjectType: PlacedObject\n  FormKey: {fk(local)}\n{flags}  Base: {base}\n{extra}'
            f'  Placement:\n    Position: {x}, {y}, {z}\n    Rotation: 0, 0, {math.radians(rz_deg):.6f}\n')


def winner_cell_text(edid, sources):
    """The last overrider's cell file text, from (root, label) pairs in load order."""
    last = None
    for root in sources:
        f = cell_file(root, edid)
        if f:
            last = f
    return read(last), last


def cell_header(text):
    """The cell record without its navmesh and ref lists (keys after them, like EGO's MajorFlags, are kept)."""
    out = re.sub(r'^(?:Persistent|Temporary|NavigationMeshes):.*\n(?:(?:  |- ).*\n)*', '', text + '\n', flags=re.M)
    return out.rstrip('\n') + '\n'


def with_teleport(block, door, pos, rot):
    tele = f'  TeleportDestination:\n    Door: {door}\n    Position: {pos}\n    Rotation: {rot}\n'
    assert 'TeleportDestination' not in block
    return block.replace('  Placement:\n', tele + '  Placement:\n', 1)


def group_files(block, sub):
    write('Cells/GroupRecordData.yaml', '{}')
    write(f'Cells/{block}/GroupRecordData.yaml', f'BlockNumber: {block}\nGroupType: InteriorCellBlock\nUnknown: 16843009')
    write(f'Cells/{block}/{sub}/GroupRecordData.yaml',
          f'BlockNumber: {sub}\nGroupType: InteriorCellSubBlock\nUnknown: 16843009')


def cell_block_dirs(local):
    """An interior cell's block / sub-block: the object ID's last and second-to-last decimal digits (CK rule;
    checked on base and FS cells, e.g. 0D8E1B -> 7/4, FS's 02B47F -> 9/7)."""
    return str(local % 10), str((local // 10) % 10)


def move_shelf(p, place):
    """The wall shelves beside Ostric's booth seat, SHELF_SHIFT along their wall (see SHELF). Takes them out of
    penny.build()'s pulled pieces, so ringroom.apply() sees only its own."""
    for n, (edid, at) in enumerate(SHELF):
        hit = [q for q in p['pulled'] if q[0] == edid and math.dist(q[1], at) < 0.5]
        assert len(hit) == 1, ('shelf piece', edid, at, len(hit))
        p['pulled'].remove(hit[0])
        _, (x, y, z), lst, b = hit[0]
        b = re.sub(r'^  RagdollData: .*\n', '', b, flags=re.M)     # the settled pose of the old place
        (p['persistent'] if lst == 'Persistent' else p['temporary']).append(
            place(b, fk(SHELF_REFS + n), (x + SHELF_SHIFT, y, z)))
    # his way out: from where the chair sets him down, straight to the door, with his body's half width to spare from
    # the chair, the wall and the shelves' new place
    chair = next(q for q in PLACED if q[0] == 'guestchair1')
    door = (1372.0, -952.0)
    ex, ey = chair[2], chair[3] + CHAIR_EXIT
    assert ey - (chair[3] + CHAIR_HALF) > BODY_HALF + 8 and WALL_FACE - ey > BODY_HALF + 8, (ex, ey)
    end = SHELF[0][1][0] + SHELF_SHIFT + SHELF_HALF
    dx, dy = door[0] - ex, door[1] - ey
    off = abs(dx * (SHELF_FRONT - ey) - dy * (end - ex)) / math.hypot(dx, dy)
    assert end < ex - BODY_HALF and off > BODY_HALF + 5, ('the shelf is in his way', end, off)
    print(f'  Booth: Ostric gets up at {ex:.0f}, {ey:.0f}, {ey - chair[3] - CHAIR_HALF:.0f} from his chair, '
          f'{WALL_FACE - ey:.0f} from the wall; passes the shelves {off:.0f} off (body {BODY_HALF:.0f})')


def cells(npc_keys):
    """The Penny (a copy of The False Dog), the Old Marketplace's door and Brakk outside it. Returns (refs, npc_refs,
    arrivals)."""
    global PENNY_CELL_FK, PENNY_DOOR
    ids = Ids(COPY_BASE, COPY_LIMIT)
    import ringroom                                   # the Penny Ring's room east of the back room (2026-12-04)
    p = penny.build(read, cell_file, BASE, fk, ids.take, ID['PennyCell'], ID['PennyNavmesh'],
                    pull=ringroom.PULL + SHELF)
    move_shelf(p, ringroom.place)
    ringroom.apply(p, fk)
    PENNY_CELL_FK, PENNY_DOOR = fk(ID['PennyCell']), p['door']
    nav = navmesh('NavigationMeshes:\n' + p['navmesh'])
    market_src = cell_file(MARKET_ROOT, MARKET)          # no other plugin of the list masters Undercity Cut Content
    market_text = read(market_src)
    market_nav = navmesh(market_text)

    refs = {k: fk(v) for k, v in REF_IDS.items()}
    for role, bee in BEE_ROLES.items():
        refs[role] = p['mapping'][bee]
    refs['penny_door'] = p['door']
    npc_refs = {k: fk(NPC_REF_IDS[k]) for k in npc_keys}

    # the doors: the Old Marketplace's dead door <-> the Penny's copy of the Bee's door
    market_door = ref_block(market_text, MARKET_DOOR)
    # a temporary ref flagged Inaccessible (0x100): a load door is persistent (0x400) and can be used
    market_door, n = re.subn(r'^  MajorRecordFlagsRaw: 256\n  SkyrimMajorRecordFlags:\n  - 0x100\n',
                             '  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n', market_door, flags=re.M)
    assert n == 1, market_door
    door_block = re.sub(r'^  TeleportDestination:\n(?:    .*\n)+', '', p['door_block'], count=1, flags=re.M)
    p_pos, p_rot = penny.SRC_ARRIVAL                                           # arriving in the Penny: Enderal's spot
    px, py, pz = vec(p_pos)
    h = nav_height(nav, px, py, pz)
    assert h is not None and abs(h - pz) < 2.0, ('the Penny arrival is not on its navmesh', p_pos, h)
    calc, _ = arrival(door_block, nav)
    assert math.dist(vec(calc), (px, py, pz)) < 32.0, ('the computed arrival strays from Enderal\'s', calc, p_pos)
    m_pos, m_rot = arrival(market_door, market_nav)                            # arriving in the Old Marketplace
    penny_door_out = with_teleport(door_block, MARKET_DOOR, m_pos, m_rot)
    market_door_out = with_teleport(market_door, p['door'], p_pos, p_rot)

    # the Penny's header: the source's lighting, lighting template, music, image space and acoustics where it has them;
    # our name, location and owner; no sky, weather region or water
    hdr = p['header']
    lighting = re.search(r'^Lighting:\n(?:  .*\n)+', hdr, re.M).group(0)
    keep = {}
    for k in ('LightingTemplate', 'AcousticSpace', 'Music', 'ImageSpace'):
        m = re.search(rf'^{k}: (\S+)$', hdr, re.M)
        keep[k] = m.group(1) if m else None
    header = (f'FormKey: {PENNY_CELL_FK}\nEditorID: {PENNY_EDID}\n' + name_block(PENNY_NAME)
              + 'Flags:\n- IsInteriorCell\n- PublicArea\n' + lighting
              + (f'LightingTemplate: {keep["LightingTemplate"]}\n' if keep['LightingTemplate'] else '')
              + f'Location: {fk(ID["Location"])}\nOwner: {fk(ID["GuildFaction"])}\n'
              + ''.join(f'{k}: {keep[k]}\n' for k in ('AcousticSpace', 'Music', 'ImageSpace') if keep[k]))
    # Halfcrown's door: the script locks it (requires key) until the player is invited; its own Adept lock goes
    boothdoor = refs['boothdoor']
    found = 0
    for lst in (p['persistent'], p['temporary']):
        for i, b in enumerate(lst):
            if f'  FormKey: {boothdoor}\n' in b:
                lst[i] = re.sub(r'^  Lock:\n(?:    .*\n)+', '', b, count=1, flags=re.M)
                assert 'Lock:' not in lst[i]
                found += 1
    assert found == 1, found

    pers, temp = [penny_door_out] + p['persistent'], list(p['temporary'])
    for key, base, x, y, z, rz, persistent in PLACED:
        if key in ('boothcandle', 'boothlight'):
            # on the table, not the floor (the navmesh is cut round the table's legs): inside its top instead
            assert abs(x - BOOTH[0]) <= 54 - 9 and abs(y - BOOTH[1]) <= 85 - 9, ('off the table', key)
        else:
            assert on_navmesh(nav, x, y, FLOOR, dz=40), ('placed off the navmesh', key)
        (pers if persistent else temp).append(placed(REF_IDS[key], base, x, y, z, rz, persistent))
    # where PH_IntroQuest sets Ostric down on the stair landing when the player comes in (ninth round): AT the navmesh's
    # height. Set down at the player's height (z 10.9, the floor under a navmesh at 17.6) his travel package found no
    # path and fell back to his own sit package; he stood at the stairs until the watchdog teleported him to Bram.
    ax, ay, az = vec(p_pos)
    arz = math.radians(90.0)                                   # the arrival faces +X (into the room)
    sx = ax + PENNY_SETDOWN[0] * math.sin(arz) + PENNY_SETDOWN[1] * math.cos(arz)
    sy = ay + PENNY_SETDOWN[0] * math.cos(arz) - PENNY_SETDOWN[1] * math.sin(arz)
    sz = nav_height(nav, sx, sy, az)
    assert sz is not None, ('Ostric\'s set-down point is off the Penny\'s navmesh', sx, sy)
    for i in range(8):
        a = i * math.pi / 4
        assert nav_height(nav, sx + 30 * math.cos(a), sy + 30 * math.sin(a), sz, dz=40) is not None, \
            ('Ostric\'s set-down point at the navmesh\'s edge', sx, sy)
    pers.append(placed(REF_IDS['pennysetdown'], XMARKER, sx, sy, sz, 90, True))
    gm = GATE_MARKER
    pers.append(placed(REF_IDS[gm[0]], XMARKER, gm[1], gm[2], gm[3], 0, True))
    for vkey, (key, base, x, y, z) in CHESTS.items():
        pers.append(placed(REF_IDS[key], fk(ID[base]), x, y, z, 0, True))
    door_xy = vec(p_pos)
    for key in npc_keys:
        if key == 'Brakk':
            continue                                   # outside, in the Old Marketplace (below)
        x, y, z, face, link = CAST_AT[key]
        assert on_navmesh(nav, x, y, z, dz=40), ('NPC off the navmesh', key)
        if face is None:
            face = math.degrees(math.atan2(door_xy[0] - x, door_xy[1] - y))
        link_ref = refs.get(link, link) if link else None
        extra = f'  LinkedReferences:\n  - Reference: {link_ref}\n' if link_ref else ''
        pers.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {npc_refs[key]}\n  MajorRecordFlagsRaw: 1024\n'
                    f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {fk(NPC_IDS[key])}\n{extra}'
                    f'  Placement:\n    Position: {x}, {y}, {z}\n    Rotation: 0, 0, {math.radians(face % 360):.6f}\n')
    # the show (ninth round): each performer on its own idle marker (linked ref, the package's target), the music from
    # a sound marker over the bard, as the Silver Cloud's drummer and Ark's Common Tavern band have it
    import phase3_intro
    for ref_key, marker_key, npc_key, marker_base, x, y, rz in PENNY_SHOW:
        assert on_navmesh(nav, x, y, FLOOR, dz=40), ('a performer off the navmesh', ref_key)
        pers.append(placed(REF_IDS[marker_key], marker_base, x, y, FLOOR, rz, True, '  IsIgnoredBySandbox: True\n'))
        pers.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(REF_IDS[ref_key])}\n  MajorRecordFlagsRaw: 1024\n'
                    f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {fk(phase3_intro.ID[npc_key])}\n'
                    f'  LinkedReferences:\n  - Reference: {fk(REF_IDS[marker_key])}\n'
                    f'  Placement:\n    Position: {x}, {y}, {FLOOR}\n    Rotation: 0, 0, {math.radians(rz % 360):.6f}\n')
    mx, my, mz = PENNY_MUSIC[1]
    temp.append(placed(REF_IDS['bardmusic'], PENNY_MUSIC[0], mx, my, mz, 0, False))
    # the Penny Ring in the back room (2026-11-30): its ring, fighters, ring leader and patrons (tools/fightclub.py)
    import fightclub
    pers.extend(fightclub.penny_refs(sys.modules[__name__], nav))
    # copies a package or script names must be persistent (the three role refs are persistent in the Bee already)
    role_fks = {refs[r] for r in BEE_ROLES}
    assert all(any(f'  FormKey: {k}\n' in b for b in pers + temp) for k in role_fks)
    still = []
    for b in temp:
        if re.search(r'^  FormKey: (.+)$', b, re.M).group(1) in role_fks:
            pers.append(mark_persistent(b))
        else:
            still.append(b)
    temp = still

    blk, subblk = cell_block_dirs(ID['PennyCell'])
    group_files(blk, subblk)
    write(f'Cells/{blk}/{subblk}/{fname(PENNY_EDID, PENNY_CELL_FK)}/RecordData.yaml',
          header + 'NavigationMeshes:\n' + p['navmesh'] + 'Persistent:\n' + ''.join(pers) + 'Temporary:\n' + ''.join(temp))
    navi_text = penny.navi(FS, p['navm'], p['door'], PENNY_CELL_FK, p['centre'])

    write(f'NavigationMeshInfoMaps/000802_{FS}.yaml', navi_text)

    # Brakk in the archway: BRAKK_AT, facing the market, then BRAKK_ASIDE (PH_BrakkFront / PH_BrakkAside hold him at the
    # two markers). All of it on the mod's own navmesh, so he walks back to his post after a fight or a shove
    mpos = vec(re.search(r'^    Position: (.*)$', market_door, re.M).group(1))
    mrz = vec(re.search(r'^    Rotation: (.*)$', market_door, re.M).group(1))[2]
    dfx, dfy = math.sin(mrz), math.cos(mrz)

    def door_xy_of(a, b):                              # door coordinates -> world
        return mpos[0] + a * dfx + b * dfy, mpos[1] + a * dfy - b * dfx

    def clear_spot(x, y, z, r, what):
        h = nav_height(market_nav, x, y, z)
        assert h is not None, (what, 'off the navmesh', x, y)
        for i in range(8):
            t = i * math.pi / 4
            assert nav_height(market_nav, x + r * math.cos(t), y + r * math.sin(t), h, dz=40) is not None, \
                (what, 'at the navmesh\'s edge', x, y)
        return h

    bx, by = door_xy_of(*BRAKK_AT)
    sx, sy = door_xy_of(*BRAKK_ASIDE)
    bz, sz = clear_spot(bx, by, -774.0, 60, 'Brakk'), clear_spot(sx, sy, -774.0, 40, 'Brakk aside')
    brakk = (f'- MutagenObjectType: PlacedNpc\n  FormKey: {npc_refs["Brakk"]}\n  MajorRecordFlagsRaw: 1024\n'
             f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {fk(NPC_IDS["Brakk"])}\n'
             f'  Placement:\n    Position: {bx:.4f}, {by:.4f}, {bz:.4f}\n    Rotation: 0, 0, {mrz:.6f}\n')
    for key, x, y, z in (('BrakkFront', bx, by, bz), ('BrakkAside', sx, sy, sz)):
        brakk += placed(ID[key], '000034' + SK, f'{x:.4f}', f'{y:.4f}', f'{z:.4f}', math.degrees(mrz), True)
    print(f'  Brakk: in the archway at {bx:.1f}, {by:.1f}, {bz:.1f}, {BRAKK_AT[0]:.0f} from the door; aside at '
          f'{sx:.1f}, {sy:.1f}, {sz:.1f}')

    lanterns = ''
    for key, light, a, b, z, la, lb in LANTERNS:
        x, y = door_xy_of(a, b)
        assert nav_height(market_nav, x, y, z) is None, (key, 'stands on the walkway')
        lx, ly = door_xy_of(la, lb)
        lanterns += placed(ID[key], LANTERN, f'{x:.4f}', f'{y:.4f}', f'{z + 1.0:.4f}', 0, False)
        lanterns += placed(ID[light], LANTERN_LIGHT, f'{lx:.4f}', f'{ly:.4f}', f'{z + LANTERN_LIGHT_UP:.4f}', 0, False)

    # the thug's marker, at the navmesh's height, facing the way a player comes from the Town Hall Square
    ax, ay, az0 = AMBUSH_SPOT
    az = nav_height(market_nav, ax, ay, az0)
    assert az is not None and abs(az - az0) < 10.0, ('the thug\'s spot is off the navmesh', AMBUSH_SPOT, az)
    assert math.dist((ax, ay), (bx, by)) > 1000.0, 'the thug\'s spot inside the archway\'s trigger: the two would race'
    assert math.dist((ax, ay), AMBUSH_FACING) > 900.0, 'the thug\'s scene would start at the load door'
    arz = math.atan2(AMBUSH_FACING[0] - ax, AMBUSH_FACING[1] - ay) % (2 * math.pi)
    ambush = (f'- MutagenObjectType: PlacedObject\n  FormKey: {fk(ID["AmbushMarker"])}\n  MajorRecordFlagsRaw: 1024\n'
              f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: 000034:Skyrim.esm\n'
              f'  Placement:\n    Position: {ax:.4f}, {ay:.4f}, {az:.4f}\n    Rotation: 0, 0, {arz:.6f}\n')
    import phase3_intro
    fwd, right = (math.sin(arz), math.cos(arz)), (math.cos(arz), -math.sin(arz))
    for ref_key, npc_key, (f, r) in THUG_SPOTS:
        tx, ty = ax + f * fwd[0] + r * right[0], ay + f * fwd[1] + r * right[1]
        tz = nav_height(market_nav, tx, ty, az0)
        assert tz is not None, ('a thug off the navmesh', ref_key, tx, ty)
        for i in range(8):
            a = i * math.pi / 4
            assert nav_height(market_nav, tx + 40 * math.cos(a), ty + 40 * math.sin(a), tz, dz=40) is not None, \
                ('a thug at the navmesh\'s edge', ref_key)
        ambush += (f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(ID[ref_key])}\n  MajorRecordFlagsRaw: 3072\n'
                   f'  SkyrimMajorRecordFlags:\n  - 0x400\n  - InitiallyDisabled\n'
                   f'  Base: {fk(phase3_intro.ID[npc_key])}\n'
                   f'  Placement:\n    Position: {tx:.4f}, {ty:.4f}, {tz:.4f}\n    Rotation: 0, 0, {arz:.6f}\n')
    print(f'  Thugs: {len(THUG_SPOTS)} wait at {ax:.1f}, {ay:.1f}, {az:.1f} ({math.dist((ax, ay), (bx, by)):.0f} from '
          f'Brakk)')

    # the Old Marketplace: the mod's own header, the door with its teleport, Brakk, the thugs' spot, the two lanterns
    mh = cell_header(market_text)
    m = re.search(r'Cells[\\/](\d+)[\\/](\d+)[\\/]', market_src)
    group_files(m.group(1), m.group(2))
    write(f'Cells/{m.group(1)}/{m.group(2)}/{fname(MARKET, MARKET_FK)}/RecordData.yaml',
          mh + 'Persistent:\n' + market_door_out + brakk + ambush + 'Temporary:\n' + lanterns)
    print(f'  The Honest Penny: {p["copied"]} objects copied from {penny.SRC} ({len(p["dropped"])} left out), '
          f'FormIDs 0x{COPY_BASE:X}-0x{ids.n - 1:X}')
    return refs, npc_refs, (p_pos, m_pos)


def mark_persistent(block):
    """A temporary copy that a package or script names: made persistent (flag 0x400)."""
    m = re.search(r'^  MajorRecordFlagsRaw: (\d+)$', block, re.M)
    if m:
        block = block.replace(m.group(0), f'  MajorRecordFlagsRaw: {int(m.group(1)) | 0x400}')
    else:
        block = re.sub(r'^(  FormKey: .*\n)', r'\1  MajorRecordFlagsRaw: 1024\n', block, count=1, flags=re.M)
    if '  SkyrimMajorRecordFlags:\n' in block:
        block = block.replace('  SkyrimMajorRecordFlags:\n', '  SkyrimMajorRecordFlags:\n  - 0x400\n', 1)
    else:
        block = re.sub(r'^(  Base: )', '  SkyrimMajorRecordFlags:\n  - 0x400\n' + r'\1', block, count=1, flags=re.M)
    return block


# ---------------------------------------------------------------- quest and dialogue
def cond_member(value):
    return ['- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetInFactionConditionData',
            '    RunOnType: Reference', f'    Reference: {PLAYER_REF}', f'    Faction: {fk(ID["GuildFaction"])}',
            f'  ComparisonValue: {value}']


def cond_global(local, value):
    return ['- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetGlobalValueConditionData',
            f'    Global: {fk(local)}', f'  ComparisonValue: {value}']


def cond_is(npc_key):
    """The speaker is this cast member's placed reference (GetIsReference compares the reference itself). Switched
    from GetIsID on 2026-11-21 on a wrong guess: the 'silent' hideout lines were misnamed .fuz files (tools/03), and
    the actors' bases are our own records, so GetIsID matched too. Either works; this one stays."""
    return ['- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetIsReferenceConditionData',
            f'    Target: {fk(NPC_REF_IDS[npc_key])}', '  ComparisonValue: 1']


def info_yaml(local, edid, texts, conds, flags=(), fragment=None):
    out = [f'FormKey: {fk(local)}', f'EditorID: {edid}']
    if fragment:
        out += ['VirtualMachineAdapter:', '  Scripts:', f'  - Name: {fragment}', '  ScriptFragments:',
                '    MutagenObjectType: ScriptFragments', f'    FileName: {fragment}', '    OnEnd:',
                '      ExtraBindDataVersion: 1', f'      ScriptName: {fragment}', '      FragmentName: Fragment_0']
    out += (['Flags:', '  Flags:'] + [f'  - {f}' for f in flags]) if flags else ['Flags: {}']
    out += ['PreviousDialog: Null', 'FavorLevel: None', 'Responses:']
    for n, text in enumerate(texts, 1):
        out += ['- EmotionValue: 50', f'  ResponseNumber: {n}', '  Unknown2: 0x000000', '  Flags:',
                '  - UseEmotionAnimation', '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English',
                f'    Value: {quoted(text)}', "  ScriptNotes: ''", "  Edits: ''"]
    out += ['Conditions:'] + conds
    return '\n'.join(out)


NPC_NAMES = {'Halfcrown': 'Halfcrown', 'Odo': 'Odo', 'Benno': 'Benno', 'Brakk': 'Brakk', 'Bram': 'Bram', 'Tilda': 'Tilda'}
SHORT = {'Halfcrown': 'Hal', 'Odo': 'Odo', 'Benno': 'Ben', 'Brakk': 'Brk', 'Bram': 'Brm', 'Tilda': 'Til'}


def conditions_for(npc_key, cond_text):
    c = cond_is(npc_key)
    t = (cond_text or '').lower()
    if 'expected' in t:
        # 2026-11-21 (curator): while Ostric's visit or the trial job is on, Odo and the twins had no hello at all
        c += cond_member(0) + cond_global(ID['Appointment'], 1)
    elif 'not a member' in t or 'not invited' in t:
        c += cond_member(0) + cond_global(ID['Appointment'], 0)    # not while Ostric's visit is on
    elif 'member' in t:
        c += cond_member(1)
    if 'before the trial' in t:
        c += cond_global(ID['TrialDone'], 0)
    elif 'after the trial' in t:
        c += cond_global(ID['TrialDone'], 1)
    return c


# Conversations that open up (curator 2026-11-21: "the dialog all needs to flow and make sense, not all options need to
# be present without digging a bit deeper"). opener line -> follow-ups its answer offers (each then offers its
# siblings); a follow-up's branch is not top level (Enderal's own shape, phase3_intro.player_topic). Lines are named
# by their first recording; IDs stay as they were, so no voice file is renamed.
HIDEOUT_FLOWS = {'PH00_BEN_020': ['PH00_BEN_021', 'PH00_BEN_022', 'PH00_BEN_023', 'PH00_BEN_024', 'PH00_BEN_026']}
# Benno's tips: each only while that job is running (1 heirloom, 2 evidence, 3 contract, 4 panic, 5 jail break;
# tools/phase4_jobs.py), so the list holds the ones that help. Since 2026-11-22 several jobs run at once: each tip reads
# its type's PH_JobState<t> (0x8D0-0x8D4, 1 = running; was the one-job PH_JobActive 0x9A7)
TIP_JOB = {'PH00_BEN_030': 1, 'PH00_BEN_031': 2, 'PH00_BEN_032': 3, 'PH00_BEN_033': 4, 'PH00_BEN_034': 5}
JOB_STATE = {t: 0x8CF + t for t in range(1, 6)}


def dialogue(ids):
    rows = [r for r in csv.DictReader(open(LINES, encoding='utf-8-sig')) if r['quest'].startswith('PH00')]
    rows = [r for r in rows if r['kind'] != 'bark' and r['npc'] in NPC_IDS]       # combat barks: phase 5
    quest = fk(ID['Quest'])
    infos = {}            # topic key -> list of (edid, texts, conds, flags, fragment, files)
    order = []
    prompts = {}
    current = None
    for r in rows:
        if r['prompt'] == '(continues)':
            current[1].append(r['text'])
            current[5].append(r['file'])
            continue
        kind = r['kind']
        if kind in ('hello', 'forcegreet'):
            tkey = 'HELLO'
        elif kind == 'bye':
            tkey = 'BYE'
        else:
            tkey = (r['npc'], r['prompt'])
            prompts[tkey] = r['prompt']
        if tkey not in infos:
            infos[tkey] = []
            order.append(tkey)
        frag = 'PH_TIF_Barter' if 'opens trade' in r['condition'] else None
        conds = conditions_for(r['npc'], r['condition'])
        line = r['file'].rsplit('_', 1)[0]
        if line in TIP_JOB:
            conds = conds + cond_global(JOB_STATE[TIP_JOB[line]], 1)
        current = [r['npc'], [r['text']], conds, r['condition'], frag, [r['file']]]
        infos[tkey].append(current)
    line_topic = {}       # first recording's line -> topic key
    for tkey in order:
        if isinstance(tkey, tuple):
            for g in infos[tkey]:
                line_topic.setdefault(g[5][0].rsplit('_', 1)[0], tkey)
    follow = {line_topic[c] for cs in HIDEOUT_FLOWS.values() for c in cs}
    assert all(o in line_topic for o in HIDEOUT_FLOWS) and len(follow) == sum(map(len, HIDEOUT_FLOWS.values())), HIDEOUT_FLOWS
    topic_fk, topic_files = {}, {}
    manifest = []
    for tkey in order:
        group = infos[tkey]
        if tkey in ('HELLO', 'BYE'):
            edid = 'PHHello' if tkey == 'HELLO' else 'PHBye'
            local = ids.take()
            sub, subname = ('Hello', 'HELO') if tkey == 'HELLO' else ('Goodbye', 'GBYE')
            topic = [f'FormKey: {fk(local)}', f'EditorID: {edid}', name_block(edid).rstrip('\n'), f'Quest: {quest}',
                     'Category: Misc', f'Subtype: {sub}', f'SubtypeName: {subname}']
            branch_local = None
        else:
            npc_key, prompt = tkey
            n = sum(1 for k in order[:order.index(tkey)] if isinstance(k, tuple) and k[0] == npc_key) + 1
            edid = f'PH{SHORT[npc_key]}{n:02d}'
            branch_local, local = ids.take(), ids.take()
            write(f'DialogBranches/{fname(edid + "B", fk(branch_local))}.yaml',
                  '\n'.join([f'FormKey: {fk(branch_local)}', f'EditorID: {edid}B', f'Quest: {quest}', 'Category: Player']
                            + (['Flags: []'] if tkey in follow else ['Flags:', '- TopLevel'])
                            + [f'StartingTopic: {fk(local)}']))
            topic_fk[tkey], topic_files[tkey] = fk(local), []
            topic = [f'FormKey: {fk(local)}', f'EditorID: {edid}', name_block(prompt).rstrip('\n'),
                     f'Branch: {fk(branch_local)}', f'Quest: {quest}', 'SubtypeName: CUST']
        tdir = f'DialogTopics/{fname(edid, fk(local))}'
        write(f'{tdir}/RecordData.yaml', '\n'.join(topic))
        # random groups: consecutive infos of one NPC under one condition text
        for i, (npc_key, texts, conds, cond_text, frag, files) in enumerate(group):
            nxt = group[i + 1] if i + 1 < len(group) else None
            same_next = nxt and nxt[0] == npc_key and nxt[3] == cond_text
            prev = group[i - 1] if i else None
            same_prev = prev and prev[0] == npc_key and prev[3] == cond_text
            flags = []
            if same_next or same_prev:
                flags.append('Random')
                if not same_next:
                    flags.append('RandomEnd')
            ilocal = LATE_INFO_IDS[files[0]] if files[0] in LATE_INFO_IDS else ids.take()
            iedid = f'{edid}I{i + 1}'
            ipath = f'{tdir}/Responses/{fname(iedid, fk(ilocal))}.yaml'
            write(ipath, info_yaml(ilocal, iedid, texts, conds, flags, frag))
            if tkey in topic_files:
                topic_files[tkey].append(ipath)
            for n, f in enumerate(files, 1):
                manifest.append({'file': f, 'npc': npc_key, 'quest': 'PH00_Hideout', 'topic': edid,
                                 'info': '%08X' % ilocal, 'response': n, 'text': texts[n - 1]})
    def link(parent, children):
        block = 'LinkTo:\n' + ''.join(f'- {topic_fk[c]}\n' for c in children)
        for path in topic_files[parent]:
            s = read(os.path.join(ESP, path))
            assert 'LinkTo:' not in s and s.count('FavorLevel: None\n') == 1, path
            write(path, s.replace('FavorLevel: None\n', 'FavorLevel: None\n' + block, 1))
    for opener, kids in HIDEOUT_FLOWS.items():
        ks = [line_topic[c] for c in kids]
        link(line_topic[opener], ks)
        for k in ks:
            link(k, [s for s in ks if s != k])
    used = {m['file'] for m in manifest}
    assert set(LATE_INFO_IDS) <= used, ('late lines missing from the sheet', sorted(set(LATE_INFO_IDS) - used))
    assert ids.n <= min(LATE_INFO_IDS.values()), ('the sequential IDs ran into the late ones', hex(ids.n))
    return manifest


def no_spectate(s):
    """Drop ObserveCombatBehavior from a package's interrupt flags. With it, a nearby fight between others (the Penny
    Ring's bouts, real combat since its fifteenth build) pulls the NPC off the package to stand and watch: Ostric and
    Halfcrown got up out of the booth mid-dialogue (curator 2026-12-08). Fog Wood's Dakeyras sit package, same fix."""
    s, n = re.subn(r'^- ObserveCombatBehavior\n', '', s, flags=re.M)
    assert n <= 1 and 'ObserveCombatBehavior' not in s
    return s


def cast_packages():
    """The cast's own copies of Skyrim's default sit (_DefaultSitLinkedRef) and sandbox
    (_DefaultSandboxEditorLocation256) packages, minus ObserveCombatBehavior (no_spectate), so the Penny Ring's bouts
    leave them in their seats."""
    for key, edid, src in (('PkgCastSit', 'PH_CastSit', '_DefaultSitLinkedRef - 0DD723_Skyrim.esm.yaml'),
                           ('PkgCastSandbox', 'PH_CastSandbox', '_DefaultSandboxEditorLocation256 - 09361E_Skyrim.esm.yaml')):
        s = read(os.path.join(BASE, 'Skyrim', 'Packages', src))
        assert 'ObserveCombatBehavior' in s, src
        s = re.sub(r'^FormKey: .*$', f'FormKey: {fk(ID[key])}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
        s = no_spectate(s)
        assert 'HellosToPlayer' in s
        write(f'Packages/{fname(edid, fk(ID[key]))}.yaml', s)


def tilda_package(refs):
    """Tilda works the bar as The False Dog's innkeeper does: Samuu's own package (_00E_UC0_SaamuLeaning10x23) on our
    copy of his marker, all day instead of 10:00-23:00. Enderal's tavern package carries the full interrupt-flag set."""
    s = read(os.path.join(BASE, 'Skyrim', 'Packages', TILDA_PKG_SRC))
    s = re.sub(r'^FormKey: .*$', f'FormKey: {fk(ID["PkgTilda"])}', s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: PH_TildaWork', s, count=1, flags=re.M)
    s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
    s, n = re.subn(r'^(      Reference: )0E5DA5:Skyrim\.esm$', rf'\g<1>{refs["tildalean"]}', s, flags=re.M)
    assert n == 1 and 'HellosToPlayer' in s
    s, n = re.subn(r'^ScheduleHour: 10$', 'ScheduleHour: -1', s, flags=re.M)
    assert n == 1
    s, n = re.subn(r'^ScheduleDurationInMinutes: 780\n', '', s, flags=re.M)
    assert n == 1
    write(f'Packages/{fname("PH_TildaWork", fk(ID["PkgTilda"]))}.yaml', no_spectate(s))


def guard_package():
    """The twins hold their spot: _DefaultHoldPositionEditorLoc128 without Weapon Drawn or the Combat override, with the
    sandbox package's interrupt flags, so they still greet and talk (the bare package has none)."""
    s = read(os.path.join(BASE, 'Skyrim', 'Packages', GUARD_PKG_SRC))
    flags = re.search(r'^InteruptFlags:\n(?:- .*\n)+',
                      read(os.path.join(BASE, 'Skyrim', 'Packages', '_DefaultSandboxEditorLocation256 - 09361E_Skyrim.esm.yaml')),
                      re.M).group(0)
    s = re.sub(r'^FormKey: .*$', f'FormKey: {fk(ID["PkgGuard"])}', s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: PH_GuardStand', s, count=1, flags=re.M)
    s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
    for pat, rep in ((r'^Flags:\n- WeaponDrawn\n', ''), (r'^InterruptOverride: Combat\n', ''),
                     (r'^(Unknown: 130\n)', r'\g<1>' + flags)):
        s, n = re.subn(pat, rep, s, count=1, flags=re.M)
        assert n == 1, pat
    assert 'WeaponDrawn' not in s and 'HellosToPlayer' in s
    write(f'Packages/{fname("PH_GuardStand", fk(ID["PkgGuard"]))}.yaml', no_spectate(s))
    # Brakk steps aside (curator 2026-11-21: in front of the door, "then move to the side once Ostric's dialog with
    # him is finished"), once the player is expected or a member
    conds = ['- MutagenObjectType: ConditionFloat', '  CompareOperator: GreaterThanOrEqualTo', '  Flags:', '  - OR',
             '  Data:', '    MutagenObjectType: GetGlobalValueConditionData', f'    Global: {fk(ID["Appointment"])}',
             '  ComparisonValue: 1'] + cond_member(1)
    write(f'Packages/{fname("PH_BrakkAside", fk(ID["PkgBrakkAside"]))}.yaml',
          no_spectate(hold_at_package(fk(ID['PkgBrakkAside']), 'PH_BrakkAside', fk(ID['BrakkAside']), conds)))
    # and until then he holds in the archway, at a marker instead of PH_GuardStand's "near editor location": a save made
    # when he stood at the drinks stall may still hold that as his editor location
    write(f'Packages/{fname("PH_BrakkFront", fk(ID["PkgBrakkFront"]))}.yaml',
          no_spectate(hold_at_package(fk(ID['PkgBrakkFront']), 'PH_BrakkFront', fk(ID['BrakkFront']), [])))


def hold_at_package(form_key, edid, marker, conds):
    """Walk to `marker` and stay there, while `conds` (YAML condition lines, may be none) hold. Skyrim's
    _DefaultHoldPositionLinkedRef512WithTravel retargeted from a linked ref to the marker and onto the 16-unit
    template (a Travel procedure while more than 16 away, then HoldPosition), at walking speed, no Combat override.
    Ninth round: Brakk's first step-aside copied the guard's plain HoldPosition template, whose only procedure holds the
    actor where he stands, so he never left the door (test 8). Also Ostric's stand in the booth room (phase3_intro)."""
    a = read(os.path.join(BASE, 'Skyrim', 'Packages', '_DefaultHoldPositionLinkedRef512WithTravel - 101C01_Skyrim.esm.yaml'))
    a = re.sub(r'^FormKey: .*$', f'FormKey: {form_key}', a, count=1, flags=re.M)
    a = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', a, count=1, flags=re.M)
    a = re.sub(r'^Version2: .*\n', '', a, flags=re.M)
    for pat, rep in ((r'^InterruptOverride: Combat\n', ''), (r'^PreferredSpeed: Run$', 'PreferredSpeed: Walk'),
                     (r'^PackageTemplate: 02A85F:Skyrim\.esm$', 'PackageTemplate: 0EE526:Skyrim.esm'),   # ...WithTravel16
                     (r'^      Target:\n        MutagenObjectType: LocationKeyword\n      Radius: 512\n',
                      f'      Target:\n        MutagenObjectType: LocationTarget\n        Link: {marker}\n      Radius: 16\n'),
                     (r'^    Target:\n      MutagenObjectType: PackageTargetLinkedReference\n',
                      f'    Target:\n      MutagenObjectType: PackageTargetSpecificReference\n      Reference: {marker}\n')):
        a, n = re.subn(pat, rep, a, count=1, flags=re.M)
        assert n == 1, pat
    assert 'HellosToPlayer' in a and 'LinkedReference' not in a and '\nConditions:' not in a
    return a.rstrip('\n') + '\n' + ('Conditions:\n' + '\n'.join(conds) + '\n' if conds else '')


def quest(refs, npc_refs, stock):
    props = [('PlayerRef', PLAYER_REF), ('GuildFaction', fk(ID['GuildFaction'])), ('GateMarker', refs['gatemarker']),
             ('Appointment', fk(ID['Appointment'])),
             ('FenceChest', refs['fencechest']), ('BarChest', refs['barchest']), ('PennyCell', fk(ID['PennyCell'])),
             # the way in under new names since it moved (2026-12-27): a save keeps an Auto property's value
             ('OldMarketCell', MARKET_FK), ('PennyEntrance', MARKET_DOOR), ('BoothDoor', refs['boothdoor']),
             ('BrakkRef', npc_refs['Brakk']), ('BrakkSpot', fk(ID['BrakkAside']))]
    t = [f'FormKey: {fk(ID["Quest"])}', 'EditorID: PH00_Hideout', 'VirtualMachineAdapter:', '  Scripts:',
         '  - Name: PH_HideoutQuest', '    Properties:']
    for n, o in props:
        t += ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {n}', f'      Object: {o}']
    # the shops' daily restock (2026-11-28): one use-all leveled list per shop (shop_stock), read from the plugin at
    # every restock. The first build passed the stock as Form[]/Int[] properties, which a save keeps: a later stock
    # change (the Penny scroll, the same day) never reached a save that had run it. Those properties are left unfilled
    for name in ('Odo', 'Tilda'):
        t += ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {name}StockList',
              f'      Object: {fk(ID[name + "StockList"])}']
    t += ['    - MutagenObjectType: ScriptStringListProperty', '      Name: ExtraPlugins', '      Data:']
    t += [f'      - {e[1]}' for e in SHOP_EXTRAS]
    for name, col in (('ExtraIds', 2), ('ExtraCounts', 3), ('ExtraShops', 0)):
        t += ['    - MutagenObjectType: ScriptIntListProperty', f'      Name: {name}', '      Data:']
        t += [f'      - {e[col]}' for e in SHOP_EXTRAS]
    t += ['    - MutagenObjectType: ScriptObjectListProperty', '      Name: Cast', '      Objects:']
    for k in CAST:
        t += ["      - Name: ''", f'        Object: {npc_refs[k]}']
    # each cast member's home cell (Brakk's is the Old Marketplace, outside the door), for Migrate()
    t += ['    - MutagenObjectType: ScriptObjectListProperty', '      Name: HomeCells', '      Objects:']
    for k in CAST:
        t += ["      - Name: ''", f'        Object: {MARKET_FK if k == "Brakk" else fk(ID["PennyCell"])}']
    # a start-up stage like the intro's (the first build had none; harmless, and the quest's own tick restarts it
    # if it is ever found stopped)
    t += ["  FileName: ''", name_block('The Pathless Hand').rstrip('\n'), 'Flags:', '- StartGameEnabled', 'Priority: 60',
          'Type: Misc', 'Stages:', '- Index: 0', '  Flags:', '  - StartUpStage']
    write(f'Quests/{fname("PH00_Hideout", fk(ID["Quest"]))}.yaml', '\n'.join(t))


def winning_container(base):
    """A base container as the list has it: EGO's record when EGO overrides it (both shops' are), else FS's/base."""
    for root in (os.path.join(MODS, 'EGO'), os.path.join(BASE, 'EnderalFS'), os.path.join(BASE, 'Skyrim')):
        hits = glob.glob(os.path.join(root, 'Containers', f'* - {base.replace(":", "_")}.yaml'))
        if hits:
            return read(hits[0])
    raise AssertionError(base)


def edid_of(formkey):
    local, plugin = formkey.split(':', 1)
    roots = {'Skyrim.esm': ['Skyrim'], FS: ['EnderalFS']}[plugin]
    hits = [h for r in roots for h in glob.glob(os.path.join(BASE, r, '*', f'* - {local}_{plugin}.yaml'))]
    assert hits, formkey
    return os.path.basename(hits[0]).split(' - ')[0]


def shop_stock(shop_armor, extra=()):
    """Odo's and Tilda's stock (see ODO_STOCK): their containers, and the lists PH_HideoutQuest restocks from daily.
    Returns {'Odo': [(FormKey, count)], 'Tilda': [...]}; every SHOP_EXTRAS form is checked against its serialization."""
    fence = re.findall(r'^    Item: (\S+)\n    Count: (\d+)$', top_block(winning_container(FENCE_CHEST_BASE), 'Items'), re.M)
    books = [(f, int(c)) for f, c in fence if ODO_KEEP.match(edid_of(f))]
    assert len(books) == 12, books                      # Sneak + Lockpicking + Sleight of Hand, four tiers each
    odo = ODO_STOCK + list(extra) + books + [(a, 1) for a in shop_armor]
    bar = re.findall(r'^    Item: (\S+)\n    Count: (\d+)$', top_block(winning_container(BAR_CHEST_BASE), 'Items'), re.M)
    kept = [(f, int(c)) for f, c in bar if not TILDA_DROP.match(edid_of(f))]
    assert len(kept) == len(bar) - 1, 'the powder barrels'
    tilda = kept + TILDA_STOCK
    for shop, plugin, local, count, where in SHOP_EXTRAS:
        hits = glob.glob(os.path.join(REPO, where, '**', f'* - {local:06X}_{plugin}.yaml'), recursive=True)
        assert hits, ('a shop extra is not in its plugin', plugin, hex(local))
    for name, items in (('Odo', odo), ('Tilda', tilda)):
        assert len({f for f, _ in items}) == len(items), (name, 'an item twice')
        key = 'OdoChest' if name == 'Odo' else 'TildaChest'
        src = winning_container(BAR_CHEST_BASE)            # the False Dog's chest: model and bounds
        t = [f'FormKey: {fk(ID[key])}', f'EditorID: PH_Merchant{name}', top_block(src, 'ObjectBounds').rstrip('\n'),
             top_block(src, 'Name').rstrip('\n'), top_block(src, 'Model').rstrip('\n'), 'Items:']
        for f, c in items:
            t += ['- Item:', f'    Item: {f}', f'    Count: {c}']
        write(f'Containers/{fname(f"PH_Merchant{name}", fk(ID[key]))}.yaml', '\n'.join(t))
        # the same stock as a use-all leveled list (every entry, its count), which PH_HideoutQuest adds each day
        lk, edid = fk(ID[name + 'StockList']), f'PH_Stock{name}'
        t = [f'FormKey: {lk}', f'EditorID: {edid}', 'Flags:', '- UseAll', 'Entries:']
        for f, c in items:
            assert 0 < c < 32768, (f, c)
            t += ['- Data:', '    Level: 1', f'    Reference: {f}', f'    Count: {c}']
        write(f'LeveledItems/{fname(edid, lk)}.yaml', '\n'.join(t))
    return {'Odo': odo, 'Tilda': tilda}


# ---------------------------------------------------------------- validation
def defined_forms(extra_cells=()):
    out = set()
    out |= set(re.findall(r'^\s*-? ?FormKey: ([0-9A-F]{6}:\S+?\.es[mp])$', read(cell_file(MARKET_ROOT, MARKET)), re.M))
    for edid in ('CapitalCityBar01', 'CapitalCityGaborsWarenhaus') + tuple(extra_cells):   # placed refs of the cells we touch
        for root in (os.path.join(BASE, 'Skyrim'), os.path.join(BASE, 'EnderalFS')):
            f = cell_file(root, edid)
            if f:
                out |= set(re.findall(r'^\s*-? ?FormKey: ([0-9A-F]{6}:\S+?\.es[mp])$', read(f), re.M))
    for root in [os.path.join(BASE, t) for t in ('Skyrim', 'Update', 'EnderalFS')] + [os.path.join(MODS, 'RAO'), MARKET_ROOT]:
        for f in glob.glob(os.path.join(root, '**', '*.yaml'), recursive=True):
            m = re.search(r' - ([0-9A-F]{6})_(.+?)\.yaml$', os.path.basename(f))
            if m:
                out.add(f'{m.group(1)}:{m.group(2)}')
        for d in glob.glob(os.path.join(root, '**', '* - *_*.es[mp]'), recursive=True):
            m = re.search(r' - ([0-9A-F]{6})_(.+?\.es[mp])$', os.path.basename(d))
            if m:
                out.add(f'{m.group(1)}:{m.group(2)}')
    return out


def check(defined):
    emitted, own = set(), set()
    for f in glob.glob(os.path.join(ESP, '**', '*.yaml'), recursive=True):
        t = read(f)
        emitted |= set(re.findall(r'\b([0-9A-F]{6}:[^\n\'"]+?\.es[mpl])\b', t))
        own |= set(re.findall(r'^\s*-? ?FormKey: ([0-9A-F]{6}:' + re.escape(PLUGIN) + ')$', t, re.M))
    missing = sorted(k for k in emitted if k not in defined and k not in own
                     and k.split(':', 1)[1] in MASTERS + [PLUGIN] and k != PLAYER_REF and k != XMARKER and k != COLLISION
                     and k != f'000802:{FS}')      # FS's NAVI (serialized without a FormKey in reference/base-2.1.4.4)
    foreign = sorted(k for k in emitted if k.split(':', 1)[1] not in MASTERS + [PLUGIN])
    assert not foreign, ('forms from plugins not mastered', foreign[:10])
    assert not missing, ('unresolved FormKeys', missing[:20])
    return len(emitted), len(own)


def write_seq():
    """SEQ/<plugin>.seq: the start-game-enabled quests that own dialogue, as the plugin's own FormIDs (master index =
    number of masters), what xEdit's "Create SEQ File" writes. Skyrim loads such a quest's dialogue from it; the Penny
    Ring (2026-11-30, a new start-game quest in a plugin the save already had) ran its scripts and said nothing."""
    owners = set()
    for f in glob.glob(os.path.join(ESP, 'DialogTopics', '*', 'RecordData.yaml')):
        m = re.search(r'^Quest: ([0-9A-F]{6}):' + re.escape(PLUGIN) + '$', read(f), re.M)
        if m:
            owners.add(int(m.group(1), 16))
    ids = []
    for f in glob.glob(os.path.join(ESP, 'Quests', '*.yaml')):
        t = read(f)
        m = re.search(r'^FormKey: ([0-9A-F]{6}):' + re.escape(PLUGIN) + '$', t, re.M)
        if m and re.search(r'^Flags:\n(?:- .*\n)*- StartGameEnabled$', t, re.M) and int(m.group(1), 16) in owners:
            ids.append(int(m.group(1), 16))
    assert ids, 'no start-game quest with dialogue'
    os.makedirs(os.path.dirname(SEQ), exist_ok=True)
    with open(SEQ, 'wb') as out:
        for i in sorted(ids):
            out.write(struct.pack('<I', (len(MASTERS) << 24) | i))
    print('  SEQ: ' + ', '.join('%03X' % i for i in sorted(ids)))


def main():
    for d in GENERATED:
        shutil.rmtree(os.path.join(ESP, d), ignore_errors=True)
    os.makedirs(ESP, exist_ok=True)
    header()
    refs, npc_refs, arrivals = cells(list(CAST))
    cast_packages()
    tilda_package(refs)
    guard_package()
    factions(refs)
    location()
    globals_()
    sys.path.insert(0, HERE)
    import phase3_intro
    import phase4_jobs
    defined = defined_forms(phase4_jobs.REF_CELLS)
    sets = armor_sets(Ids(ARMOR_BASE, REF_BASE), defined)
    outfits(sets)
    for k in CAST:
        npc(k)
    shop_set(sets['shop'])
    # Odo also sells our own Scroll: Teleport to the Honest Penny (phase 4 writes it), three a day
    quest(refs, npc_refs, shop_stock(sets['shop'], [(fk(phase4_jobs.ID['Scroll']), 3)]))
    manifest = dialogue(Ids(DIALOG_BASE, 0x980))
    manifest += phase3_intro.build(sys.modules[__name__], refs, npc_refs, fk(OUTFIT_IDS['ostric']))
    manifest += phase4_jobs.build(sys.modules[__name__], refs, npc_refs)
    import fightclub
    manifest += fightclub.build(sys.modules[__name__], refs, npc_refs)
    with open(os.path.join(HERE, '..', 'dialogue', 'voice-manifest.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
        f.write('\n')
    n_emitted, n_own = check(defined)
    write_seq()
    print(f'wrote {ESP}')
    print(f'  arrival in the Penny {arrivals[0]}, in the Old Marketplace {arrivals[1]}')
    print(f'  {len(refs) + len(npc_refs)} placed refs, {len(CAST)} NPCs, {len(manifest)} voiced lines wired, '
          f'{n_own} own records, {n_emitted} FormKeys resolved')


if __name__ == '__main__':
    main()
