"""The Ebon Covenant's gear, under records of our own. The mods' plugins stay unticked; only their meshes and
textures are used (Prophecy Armor Sets' pattern):

  * Ebonwraith - Dark Knight Armors and Weapons (Nexus 172689, LeiteUHT): the knights' plate, helmets, weapons and
    shield, the acolytes' tunic and hood, the Ebon Lord's crown;
  * Eclipse Mage Outfit (Nexus 77244): the necromancers' and soulbinders' robes, hood, cloak, gloves, boots and plates.

Ebonwraith's robes, gloves, light boots, crowned hood and mask (the crowned hooded helmet) are Prophecy Armor Sets'
Deathbinder (Necromancy) set and are never used here (curator 2026-11-29: "keep our Prophecy set unique"); nor is
its Hooded Helmet, which is that crowned hood over a helmet (renders, 2026-11-29). The crowned helmet (a plate helmet
under the same spiked crown) is the Ebon Lord's alone.

Stats sit on EGO's ladder (winning values, ArmorBalance's tools/00 scan and EGO's Weapons, 2026-11-29), each piece
at one Enderal tier, so a low-level camp drops the lower pieces only:

  heavy cuirass   Iron 34.3 (t5) / Fine Steel 39.1 (t10) / Starling 44.7 (t19) / Righteous Path 48.4 (t24) /
                  Endralean Plate 52.8 (t30)
  light           Thief (t14): tunic 23.9, hood 13.1, gauntlets 8.4, boots 9.0;
                  Assassin (t22): cuirass 27.0, hood 17.1, gauntlets 12.5, shoes 11.9
  weapons         Starling (t21, unforged): sword 18, dagger 15, war axe 20, mace 22, greatsword 31,
                  battleaxe 33, warhammer 36

The casters' gloves and boots sit between Thief and Assassin (all casters wear them). The soulbinders' shoulder,
arm and leg plates are cosmetic (clothing, no armor, Prophecy Armor Sets' EXTRA_STATS shape): they take biped slots
57/59/60, which no counted piece uses. Ebonwraith's own numbers (plate 46, sword 17) were Skyrim's. The table below is
the only place a stat lives: change it and rerun 01-build-records.py.
"""

# serialized source mods (reference/mods/<dir>) and their plugins; a piece names its mod record by EditorID
MODS = {'Ebonwraith': 'LEITEUHTDarkKnight.esp', 'EclipseMageOutfit': 'Eclipse Mage Outfit.esp'}
MOD = 'Ebonwraith'                         # the weapons' and first-person statics' mod
MOD_PLUGIN = MODS[MOD]

# key: (mod EditorID, in-game name, armor type, slot, armor rating, weight, value)
# type: light / heavy / cloth / extra (cosmetic clothing); slot: body / head / hands / feet / shield / circlet / extra
ARMOR = {
    # --- acolytes: Ebonwraith's tunic and plain hood (not in the Deathbinder set) ---
    'NecroTunic':       ('LEITEArmorDarkKnightTunic', "Acolyte's Tunic", 'light', 'body', 23.9, 7, 78),
    'NecroHood':        ('LEITEDarkKnightHood', "Acolyte's Hood", 'light', 'head', 13.1, 1.5, 50),
    # --- necromancers and soulbinders: the Eclipse Mage Outfit ---
    'EclipseRobes':     ('000EclipseMageRobes', "Necromancer's Robes", 'light', 'body', 27.0, 7, 250),
    'EclipseHood':      ('000EclipseMageHood', "Necromancer's Hood", 'light', 'head', 17.1, 2, 110),
    'EclipseCloak':     ('000EclipseMageCloak', "Soulbinder's Cloak", 'light', 'head', 17.1, 4, 160),
    'EclipseGloves':    ('000EclipseMageGloves', "Necromancer's Gloves", 'light', 'hands', 10.1, 2, 75),
    'EclipseBoots':     ('000EclipseMageBoots', "Necromancer's Boots", 'light', 'feet', 9.3, 3, 65),
    'EclipsePauldron':  ('000EclipseMageShoulderPad', "Soulbinder's Pauldron", 'extra', 'extra', 0, 1, 60),
    'EclipseVambraces': ('000EclipseMageArmPlate', "Soulbinder's Vambraces", 'extra', 'extra', 0, 1, 50),
    'EclipseGreaves':   ('000EclipseMageLegPlate', "Soulbinder's Greaves", 'extra', 'extra', 0, 1, 50),
    # --- death knights: the mod's plate ---
    'DKMail':           ('LEITEArmorDarkKnightMail', 'Death Knight Mail', 'heavy', 'body', 39.1, 26, 98),
    'DKHalfPlate':      ('LEITEArmorDarkKnightPlate', 'Death Knight Half Plate', 'heavy', 'body', 44.7, 35, 400),
    'DKPlate':          ('LEITEArmorDarkKnightLordArmor', 'Death Knight Plate Armor', 'heavy', 'body', 52.8, 40, 350),
    'DKHelmet':         ('LEITEDarkKnightWingedHelmet', 'Death Knight Helmet', 'heavy', 'head', 20.1, 6, 52),
    'DKGreathelm':      ('LEITEDarkKnightGreathelm', 'Death Knight Horned Greathelm', 'heavy', 'head', 24.0, 10, 200),
    'DKCrownedHelmet':  ('LEITECrownedDarkKnightHelmet', 'Death Knight Crowned Helmet', 'heavy', 'head', 28.8, 10, 182),
    'DKGauntlets':      ('LEITEArmorDarkKnightGauntlets', 'Death Knight Gauntlets', 'heavy', 'hands', 18.0, 8, 85),
    'DKGreaves':        ('LEITEArmorDarkKnightBoots', 'Death Knight Greaves', 'heavy', 'feet', 12.6, 9, 58),
    'DKSabatons':       ('LEITEArmorDarkKnightsSabatons', 'Death Knight Sabatons', 'heavy', 'feet', 21.6, 7, 150),
    'DKShield':         ('LEITEArmorDarkKnightShield', 'Death Knight Shield', 'heavy', 'shield', 43.6, 15, 225),
    # --- the Ebon Lord's circlet ---
    'LordCrown':        ('LEITEDarkKnightCrown', 'Crown of the Ebon Lord', 'cloth', 'circlet', 0, 2, 500),
}

# key: (mod EditorID, in-game name, damage, crit damage, value, weight, EGO Starling record whose Speed/Reach/Stagger
#       it takes; None keeps the mod's)
WEAPON = {
    'DKLongsword':  ('DarkKnightLongsword', 'Death Knight Longsword', 18, 13, 180, 12, '_03E_21_Sternlingsschwert'),
    'DKBlade':      ('DarkKnightBlade', 'Death Knight Blade', 17, 12, 170, 11, '_03E_21_Sternlingsschwert'),
    'DKDagger':     ('DarkKnightDagger', 'Death Knight Dagger', 15, 11, 145, 3.5, '_03E_21_Sternlingsdolch'),
    'DKWarAxe':     ('DarkKnightWarAxe', 'Death Knight War Axe', 20, 15, 195, 14, '_03E_21_Sternlingskriegsaxt'),
    'DKMace':       ('DarkKnightMace', 'Death Knight Mace', 22, 16, 205, 16, '_03E_21_Sternlingsstreitkolben'),
    'DKGreatsword': ('DarkKnightGreatsword', 'Death Knight Greatsword', 31, 15, 345, 19, '_03E_21_Sternlingsgrossschwert'),
    'DKClaymore':   ('DarkKnightClaymore', 'Death Knight Claymore', 31, 15, 345, 20, '_03E_21_Sternlingsgrossschwert'),
    'DKPike':       ('DarkKnightPike', 'Death Knight Pike', 30, 15, 340, 19, None),
    'DKHalberd':    ('DarkKnightHalberd', 'Death Knight Halberd', 33, 16, 375, 23, None),
    'DKWarhammer':  ('DarkKnightWarhammer', 'Death Knight Warhammer', 36, 18, 395, 27, '_03E_21_Sternlingskriegshammer'),
    'DKGreatMace':  ('DarkKnightGreatMace', 'Death Knight Great Mace', 36, 18, 395, 27, '_03E_21_Sternlingskriegshammer'),
}
