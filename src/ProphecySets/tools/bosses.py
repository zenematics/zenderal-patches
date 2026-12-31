"""Which unique endgame boss drops each Prophecy armor set (curator 2026-12-07: "put all the armors on unique endgame
bosses instead of just laying around"; until then each set lay on a dungeon floor, placed by the retired
02-place-sets.py, and the light variants were about to get dungeons of their own).

Picked from the 91 ActorTypeBoss NPCs (Enemy Threat's list, src/EnemyThreat/tools/_npcs.py) at level 35 and up whose
base record
  * is placed exactly once in Skyrim.esm + Forgotten Stories (a death item rides on the base record: every placed
    copy would drop the set) and is no other NPC's template,
  * wins with EGO's record (00-scan-bosses.py checks the live load order): no Zenderal plugin owns it (Flintlock
    Overhaul, UCR x EGO and Unresolved References Cleanup own nine of the others; Sting and Rise owns Princess
    Aisolon 1003C5 and Caldera the Dragon 127B47 for their own drops: one owner per record),
  * can die: the four bounty targets carry Essential in EGO's 2.0-era record (2.1's own is Protected), which the
    bounty target script `_00E_NQ_Bounty01_TargetScript` clears with SetEssential(false) when the quest enables them,
  * is no quest-spawned or scripted kill (Ryneus, the Avatar, the Ishyian ghost left out).
Matched to a set by class and place. '<set>.light' is the set's light variant on a boss of its own. Read by
00-scan-bosses.py and 02-boss-loot.py.
"""

BOSSES = {
    # Faith, heavy (Knight of the Path plate and its shield): a draugr warrior below the Destroyed Abbey
    'LightbornPenitent': dict(npc='144815:Skyrim.esm', name='Archivist', level=45,
                              where='Destroyed Abbey, Basement'),
    # Faith, light (Lifesworn's penitent robes): a Sister, block master, in a desert crypt (bounty, Forgotten Stories)
    'LightbornPenitent.light': dict(npc='01C6B4:Enderal - Forgotten Stories.esm', name='Sister Celea', level=35,
                                    where="Duneville's Crypt (bounty)"),
    # Glory: an expedition's leader
    'BannerBearer': dict(npc='036A1D:Skyrim.esm', name='Expedition Leader Melren', level=65,
                         where='Old Iniath, Glacial Pass'),
    # Rage, heavy (Wild Boar Hunter): the barbarian of the Undercity's tar pit (bounty)
    'Bloodsworn': dict(npc='14F5A3:Skyrim.esm', name='Ralaf Crocco', level=45, where='Undercity, Tarpit (bounty)'),
    # Rage, light (Gorm): the giant that hunts men, its victims' furs (bounty, Forgotten Stories)
    'Bloodsworn.light': dict(npc='01C6B6:Enderal - Forgotten Stories.esm', name='The Manhunter', level=40,
                             where='Vyn (bounty)'),
    # Firearms: the boss of the powder mine where the set lay until now
    'PowderDuelist': dict(npc='13F2E8:Skyrim.esm', name='Malgor', level=40, where='Powder Mines, Sulfur Stillhouse'),
    # Arcane Archery: an elven mage in the wilds (bounty)
    'StarseerRanger': dict(npc='1497FC:Skyrim.esm', name='Poldir', level=40, where='Hermit Cave (bounty)'),
    # Druidic: Goldenforst's own
    'Grovewarden': dict(npc='1357BD:Skyrim.esm', name='Esartira', level=35,
                        where="Goldenforst, Princess Dal'Marak's Grave"),
    # Shadow
    'Veilwalker': dict(npc='148756:Skyrim.esm', name='Urtas', level=55, where='Thalgard, Myrad Hall'),
    # Martial Arts
    'DustPitBrawler': dict(npc='13B902:Skyrim.esm', name='Mogar Bitterstone', level=40, where='Kynea Grotto'),
    # Sorcery: a high elf conjurer
    'Eclipse': dict(npc='0211C0:Skyrim.esm', name='Bordam', level=60, where="Vyn, the north-west coast"),
    # Gadgets: a Nehrimese scientist
    'StarlingTinker': dict(npc='1501A2:Skyrim.esm', name='Nehrimese Scientist', level=55,
                           where="Old Hatolis, Ice King's Hall"),
    # Necromancy: a necromancer
    'Deathbinder': dict(npc='03D7D0:Skyrim.esm', name='The Experimenter', level=60, where='Fortress Rockwatch'),
    # the Vanguard (outside the trees): the strongest boss in the list
    'Vanguard': dict(npc='03D822:Skyrim.esm', name='The Colossus', level=70, where='Vyn, a north-west summit'),
}
