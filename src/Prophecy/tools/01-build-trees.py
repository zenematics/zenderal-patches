"""Build the four Prophecy perk trees (Faith, Sharpshooter, Gadgets, Martial Arts).

Regenerates, from the serialized source mods in reference/mods/:
  ProphecyESP/{Perks,Spells,MagicEffects,...}/   every record a picked perk needs, renumbered into
                                                  Zenderal - Prophecy.esp (block 0x810+)
  Scripts/compiled/*.pex                          the source mods' compiled scripts those records use
  assets/                                         meshes/textures those records use (from the BSAs)
  csf/Prophecy.json                               the Custom Skills Framework menu: 4 trees, 5 nodes each

Sources (both allow modification/redistribution with credit; see arch-docs/ordinator/README.md):
  Ordinator - Perks of Skyrim (Enai Siaion)  reference/mods/Ordinator, raw BSA in reference/mods/_raw/Ordinator
  Subclasses of Skyrim 2 (Darenii)            reference/mods/SubclassesOfSkyrim, raw in reference/mods/_raw/SubclassesOfSkyrim

Rules the copy follows (asserted, the script fails loudly otherwise):
  * a reference to a copied record is repointed to its new FormKey;
  * a reference to a source PERK we did not pick is repointed to ZP_Prophecy_Never (never owned), so every
    "has perk X" condition on an unpicked perk evaluates exactly as it would for a player who lacks it;
  * any other reference into a source plugin, or to a base-game form Enderal does not define, is an error.
Never hand-edit what this script writes - edit the SPEC below and re-run, then 02 (fever tax) is folded in here.
"""
import os, re, sys, json, glob, shutil, struct, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
from _closure import index, FK
import _bsa

PATCH = os.path.join(REPO, 'src', 'Prophecy')
ESP = os.path.join(PATCH, 'ProphecyESP')
MOD = 'Zenderal - Prophecy.esp'
ORD = 'Ordinator - Perks of Skyrim.esp'
SOS = 'SubclassesOfSkyrim.esp'
REF = os.path.join(REPO, 'reference')
SRC = {ORD: os.path.join(REF, 'mods', 'Ordinator'), SOS: os.path.join(REF, 'mods', 'SubclassesOfSkyrim')}
RAW = {ORD: os.path.join(REF, 'mods', '_raw', 'Ordinator'), SOS: os.path.join(REF, 'mods', '_raw', 'SubclassesOfSkyrim')}
BSAS = {ORD: ['Ordinator - Perks of Skyrim.bsa', 'Ordinator - Perks of Skyrim - Textures.bsa'], SOS: ['SubclassesOfSkyrim.bsa']}

FIRST_ID = 0x810                   # 0x800-0x807 are the prototype's hand-written records
NEVER = f'000808:{MOD}'            # ZP_Prophecy_Never            # ZP_Prophecy_Never, written below
FEVER = '11A4B6:Skyrim.esm'        # _00E_IncreaseArcaneFeverFFSelf - Enderal's healing-magic tax
WEAPTYPEBOW = '01E715:Skyrim.esm'  # muskets carry it (arch-docs/patches/MusketHandling.md)
FIRE_ENCH = '04605A:Skyrim.esm'    # EnchFireDamageFFContact

o = lambda h: f'{h}:{ORD}'
s = lambda h: f'{h}:{SOS}'

# Smokescreen also turns the player invisible on cast (curator 2026-10-23). Enderal's plain InvisibillityFFSelf
# 01EA6A (no script; attacking or activating ends it), not Spectral Veil's _00E_A1_InvisibilityME 067239, whose
# script SETS base Sneak +75 and writes the old value back: overlapping the player's own Spectral Veil could leave
# Sneak permanently changed. 10 s = Spectral Veil's first rank.
SMOKE_INVISIBLE = '01EA6A:Skyrim.esm'
SMOKE_INVISIBLE_SECONDS = 10

# Arcane Archery's numbers (curator 2026-10-23; Ice Shot first followed Flame Shot's middle tier: 14 s, 110 s recovery;
# after play: no time limit (IceSeconds = a day: the arrows stay until fired), no cooldown, a 50 Magicka cost;
# No Distractions casts the list's own Spell Ward (Rank II) - SPELL_WARD_RANK2)
# Ice Shot is a talent (a shout) with Flame Shot's cooldown since 2026-10-28 (curator): IceCooldown = EGO's Fire Arrow
# RecoveryTime (110, all ranks), and no Magicka cost - the 50 Magicka replaced the first build's cooldown on 2026-10-23
ARC = {'ElementDamage': 10, 'IceArrows': 3, 'IceSeconds': 1, 'IceMagicka': 0, 'IceCooldown': 110, 'IceDamage': 25,
       'FreezeSeconds': 8, 'OwlDrain': 10, 'OwlRegen': 2, 'OwlActive': 10, 'OwlCooldown': 20}
# Necromancy's numbers (curator's design 2026-10-23; the balance is ours). A Willing Sacrifice deals half the summon's
# base Health - SureAI's own Corpse Explosion rule (_00E_FS_Entropy_CorpseExplosionSC) - to each enemy within
# 300 units (14 ft; Enderal's Fireball is 12 ft), with a 15 s cooldown so it cannot be chained with Revive.
# Legion: 5 minutes, 80 + 8 Health per player level. Dark Effigy prices like Triumvirate's Create Earth Totem (76, 60 s).
NEC = {'FeverStep': 25, 'EffigyCost': 100, 'EffigySeconds': 60, 'EffigyHeal': 2, 'EffigyArmor': 250, 'EffigyRadius': 512,
       'SacrificeRadius': 300, 'SacrificeFraction': 0.5, 'SacrificeCooldown': 15, 'DeadMagicka': 50,
       'LegionFever': 50, 'LegionSeconds': 300, 'LegionHealth': 80, 'LegionHealthPerLevel': 8}
# Rage (curator 2026-10-27). Seconds are wall-clock seconds of unpaused game, counted by ZenProphecyRage.dll.
RAGE = {'Max': 10, 'MaxUntempered': 15, 'DamagePerStack': 2, 'FadeAfter': 6, 'FadeEvery': 3, 'CombatGrace': 3,
        'SprintGrace': 1.0, 'HitDedupe': 0.25, 'SwingWindow': 0.5, 'WhiffDelay': 0.45, 'VehemenceSeconds': 15,
        # the meter (Oxygen Meter 2's movie, our menu): where the casting bar sits, between the compass and the health bar
        # (curator 2026-10-27) - Casting Bar 4.0's CenterSlot fPositionY 90.7 and fScale 56 (Aspect Layout's CastingBar.ini);
        # X 50 is the screen's centre line in Oxygen Meter's movie. Bold orange-red (curator)
        'Meter': {'x': 50.0, 'y': 90.7, 'rotation': 0.0, 'xscale': 56.0, 'yscale': 56.0,
                  'barColour': 'E8400C', 'flashColour': 'FF2A00',
                  'followCastingBar': True,
                  # the health bar's width and centre (curator's screenshot 2026-10-27: the bar was 215 of the
                  # health bar's 265 px, centred 18 px left): xscale 56 -> 69, centre +0.9% of the stage width
                  'width': 63.0, 'xOffset': 0.1},   # in game (curator's screenshots): 69 too wide, 63 matches; +0.9 and 0.55 sat right of it   # the DLL reads Casting Bar's live CastingBar.ini (centre slot, spell scale) - x/y above are the fallback
        # costs doubled-ish (curator 2026-10-28: "so you can't just spam them"; was 5/3/3/5/3/3): a full 10-stack bar
        # buys one big action (sprint/standing) or one small one with a few stacks left
        'Cost': {'Heavenfall': 8, 'Shadow Carve': 6, 'Dark Deluge': 6, 'Shadowbringer': 8, 'Bloodletter': 6, 'Soulrender': 6}}
# Shadow's Darkness (curator 2026-10-28): a meter that fills in darkness and pays for the Shadow talents' spells instead
# of Mana (ZenProphecyDarkness.dll, src/Prophecy/darkness). Fill steps use Gather Shadows' own light thresholds
# (TVR_Shadows_Global_GatherShadows_Threshold_1-3: 60/40/20, the light level behind the sneak eye): darker fills faster.
# Above the last step it drains. Nightfall costs the full meter ('full').
# 2026-10-28 (curator): daytime shade outdoors filled nothing at 60, so a fourth, slower step up to 90 (the log showed
# 137 in open light); the DLL logs the light level every 5 s for the next tuning.
DARKNESS = {'Max': 10, 'Fill': [(20, 1.0), (40, 1.5), (60, 2.0), (90, 3.0)], 'VeilMult': 2.0, 'DrainEvery': 4.0,
            'Cost': {'shd1': 3, 'shd2': 4, 'shd3': 'full', 'shd4': 3, 'shd5': 'full', 'shd7': 2},   # shd3: the spell is retired (2026-11-16), its entry only guards a save that still holds it
            # the meter: Rage's (Oxygen Meter 2's movie, our own menu), dark navy / purple (curator 2026-10-28; bar #4E5180, was 2A1A5E). Rage
            # follows the casting bar's slot (90.7% in Vel'dun's bottom HUD); this sits just below the Stamina / Mana
            # bars (curator's screenshots: -2.5 sat on the compass, 2.8 on the Stamina / Mana bars, 4.0 a little high and wide)
            'Meter': {'x': 50.0, 'y': 90.7, 'rotation': 0.0, 'xscale': 56.0, 'yscale': 56.0,
                      'barColour': '4E5180', 'flashColour': '6B48C8', 'followCastingBar': True,
                      'width': 60.0, 'xOffset': 0.1, 'yOffset': 4.8}}
# Nightblade on Darkness (curator 2026-10-28: "scale its damage on the Darkness meter instead of Mana"). Triumvirate's
# proc (TVR_Shadow_Spell_Nightblade_Proc 335B4F, cast by TVR_BlinkStrikes_Script on each power attack) deals a flat 45
# and its 335B52 effect takes 50% of the CASTER's current Magicka (TVR_PercentageDamage_Script: akCaster) - the "50% of
# your Magicka into damage" of its text, though the damage never read it. The Mana drain is removed (2026-10-30) and
# the DLL spends Fraction of the Darkness (rounded up) on each proc hit, adding PerPoint magic damage per point spent.
# 2026-11-15 (a tester: 70-100 a dash, spammable with a dodge back, "the weapon you use almost irrelevant"; curator:
# "it should cost an entire darkness meter to use Nightblade at the very least"): the cast costs the full meter
# (DARKNESS Cost 'full', like Nightfall) and each dash spends ALL the Darkness, so a dash is worth what was gathered
# since the last one and a spammed dash is the base 45. Same day, curator: "remove the damage from nightblade all
# together": the proc's 45 is 0 (its damage effect stays for the hit look) and the DLL's Darkness damage is off
# (records nbspell/nbme kept, unused). Nightblade is the dash alone - and (curator, same day: "instead you regain
# some darkness if you successfuly kill the enemy you dash to") a kill by the player of the enemy last dashed to,
# within Window seconds of the dash, gives Refund Darkness back (Darkness DLL 1.4.0, TESDeathEvent).
# 2026-11-16 (curator: "to confirm: Nightblade 1 dash costs all Darkness"): EVERY dash spends Fraction (all) of the
# Darkness whether or not the damage is on (Darkness DLL 1.4.1); the cast still costs the full meter.
# Same day, curator ("no I don't want this" to free dashes on an empty meter): A DASH NEEDS A FULL METER. Every effect
# of the proc 335B4F (the four Blink dashes, the marker, the 0-damage effect) carries GetGlobalValue ZP_Darkness >=
# Max, so below a full meter a power attack is a plain power attack, and the DLL (1.4.2) spends only on a hit it sees
# with a full meter (FullOnly). The DLL keeps the global in step with the meter (Publish).
NIGHTBLADE = {'Fraction': 1.0, 'PerPoint': 0, 'Damage': False, 'Refund': 3, 'Window': 8.0, 'FullOnly': True}
# 2026-11-16 (curator: "have nightblade activate on a power attack with full darkness, no cast of the spell"): the
# talent no longer grants Triumvirate's spell. Its perk carries a constant ability (NIGHTBLADE_ABILITY_RECORDS) whose
# effect is our copy of the 60 s buff 335B49 - the same TVR_BlinkStrikes_Script, which listens for the power attack
# and casts the (full-meter-gated) proc - without the buff's art, sounds and keyword dispel. The old spell is taken off
# existing saves by the Darkness DLL (1.5.0, 'retiredSpells') at every load.
NIGHTBLADE_ABILITY_FIRST_ID = 0xB79
NIGHTBLADE_ABILITY_RECORDS = ('nbab', 'nbabme')
# 2026-11-16 (curator: "I still want the effects and sounds to play on dash"): the buff's look went with the spell, so
# the Darkness DLL (1.5.1) plays it on each full-meter dash instead - Triumvirate's Rift buff art on the player for
# DashArtSeconds and the buff's release sound at the player (the proc's own Blink arts and hit sounds still play).
NIGHTBLADE_DASH_FX = {'Art': '2FDF74', 'ArtSeconds': 2.0, 'Sound': '000D66'}   # TVR_Rift_Art_Buff, TVR_Shadow_Descriptor_Release
ORBIT_SHIELD = {'Hits': 2, 'Fraction': 0.5}   # Orbit Ward's shield (2026-11-14): hits mitigated per cast, share taken off each (ORBIT_SHIELD_RECORDS)
# Starling Power Armor (2026-11-15; curator: the Centurion Armor renamed, and "add Shock Nova to the left Power attack
# and Chain Lightning on hit to the Right power attacks ... only when piloting it, when its just following you around
# it just does standard attacks and steam"). One new record: a global the control script raises for a right-arm power
# swing and ZenProphecyRage.dll (1.9.0) reads on the hit that swing lands (Dragon's Breath's chain lightning cast from
# the player at the enemy struck, once per swing, then the global is cleared). The left arm's power swing places Flow
# State's Shock Nova explosion (0x93D) at the armor. The companion by itself keeps EGO's Starling Centurion attacks and
# steam breath. The gold look is tools/09 (textures + the mesh's texture paths). Append LAST
CENTURION_ARM_ID = 0xB78
# Draining Shroud builds Darkness (curator 2026-10-30: "let draining shroud slowly build up darkness like an absorb from
# enemies"): the DLL counts its cloak proc's absorb ticks (about one per enemy per second), a point per TicksPerPoint
SHROUD_DARKNESS = {'TicksPerPoint': 4}
# Dragon's Breath (curator 2026-10-28): every Every-th unarmed hit, ZenProphecyRage.dll casts one of three elemental
# cones at the target - Hissing Dragon's fire/frost/shock procs, reaching Range units (~5 m) instead of 128
DRAGONS_BREATH = {'Every': 7, 'Damage': 60}
# Centurion Armor (Gadgets' second capstone, curator 2026-11-13): Ashihito Power Armor's (Nexus 50659, ashihito; assets
# usable with credit) boardable Steam Centurion as a Prophecy power. The mod's plugin never loads in Enderal (Skyrim
# cells, Tamriel = MQP01Home, NAVI 012FB4, DLC masters); its Centurion closure is copied here under our IDs with the
# three scripts rewritten (ZP_Centurion*). Duration / cooldown = the mod's defaults.
CENTURION = {'Duration': 180, 'Cooldown': 0}   # Cooldown 300 -> 0 and RebuildCost (30 Spare Parts) gone with the Gadget Battery (curator 2026-12-11);
                                                # Duration is only the ride's fallback now: a ride lasts what is left of the armor's uptime
# The armor's melee (curator 2026-12-11: "increase the melee damage it does by 100% it feels too weak currently for a
# capstone", "add melee shockwaves similar to the martial arts tree"): every attack's DamageMult on the armor race x2
# (the player piloting it and the companion both fight on that race), and ZenProphecyRage.dll 1.41.0 casts a
# hostile-only copy of Hissing Dragon's lightning cone (its effect 0x874, Magnitude = Shockwave) from the armor at the
# enemy each swing that lands (SwingSeconds apart at most). The shockwave's damage is mine (the armor's nova/chain 40).
CENTURION_MELEE = {'DamageMult': 2.0, 'Shockwave': 40, 'SwingSeconds': 0.5}
HISSING_SHOCK = (0x873, 0x874)        # ZP_ORD_Lia_HissingDragon_Spell_Proc_Shock / _Effect_Proc_Shock (asserted below)
# The Gadget Battery (curator 2026-12-11; ZP_GadgetBattery): gadget -> (cost in % of a full battery, uptime in seconds;
# 0 = until tripped). Every gadget needs a FULL battery and spends its cost the moment it is used; the battery starts
# recharging at once (curator, same day: "the charge mechanic should start as soon as you use a skill" - until then the
# cost drained over the uptime and recharging waited for it). The droid and the armor come apart when their uptime is
# up (the battery's timers); the turret and Smokescreen end with their own effects. The ids are ZP_GadgetBattery's
# kTripwire..kArmor.
BATTERY = {'RechargeSeconds': 180, 'MaxWires': 5,
           'Tripwire': (25, 0), 'Smokescreen': (50, 30), 'Turret': (100, 30), 'Droid': (100, 300), 'Armor': (100, 300)}
GADGET_IDS = {'Tripwire': 1, 'Smokescreen': 2, 'Turret': 3, 'Droid': 4, 'Armor': 5, 'Mines': 6, 'Cryo': 7}
BATTERY.update({'Mines': (25, 0), 'Cryo': (25, 0)})   # 25% a mine / a grenade, usable from 25% charge like the tripwire (curator, later 2026-12-11; the first
                                                       # build wanted a full battery for 3 mines / one grenade). ZP_GadgetBattery.TryUse: a cost under 100 needs its share
QUARTER_GADGETS = ('Tripwire', 'Mines', 'Cryo')
assert all(BATTERY[g][0] == 25 for g in QUARTER_GADGETS)
# Lightning kills charge the battery (curator, later 2026-12-11): a kill within LIGHTNING_KILL['Window'] s of the player's lightning hit
# (effects resisted by Shock; Clockwork Thunder's rifle and every form of its plugin) adds LIGHTNING_KILL['PerKill'] % (Rage DLL 1.42.0)
LIGHTNING_KILL = {'PerKill': 5, 'Window': 3.0, 'Forms': [('Zenderal - Clockwork Thunder.esp', '000800')], 'Plugins': ['Zenderal - Clockwork Thunder.esp']}
# Lightning hits charge it too (curator 2026-12-26: "lets have Lightning damage hits also charge a small % of battery"; Rage DLL
# 1.43.0): PerHit % for every enemy a lightning hit lands on, the same lightning as above. One enemy counts once per HitGap s (a
# weapon's blow and its enchantment are two hit events), a channelled spell once per StreamGap s. The numbers are mine
LIGHTNING_HIT = {'PerHit': 1, 'HitGap': 0.25, 'StreamGap': 1.0}
# Landmines + Cryo Grenade (Artificer, off Explosive Tripwire; curator 2026-12-11; write_gadget_mines, ZP_Landmine*/ZP_Cryo* scripts):
# mines are thrown like the Utility Droid and arm where they land, up to MaxMines at once; an enemy within TriggerRadius sets one
# off: Explosive Tripwire's blast + Seismic Stomp's bleed on everyone caught, a knockdown for enemies no higher than the player's
# level. The grenade's burst freezes enemies below the player's level (Ice Shot's freeze; any player hit shatters), the rest take frost.
# DamagePerLevel (curator 2026-12-26: "landmine still seems pretty weak, its damage needs scaling up"): the blast's flat 40
# (TRIPWIRE_DAMAGE, shared with the tripwire) was 8% of an ordinary enemy's Health at level 30 (EGO's NPCs: median ~200 at
# 10-19, ~440 at 20-29, ~530 at 30-39, ~925 at 40-49); 40 + 6 a level = 100 at 10, 226 at 31, 340 at 50, with the bleed's 50
# about half an ordinary enemy of the player's level. The tripwire's blast gets the same (spell 0xBF7, ZP_TripwireBlastEffect;
# curator, same night: "Scale both"). The Cryo Grenade scaled for an hour (25 + 3 a level) and killed the goblins it should have
# frozen: "should not do much damage, only freeze lesser enemies (never bosses)", so its frost is a flat 25 again
MINES = {'MaxMines': 3, 'TriggerRadius': 192.0, 'BlastRadius': 300.0, 'ArmSeconds': 1.0, 'KnockForce': 4.0, 'Poll': 0.4, 'DamagePerLevel': 6.0}
CRYO = {'Radius': 250.0, 'FreezeSeconds': 6, 'FrostDamage': 25, 'ArmDelay': 0.5}
# Both strip a resistance (curator 2026-12-26): a landmine's blast takes 50 points of Magic Resistance off everyone caught for
# 120 s; the grenade's frost takes 25 points of Shock Resistance off everyone it touches, frozen or not, for the same 120 s
# (ValueModifier effects on their own spells; the mine casts its spell beside the bleed, the grenade's freeze spell carries its effect)
# The grenade's effect also halves the target's armor for as long (curator, same night: "it also should prime enemies by reducing
# armor and lightning resistance"): ZP_CryoSunderEffect on the same effect, Smite's sunder's half
SUNDER = {'MineMagicResist': 50, 'MineSeconds': 120, 'CryoShockResist': 25, 'CryoSeconds': 120, 'CryoArmor': 0.5}
FEET = lambda units: int(round(units / 21.3))   # game units -> feet for the talent texts
MINES_DAMAGE_TEXT = f'40 damage plus {MINES["DamagePerLevel"]:g} for each of your levels'   # 40 = TRIPWIRE_DAMAGE, asserted in write_gadget_mines; the tripwire's too
CRYO_SUNDER_TEXT = f'half their armor and {SUNDER["CryoShockResist"]}% Shock Resistance for {SUNDER["CryoSeconds"]} seconds'
assert SUNDER['CryoArmor'] == 0.5, 'the texts say half'
TRIPWIRE_PLACE_SECONDS = 8      # the placing effect only needs to outlive ORD_SpawnDelay (5 s); the wire stays until tripped
# The Utility Droid's two talents (curator 2026-12-11; ZP_UtilityDroidEffect): Juggernaut Chassis "big health" tank,
# Silent Mender the undetected healer. Scale/Health/heal multipliers are the script's properties. The Juggernaut is 3x
# the size and, in combat, bursts in Flow State's Shock Nova (0x93D, JUG_NOVA_ID) when an enemy is within NovaRadius
# and hurls Twin Effigies' chain lightning (EFFIGY_CHAIN_ID) at its foe (curator, same day); both records only harm
# actors hostile to the player, both deal FLOW_NOVA['Damage'] (ShockDamage, asserted).
TIMES = {2: 'twice', 3: 'three times', 4: 'four times'}     # the talent texts' words for a multiplier
DROID_VARIANT = {'JuggernautScale': 3.0, 'JuggernautHealthMult': 3.0, 'JuggernautArmor': 150, 'JuggernautResistShock': 50,
                 'JuggernautCloak': 12.5, 'JuggernautCloakDamage': 12, 'SilentHealMult': 2.0,
                 'VariantHealInterval': 2,   # both talents heal every 2 s instead of the plain droid's DROID HealInterval 4 (curator 2026-12-11: "increase the frequency of the heal")
                 'NovaEvery': 10, 'NovaRadius': 300.0, 'ChainEvery': 6, 'ChainRange': 2000.0, 'ShockDamage': 40}
JUG_NOVA_ID = 0x93D                  # Flow State's Shock Nova explosion (FLOW_NOVA_RECORDS 'novaexp', asserted in main)
SHADE_VEIL_DETECT = 50   # Shade Veil: ModDetectionSneakSkill Add, SureAI's "percent" (Infiltrator: Devious 15)
NIGHTFALL_FEVER = 50     # Shadow's capstone power: Arcane Fever per use; refused at this much or more (as Wrath)
# Druid's numbers (curator 2026-10-27). Force of Nature's 60 s are Triumvirate's own (its spell 28E6EB); the familiars
# last FamiliarSeconds unless the form ends first.
TWISTER_COST = 97       # Abyssal Wind's Twister (tier 75, FireAndForget) on EGO's ladder: 409 Mana on Skyrim's scale
# 2026-12-27 (curator): the old Twister split in two (write_tornado). Twister = a cone of small twisters; Tornado = one large
# twister that hunts the nearest enemy, empowered by the player's fire / frost / shock casts at it.
TWISTER_CONE_COST = 53          # the ladder's apprentice rung (53.5): Twister hangs off the tree's first node
TORNADO_COST = TWISTER_COST     # the old Twister's expert rung
TWISTER_CONE = {'Gusts': 1, 'Spread': 14.0, 'Damage': 25, 'Force': 3.0, 'Range': 1100, 'Speed': 1000}   # gusts (ONE since 18:05, curator: "just 1 (smaller than what we have now)"; tools/17 GUST_SCALE 0.08), degrees apart, physical, PushActorAway, units
TORNADO = {'Seconds': 12, 'Damage': 12, 'Element': 12, 'Burn': (4, 4), 'Slow': (30, 4),   # per 0.5 s tick: physical, + the element's; fire's burn /s x s; frost's slow % x s
           'Radius': 190.0, 'Speed': 350.0, 'Seek': 2500.0, 'KnockEvery': 3.0, 'Lift': 90.0, 'Scale': 0.6}
# 20:45 (curator: "these new druid spells should scale with Elementalism"): Enderal's spells scale only through the Elementalist
# perks, whose ModSpellMagnitude entries key on MagicDamageFire/Frost/Shock (069D0B/069D0E/069D10) and whose cost entries key on
# the spell's HalfCostPerk tier (SpellHasCastingPerk DestructionNovice00..Master100). Wind damage is physical, so the Gust node's
# perk carries its own entry: every wind spell (keyword windkw) x (1 + WIND_SCALING x Elementalism), and each spell names its
# tier's half-cost perk so Elemental Apprentice / Adept / Expert / Unleashed Might discount it like any other elemental spell
WIND_SCALING = 0.005            # +0.5% magnitude per Elementalism point: +12% at Twister's 25, +50% at 100
HALF_COST = {'novice': '0F2CA8:Skyrim.esm', 'apprentice': '0C44BF:Skyrim.esm', 'adept': '0C44C0:Skyrim.esm', 'expert': '0C44C1:Skyrim.esm', 'master': '0C44C2:Skyrim.esm'}
GUST_COST = 8                   # Gust (curator 18:45): the novice channel rung, EGO's _01E_FlameBite (8 Mana/s, 4.6 fire/s, 0.75 s charge)
GUST = {'Damage': 5, 'Every': 5.0, 'Chance': 50, 'Magnitude': 0.5, 'Range': 900}   # physical /s; a stagger roll every Every s at Chance %, staggerMagnitude; stream range
STORM_COST = 124                # the master rung: the line's third spell (curator 18:10)
STORM = {'Seconds': 40, 'Bolt': 35, 'Radius': 1100.0, 'Every': 1.5, 'Scale': 1.0, 'Height': 330.0}   # 19:25: tools/18 draws the cloud itself at scale 1, Height over the feet (curator: "right above the players head, not in the sky"); strike radius 1800 -> 1100   # Storm Cloud: life (20 -> 40, curator 2026-12-30 "double its duration"), shock a bolt (+ half as Mana), strike radius round the player, seconds a strike, the cloud mesh's ref scale
# Drowning Orb (Water Globe) drains OrbDrain Mana per second from each enemy inside it into the caster, and restores
# OrbRegen per second to the player standing in it. Mana Burn (the capstone power of 2026-10-27, replaced by
# Shatterveil's Veil Wyrm shout on 2026-10-28) lives on as the shout's buff (curator, same day): every word casts its
# marker (spells x CostMult Mana, the blue-flame aura) and the RegenPerSecond restore, both BurnSeconds; no fever
# BurnSeconds 60 -> 20 and the shout's recovery doubled (WYRM_COOLDOWN_MULT; curator 2026-10-28)
# Blink Step is a lesser power (curator 2026-10-28): a power spends no Mana, so the spell gets a second effect that
# takes BLINK_MANA (blinkme), and both effects need that much Mana first - the blink is listed first, so it is checked
# before the Mana comes off
BLINK_MANA = 35
# ...and, as a power plays no hand-casting sounds, it plays the spell's own cast sound - its effect's Release sound,
# vanilla MAGIllusionReleaseSelfSD 07BBAE - through sound_records: a third effect that plays it (Explosive Tripwire's
# pattern). As a Release sound on the power it did not play, and a mix of Shatterveil's glass shatter + re-form added a
# bell the original never had (curator, in game, 2026-10-28; 'blinksnd' 0xAE3 retired)
BLINK_CAST_SOUND = '07BBAE:Skyrim.esm'
# ...plus the curator's swoosh (2026-10-29, "add this sound to the Sorcery blink step"): Motion Array's
# MA_Originals_FastSwooshTransitions_5 (24-bit, converted to 16-bit by tools/07-build-sounds.py, not committed),
# played by a fourth effect the same way
BLINK_SWOOSH_RECORDS = ('swooshsnd', 'swooshmarker', 'swooshplay')
BLINK_SWOOSH_FILE = r'Data\Sound\FX\ZenProphecy\ZP_BlinkStepSwoosh.wav'
# Gravity Well (Celestial Vortex) drains GW_ABSORB Health from each enemy it catches into the caster (curator
# 2026-10-28). Its hazard re-casts _K01_CelestialVortexHazardEffect 000826 on everyone inside every 0.3 s for 3.1 s, and
# that spell's first effects include a 9 s marker (000810, "cooldown"): the absorb is listed first and needs the marker
# not yet on the target, so it lands once per enemy per well. Enemies only (IsHostileToActor player)
GW_ABSORB = 20
GW_HAZARD_SPELL = '000826:KittySpellPack01.esl'
GW_COOLDOWN_MGEF = '000810:KittySpellPack01.esl'
WYRM_COOLDOWN_MULT = 2   # the Veil Wyrm's word recovery times (Shatterveil's 20/35/50 s) x this - until 2026-11-05:
WYRM_COOLDOWN = 600      # now one 10-minute cooldown of its own (curator), any word; the words share SHOUT_RECOVERY
# Balance pass (curator 2026-10-29: "match up with similar tiered spells in EGO"). Every Sorcery spell sits on EGO's
# 97-Mana rung (Expert); EGO's damage at that rung, base magnitudes from arch-docs/magic: single target Blazing Spark VI
# 78.5 (85 Mana), Firebolt VI 62 (68); area Fireball III 63 (90, area 12), Chain Lightning III 75 (107, area 20),
# Frostwind III 53 + slow (78); per second Flame Bite III 19.2, Grounding III 23.85 (concentration). The packs' own:
# Frost Spires 80 per spire up to four, Wildfire 80 on impact plus a homing hazard of 32 every 0.6 s for 10 s,
# Starlance 120 (its sub-spell _SS_CelestialRaysDamageSpell), Drowning Orb 30 Stamina + Mana per hazard tick (60/s).
# Falling Star (60, area 18 - Fireball III's) and Gravity Well (20 + 20 absorbed) already sit on the ladder.
SORC_MAG = {'Spires': 30, 'WildfireHit': 40, 'WildfireBurn': 12, 'OrbSap': 15, 'OrbSapPerSecond': 30}
# record -> [(effect, nth occurrence, magnitude)]: the packs' spells (and sub-spells) at Enderal's ladder
SORC_TUNE = {'000825:KittySpellPack02.esl': [('000817:KittySpellPack02.esl', 0, SORC_MAG['Spires'])],     # Frost Spires
             '000829:KittySpellPack02.esl': [('00081E:KittySpellPack02.esl', 0, SORC_MAG['WildfireHit'])],  # Wildfire
             '000827:KittySpellPack02.esl': [('000819:KittySpellPack02.esl', 0, SORC_MAG['WildfireBurn'])],  # its hazard
             '000828:KittySpellPack01.esl': [('000813:KittySpellPack01.esl', 0, SORC_MAG['OrbSap'])]}        # Drowning Orb
EFFIGY_EVERY = 6.0   # Twin Effigies' chain lightning (curator 2026-10-29 "balance"): 3 s was 2 x 40 every 3 s for 30-60 s
SORC = {'OrbDrain': 10, 'OrbRegen': 10, 'BurnSeconds': 20, 'CostMult': 0.5, 'RegenPerSecond': 10}
ELEMENTAL_FIRE = 25     # Elemental Rounds' fire per hit (10 until 2027-01-01, curator: "Buff Elemental Rounds to 25 damage")
# Elemental Rounds' armor strip (curator 2027-01-01 20:30: "a 50% armor strip / pen to the muskets once shot with an elemental
# round"): ZenProphecyRage.dll 1.74.0 casts the sunder spell (write_elemental_sunder, ELEMENTAL_SUNDER_FIRST_ID) on every
# musket hit with the talent owned; its effect rides ZP_CryoSunderEffect (the Cryo Grenade's armor cut: takes Armor of the
# target's DamageResist for Seconds and gives exactly that back; a new hit replaces the running one)
ELEMENTAL_SUNDER = {'Armor': 0.5, 'Seconds': 10}
# Ricochet Rounds (2026-10-29): chance per pistol hit, the second target's search radius (units, ~feet)
# The 50%-fever powers are shouts (curator 2026-11-05: "All the 50% arcane fever powers change to Shouts with 200s
# cooldowns ... also do this for Seismic stomp with 150s timer"): no Arcane Fever, the shout's recovery time instead.
# (node, EditorID stem, cooldown s). convert_powers_to_shouts() retypes each power spell to Voice, strips the perk's
# PerkAbilityEffect (the menu grants the shout, as Ice Shot's), zeroes the fever in its effect, and writes Word + Shout.
SHOUT_COOLDOWN = 200
STOMP_COOLDOWN = 150
# Every talent its own timer (curator 2026-11-05: "individual shouts have their own cooldowns"): a shout's RecoveryTime
# is one shared clock for every shout, so each word gets SHOUT_RECOVERY and the talent's effect script runs its own
# cooldown spell (CooldownSpell / CooldownEffect / NotReady on ZP_WrathGate, ZP_LegionEffect, ZP_ForceOfNatureEffect,
# ZP_IceShotEffect; Seismic Stomp already had one, now STOMP_COOLDOWN long). Ice Shot (ARC['IceCooldown']) joins.
SHOUT_RECOVERY = 3
# Wrath of the Lightborn and Legion of the Damned (curator 2026-11-05): 10 minutes and 25% Arcane Fever each.
LONG_COOLDOWN = 600
LONG_FEVER = 25
# (node, EditorID stem, cooldown s, Arcane Fever per use - 0 = none)
POWER_SHOUTS = [('faith4', 'ZP_Prophecy_WrathoftheLightborn', LONG_COOLDOWN, LONG_FEVER), ('glo1', 'ZP_Prophecy_SeismicStomp', STOMP_COOLDOWN, 0),
                ('dru7', 'ZP_Prophecy_ForceOfNature', SHOUT_COOLDOWN, 0), ('nec5', 'ZP_Prophecy_LegionDamned', LONG_COOLDOWN, LONG_FEVER),
                ('gun11', 'ZP_Prophecy_FanTheHammer', SHOUT_COOLDOWN, 0)]
RICOCHET = {'Chance': 25, 'Range': 960, 'Feet': 45, 'Cooldown': 1.0,
            'HairTriggerBonus': 25}   # added with Hair Trigger (2026-11-02: its faster reload went; the ramrod reload is the pace)
# The pistol branch (curator 2026-11-01: "more Pistol related talents"), under Ricochet Rounds. Both instant reloads
# are the Flintlock Overhaul's reload script (it looks Fan's marker up by FormID);
# the hits are ZenProphecyRage.dll 1.4.0 (write_rage's 'pistols'). PointBlankRange in units (~12 ft); bonuses are
# fractions of the shot's own damage (its magnitude after the player's ModSpellMagnitude perks), dealt by one extra
# damage spell. Fan the Hammer: FanSeconds of Seismic Stomp's slow time at FanSlow world speed, 50% Arcane Fever
PISTOL = {'PointBlankRange': 256, 'PointBlankFeet': 12, 'PointBlankBonus': 0.5,
          'BladeBonus': 1.25, 'BladeSeconds': 3.0, 'CoupBonus': 1.0, 'CoupHealth': 0.25,
          'BladeReloadCooldown': 15,   # text only: the reload script's own BladeReloadCooldown is the real one
          'FanSeconds': 6, 'FanSlow': 0.3, 'FanFever': 50,
          # the Marksman curve (curator 2027-01-01, "a scaling damage curve with pistols with the marksman stat"; Rage DLL
          # 1.73.0): every pistol shot by the player does + MarksmanMax x (Marksman/100)^MarksmanPower of the shot's
          # damage, talent or not - the shot is a flat enchantment magnitude that the skill never reached. 1.5: +6% at
          # skill 15, +35% at 50, +100% at 100
          'MarksmanMax': 1.0, 'MarksmanPower': 1.5}
# The Hunt (2026-10-29): Goodberries spent per call; the wolves' summon lasts HUNT['Seconds'] - "until killed"
HUNT = {'Berries': 5, 'Seconds': 100000}
# The Aspects (curator 2026-12-26): a standing totem of the player's within Radius units of them, in combat, calls the
# Aspect's creatures for Seconds; Full Moon: Count werewolves for Seconds, its own Cooldown, Health + HealthPerLevel each
ASPECT = {'Radius': 512.0, 'Seconds': 45, 'Poll': 1.0}
ENTANGLE = {'Slow': 50, 'Seconds': 5, 'Poison': (3, 6)}      # Druidic's Entangle (curator 2026-12-27; 25% "didn't seem to do anything", 50 since the evening)
FULL_MOON = {'Count': 3, 'Seconds': 60, 'Cooldown': 300, 'Health': 200.0, 'HealthPerLevel': 10.0}
# Shadow Clone (curator 2026-12-26): Count clones, the first dashes FirstDelay s after the player's, Gap s apart, each
# strike = the player's weapon damage x DamageMult (Unarmed when no weapon); a target already dead returns Refund Darkness
# Round 2 (curator, same night: 'faceless shadow entity ... spawn on nightblades activation and strike the target with the
# player as the nightblade lands. They are armed with a dagger'): own NPC record in Triumvirate's Shadowform silhouette
# shader, placed beside the enemy as the proc lands, both strike StrikeDelay s later (the player's landing), gone LifeSeconds after
# Round 3 (curator, later that night: 'have the clones linger, if they get destroyed by enemies who are aggroed on them, they
# refund Darkness back to the player'): after the strike the shadows stay Linger s as the player's teammates fighting the
# enemy (real actors, Health + HealthPerLevel x level, their own blows still x0: decoys); a shadow an enemy kills returns
# DeathRefund Darkness (ZP_ShadowCloneAbilityEffect on the NPC's own ability); one that fades at its time returns nothing
# Round 4 (curator: "don't make the clones naked, give them the Veilwalker armor (keep them shrouded in black still) ... give them
# small health pools. the aim is to have them be easily destroyed as distractions and then refund darkness"): Health 30 flat;
# the shadows wear the Set of the Veilwalker (Prophecy Armor Sets' 8 pieces, equipped by GetFormFromFile in ZP_ShadowCloneEffect:
# that plugin masters Prophecy, so Prophecy cannot master it; the set script is player-only, a clone wearing it counts nothing)
# 2026-12-27 (curator: "they triggered even though my nightblade skill failed due to distance", then "the conditions for them
# spawning: A) Nightblade + Melee hit lands"): the proc lands on the enemy whether or not the dash carries the player there,
# so the mark's script waits for the PLAYER'S WEAPON HIT on the enemy (ActiveMagicEffect.OnHit on the marked enemy: a Weapon
# source, not a bash, not blocked) within HitWindow s of the proc; no hit = nothing (no shadows, no refund)
# 00:20 (curator: "have 1 clone spawn, per time a crouched Nightblade melee is hit, up to a limit of 3 clones. the damage they
# deal is equal to the players current weapon"): Count 1 a hit, Max 3 living (a 4th rises only once one is gone), crouched =
# IsSneaking alone, DamageMult 1.0 (the weapon's base damage); Refund (a blade kill) kept
# 01:00 (curator: "the shadow clones are inconsistent on if they trigger / spawn or not", "often, nightblade triggers from
# crouch / stealth and nothing happens"; the logs: the proc is cast on EVERY attack start (light attacks too), and each cast
# re-applies the proc's effects, so the mark instance that was armed at the dash was replaced by a fresh 'not crouched' one
# before the blow landed): the trigger moved into the Darkness DLL (1.8.0), which already knows the real, spent dash: a weapon
# hit on the dashed-to enemy within HitWindow s of a crouched dash (sneaking at the dash, or within the last 1.5 s) sends the
# mod event ZP_ShadowCloneHit (sender = the enemy, numArg 1 = already dead) to ZP_ShadowClonePlayerEffect, the perk's
# constant ability on the player. The proc's 7th effect ('clonemark' 0xC1D) is no longer written: a retired ID.
CLONE = {'Count': 1, 'Max': 3, 'DamageMult': 1.0, 'Unarmed': 15.0, 'Refund': 5, 'Linger': 20.0,
         'DeathRefund': 2, 'Health': 30.0, 'HealthPerLevel': 0.0, 'HitWindow': 3.0}
DRUID = {'CraftBerries': 1, 'CraftHeal': 20, 'FormFever': 50, 'FormSeconds': 60, 'FamiliarSeconds': 65, 'ExtraSummons': 4}

# id, name, description, source seed, perks folded INTO this node (their FormKeys alias to it), parents
TREES = [
  # Faith reworked 2026-10-25 around Kittytails' Holy Templar Magic (curator's design). The node ids, seeds and so the
  # FormIDs stay (0x810-0x814): faith1-faith4's old perks (Descending Light, Respite, Edgewalker, Healing Presence) are
  # rewritten in place (FAITH_NEW), so their seed closures - and every ID after them - are unchanged, and a save that
  # owned one owns its successor in the same place. faith4 is now the capstone and faith5 (Templar) the merge talent:
  # FAITH_CAPSTONE tells weave_stats.
  ('Faith', 'Holy light, sacred wards and smiting.', [
    ('faith1', 'Consecrate Dead', 'Grants the "Consecrate Dead" spell: cast it on a corpse to burn it to ash with holy light and restore 30 Health, Mana and Stamina. Undead it strikes take 15 damage and stagger.', o('01435F'), [], []),
    ('faith2', 'Righteous Path', 'While you block with a spell or nothing in your left hand, a ward of sunlight surrounds you: you gain 25% resistance to magic and immunity to disease, and each attacker you block is struck by a beam of light that leaps between enemies for 20 damage, for 10 Mana (with less, you simply block).', '0581F9:Skyrim.esm', [], ['faith1']),
    ('faith3', 'Smite', 'Your hits with silver weapons have a 15% chance to call down a pillar of holy light on the target: 40 damage, while beams of light strike the enemies around it for 10 each. Undead take double damage. Enemies the light strikes lose half their armor and 25 points of magic resistance for 10 seconds.', '0581F8:Skyrim.esm', [], ['faith1']),
    ('faith4', 'Wrath of the Lightborn', f'Grants the "Wrath of the Lightborn" talent ({LONG_COOLDOWN // 60} minutes cooldown, {LONG_FEVER}% Arcane Fever): for 60 seconds, bolts of sunlight strike enemies within 20 feet of you for 40 damage each. Undead take double damage.', s('000820'), [], ['faith5']),
    ('faith5', 'Templar', 'Once every 90 seconds, dropping below 25% Health makes you immune to damage for 6 seconds, then heals you for 100 Health.', s('000849'), [], ['faith2', 'faith3']),
  ]),
  ('Firearms', 'Muskets, powder and lead.', [
    # Two roots since 2027-01-01 (curator: "Players can choose to start on muskets or pistols"). The musket line is
    # Elemental Rounds -> Quick Reload -> Run and Gun -> Bleeding Shot -> Hardened Nerves -> Deadeye (curator 20:30:
    # "Elemental rounds > quick reload > Run and gun > Bleeding shot"); the pistol line
    # Blade and Barrel -> Ricochet Rounds -> Hair Trigger -> Point Blank -> Coup de Grace -> Fan the Hammer. The stat
    # talents are placed by hand (HAND_STATS) and Steady Aim joins the two roots (either unlocks it). The LIST ORDER is
    # the woven order of 2026 and fixes every perk's FormID (saves hold them): never reorder it, only the parents.
    ('gun1', 'Quick Reload', 'You reload muskets 30% faster.', '105F19:Skyrim.esm', [], ['gun2']),
    ('gst1', 'Steady Aim', None, None, [], ['gun2', 'gun9']),
    ('gst2', 'Powder Lungs', None, None, [], ['gun1']),
    ('gun2', 'Elemental Rounds', f'Your musket hits deal {ELEMENTAL_FIRE} extra fire damage and strip half the target\'s armor for {ELEMENTAL_SUNDER["Seconds"]} seconds (the fire reaches your pistol shots too, once you know Hair Trigger).', None, [], []),   # the musket root (2027-01-01 20:30); the armor strip is ZenProphecyRage.dll 1.74.0's cast on the musket hit (ELEMENTAL_SUNDER)
    ('gst3', 'Quick Breath', None, None, [], ['gun2']),
    ('gun3', 'Bleeding Shot', 'Your musket hits make living targets bleed for 50 damage over 5 seconds (your pistol shots too, once you know Hair Trigger).', None, [], ['gun4']),
    ('gst4', 'Leather Duster', None, None, [], ['gun3']),
    # Ricochet Rounds (curator 2026-10-29): pistols, allocated last (FIREARMS_LATE_NODES). ZenProphecyRage.dll does the
    # bounce (write_rage's 'ricochet'). Second on the pistol line since 2027-01-01
    ('gun6', 'Ricochet Rounds', f"Your pistol shots have a {RICOCHET['Chance']}% chance to ricochet off their target into another enemy up to {RICOCHET['Feet']} feet away, hitting it with the same shot.", None, [], ['gun9']),
    # the pistol branch (curator 2026-11-01), allocated last (FIREARMS_LATE_NODES_2); Fan the Hammer is a second
    # capstone (EXTRA_CAPSTONES)
    ('gun7', 'Hair Trigger', f"Your pistol shots are another {RICOCHET['HairTriggerBonus']}% likelier to ricochet, and Elemental Rounds and Bleeding Shot work with your pistols too.", None, [], ['gun6']),
    ('gun8', 'Point Blank', f"Your pistol hits on an enemy within {PISTOL['PointBlankFeet']} feet deal {round(PISTOL['PointBlankBonus'] * 100)}% more damage and stagger it.", None, [], ['gun7']),
    ('gun9', 'Blade and Barrel', f"A melee hit reloads your pistols at once (once every {PISTOL['BladeReloadCooldown']} seconds), and a pistol hit makes your next melee hit within {PISTOL['BladeSeconds']:g} seconds deal {round((PISTOL['BladeBonus'] - 1) * 100)}% more damage.", None, [], []),   # the pistol root (2027-01-01)
    ('gun10', 'Coup de Grace', f"Your pistol hits deal double damage to enemies that are staggered, knocked down, bleeding out or below {round(PISTOL['CoupHealth'] * 100)}% Health.", None, [], ['gun8']),
    ('gun11', 'Fan the Hammer', f'Grants the "Fan the Hammer" talent ({SHOUT_COOLDOWN} seconds cooldown): for {PISTOL["FanSeconds"]} seconds time slows around you, your pistols reload at once and every pistol hit ricochets into another enemy.', None, [], ['gun10']),
    ('gun4', 'Run and Gun', 'You move at full speed while aiming a musket.', '058F63:Skyrim.esm', [], ['gun1']),
    ('gst5', 'Bandolier', None, None, [], ['gun4']),
    ('gst6', 'Hardened Nerves', None, None, [], ['gun3']),
    ('gun5', 'Deadeye', "A musket shot at a target you haven't shot in the last 10 seconds is a critical strike that deals triple critical damage, and its weapon enchantments are twice as strong.", o('0064C0'), [], ['gst6']),
  ]),
  ('Gadgets', 'Traps, smoke and clockwork.', [
    # The Gadget Battery (curator 2026-12-11, BATTERY): every gadget needs a full battery and spends its cost the moment
    # it is used; the battery recharges at once, from empty in BATTERY['RechargeSeconds'].
    # Since 2027-01-01 (curator: "allow Utility Droid to be chosen as a 2nd node, make Tinkerer a side optional node")
    # every branch hangs straight off Explosive Tripwire and the stat talents are placed by hand (HAND_STATS), in the
    # woven order of 2026 so no perk's FormID moves: never reorder the list, only the parents.
    ('gad1', 'Explosive Tripwire', f'Grants the "Explosive Tripwire" power: set a tripwire in front of you that stays until something trips it ({BATTERY["MaxWires"]} at most; another replaces the oldest). When tripped, it snaps and knocks everyone it hits to the ground, and an enemy who trips it sets off an explosion that deals {MINES_DAMAGE_TEXT}. Your gadgets run on a Gadget Battery: the tripwire, Landmines and Cryo Grenade each take {BATTERY["Tripwire"][0]}% of it and work from {BATTERY["Tripwire"][0]}% charge; the rest need it full. The charge is spent the moment you use a gadget and starts coming back at once, from empty in {BATTERY["RechargeSeconds"] // 60} minutes. Every hit you land with lightning damage puts {LIGHTNING_HIT["PerHit"]}% back (channelled lightning {LIGHTNING_HIT["PerHit"]}% a second), and every enemy you kill with it another {LIGHTNING_KILL["PerKill"]}%.', o('0379AA'), [], []),
    ('dst1', 'Tinkerer', None, None, [], ['gad1']),
    ('dst2', 'Toolbelt', None, None, [], ['gad1']),
    ('gad2', 'Smokescreen', f'Grants the "Smokescreen" power: on a full Gadget Battery, create a 35-foot cloud of smoke for {BATTERY["Smokescreen"][1]} seconds and turn invisible for {SMOKE_INVISIBLE_SECONDS} seconds, for half the battery. Those inside the cloud are blinded and cannot see sneaking targets, and your sneak attacks against them deal 50% more damage.', o('037419'), [], ['gad1']),
    ('dst3', 'Fume Mask', None, None, [], ['gad2']),
    # Chaff (curator 2026-10-26): a side talent off Smokescreen. No effect of its own - fix_smoke_blind lets the cloud's
    # blindness take automatons when the player has it. Allocated last (LATE_NODES), so no older ID moved.
    ('gad6', 'Chaff', 'Your Smokescreen cloud also blinds automatons: mechanical spiders, spheres and centurions inside it can no longer see you.', None, [], ['gad2']),
    # gad3 was Bear Traps (Ordinator 0306CB + Lockjaw 030C45). Utility Droid replaced it 2026-10-23; the seed and the
    # folded perk stay so the copy closure, and every ID after it, is unchanged. The perk itself is rewritten (DROID_NODE).
    ('gad3', 'Utility Droid', f'Grants the "Utility Droid" power: on a full Gadget Battery, throw out a mechanical spider that follows you, heals you, staggers enemies around it and now and then finds a Spare Part for you (at most one every 3 hours). It costs the whole battery and lasts {BATTERY["Droid"][1] // 60} minutes, then comes apart. Using the power again calls it back to you.', o('0306CB'), [o('030C45')], ['gad1']),
    ('dst4', 'Riveted Plating', None, None, [], ['gad3']),
    # The droid's two talents (curator 2026-12-11): learn one or the other (RIVALS; Respec frees the choice). Allocated
    # after everything else (GADGETS_LATE_NODES_3, the battery block). Numbers = DROID_VARIANT, defined below
    ('gad8', 'Juggernaut Chassis', f'Your Utility Droid is built {TIMES[DROID_VARIANT["JuggernautScale"]]} as large, with {TIMES[DROID_VARIANT["JuggernautHealthMult"]]} the Health, {DROID_VARIANT["JuggernautArmor"]} more armor, {DROID_VARIANT["JuggernautResistShock"]}% resistance to lightning and a shock cloak that strikes nearby enemies in combat. In combat it also bursts in a Shock Nova every {DROID_VARIANT["NovaEvery"]} seconds while enemies are close, and hurls chain lightning at its foe every {DROID_VARIANT["ChainEvery"]} seconds, each dealing {DROID_VARIANT["ShockDamage"]} shock damage, and it heals you every {DROID_VARIANT["VariantHealInterval"]} seconds: a tank that holds the front line for you. You can learn only one of Juggernaut Chassis and Silent Mender.', None, [], ['gad3']),
    ('gad9', 'Silent Mender', f'Your Utility Droid never fights: it does not attack or stagger enemies, and they never detect it. It heals you {TIMES[DROID_VARIANT["SilentHealMult"]]} as much, every {DROID_VARIANT["VariantHealInterval"]} seconds. You can learn only one of Silent Mender and Juggernaut Chassis.', None, [], ['gad3']),
    # Landmines and the Cryo Grenade (curator 2026-12-11), off Explosive Tripwire (straight since 2027-01-01; through Tinkerer
    # before); allocated in the mines block (GADGETS_LATE_NODES_4)
    ('gad10', 'Landmines', f'Grants the "Landmines" power: for {BATTERY["Mines"][0]}% of the Gadget Battery, throw a landmine wherever you aim ({MINES["MaxMines"]} laid at most; another replaces the oldest). An enemy that comes within {FEET(MINES["TriggerRadius"])} feet of one sets it off: a blast that deals {MINES_DAMAGE_TEXT}, makes everyone caught in it bleed, and throws enemies no higher than your level off their feet. Everyone caught loses {SUNDER["MineMagicResist"]}% Magic Resistance for {SUNDER["MineSeconds"]} seconds.', None, [], ['gad1']),
    ('gad11', 'Cryo Grenade', f'Grants the "Cryo Grenade" power: for {BATTERY["Cryo"][0]}% of the Gadget Battery, throw a grenade of frost that primes your enemies for what follows: everyone it touches loses {CRYO_SUNDER_TEXT}. Lesser enemies, those no higher than your level and never bosses or unique enemies, also freeze solid for {CRYO["FreezeSeconds"]} seconds, and your next hit on a frozen enemy shatters it. The frost itself deals only {CRYO["FrostDamage"]} damage.', None, [], ['gad1']),
    ('gad4', 'Clockwork Turret', f'Grants the "Clockwork Turret" power: on a full Gadget Battery, deploy a Clockwork Turret for {BATTERY["Turret"][1]} seconds, for the whole battery. It turns and fires at your target, or the nearest enemy in combat, dealing damage equal to 30% of your Handicraft skill.', o('056C92'), [], ['gad2', 'gad3']),
    ('dst5', 'Insulated Gloves', None, None, [], ['gad4']),
    ('dst6', 'Steady Hands', None, None, [], ['gad4']),
    ('gad5', 'Overclock', 'Your Clockwork Turret power deploys two turrets side by side, and they fire 2% faster with every shot, up to 200%.', None, [o('056C9F'), o('056CA7')], ['dst6']),
    # Centurion Armor (2026-11-13): a second capstone off Overclock (EXTRA_CAPSTONES), allocated after everything
    # else (GADGETS_LATE_NODES_2) so no older ID moved. The battery (2026-12-11) replaced its 3-minute ride, cooldown
    # and rebuild cost
    ('gad7', 'Starling Power Armor', f'Grants the "Starling Power Armor" power: on a full Gadget Battery, call a gilded Starling war machine to your side for {BATTERY["Armor"][1] // 60} minutes, for the whole battery; then it comes apart. Meanwhile it follows you and fights for you, and activating it lets you climb in and pilot it, as often as you like. Its blows strike twice as hard as a Starling Centurion\'s, and every blow it lands sends a shockwave of lightning through the enemies in front of it for {CENTURION_MELEE["Shockwave"]} damage. Attack with either arm, hold Activate to put your weight behind every blow - the left arm then bursts in a shock nova, and lightning chains from whoever the right arm strikes - hold Shout to breathe steam or an element chosen with the Favorites key, and hold the Tween Menu key to fly. Use the power again to recall the armor, or to climb out; sneak and activate it to dismiss it.', None, [], ['gad5']),
  ]),
  # Shadow (2026-10-27, curator's design): Triumvirate's Shadow Mage spells, granted by the menu (SHADOW_GRANTS; Magic
  # Patches prices them), and Nightfall as a fever-priced power (write_shadow). Allocated after every older block
  # (SHADOW_FIRST_ID), so sitting between Gadgets and Martial Arts renumbered nothing.
  ('Shadow', 'Darkness, stealth and stolen strength.', [
    ('shd1', 'Gather Shadows', f'Darkness gathers in you while you stand in shadow, up to {DARKNESS["Max"]}: the darker it is, the faster. In light it slowly fades. Your Shadow talents spend Darkness instead of Mana. Grants the "Gather Shadows" spell ({DARKNESS["Cost"]["shd1"]} Darkness): for 60 seconds, your melee attacks and Shadow spells are up to 50% stronger in darkness.', None, [], []),
    ('shd2', 'Draining Shroud', f'Grants the "Draining Shroud" spell ({DARKNESS["Cost"]["shd2"]} Darkness): for 60 seconds, you absorb 10 Health per second from nearby enemies once you are in combat (never while still hidden), and every {SHROUD_DARKNESS["TicksPerPoint"]} seconds of draining an enemy builds 1 Darkness.', None, [], ['shd1']),
    ('shd3', 'Nightblade', f'While your Darkness meter is full, your power attacks reach targets up to 50 feet away, dashing you to them and spending the meter. The dash does no damage of its own; kill the enemy you dashed to within {NIGHTBLADE["Window"]:.0f} seconds and you regain {NIGHTBLADE["Refund"]} Darkness.', None, [], ['shd1']),
    # Shade Veil (2026-10-28): off Silent Step, a dead end; added after the tree's first build, so allocated last
    # (SHADOW_LATE_NODES). The menu holds two parents at most, so it does not join the merge below
    ('shd6', 'Shade Veil', f'While you sneak, your body is wrapped in black and grey mist, you are {SHADE_VEIL_DETECT}% harder to detect, and Darkness gathers twice as fast.', None, [], ['sst1']),
    # Darkness (2026-10-28): after Shade Veil, allocated after the Darkness meter's records (SHADOW_LATE_NODES_2)
    ('shd7', 'Darkness', f'Grants the "Darkness" spell ({DARKNESS["Cost"]["shd7"]} Darkness): a bolt that leaves a pool of black mist and darkness where it strikes for 30 seconds.', None, [], ['shd6']),
    ('shd4', 'Pull Through Shadows', f'Grants the "Pull Through Shadows" spell ({DARKNESS["Cost"]["shd4"]} Darkness): pull a target up to 150 feet away to you, lowering its armor by 100 for 10 seconds.', None, [], ['shd2', 'shd3']),
    ('shd5', 'Nightfall', f'Grants the "Nightfall" power (a full Darkness meter): for 60 seconds, a pool of darkness follows you and every Shadow spell you know is cast on you at once.', None, [], ['shd4']),
    # Shadow Clone (curator 2026-12-26): a second capstone off Nightfall (EXTRA_CAPSTONES; Nightfall stays the woven one:
    # FAITH_CAPSTONE['Shadow']), fixed IDs in the clone block (SHADOW_LATE_NODES_3, write_shadow_clone)
    ('shd8', 'Shadow Clone', f'Each time a Nightblade dash lands a blow, a faceless shadow with a dagger rises beside the enemy and strikes it with you for your weapon\'s damage, then fights at your side for {int(CLONE["Linger"])} seconds. Up to {CLONE["Max"]} shadows at once. A blow that kills returns half your Darkness instead; a shadow an enemy destroys returns {CLONE["DeathRefund"]}.', None, [], ['shd5']),
  ]),
  ('Martial Arts', 'Fists, footwork and timing.', [
    ('ma1', 'Iron Fist', 'Your unarmed attacks deal extra damage equal to 10% of your current Stamina. Requires both hands to be empty.', '058F6E:Skyrim.esm', [], []),
    ('ma2', 'Hissing Dragon', 'Choose a damage type (fire, frost, shock, poison, disease or sun): every unarmed hit you land unleashes a shockwave that deals it to everyone in front of you. Requires both hands to be empty, and does not trigger while sneaking.', o('04D4E3'), [], ['ma1']),
    # Dragon's Breath (2026-10-28): beside Hissing Dragon, off Conditioning (the root's stat talent), allocated after
    # Nightblade's records (MARTIAL_LATE_NODES)
    # renamed Invoker (curator 2026-10-29); its records keep their DragonsBreath EditorIDs
    ('ma6', 'Invoker',f"Every {DRAGONS_BREATH['Every']}th unarmed hit unleashes fire, frost or lightning on the enemy, at random: a fireball explosion, a freeze that holds it for 4 seconds, or chain lightning that leaps to nearby enemies. Each deals {DRAGONS_BREATH['Damage']} damage.", None, [], ['mst1']),
    ('ma3', 'Stunning Blows', 'Your unarmed attacks have a 15% chance to stagger enemies, and deal 25% more damage to staggered enemies.', s('000851'), [], ['ma1']),
    ('ma4', 'Breaking Waves', 'Your unarmed attacks have a 15% chance to land a critical strike that deals damage equal to 40% of your current Stamina. Requires both hands to be empty.', o('04D4DA'), [], ['ma2', 'ma3']),
    ('ma5', 'Flow State', 'Dodging in combat briefly slows time to a crawl (once every 8 seconds) and releases a Shock Nova that deals 40 shock damage to nearby enemies and sends chain lightning into your foe (once every 12 seconds).', None, [], ['ma4']),   # numbers = FLOW_NOVA (defined later in the file)
  ]),
  # Glory (2026-10-21, curator's design): all hand-built - see write_glory. Its records sit AFTER every other
  # block (GLORY_FIRST_ID) so adding it did not renumber the four older trees in existing saves.
  ('Glory', 'Charges, banners and hard-won grit.', [
    ('glo1', 'Seismic Stomp', f'Grants the "Seismic Stomp" talent ({STOMP_COOLDOWN} seconds cooldown): stomp the ground to send out a shockwave that makes every enemy within 19 feet bleed for 50 damage over 5 seconds, while time briefly slows. Enemies of your level or lower are hurled into the air; stronger and unique enemies are staggered for 3 seconds instead.', None, [], []),
    ('glo2', 'Second Wind', 'While you are at or below half Health, every hit you take restores 20 Stamina. Poison never drains your Stamina.', None, [], ['glo1']),
    ('glo3', 'Dragon Scale', 'You gain 25% resistance to fire, frost and lightning.', None, [], ['glo1']),
    ('glo5', 'Surrounded', 'While 3 or more enemies are near you, you regenerate 2 Stamina per second.', None, [], ['glo2', 'glo3']),
    ('glo4', 'War Banner', 'Grants the "War Banner" power: plant a banner for 15 seconds. While you stand near it, you heal 20 Health per second, and enemies who come close are bound in chains, as by a Stave of Binding. Usable once every 5 minutes.', None, [], ['glo5']),   # capstone after Surrounded (curator 2026-10-24)
  ]),
  # Rage (2026-10-27, curator's design): A Dark Warrior's Tale's class actions (Kittytails; installed, cleaned by
  # src/KittytailsPacksClean), driven by Rage stacks. ZenProphecyRage.dll counts the stacks from hit events (no
  # ApplyCombatHitSpell: one per hit, and EGO's XionPowerStagger and Enderal's class talents already use it), fires
  # each talent's action by power-attack direction and runs Vehemence; its config is generated (write_rage_json).
  # The talents' perks are markers the DLL reads; Bloodied Fury's damage bonus and Vehemence's free power attacks
  # are perk entries on the ZP_Rage global / the Vehemence effect. Shaped by hand (HAND_STATS); after Sorcerer.
  ('Rage', 'Fury, blood and the strength of the fallen.', [
    ('rge1', 'Bloodied Fury', f'Rage builds as you fight: every melee hit you land and every hit you take adds a stack, up to {RAGE["Max"]}. Each stack makes your attacks {RAGE["DamagePerStack"]}% stronger. After {RAGE["FadeAfter"]} seconds without a hit, Rage fades by one stack every {RAGE["FadeEvery"]} seconds, and it is gone when combat ends.', None, [], []),
    ('yst1', 'Blood Oath', None, None, [], ['rge1']),
    ('yst2', 'Iron Lungs', None, None, [], ['rge1']),
    ('rge2', 'Heavenfall', f'Your sprinting power attacks with at least {RAGE["Cost"]["Heavenfall"]} Rage tear a burning line through the ground: 80 damage to everyone in it, 4 more per second for 10 seconds, and a stagger. Spends {RAGE["Cost"]["Heavenfall"]} Rage.', None, [], ['yst1']),
    ('yst3', 'Tempered Steel', None, None, [], ['rge2']),
    ('rge3', 'Shadow Carve', f'Your forward power attacks with at least {RAGE["Cost"]["Shadow Carve"]} Rage send a wave of darkness in a straight line: 40 damage, and 20 more to targets further away. Spends {RAGE["Cost"]["Shadow Carve"]} Rage.', None, [], ['rge2']),
    ('rge4', 'Dark Deluge', f'Your backward power attacks with at least {RAGE["Cost"]["Dark Deluge"]} Rage pierce the target for 40 damage and lower its magic resistance by 25% for 30 seconds. Spends {RAGE["Cost"]["Dark Deluge"]} Rage.', None, [], ['rge2']),
    ('rge5', 'Shadowbringer', f'Your standing power attacks with at least {RAGE["Cost"]["Shadowbringer"]} Rage raise a pillar of dark fire: 60 damage, knocking down everyone it strikes. Spends {RAGE["Cost"]["Shadowbringer"]} Rage.', None, [], ['yst1']),
    ('yst4', 'Scarred Hide', None, None, [], ['rge5']),
    ('rge6', 'Bloodletter', f'Your sideways power attacks with at least {RAGE["Cost"]["Bloodletter"]} Rage drain 40 Health from the target into you. Spends {RAGE["Cost"]["Bloodletter"]} Rage.', None, [], ['rge5']),
    ('yst5', 'Bloodthirst', None, None, [], ['rge6']),
    ('rge7', 'Soulrender', f'Your sideways power attacks with at least {RAGE["Cost"]["Soulrender"]} Rage drain 40 Mana and 40 Stamina from the target into you. With Bloodletter, one hit does both for one cost. Spends {RAGE["Cost"]["Soulrender"]} Rage.', None, [], ['rge5']),
    ('rge8', 'Untempered', f'Your Rage can reach {RAGE["MaxUntempered"]} stacks, and fades half as fast.', None, [], ['rge3', 'rge6']),
    ('yst6', 'Unending Fury', None, None, [], ['rge8']),
    ('rge9', 'Vehemence', f'When your Rage reaches its peak you enter Vehemence for {RAGE["VehemenceSeconds"]} seconds: your power attacks cost no Stamina, and their Rage actions spend no Rage. When it ends, your Rage is spent.', None, [], ['yst6']),
  ]),
  # Druid (2026-10-27, curator's design): Triumvirate's Druid and Shaman spells, granted by the menu (DRUID_GRANTS),
  # Druidcraft as our copy with a heal, Force of Nature a fever-priced power that also brings the familiars
  # (write_druid). Its shape is not weave_stats' - three branches, the totems a three-talent chain - so its stat
  # talents are written here and filled in from HAND_STATS. Allocated after every older block (DRUID_FIRST_ID).
  # Abyssal Wind (the third branch) waits for its spell pack; it will be appended last.
  ('Druidic', 'Roots, totems and the wild.', [
    ('dru1', 'Druidcraft', f'Grants the "Druidcraft" spell: cast it on a corpse and nature reclaims it, growing a plant you can harvest, and you heal {DRUID["CraftHeal"]} Health and gather a Goodberry.', None, [], []),
    ('vst1', 'Green Wellspring', None, None, [], ['dru1']),
    ('vst2', 'Barkskin', None, None, [], ['dru1']),
    # The Hunt (curator 2026-10-29) replaced Parasitic Growth on dru2 (its perk ID stays; a save that bought dru2 keeps
    # the spell it was given then): a power that spends Goodberries to call Triumvirate's Gray Wolf (write_hunt)
    ('dru2', 'The Hunt', f'Grants "The Hunt" power: spend {HUNT["Berries"]} Goodberries to call a Gray Wolf to your side. It stays until it is killed.', None, [], ['vst1']),
    # Wolf Pack (2026-10-29): a branch off The Hunt, allocated last (DRUID_LATE_NODES_2)
    ('dru9', 'Wolf Pack', 'The Hunt calls two Gray Wolves instead of one.', None, [], ['dru2']),
    ('vst3', 'Sap of Life', None, None, [], ['dru2']),
    ('dru3', 'Bramble Growth', 'Grants the "Bramble Growth" spell: aim it at the ground and a bed of brambles grows there, dealing 10 bleed and poison damage for 15 seconds to all who stand in it. A target that dies on it sprouts a Goodberry. Aimed straight at a body it only pricks.', None, [], ['dru2']),
    # Twister (2026-10-27): the third branch, Abyssal Wind Magic's spell (Aero.esl, which Prophecy masters). Added after
    # the tree's first build, so allocated last (DRUID_LATE_NODES). A dead end: the menu holds two parents at most.
        ('dru19', 'Gust', f'Grants the "Gust" spell ({GUST_COST} Mana a second): channel a stream of wind, leaves and stones that deals {GUST["Damage"]} physical damage a second; every {GUST["Every"]:.0f} seconds it has a {GUST["Chance"]}% chance to stagger the enemy. Every point of Elementalism makes your wind spells {WIND_SCALING * 100:g}% stronger.', None, [], ['vst1']),
('dru8', 'Twister', f'Grants the "Twister" spell ({TWISTER_CONE_COST} Mana): a small twister tears out from you along your aim, throwing back the enemies in its path and dealing {TWISTER_CONE["Damage"]} physical damage.', None, [], ['dru19']),
    # Tornado (curator 2026-12-27, the old Twister's other half): one great twister, off Twister; fixed IDs (TORNADO_RECORDS, write_tornado)
    ('dru17', 'Tornado', f'Grants the "Tornado" spell ({TORNADO_COST} Mana): one great twister rises before you and hunts your enemies for {TORNADO["Seconds"]} seconds, dealing {TORNADO["Damage"] * 2} physical damage a second and hurling those it catches into the air. Cast a fire, frost or shock spell at it to lend it that element.', None, [], ['dru8']),
    # Storm Cloud (curator 2026-12-27 18:10, the line's third spell): off Tornado, fixed IDs in the same block
    ('dru18', 'Storm Cloud', f'Grants the "Storm Cloud" spell ({STORM_COST} Mana): a storm cloud gathers over you and follows you for {STORM["Seconds"]} seconds; every {STORM["Every"]} seconds its lightning strikes an enemy beneath it for {STORM["Bolt"]} shock damage and half as much Mana.', None, [], ['dru17']),
    ('dru4', 'Water Totem', 'Grants the "Create Water Totem" spell: a totem stands for 60 seconds, heals 5 Health and Mana per second and cures disease. An Elementalism spell.', None, [], ['vst1']),
    ('vst4', 'Deep Roots', None, None, [], ['dru4']),
    ('dru5', 'Tree Totem', 'Grants the "Create Tree Totem" spell: a totem stands for 60 seconds and deals 10 poison damage per second to nearby enemies in combat. An Elementalism spell.', None, [], ['dru4']),
    ('vst5', 'Thornhide', None, None, [], ['dru5']),
    # Nature's Way (2026-10-29): a branch off the totems, allocated last (DRUID_LATE_NODES_2)
    ('dru10', "Nature's Way", 'You can have one more totem standing at a time.', None, [], ['dru5']),
    ('dru6', 'Earth Totem', 'Grants the "Create Earth Totem" spell: a totem stands for 60 seconds and casts tremors that deal 120 damage every 7 seconds in combat. An Elementalism spell.', None, [], ['dru5']),
    ('vst6', 'Heart of the Grove', None, None, [], ['dru3', 'dru6']),
    # Entangle (curator 2026-12-27): a passive off Bramble Growth, in its own fixed block (ENTANGLE_RECORDS, write_entangle)
    ('dru16', 'Entangle', f'Your weapon hits and harmful spells entangle the enemy: vines wrap around it, slow it by {ENTANGLE["Slow"]}% for {ENTANGLE["Seconds"]} seconds and poison it for {ENTANGLE["Poison"][0]} damage a second over {ENTANGLE["Poison"][1]} seconds.', None, [], ['dru3']),
    ('dru7', 'Force of Nature', f'Grants the "Force of Nature" talent ({SHOUT_COOLDOWN} seconds cooldown): for {DRUID["FormSeconds"]} seconds you take the form of a Horned Lord, whose power attacks steal Mana, and a raven, a snow leopard and two rattlesnakes fight at your side until they are killed or the form ends.', None, [], ['dru3']),
    # Aspects + Full Moon (curator 2026-12-26): fixed IDs in the aspects block (DRUID_LATE_NODES_3, write_aspects). Force of
    # Nature moved off W2 the same day (parents ['dru3']): the talent after vst6 is the capstone, and that is Full Moon now
    # 2026-12-27 (curator: "all spawn on every totem ... instead of them only spawning depending on the totem"): one totem each -
    # the Tree Totem calls the ravens, the Water Totem the serpents, the Earth Totem the snow leopard and the bear (ASPECT_TOTEM)
    ('dru11', 'Aspect of the Raven', f'While you fight near your Tree Totem, two ravens come to your aid for {ASPECT["Seconds"]} seconds, hunting the enemies who shoot or cast at you from afar.', None, [], ['dru4']),
    ('dru12', 'Aspect of the Serpent', f'While you fight near your Water Totem, two rattlesnakes come to your aid for {ASPECT["Seconds"]} seconds, biting the people and animals you fight.', None, [], ['dru5']),
    ('dru13', 'Aspect of the Cat', f'While you fight near your Earth Totem, a snow leopard comes to your aid for {ASPECT["Seconds"]} seconds, hunting the enemies who fight you up close.', None, [], ['dru6']),
    ('dru14', 'Aspect of the Bear', f'While you fight near your Earth Totem, a brown bear comes to your aid for {ASPECT["Seconds"]} seconds, mauling the enemies who fight you up close.', None, [], ['dru6']),
    ('dru15', 'Full Moon', f'Grants the "Full Moon" talent ({FULL_MOON["Cooldown"]} seconds cooldown): {FULL_MOON["Count"]} werewolves answer your howl and fight for you for {FULL_MOON["Seconds"]} seconds.', None, [], ['vst6', 'dru9']),
  ]),
  # Arcane Archery (2026-10-23, curator's design): hand-built but Lion's Arrow (Ordinator's, its own description).
  # Every record of this tree - its perks, write_arcane's records and Lion's Arrow's copied closure - is allocated
  # AFTER all older blocks (ARCANE), so adding it renumbered nothing in existing saves.
  ('Arcane Archery', 'Arrows, wards and spellcraft.', [
    ('arc1', 'Arcane Arsenal', f'Grants the "Arcane Arsenal" power: choose Fire, Frost or Lightning, and your bow hits deal {ARC["ElementDamage"]} extra damage of that element.', None, [], []),
    ('arc2', 'No Distractions', 'While you aim a bow, a Spell Ward (Rank II) surrounds you. It fades when you fire or lower the bow.', None, [], ['arc1']),
    ('arc3', 'Ice Shot', f'Grants the "Ice Shot" talent ({ARC["IceCooldown"]} seconds cooldown): with a bow equipped, add {ARC["IceArrows"]} ice arrows to your quiver. They deal {ARC["IceDamage"]} frost damage and freeze a weak target - no higher level than you, never a unique foe - solid for {ARC["FreezeSeconds"]} seconds, and your next arrow shatters it.', None, [], ['arc1']),
    ('arc4', "Andrasta's Owl", f'Your bow hits send a barn owl to attack the target for {ARC["OwlActive"]} seconds, or until it is killed; each later hit sends it after that target. Each of its strikes drains {ARC["OwlDrain"]} Magicka from its target and gives it to you, and while it is out you regenerate {ARC["OwlRegen"]} Magicka per second. Afterwards it needs {ARC["OwlCooldown"]} seconds to return.', None, [], ['arc2', 'arc3']),
    ('arc5', 'Arcane Echo', 'Grants the "Arcane Echo" power: use it while dual casting a spell to store that spell. Your fully drawn bow shots in combat then also release the stored spell toward your crosshair. Only works with spells cast at others.', o('010258'), [], ['arc4']),  # Ordinator's Lion's Arrow, renamed (curator 2026-10-23)
  ]),
  # Necromancy (2026-10-23, curator's design): all hand-built - see write_necro. Allocated after every older block
  # (NECRO), so adding it renumbered nothing. The Dead Don't Forget improves A Willing Sacrifice, so only it unlocks it.
  ('Necromancy', 'Summons, sacrifice and the souls you feed.', [   # shown as Occult (TREE_DISPLAY)
    ('nec1', 'Corpse Fever', f'You can command one more summon for every {NEC["FeverStep"]}% Arcane Fever you have.', None, [], []),
    ('nec2', 'Dark Effigy', f'Grants the "Dark Effigy" spell ({NEC["EffigyCost"]} Magicka): raise a dark totem for {NEC["EffigySeconds"]} seconds. You and your undead summons near it heal {NEC["EffigyHeal"]} Health per second, and you and your allies near it gain {NEC["EffigyArmor"]} armor.', None, [], ['nec1']),
    ('nec3', 'A Willing Sacrifice', f'Grants the "A Willing Sacrifice" power: every summon you command explodes, dealing damage equal to half its maximum Health to each enemy within 14 feet of it. Usable once every {NEC["SacrificeCooldown"]} seconds.', None, [], ['nec1']),
    ('nec4', "The Dead Don't Forget", f'A Willing Sacrifice restores {NEC["DeadMagicka"]} Magicka for every enemy it hits.', None, [], ['nec3']),
    ('nec5', 'Legion of the Damned', f'Grants the "Legion of the Damned" talent ({LONG_COOLDOWN // 60} minutes cooldown, {LONG_FEVER}% Arcane Fever): raise six skeletons (two warriors, two archers and two mages) that fight at your side for {NEC["LegionSeconds"] // 60} minutes. They do not count against your summon limit, and A Willing Sacrifice can explode them. A new Legion replaces the old one.', None, [], ['nec4']),
    # Soulglass (2026-12-31): a second root, the orb that casts Marvellite's Forbidden Witchcraft (OCCULT_NODES above the ID
    # blocks; the strikes through ZenProphecyRage.orb.json, the big spells as talents with cooldowns via ZP_CastFromFileEffect).
    # Its texts are the mod's own effect descriptions, in our voice.
    ('occ1', 'Soulglass', 'Grants Soulglass, a sigil stone of black glass - the Occult tree\'s implement, learned beside its summons. Equip it like a spell and it floats over your left hand. Tap the left cast key to fire Eldritch Blast (20 Mana, no Health, one every 2 seconds): tormented souls twist into a bolt that runs through every enemy in its path. Hold the key instead and the orb charges its heavier casts. An enemy burning with Witch Bolt takes 20 more from every Blast, the same resonance the Warlock\'s Eldritch Blast has. Every Soulglass spell but the Blast costs a little Health as well as Mana, and all of them grow with your Entropy. And the "Soul Offering" power: crush the smallest filled soul gem you carry to feed the souls. Leave them hungry and they drink from the only cup they can reach.', None, [], []),
    ('occ2', 'Hands of the Grave', 'Grants Hands of the Grave, a spell for your right hand cast only while Soulglass is in your left: opens a black pit where you aim. The hands inside seize whoever steps in and drag them down.', None, [], ['occ4']),
    ('occ3', 'Ravenous Swarm', 'Grants Ravenous Swarm, a spell for your right hand cast only while Soulglass is in your left: starving souls hunt your enemies on their own for 8 seconds, longer for every kill. When their victim dies, they leap to the next.', None, [], ['occ4']),
    ('occ4', 'Cursed Bond', 'Soulglass learns Cursed Bond, its charged cast: hold the left cast key until the bar fills and release to bind the enemy you aim at, and all those close to it, to a single heart (90 Mana, 15 Health). The pain of one is felt by the others, and Eldritch Blast drinks from the bound: half the Health a Blast takes from them is yours.', None, [], ['occ1']),
    ('occ5', 'Wave of Subjugation', 'Grants Wave of Subjugation, the orb\'s crowning spell, for your right hand and cast only while Soulglass is in your left: hold it, and a tide of tormented souls seeks out the enemy you aim at and swallows it. The weaker the victim, the faster it is engulfed. Only lesser enemies can be held: anyone above your level, bosses, legendary enemies and the unique are refused by the souls.', None, [], ['ost2']),   # 20:05 curator: "wave of subjugation should be a capstone": after Procession of the Dead (the tide the Wave grows from), level 30 (EXTRA_CAPSTONES)
    ('occ6', 'Marionette', f'Grants the "Marionette" talent ({SHOUT_COOLDOWN} seconds cooldown): something climbs onto an enemy\'s back and makes it fight for you. When it is done playing, the souls collect.', None, [], ['occ2']),
    ('occ7', 'Restless Legion', f'Grants the "Restless Legion" talent ({SHOUT_COOLDOWN} seconds cooldown): souls crawl into every corpse nearby and raise them all at once to fight for you.', None, [], ['ost3']),
    ('occ8', 'Death Pact', f'Grants the "Death Pact" talent ({SHOUT_COOLDOWN} seconds cooldown): for a while, the blow that would kill you does not. The souls take someone nearby instead.', None, [], ['occ2']),
    ('occ9', 'Procession of the Dead', f'Grants the "Procession of the Dead" talent ({SHOUT_COOLDOWN} seconds cooldown): a tide of souls rises before you and sweeps everything away. It leaves them ravenous.', None, [], ['occ3']),
    ('occ10', 'The Long Night', f'Grants the "Long Night of Solace" talent ({LONG_COOLDOWN // 60} minutes cooldown, {LONG_FEVER}% Arcane Fever): the sky goes black and burns from within with your magic. Hordes of souls break loose and fall upon anyone in their path - foe, friend or stranger. You alone are spared, and sheltered.', None, [], ['occ6', 'ost4']),
    # 20:55 (curator: "The unlock path: Soulglass > Curse Bond > Ravenous Swarm + Hands of the Grave (as branching nodes, Spectral step as an
    # off shoot node), soul reap + Death pact + procession of the dead after and then: Long night of solace, Waves of subjugation and
    # Restless legion are capstones"; "add in some mana regen and flat health nodes too"): Spectral Step and Soul Reap become talents of
    # their own (OCCULT_NODES_2, 0xCB0+), four stat talents (OCCULT_STATS) sit before the capstones and beside the root; Marionette
    # (not named) keeps its place after Hands of the Grave and stays a door to the Long Night.
    ('occ11', 'Spectral Step', 'Soulglass learns Spectral Step: a tap while sprinting, with the orb in your left hand, and you come apart into smoke and take shape again farther ahead (15 Mana, no Health).', None, [], ['occ4']),
    ('occ12', 'Soul Reap', 'Grants Soul Reap, a spell for your right hand cast only while Soulglass is in your left: tears the soul out of a weakened enemy. A soul still strong snaps back, and it hurts.', None, [], ['occ3']),
    ('ost1', 'Grave Vigour', 'Your maximum Health is increased by 25.', None, [], ['occ1']),
    ('ost2', 'Whispering Well', 'Your Mana regenerates 10 percent faster.', None, [], ['occ9']),
    ('ost3', 'Deathless Flesh', 'Your maximum Health is increased by 25.', None, [], ['occ12']),
    ('ost4', 'Soulfed Mind', 'Your Mana regenerates 10 percent faster.', None, [], ['occ8']),
  ]),
  # Sorcerer (2026-10-27, curator's design): Kittytails' Obscure Magic, Elemental Mastery Magic and Constellation Magic,
  # installed and mastered (src/KittytailsPacksClean), their spells granted by the menu and renamed for Enderal
  # (SORC_SPELLS, write_sorcerer). Since 2026-10-28 four nodes are Shatterveil's (installed and mastered): Bursting
  # Effigy (sor1, was Arcane Brand) climbs its tiers with Psionics (SHVL_TIERS), Orbit Ward (sor2, was Rimefire, then
  # Twin Effigies) rises while the player casts (ORBIT_WARD), Blink Step (sor6, was Star Prison) and the Veil Wyrm
  # shout as the capstone (sor9, was Mana Burn). Shaped by
  # hand (HAND_STATS); allocated after Druid (SORC_FIRST_ID). Between Necromancy and Faith on the map.
  # Rewritten 2026-12-10 around the Arcane Bladestaff (src/SorceryBladestaff): the root grants the staff and the attune
  # power, four attunement talents open the staff's elements, the old spell talents hang off their element. The old
  # nodes keep their IDs (SORC_FROZEN_ORDER), the five new ones are allocated last (SORC_LATE_NODES, 0xB9D+).
  # 2026-12-11 (curator: "the non bladestaff related talents from Sorcery. Drowning Orb, the Star spells, Veil Wyrm etc.
  # leave the resistance nodes and mana / mana regen nodes"): Blink Step (sor1), Orbit Ward (sor2), Frost Spires' Drowning
  # Orb (sor10), Gravity Well (sor7) and the Veil Wyrm shout (sor9) are RETIRED (SORC_RETIRED: their perk IDs stay
  # allocated and their records stay in the plugin; the Rage DLL takes the perks, spells and shout off a save at load
  # and refunds the points). The three end talents of the element lines are the tree's capstones (level 30).
  ('Sorcery', 'The Arcane Bladestaff or the Sorcerer\'s Wand: elements, stars and raw arcane might.', [
    ('sor11', 'Arcane Bladestaff', 'Grants the Arcane Bladestaff and the "Attune Bladestaff" power. Wielded like a warhammer, the staff casts the element it is attuned to with every swing: bolts on light hits; fireballs, storms, a cloak and a summon on its seven power attacks - paid in Mana, never Stamina. Learn an attunement to give it an element.', None, [], []),
    ('cst2', 'Mana Font', None, None, [], ['sor11', 'sor20']),
    ('sor19', 'Misty Step', 'With the attuned Arcane Bladestaff drawn, every dodge turns you to mist: unseen for the roll, re-formed where it lands. You can also dodge out of a sprint. With a wand drawn you dodge the wand\'s own way: its quick steps, roll and whirl.', None, [], ['sor11', 'sor20']),
    ('cst1', 'Arcane Study', None, None, [], ['sor11', 'sor20']),
    ('sor12', 'Flame Attunement', 'You can attune the Arcane Bladestaff to flame (the Attune power, or the High stance): its first two light attacks cast firebolts and its power attack a fireball, repeated. The talents of the flame, one after another, open the rest of its moveset.', None, [], ['sor11']),
    ('sor4', 'Wildfire', f'Grants the "Wildfire" spell: a bolt of flame strikes for {SORC_MAG["WildfireHit"]} damage and leaves a fire that chases your targets for 10 seconds, burning {SORC_MAG["WildfireBurn"]} damage each time it catches them. The bladestaff\'s last two power attacks open with it: Wildfire itself after the first light attack, a Fire Elemental after the third.', None, [], ['sor5']),
    ('cst3', 'Ember Ward', None, None, [], ['sor12', 'sor21']),
    ('sor13', 'Frost Attunement', 'You can attune the Arcane Bladestaff to frost (the Attune power, or the Mid stance): its first two light attacks cast ice spikes and its power attack a heavier one, repeated. The talents of the frost, one after another, open the rest of its moveset.', None, [], ['sor11']),
    ('cst4', 'Rime Ward', None, None, [], ['sor13', 'sor22']),
    ('sor3', 'Frost Spires', f'Grants the "Frost Spires" spell: spires of ice burst from the ground, dealing {SORC_MAG['Spires']} damage to Health and Stamina - up to four times that the more spires strike - and staggering. The bladestaff\'s last two power attacks open with it: Ice Form after the first light attack, an Ice Elemental after the third.', None, [], ['sor16']),
    ('sor14', 'Storm Attunement', 'You can attune the Arcane Bladestaff to storm (the Attune power, or the Low stance): its first two light attacks cast sparks and its power attack chain lightning, repeated. The talents of the storm, one after another, open the rest of its moveset.', None, [], ['sor11']),
    ('sor6', 'Twin Effigies', f'Grants the "Twin Effigies" spell: two copies of you, one on each side, draw your enemies\' attacks for 30 seconds and hurl chain lightning at them every {EFFIGY_EVERY:g} seconds, 40 damage a bolt. Each shatters after taking a third of your Health in damage. They grow with your Psionics: at 50 they last 40 seconds and take almost half your Health, at 75 50 seconds and two thirds, at 100 a full minute and more than your whole Health. The bladestaff\'s last two power attacks open with it: a wall of lightning after the first light attack, the effigies after the third. Your effigies carry storm-attuned bladestaffs of their own, fight with its full moveset, and follow you between fights.', None, [], ['sor18']),
    ('cst5', 'Storm Ward', None, None, [], ['sor14', 'sor23']),
    ('sor15', 'Breath of Flame', 'The flame-attuned bladestaff learns its first combo: three light attacks and three power attacks in a chain. The third power attack breathes fire.', None, [], ['sor12']),
    ('sor5', 'Mantle of Flame', 'The flame-attuned bladestaff learns its full combo of five light attacks and five power attacks: the fifth light attack casts a second, heavier bolt, the fourth power attack throws a volley of firebolts, the fifth wraps you in a cloak of flames and calls a storm of fire.', None, [], ['sor15']),
    ('sor8', 'Frostwind', 'The frost-attuned bladestaff learns its first combo: three light attacks and three power attacks in a chain. The third power attack scatters wisps of frost.', None, [], ['sor13']),
    ('sor16', 'Winter Skin', 'The frost-attuned bladestaff learns its full combo of five light attacks and five power attacks: the fifth light attack casts a second, heavier spike, the fourth power attack raises a frostwind, the fifth skins you in winter and calls a blizzard around you.', None, [], ['sor8']),
    ('sor17', 'Storm Call', 'The storm-attuned bladestaff learns its first combo: three light attacks and three power attacks in a chain. The third power attack calls a bolt from the sky.', None, [], ['sor14']),
    ('sor18', 'Lightning Cowl', 'The storm-attuned bladestaff learns its full combo of five light attacks and five power attacks: the fifth light attack casts a second, heavier spark, the fourth power attack bursts with sparks, the fifth cowls you in lightning and calls a storm of chain lightning.', None, [], ['sor17']),
    ('cst6', 'Arcane Tide', None, None, [], ['sor19', 'sor24']),   # off Misty Step since 2026-12-11 (Gravity Well, its parent, retired); or Descendo
    # The Sorcerer's Wand (2026-12-29, curator: lSmoothl's Hogwarts in Skyrim "as an option instead of Staffs"): a second root,
    # beside the Arcane Bladestaff (NOT exclusive: curator 2026-12-29, "players could invest in either"), that gifts a wand (GIFTS). Its talents gate the wand's casts through
    # ZenProphecyRage.wand.json's perk field (src/SorceryWand/tools/01-build-wand-patch.py holds the tag -> node map): the
    # root the light swings and the sprint attack, each element its directional power attack, charge and full charge, Protego
    # the ward and the charge shockwaves. The balance patch (freezes gated, knockdowns = staggers, the time stop a 6 s slow)
    # is src/SorceryWand. Fixed IDs 0xC6D-0xC72 (SORC_LATE_NODES_4), after Druidcraft's block.
    ('sor20', "Sorcerer's Wand", 'Grants a wand, the Sorcery tree\'s second implement beside the Arcane Bladestaff - learn either or both. Wielded like a sword in the right hand, a spell free in the left, it casts with every strike: Flipendo on light attacks (and restores a little Mana), Stupefy on a standing power attack, a shockwave out of a sprint. Its elements are talents of their own: hold a direction while power attacking to cast that element, hold the attack to charge it.', None, [], []),
    ('sor21', 'Bombarda', 'The wand learns flame (hold LEFT while power attacking): Bombarda, an exploding bolt; charged, Bombarda Maxima; fully charged, Incendio Ardere, a storm of fire on every enemy around you.', None, [], ['sor20']),
    ('sor22', 'Glacius', 'The wand learns frost (hold RIGHT while power attacking): Glacius, a bolt that slows its target by half for four seconds; charged, Glacius Maxima slows a group; fully charged, Gelida Tempore slows the world around you for six seconds.', None, [], ['sor20']),
    ('sor23', 'Verdimillious', 'The wand learns storm (hold BACK while power attacking): Verdimillious, a crackling bolt; charged, Verdimillious Maxima; fully charged, Tonitrus Canere calls lightning on every enemy around you.', None, [], ['sor20']),
    ('sor24', 'Descendo', 'The wand learns gravity (hold FORWARD while power attacking): Descendo slams an enemy with a heavy stagger - dearly paid, so it cannot be spammed; charged, Deprimo crushes a group; fully charged, Levicorpus lifts every enemy around you and throws them down - bosses stand their ground.', None, [], ['sor20']),
    ('sor25', 'Protego', 'The wand learns Protego: a charged standing power attack raises a ward for five seconds that turns the spells it catches back on their casters; the charge itself staggers everyone around you, and the full charge burns them.', None, [], ['sor20']),
  ]),
]

# Stat talents (curator 2026-10-25, after Subclasses of Skyrim 2's stat nodes): six per tree, each one constant ability.
# W1 sits between the root and both branches (they now need it), W2 between the last talent and the capstone, and
# the four side talents hang off one talent each. Woven into TREES below, so the menu arrays list them in place;
# their FormIDs are allocated after every other block (STAT_FIRST_ID), so nothing older is renumbered.
# kind -> (effects, description). '@' = one of our two regen MGEFs (STAT_RATE_MGEFS). Regen magnitudes follow SureAI's
# convention: points on the 100-scale *RateMult read as "percent" (Mental Master: MagickaRateMult +10 = "10 percent
# faster") although the player's Health/Mana mults sit at 1/10 (_00E_Game_AbHealRateDamageFull 01DA25 on Player).
STAT_FX = {
    'health': (['0A1A3F'], 'Your maximum Health is increased by {m}.'),               # AbFortifyHealth
    'mana': (['0CDA4B'], 'Your maximum Mana is increased by {m}.'),                     # AbFortifyMagickaHighElf
    'stamina': (['091F77'], 'Your maximum Stamina is increased by {m}.'),               # AbFortifyStamina
    'staminarate': (['105F21'], 'Your Stamina regenerates {m} percent faster.'),       # AbFortifyStaminaRate
    'healrate': (['@healrate'], 'Your Health regenerates {m} percent faster.'),
    'manarate': (['@manarate'], 'Your Mana regenerates {m} percent faster.'),
    'armor': (['0CAB90'], 'Your armor rating is increased by {m}.'),                    # AbResistDamage
    'resmagic': (['053124'], 'You gain {m}% resistance to magic.'),                     # AbResistMagic
    'resfrost': (['024315'], 'You gain {m}% resistance to frost.'),                     # AbResistFrost
    'resshock': (['024318'], 'You gain {m}% resistance to lightning.'),                 # AbResistShock
    'respoison': (['0AA024'], 'You gain {m}% resistance to poison.'),                   # AbResistPoison
    'carry': (['10CED9'], 'Your carry weight is increased by {m}.'),                    # AbFortifyCarryWeight
    'unarmed': (['0424E2'], 'Your unarmed attacks deal {m} more damage.'),              # AbFortifyUnarmedDamage
    'melee': (['023166', '023167'], 'Your One-handed and Two-handed skills are increased by {m}.'),
    'light': (['023162'], 'Your Light Magic skill is increased by {m}.'),
    'archery': (['023163'], 'Your Marksman skill is increased by {m}.'),
    'handicraft': (['0438F4'], 'Your Handicraft skill is increased by {m}.'),
    'block': (['03E15B'], 'Your Blocking skill is increased by {m}.'),
    'entropy': (['023165'], 'Your Entropy skill is increased by {m}.'),
    'sneak': (['02E1C6'], 'Your Sneak skill is increased by {m}.'),                     # AbFortifySneak
    'psionics': (['02E1C5'], 'Your Psionics skill is increased by {m}.'),               # AbFortifyIllusion
    'elementalism': (['02E1C4'], 'Your Elementalism skill is increased by {m}.'),       # AbFortifyDestruction
    'resfire': (['024314'], 'You gain {m}% resistance to fire.'),                       # AbResistFire
    'onehanded': (['023166'], 'Your One-handed skill is increased by {m}.'),            # AbFortifyOneHanded
}
# (key, EditorID, name, actor value) - copies of AbFortifyStaminaRate 105F21 on the other two rate multipliers
STAT_RATE_MGEFS = [('healrate', 'ZP_Prophecy_FortifyHealRate', 'Fortify Health Regeneration', 'HealRateMult'),
                   ('manarate', 'ZP_Prophecy_FortifyManaRate', 'Fortify Mana Regeneration', 'MagickaRateMult')]
# tree -> (W1, [side talents with their parent], W2); a talent = (id, name, kind, magnitude[, parent])
STAT_NODES = {
    'Faith': (('fst1', 'Devotion', 'light', 10),
              [('fst2', 'Inner Light', 'mana', 25, 'faith1'), ('fst3', 'Blessed Vigour', 'health', 25, 'faith2'),
               ('fst4', 'Mending Grace', 'healrate', 25, 'faith3'), ('fst5', 'Serenity', 'manarate', 10, 'faith5')],
              ('fst6', 'Warding Faith', 'resmagic', 10)),
    # Firearms' and Gadgets' stat talents moved to HAND_STATS on 2027-01-01 (two roots / Tinkerer as a side talent); their
    # perk IDs are unchanged because TREES keeps them in the woven order
    # Shadow's (2026-10-27): Mana and stealth (curator)
    'Shadow': (('sst1', 'Silent Step', 'sneak', 10),
              [('sst2', 'Dark Reservoir', 'mana', 25, 'shd1'), ('sst3', 'Soul Siphon', 'manarate', 10, 'shd2'),
               ('sst4', 'Umbral Edge', 'onehanded', 10, 'shd3'), ('sst5', 'Whispering Mind', 'psionics', 10, 'shd4')],
              ('sst6', 'Unseen', 'sneak', 10)),
    'Martial Arts': (('mst1', 'Conditioning', 'stamina', 25),
              [('mst2', 'Iron Knuckles', 'unarmed', 5, 'ma1'), ('mst3', 'Breath Control', 'staminarate', 25, 'ma2'),
               ('mst4', 'Toughened Body', 'armor', 40, 'ma3'), ('mst5', 'Unbroken', 'health', 25, 'ma4')],
              ('mst6', 'Inner Calm', 'resmagic', 10)),
    'Glory': (('lst1', 'Battle-Hardened', 'health', 25),
              [('lst2', 'Shield Discipline', 'block', 10, 'glo1'), ('lst3', 'Thick Hide', 'armor', 60, 'glo2'),
               ('lst4', 'War Cry', 'stamina', 25, 'glo3'), ('lst5', 'Veteran', 'melee', 10, 'glo5')],
              ('lst6', 'Iron Constitution', 'healrate', 25)),
    'Arcane Archery': (('ast1', 'Arcane Focus', 'mana', 25),
              [('ast2', "Fletcher's Eye", 'archery', 10, 'arc1'), ('ast3', 'Mana Spring', 'manarate', 10, 'arc2'),
               ('ast4', 'Frostbound', 'resfrost', 15, 'arc3'), ('ast5', "Owl's Vigil", 'stamina', 25, 'arc4')],
              ('ast6', 'Spellward', 'resmagic', 10)),
    'Necromancy': (('nst1', 'Dark Studies', 'entropy', 10),
              [('nst2', 'Grave Pact', 'mana', 25, 'nec1'), ('nst3', 'Corpse Ward', 'respoison', 15, 'nec2'),
               ('nst4', "Death's Patience", 'manarate', 10, 'nec3'), ('nst5', 'Cold Blood', 'resfrost', 15, 'nec4')],
              ('nst6', 'Bone Armour', 'armor', 40)),
}
# Stat talents placed by hand in TREES (a tree whose shape weave_stats cannot make): id -> (kind, magnitude); the
# tree's W2 (the one before its capstone) is listed in HAND_W2. Druid's (2026-10-27): Mana, armor and regeneration.
HAND_STATS = {'Druidic': {'vst1': ('manarate', 10), 'vst2': ('armor', 40), 'vst3': ('healrate', 25),
                        'vst4': ('mana', 25), 'vst5': ('armor', 40), 'vst6': ('mana', 25)},
              'Sorcery': {'cst1': ('elementalism', 10), 'cst2': ('mana', 75), 'cst3': ('resfire', 15),   # Mana Font 25 -> 75 (curator 2026-10-28)
                           'cst4': ('resfrost', 15), 'cst5': ('resshock', 15), 'cst6': ('manarate', 10)},
              'Rage': {'yst1': ('health', 25), 'yst2': ('stamina', 25), 'yst3': ('melee', 10),
                       'yst4': ('armor', 40), 'yst5': ('healrate', 25), 'yst6': ('staminarate', 25)},
              # 2027-01-01: Firearms (two roots) and Gadgets (Tinkerer a side talent) - the 2026 woven talents, now by hand
              'Firearms': {'gst1': ('archery', 10), 'gst2': ('stamina', 25), 'gst3': ('staminarate', 25),
                           'gst4': ('armor', 40), 'gst5': ('carry', 25), 'gst6': ('health', 25)},
              'Gadgets': {'dst1': ('handicraft', 10), 'dst2': ('carry', 30), 'dst3': ('respoison', 15),
                          'dst4': ('armor', 40), 'dst5': ('resshock', 15), 'dst6': ('stamina', 25)}}
HAND_W2 = {'vst6', 'yst6', 'gst6', 'dst6'}            # Sorcery's cst6 is a plain stat talent since 2026-12-11: its three capstones are EXTRA_CAPSTONES
STAT_FIRST_ID = 0x9C4
FAITH_CAPSTONE = {'Faith': 'faith4', 'Gadgets': 'gad5', 'Shadow': 'shd5', 'Necromancy': 'nec5'}   # Necromancy: Bone Armour stays before Legion of the Damned, not before whichever Occult node is last (bug found 2026-12-31 21:00: Bone Armour had slid in front of The Long Night / Soulfed Mind)   # Gadgets: Overclock stays the woven capstone; Centurion Armor (gad7, last in the list) is the extra one     # the 2026-10-25 rework: Templar (faith5) is the merge talent now
CAPSTONE_LEVEL = 30
# the name a tree shows in game where it differs from its internal key (TREES, HAND_STATS, set counters, shapes, the
# ZP_SetCount_<key> EditorIDs all keep the key): the tree-choice box and the v3 constellation map read this
TREE_DISPLAY = {'Gadgets': 'Artificer', 'Necromancy': 'Occult'}   # curator 2026-12-11; Necromancy -> Occult (curator 2026-12-31: the tree gains Marvellite's Forbidden Witchcraft through an orb; key, files and sets keep 'Necromancy')
SHADOW_LATE_NODES = ('shd6',)            # Shade Veil (2026-10-28): allocated after Shatterveil's records
SHADOW_LATE_NODES_2 = ('shd7',)          # Darkness (2026-10-28): allocated after the Darkness meter's records
SHADOW_LATE_NODES_3 = ('shd8',)          # Shadow Clone (2026-12-26): fixed IDs in the clone block (write_shadow_clone)
SHADOW_LATE = SHADOW_LATE_NODES + SHADOW_LATE_NODES_2 + SHADOW_LATE_NODES_3
MARTIAL_LATE_NODES = ('ma6',)
FIREARMS_LATE_NODES = ('gun6',)          # Ricochet Rounds (2026-10-29): allocated after The Hunt's records
FIREARMS_LATE_NODES_2 = ('gun7', 'gun8', 'gun9', 'gun10', 'gun11')   # the pistol branch (2026-11-01): after The Hunt's summon art
EXTRA_CAPSTONES = {'gun11', 'gad7', 'sor4', 'sor3', 'sor6', 'shd8', 'occ5', 'occ7', 'occ10'}      # capstones not after a W2 stat talent (Fan the Hammer: the pistol branch's; Centurion Armor; Sorcery's three end-of-line talents Wildfire / Frost Spires / Twin Effigies, curator 2026-12-11)
NO_WOVEN_CAPSTONE = {'Sorcery'}          # trees whose capstones are all EXTRA_CAPSTONES
GADGETS_LATE_NODES_2 = ('gad7',)          # Centurion Armor (2026-11-13): allocated after Enemy Threat's stagger keyword
GADGETS_LATE_NODES_3 = ('gad8', 'gad9')   # the droid's pick-one talents (2026-12-11): fixed IDs in the battery block (GADGET_BATTERY_FIRST_ID)
GADGETS_LATE_NODES_4 = ('gad10', 'gad11')   # Landmines, Cryo Grenade (2026-12-11): fixed IDs in the mines block (GADGET_MINES_FIRST_ID)
LATE_NODES = ('gad6',)                   # talents added after the stat talents: allocated after the Faith records                      # every capstone needs this player level (curator 2026-10-25; ZP_ProphecyMenu.LevelReq)
STAT = {}                          # node id -> (kind, magnitude)


OCCULT_NODES = ('occ1', 'occ2', 'occ3', 'occ4', 'occ5', 'occ6', 'occ7', 'occ8', 'occ9', 'occ10')   # the Occult orb's talents (2026-12-31); the ID block is below, with ORB
OCCULT_NODES_2 = ('occ11', 'occ12', 'ost1', 'ost2', 'ost3', 'ost4')   # 20:55: Spectral Step, Soul Reap, four stat talents (OCCULT_STATS); fixed IDs 0xCB0+ (OCCULT_NODES_2_FIRST_ID), append new ones LAST
OCCULT_STATS = {'ost1': ('health', 25), 'ost2': ('manarate', 10), 'ost3': ('health', 25), 'ost4': ('manarate', 10)}   # their texts are written out in TREES (STAT_FX's wording)


def weave_stats():
    """Insert STAT_NODES into TREES: W1 after the root (the root's children now need W1), W2 before the capstone
    (the last node; it now needs W2, which needs what the capstone needed), each side talent after its parent."""
    for k, (tree, desc, ns) in enumerate(TREES):
        if tree in HAND_STATS:                       # already in place: only their descriptions to fill in
            hs = HAND_STATS[tree]
            assert {n[0] for n in ns if n[2] is None} == set(hs), (tree, 'hand stat talents')
            TREES[k] = (tree, desc, [(n[0], n[1], STAT_FX[hs[n[0]][0]][1].format(m=hs[n[0]][1]), *n[3:])
                                     if n[0] in hs else n for n in ns])
            STAT.update(hs)
            continue
        (w1, sides, w2) = STAT_NODES[tree]
        ns = list(ns)
        root, capid = ns[0][0], FAITH_CAPSTONE.get(tree, ns[-1][0])
        stat = lambda s, parents: (s[0], s[1], STAT_FX[s[2]][1].format(m=s[3]), None, [], parents)
        kids = [i for i, n in enumerate(ns) if n[5] == [root]]
        assert len(kids) == 2, (tree, 'root should have two children', kids)
        for i in kids: ns[i] = ns[i][:5] + ([w1[0]],)
        ns.insert(1, stat(w1, [root]))
        ci = next(i for i, n in enumerate(ns) if n[0] == capid)
        cap = ns[ci]
        ns[ci] = cap[:5] + ([w2[0]],)
        ns.insert(ci, stat(w2, list(cap[5])))
        for s in sides:
            after = w1[0] if s[4] == root else s[4]          # a side talent off the root reads after W1
            at = next(i for i, n in enumerate(ns) if n[0] == after)
            ns.insert(at + 1, stat(s, [s[4]]))
        for s in [w1, w2] + sides: STAT[s[0]] = (s[2], s[3])
        assert len(ns) == 11 + sum(1 for n in ns if n[0] in LATE_NODES + SHADOW_LATE + MARTIAL_LATE_NODES + FIREARMS_LATE_NODES + FIREARMS_LATE_NODES_2 + GADGETS_LATE_NODES_2 + GADGETS_LATE_NODES_3 + GADGETS_LATE_NODES_4 + OCCULT_NODES + OCCULT_NODES_2), (tree, len(ns))
        TREES[k] = (tree, desc, ns)


weave_stats()
STAT.update(OCCULT_STATS)   # the Occult stat talents are placed by hand in TREES; their abilities come from the Occult block
assert all(STAT_FX[k][1].format(m=m) == next(n[2] for _, _, ns in TREES for n in ns if n[0] == nid) for nid, (k, m) in OCCULT_STATS.items()), 'Occult stat texts'



# ------------------------------------------------------------------------------------------------ Holy Templar Magic
# Kittytails' Holy Templar Magic (Lightpower.esl; the curator has her permission to convert the spells, 2026-10-25).
# Its six player spells and their 73-record closure are copied in from reference/mods/HolyTemplarMagic and allocated
# after everything else (HOLY_FIRST_ID). Left out: the 6 tomes and both injector quests (their 6 vanilla leveled lists
# do not exist in Enderal), the author's test cell (Dawnguard 001DBA) and the NPC/SPID variants (their factions do not
# exist). Loose assets come from reference/mods/_raw/HolyTemplarMagic (a copy of the mod folder). Triage and balance:
# arch-docs/patches/Prophecy.md, "Holy Templar Magic".
HTM = 'Lightpower.esl'
HTM_DIR = os.path.join(REF, 'mods', 'HolyTemplarMagic')
HTM_RAW = os.path.join(REF, 'mods', '_raw', 'HolyTemplarMagic')
HOLY_WARD_1ST = 'HolyShield_1st.nif'     # Righteous Path's first-person ward model (copy_holy_assets)
# the flat shapes left out of it: the white disc, then (2026-10-26, "a smaller strip in the middle") the glow-spot disc,
# both a thin bright sheet edge-on at first person's close angle; only the particles stay in first person
HOLY_WARD_1ST_DROP = ('HolyShield:0', 'HolyShield:1')
htm = lambda x: f'{x}:{HTM}'
HOLY_SEEDS = [htm('000826'), htm('000824'), htm('000820'), htm('000822'), htm('000825'), htm('000829')]
HOLY_FIRST_ID = 0xA1A
# Dawnguard/Dragonborn forms (empty stubs in Enderal) -> the list's holy look (Kata's Holy Cross: MAGINVTurnUndead,
# TurnUnFXShader) and Enderal's Restoration hand art/sounds; None drops the line (ISMs: no screen flashes; DLC races
# on the shield's ARMA)
HOLY_SUBST = {
    '00F64A:Dawnguard.esm': '01C859:Skyrim.esm',   # casting art -> Heal01HandEffects
    '018F02:Dawnguard.esm': '1097CA:Skyrim.esm',   # menu display object -> MAGINVTurnUndead
    '019C9D:Dawnguard.esm': '04C6D8:Skyrim.esm',   # hit shaders -> TurnUnFXShader
    '00A3BB:Dawnguard.esm': '04C6D8:Skyrim.esm',
    '019C9E:Dawnguard.esm': '04C6D8:Skyrim.esm',   # magiceffectshaderapply's EffectShaderFX
    '00D9AE:Dawnguard.esm': '01C2AF:Skyrim.esm',   # impact data set -> MAGFirebolt01ImpactSet
    '00D94A:Dawnguard.esm': '056622:Skyrim.esm',   # charge sound -> MAGRestorationChargeSD
    '019956:Dawnguard.esm': '02518F:Skyrim.esm',   # far sky-bolt boom -> MAGDestructionFireballExplosionDistant
    '00A3BE:Dawnguard.esm': None, '00AE9D:Dawnguard.esm': None,
    '00E88A:Dawnguard.esm': None, '00377D:Dawnguard.esm': None, '03CA97:Dragonborn.esm': None,
}
# Prices on the list's cost ladder (EGO's medians, src/MagicPatches/tools/*-cost-table.json: FF 30/53.5/76.5/97/124
# by tier, Concentration 7/16/28/37/43 per second); Wrath of the Heavens is a 60 s buff, priced between the master
# rung and Holy Aura (Rank III), 258 for its 60 s cloak.
HOLY_COST = {htm('000826'): 30, htm('000824'): 18, htm('000820'): 76, htm('000822'): 97, htm('000825'): 124,
             htm('000829'): 0}     # Wrath of the Lightborn: Arcane Fever only, no Mana (curator 2026-10-25)
# (spell, effect, field, old, new). Damage sits next to Enderal's own holy line at the same tier (Holy Ray, Holy
# Cross, Holy Sun Burst; arch-docs/magic/data/spells.json); the mod's "undead take double damage" is kept.
HOLY_EDITS = [
    ('000826', '000816', 'Magnitude', '60', '30'),    # Consecrate Dead: restores 30 Health/Mana/Stamina (was 60)
    ('000826', '000817', 'Magnitude', '8', '15'),     # ... and undead in it take 15
    ('000827', '000818', 'Magnitude', '60', '30'),    # Blessing, the heal it casts
    ('000827', '000819', 'Magnitude', '60', '30'),
    ('000824', '000810', 'Magnitude', '20', '12'),    # Sun Shards 12/s (Holy Ray III at skill 25: 11.3)
    ('000824', '000811', 'Magnitude', '20', '12'),
    ('000820', '000804', 'Magnitude', '10', '20'),    # Sunlight Targe: its beam's damage (description)
    ('000863', '000860', 'Magnitude', '8', '20'),     # ... the Reflector Beam itself
    ('000822', '000814', 'Magnitude', '80', '40'),    # Hallowed Flare (description)
    ('000823', '000812', 'Magnitude', '80', '40'),    # each sky-bolt's centre, shared with Wrath of the Heavens
    ('000823', '000813', 'Magnitude', '80', '40'),
    ('00081F', '000802', 'Magnitude', '40', '10'),    # each scattered beam (9 per Flare bolt, 6 per Wrath bolt)
    ('00081F', '000803', 'Magnitude', '40', '10'),
    ('000821', '000805', 'Magnitude', '8', '6'),      # Sanctuary's rising damage per second, x0.75
    ('000821', '000806', 'Magnitude', '12', '9'),
    ('000821', '000807', 'Magnitude', '16', '12'),
    ('000821', '000808', 'Magnitude', '20', '15'),
    ('000821', '000809', 'Magnitude', '24', '18'),
    ('000821', '00080A', 'Magnitude', '8', '6'),
    ('000821', '00080B', 'Magnitude', '16', '12'),
    ('000821', '00080C', 'Magnitude', '24', '18'),
    ('000829', '00081A', 'Magnitude', '80', '40'),    # Wrath of the Heavens (description): 60 s, not 120
    ('000829', '00081A', 'Duration', '120', '60'),
    ('000829', '00081B', 'Duration', '120', '60'),
    ('000829', '00081B', 'Magnitude', '45', '20'),    # its cloak's reach in feet (no sniping across the map)
]
# The Faith rework's names (curator 2026-10-25), on every display string of the copied records
HOLY_RENAME = [('Hallowed Flare', 'Smite'), ('Sunlight Targe', 'Righteous Path'),
               ('Wrath of the Heavens', 'Wrath of the Lightborn')]
HOLY_WRATH_FEVER = 50     # Arcane Fever per cast; refused at this much fever or more (100% kills)


def holy_closure(hidx):
    """The six player spells and everything of Lightpower.esl they reach, in source-ID order."""
    seen, q = set(), list(HOLY_SEEDS)
    while q:
        fk = q.pop()
        if fk in seen: continue
        assert fk in hidx, f'Holy Templar record {fk} missing from {HTM_DIR}'
        seen.add(fk)
        for a, b in FK.findall(hidx[fk][2]):
            if b == HTM: q.append(f'{a}:{b}')
    assert not any(hidx[fk][0] in ('Books', 'Quests', 'Cells') for fk in seen), 'Holy closure reached tomes/quests'
    return sorted(seen)


GLORY = 'Glory'
ARCANE = 'Arcane Archery'
NECRO = 'Necromancy'
GLORY_FIRST_ID = 0x916
# Glory nodes added after the Glory block was laid out get IDs at the END (after GLORY_RECORDS_5), so nothing that
# existing saves point at moves. glo5 (2026-10-22) = 0x93A: first Death or Glory (power attacks stronger below 75%
# Health), replaced the same day by Surrounded on the same perk, so a save that took one now has the other.
GLORY_LATE_NODES = ('glo5',)
# Surrounded (curator, 2026-10-22): an ability whose script restores Stamina once a second while enough living hostile
# actors stand close. Radius 400 = Seismic Stomp's.
SURROUNDED = {'Radius': 400.0, 'MinEnemies': 3, 'StaminaPerSecond': 2.0}
# Records copied for hand-built nodes (their closures come along)
EXTRA_SEEDS = [s('00084F'),          # Monk - its bleed spell/MGEF become Bleeding Shot's
               o('07B101')]          # ORD_Bck_QuickReflexes_Spell_Self - the slow-time spell Flow State casts
# Plain numeric edits on copied perk effects: (node, EntryPoint, old value, new value)
VALUE_EDITS = [('ma1', 'ModAttackDamage', '0.05', '0.10')]
IRON_FIST_SET = '0.05'   # Dust Pit Brawler set: Iron Fist adds 15% of Stamina instead of 10% (a second, gated entry)   # Iron Fist: Ordinator's 5% of Stamina; was 15% here until the 2026-11-12 balance pass
# Martial Arts balance pass (curator 2026-11-12, "do all of it"): edits on copied records, by EditorID - (regex,
# replacement, expected count), applied in write(). Hissing Dragon's cone was cast by Ordinator's ORD_RisingTide_Script
# on the Iron Fist ability from the weaponSwing/weaponLeftSwing animation events: every SWING, hit or miss, no
# cooldown. The script is dropped from the ability (the ability is now inert) and ZenProphecyRage.dll 1.7.0 casts
# the chosen cone (FormList 00087D's first form) once per punch that LANDS, from the same hit path as Invoker, not
# while sneaking. The cones' damage is halved: 50 -> 25, Sun 80/40 -> 40/20 (poison / disease untouched).
TURRET_ITEM_COND = (r'^- MutagenObjectType: ConditionFloat\n  CompareOperator: GreaterThanOrEqualTo\n  Data:\n'
                    r'    MutagenObjectType: GetItemCountConditionData\n    ItemOrList: [^\n]+\n  ComparisonValue: 1\n')
COPY_EDITS = {
    'ZP_ORD_Lia_IronFist_Effect_Ab': ((r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', 1),),
    'ZP_ORD_Lia_HissingDragon_Spell_Proc_Fire': ((r'^    Magnitude: 50$', '    Magnitude: 25', 1),),
    'ZP_ORD_Lia_HissingDragon_Spell_Proc_Frost': ((r'^    Magnitude: 50$', '    Magnitude: 25', 1),),
    'ZP_ORD_Lia_HissingDragon_Spell_Proc_Shock': ((r'^    Magnitude: 50$', '    Magnitude: 25', 1),),
    'ZP_ORD_Lia_HissingDragon_Spell_Proc_Sun': ((r'^    Magnitude: 40$', '    Magnitude: 20', 1), (r'^    Magnitude: 80$', '    Magnitude: 40', 1)),   # the 40 first, or the lowered 80 counts twice
    # The Gadget Battery (curator 2026-12-11): the battery pays for the turret, so its item is neither needed nor taken
    # (TURRET_ITEM_COND off the deploy and blocked-fail effects), and a wire stays until tripped
    'ZP_ORD_Smh_DwarvenAutocannon_Effect': ((TURRET_ITEM_COND, '', 1), (r'Deploy a Clockwork Turret from your inventory\. ', 'Deploy a Clockwork Turret. ', 1)),
    'ZP_ORD_Smh_DwarvenAutocannon_Effect_FiringLine': ((TURRET_ITEM_COND, '', 1),),
    'ZP_ORD_Smh_DwarvenAutocannon_Effect_Fail_Blocked': ((TURRET_ITEM_COND, '', 1),),
    'ZP_ORD_Sne_Tripwire_Effect': ((r'in front of you for <dur> seconds\. It snaps when tripped', 'in front of you that stays until something trips it. Then it snaps', 1),),
}
HISSING_LIST = f'00087D:{MOD}'     # ORD_Lia_HissingDragon_FormList: the chosen cone, filled by ORD_HissingDragon_Script
# Skyrim forms a copied record names that Enderal lacks (or has at that ID as something else). A target
# of None removes the YAML list entry/line carrying the reference; the DUMMY_* are inert records of ours.
DUMMY_QUEST, DUMMY_LOC, DUMMY_SPELL = f'00080A:{MOD}', f'00080B:{MOD}', f'00080C:{MOD}'
SUBST = {
    '0BC0BD:Skyrim.esm': DUMMY_QUEST,          # C00JorrvaskrFight (Iron Fist/Descending Light: "not brawling");
                                               #   in Enderal 0BC0BD is a placed ref
    '01F877:Skyrim.esm': DUMMY_LOC,            # WhiterunJorrvaskrLocation
    '047AE6:Skyrim.esm': '11A493:Skyrim.esm',  # DGIntimidateQuest -> Enderal's own brawl quest
    '064D68:Skyrim.esm': DUMMY_SPELL,          # VoiceMakeEthereal (no shouts in Enderal)
    '01397D:Skyrim.esm': '0800E4:Skyrim.esm',  # Bear Trap recipe's 20x (vanilla-only item) -> Leather Strips
    '09E0C9:Skyrim.esm': None,                 # Hunt Together wolf's faction (wolf never spawns: perk unpicked)
    '0A85C7:Skyrim.esm': None,                 # ... and its InheritsSoundsFrom
    # Lion's Arrow's exclusion list (spells it will not store): four vanilla spells Enderal does not have
    '0211EC:Skyrim.esm': None, '0211ED:Skyrim.esm': None, '0C96A0:Skyrim.esm': None, '0F9615:Skyrim.esm': None,
}
# A node renamed after release keeps its EditorID (the thumbnail file and the menu's Images path follow it).
EDITORID = {'gad1': 'ZP_Prophecy_Tripwire', 'glo5': 'ZP_Prophecy_DeathorGlory', 'arc4': 'ZP_Prophecy_SendaRaven',
            'arc5': 'ZP_Prophecy_LionsArrow',   # gad3 follows its name: ZP_Prophecy_UtilityDroid
            # the curator's thumbnail names
            'nec3': 'ZP_Prophecy_WillingSacrifice', 'nec4': 'ZP_Prophecy_DeadDontForget', 'nec5': 'ZP_Prophecy_LegionDamned'}
# Exact display strings renamed on the copied records (the power, its effect, the wire, its quest).
RENAME = {'Tripwire': 'Explosive Tripwire'}
# A copied record's script replaced by one of ours, keeping its properties (EditorID -> ((from, to), ...)).
# The wire: vanilla's Tripwire script takes the player as a trigger, and the wire lands inside its own volume's reach
# of the kneeling player (GreaseLord 2026-11-04); ZP_TripwireTrigger extends it and refuses the player.
# The Gadget Battery (2026-12-11): wires stay until tripped - ZP_TripwireSpawner no longer deletes the wire when its
# effect ends, and ZP_TripwireWire deletes only itself once tripped (Ordinator's dispelled the power, taking every wire).
SCRIPT_SWAP = {'ZP_ORD_Sne_Tripwire_Activator': (('Tripwire', 'ZP_TripwireTrigger'), ('ORD_Tripwire_Script', 'ZP_TripwireWire')),
               'ZP_ORD_Sne_Tripwire_Effect': (('ORD_Tripwire_Spawner_Script', 'ZP_TripwireSpawner'),)}


def perk_edid(node):
    return EDITORID.get(node[0], 'ZP_Prophecy_' + re.sub(r'\W', '', node[1]))


LORE = [('Dwemer Autocannon', 'Clockwork Turret'), ('Dwarven Autocannon', 'Clockwork Turret'),
        ('Dwemer', 'Clockwork'), ('Dwarven', 'Clockwork'), ('Skyrim', 'Vyn'), ('Light Armor experience', 'nothing'),
        ("Lion's Arrow", 'Arcane Echo')]   # Arcane Archery 5 (curator 2026-10-23): the perk, its power and effects


def ed(t):
    m = re.search(r'^EditorID: (.+?)\s*$', t, re.M); return m.group(1) if m else None


def enderal_formkeys():
    have = {f'000014:Skyrim.esm', '000007:Skyrim.esm'}
    for d, mk in [('base/Skyrim', 'Skyrim.esm'), ('base/Update', 'Update.esm'), ('base/EnderalFS', None), ('mods/EGO', None)]:
        for root, _, fs in os.walk(os.path.join(REF, d)):
            for f in fs:
                m = re.search(r' - ([0-9A-F]{6})_(.+?\.es[mp])\.yaml$', f)
                if m: have.add(f'{m.group(1)}:{m.group(2)}')
    return have


def main():
    idx = {p: index(SRC[p]) for p in SRC}
    rec = {}
    for p in idx: rec.update(idx[p])           # FormKey -> (type, path, text); vanilla-ID Ordinator records included
    def owner(fk):
        for p in idx:
            if fk in idx[p]: return p
    # --- closure over source records (stop at perks: perks are only copied when picked)
    nodes = {n[0]: n for _, _, ns in TREES for n in ns}
    arc_nids = [n[0] for t, _, ns in TREES if t == ARCANE for n in ns if n[0] not in STAT]
    nec_nids = [n[0] for t, _, ns in TREES if t == NECRO for n in ns if n[0] not in STAT and n[0] not in OCCULT_NODES and n[0] not in OCCULT_NODES_2]   # the orb's talents: fixed IDs (OCCULT_NODES_FIRST_ID, OCCULT_NODES_2_FIRST_ID)
    shadow_all = [n[0] for t, _, ns in TREES if t == SHADOW for n in ns if n[0] not in SHADOW_LATE]   # its stat talents too: its own block
    druid_all = [n[0] for t, _, ns in TREES if t == DRUID_TREE for n in ns if n[0] not in DRUID_LATE_NODES + DRUID_LATE_NODES_2 + DRUID_LATE_NODES_3 + DRUID_LATE_NODES_4 + DRUID_LATE_NODES_5]   # likewise
    sorc_all = [n[0] for t, _, ns in TREES if t == SORC_TREE for n in ns]
    rage_all = [n[0] for t, _, ns in TREES if t == RAGE_TREE for n in ns]
    picked = {n[3]: n[0] for n in nodes.values() if n[3]}
    alias = {a: nid for nid, n in nodes.items() for a in n[4]}
    # the older trees close over exactly the seeds they always had (same order, same IDs); Arcane Archery's own
    # closure is a second pass below, allocated last
    old_picked = {fk: nid for fk, nid in picked.items() if nid not in arc_nids}
    seeds = list(old_picked) + list(alias) + EXTRA_SEEDS
    copy, q = [], list(seeds)
    while q:
        fk = q.pop()
        if fk in copy: continue
        assert fk in rec, f'seed/ref {fk} not in any source tree'
        copy.append(fk)
        ty, _, t = rec[fk]
        for h, f in FK.findall(t):
            r = f'{h}:{f}'
            if r in rec and r not in copy and (rec[r][0] != 'Perks' or r in old_picked or r in alias):
                q.append(r)
    # COBJ recipes that unlock on a picked perk (Bear Traps, the turret) - reverse refs
    for fk, (ty, _, t) in rec.items():
        if ty == 'ConstructibleObjects' and any(p in t for p in seeds) and fk not in copy:
            copy.append(fk); q = [fk]
            while q:
                x = q.pop()
                for h, f in FK.findall(rec[x][2]):
                    r = f'{h}:{f}'
                    if r in rec and r not in copy and rec[r][0] != 'Perks': copy.append(r); q.append(r)
    copy = [fk for fk in copy if fk not in alias]          # folded perks contribute effects, not records
    # Scenes that belong to a copied quest, and what they use (Tripwire's kneel: scene 0379A9 runs package 0379A7).
    # Only quest -> scene is a reverse ref, so the forward closure missed them until 2026-10-21 (no placing
    # animation). Allocated after the Glory block, so adding them renumbered nothing.
    late = []
    for fk, (ty, _, t) in rec.items():
        qm = re.search(r'^Quest: (.+?)\s*$', t, re.M)
        if ty == 'Scenes' and qm and qm.group(1) in copy and fk not in copy:
            q = [fk]
            while q:
                x = q.pop()
                if x in copy or x in late: continue
                late.append(x)
                for h, f in FK.findall(rec[x][2]):
                    r = f'{h}:{f}'
                    if r in rec and rec[r][0] != 'Perks': q.append(r)
    # Arcane Archery's closure (Lion's Arrow + the Mage Ward art): only what the older trees did not already copy
    arc_copy = []
    q = [fk for fk, nid in picked.items() if nid in arc_nids] + ARC_SEEDS
    while q:
        fk = q.pop()
        if fk in copy or fk in late or fk in arc_copy: continue
        assert fk in rec, f'seed/ref {fk} not in any source tree'
        arc_copy.append(fk)
        for h, f in FK.findall(rec[fk][2]):
            r = f'{h}:{f}'
            if r in rec and (rec[r][0] != 'Perks' or r in picked or r in alias):
                q.append(r)
    assert not any(rec[fk][0] in ('Scenes', 'ConstructibleObjects') for fk in arc_copy), 'Arcane closure needs scenes/recipes'
    # --- allocate
    newid, nxt = {}, FIRST_ID
    nodeperk = {}
    glory_all = [n[0] for t, _, ns in TREES if t == GLORY for n in ns if n[0] not in STAT]
    glory_nodes = [nid for nid in glory_all if nid not in GLORY_LATE_NODES]
    for nid, n in nodes.items():                         # perks first, in tree order, for readable IDs
        if nid in glory_all or nid in arc_nids or nid in nec_nids or nid in STAT or nid in LATE_NODES or nid in shadow_all or nid in druid_all or nid in DRUID_LATE_NODES or nid in DRUID_LATE_NODES_2 or nid in sorc_all or nid in rage_all or nid in SHADOW_LATE or nid in MARTIAL_LATE_NODES or nid in FIREARMS_LATE_NODES or nid in FIREARMS_LATE_NODES_2 or nid in GADGETS_LATE_NODES_2 or nid in GADGETS_LATE_NODES_3 or nid in GADGETS_LATE_NODES_4 or nid in DRUID_LATE_NODES_3 or nid in DRUID_LATE_NODES_4 or nid in DRUID_LATE_NODES_5 or nid in OCCULT_NODES or nid in OCCULT_NODES_2: continue
        if n[3]: newid[n[3]] = f'{nxt:06X}:{MOD}'
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for a, nid in alias.items(): newid[a] = nodeperk[nid]
    for fk in copy:
        if fk not in newid: newid[fk] = f'{nxt:06X}:{MOD}'; nxt += 1
    gunhit = f'{nxt:06X}:{MOD}'; nxt += 1
    flowab, flowme = f'{nxt:06X}:{MOD}', f'{nxt+1:06X}:{MOD}'; nxt += 2
    blast = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('exp', 'mgef', 'glob'))}; nxt += 3
    assert nxt <= GLORY_FIRST_ID, f'older trees grew into the Glory block (next 0x{nxt:03X})'
    nxt = GLORY_FIRST_ID
    for nid in glory_nodes:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    glory = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS)}; nxt += len(GLORY_RECORDS)
    for fk in late:
        newid[fk] = f'{nxt:06X}:{MOD}'; nxt += 1
    copy += late
    glory.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS_2)}); nxt += len(GLORY_RECORDS_2)
    psound = {}
    for key, *_ in POWER_SOUNDS:                          # 3 records each, in table order (append new ones last)
        psound[key] = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('sound', 'marker', 'mgef'))}; nxt += 3
    glory.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS_3)}); nxt += len(GLORY_RECORDS_3)
    glory.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS_4)}); nxt += len(GLORY_RECORDS_4)
    glory.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS_5)}); nxt += len(GLORY_RECORDS_5)
    for nid in GLORY_LATE_NODES:                          # in order; append new late nodes last
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    assert nodeperk['glo5'] == f'00093A:{MOD}', nodeperk['glo5']
    glory.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(GLORY_RECORDS_6)}); nxt += len(GLORY_RECORDS_6)
    nova = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(FLOW_NOVA_RECORDS)}; nxt += len(FLOW_NOVA_RECORDS)
    assert nova['novaexp'] == f'{JUG_NOVA_ID:06X}:{MOD}', nova['novaexp']     # the Juggernaut's nova (DROID_VARIANT)
    droid = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DROID_RECORDS)}; nxt += len(DROID_RECORDS)
    deadeye = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('sound', 'marker', 'mgef'))}; nxt += 3
    bleedsnd = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('sound', 'marker', 'mgef'))}; nxt += 3
    # Arcane Archery (2026-10-23): its perks, its hand-built records, then Lion's Arrow's copied closure
    for nid in arc_nids:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for fk, nid in picked.items():
        if nid in arc_nids: newid[fk] = nodeperk[nid]
    assert nodeperk['arc1'] == f'00094E:{MOD}', nodeperk['arc1']
    arc = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(ARC_RECORDS)}; nxt += len(ARC_RECORDS)
    for fk in arc_copy:
        if fk not in newid: newid[fk] = f'{nxt:06X}:{MOD}'; nxt += 1
    copy += arc_copy
    sharp = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SHARP_RECORDS)}; nxt += len(SHARP_RECORDS)   # 2026-10-23
    # Necromancy (2026-10-23): its perks, then its hand-built records
    assert nxt == 0x992, f'Necromancy would not start at 0x992 (0x{nxt:03X})'
    for nid in nec_nids:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    nec = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(NEC_RECORDS)}; nxt += len(NEC_RECORDS)
    # the thrown Utility Droid (2026-10-23)
    assert nxt == 0x9AA, f'Utility Droid throw would not start at 0x9AA (0x{nxt:03X})'
    droid.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DROID_THROW_RECORDS)}); nxt += len(DROID_THROW_RECORDS)
    droid.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DROID_HEAL_RECORDS)}); nxt += len(DROID_HEAL_RECORDS)
    assert droid['healspell'] == f'0009AF:{MOD}', droid['healspell']     # ZP_UtilityDroidEffect looks it up by this ID
    glory['quickreflexes_me'] = newid[f'07B100:{ORD}']     # ORD_Bck_QuickReflexes_Effect_Self
    # the sound when a Prophecy point is gained (2026-10-25)
    assert nxt == 0x9B0, f'point sound would not start at 0x9B0 (0x{nxt:03X})'
    pointsnd = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('sound', 'marker'))}; nxt += 2
    assert pointsnd['marker'] == f'0009B1:{MOD}', pointsnd['marker']   # ZP_ProphecyMenu looks it up by this ID
    # Prophecy v3's selection notes (2026-10-25): one SNDR per note of the curator's piano melody, played in order
    notes = [f'{nxt + i:06X}:{MOD}' for i in range(SELECT_NOTES)]; nxt += SELECT_NOTES
    # the stat talents (2026-10-25): their perks in tree order, then one ability each, then the two regen MGEFs
    assert nxt == STAT_FIRST_ID, f'stat talents would not start at 0x{STAT_FIRST_ID:03X} (0x{nxt:03X})'
    stat_ids = [nid for nid in nodes if nid in STAT and nid not in shadow_all and nid not in druid_all and nid not in sorc_all and nid not in rage_all and nid not in OCCULT_NODES_2]
    for nid in stat_ids:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    statab = {}
    for nid in stat_ids:
        statab[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for i, nid in enumerate([n for n in OCCULT_NODES_2 if n in STAT]):   # the Occult stat abilities: fixed IDs in the Occult block (20:55)
        statab[nid] = f'{OCCULT_STATAB_FIRST_ID + i:06X}:{MOD}'
    ratemgef = {key: f'{nxt + i:06X}:{MOD}' for i, (key, *_) in enumerate(STAT_RATE_MGEFS)}; nxt += len(STAT_RATE_MGEFS)
    # Holy Templar Magic (2026-10-25): its copied closure, in source-ID order
    assert nxt == HOLY_FIRST_ID, f'Holy Templar records would not start at 0x{HOLY_FIRST_ID:03X} (0x{nxt:03X})'
    hidx = index(HTM_DIR)
    hcopy = holy_closure(hidx)
    SUBST.update(HOLY_SUBST)
    for fk in hcopy:
        newid[fk] = f'{nxt:06X}:{MOD}'; nxt += 1
    # the Faith rework (2026-10-25): Righteous Path's ability + its effects, Smite's hit spell + effect
    assert nxt == 0xA63, f'Faith rework records would not start at 0xA63 (0x{nxt:03X})'
    faith = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(FAITH_RECORDS)}; nxt += len(FAITH_RECORDS)
    # talents added late (2026-10-26: Chaff), in LATE_NODES order - append new ones last
    assert nxt == 0xA6D, f'late talents would not start at 0xA6D (0x{nxt:03X})'
    for nid in LATE_NODES:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    # Shadow (2026-10-27): its perks in tree order, its stat abilities, then Nightfall's records
    assert nxt == SHADOW_FIRST_ID, f'Shadow would not start at 0x{SHADOW_FIRST_ID:03X} (0x{nxt:03X})'
    for nid in shadow_all:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for nid in shadow_all:
        if nid in STAT: statab[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    shadow = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SHADOW_RECORDS)}; nxt += len(SHADOW_RECORDS)
    # Druid (2026-10-27): the same layout
    assert nxt == DRUID_FIRST_ID, f'Druid would not start at 0x{DRUID_FIRST_ID:03X} (0x{nxt:03X})'
    for nid in druid_all:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for nid in druid_all:
        if nid in STAT: statab[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    druid = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DRUID_RECORDS)}; nxt += len(DRUID_RECORDS)
    for nid in DRUID_LATE_NODES:                          # talents added to Druid later, in order; append new ones last
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    # Sorcerer (2026-10-27): the same layout
    assert nxt == SORC_FIRST_ID, f'Sorcerer would not start at 0x{SORC_FIRST_ID:03X} (0x{nxt:03X})'
    assert (set(SORC_FROZEN_ORDER) - set(SORC_RETIRED)) | set(SORC_LATE_NODES) | set(SORC_LATE_NODES_2) | set(SORC_LATE_NODES_3) | set(SORC_LATE_NODES_4) == set(sorc_all) and len(sorc_all) == len(SORC_FROZEN_ORDER) - len(SORC_RETIRED) + len(SORC_LATE_NODES) + len(SORC_LATE_NODES_2) + len(SORC_LATE_NODES_3) + len(SORC_LATE_NODES_4), 'Sorcery: frozen order vs TREES'
    for nid in SORC_FROZEN_ORDER:                      # the 2026-10-27 order: IDs that saves hold
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for nid in SORC_FROZEN_ORDER:
        if nid in STAT: statab[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for i, nid in enumerate(SORC_LATE_NODES):          # the Bladestaff talents (2026-12-10), fixed IDs after the staff's records
        nodeperk[nid] = f'{BLADESTAFF_NODES_FIRST_ID + i:06X}:{MOD}'
    for i, nid in enumerate(SORC_LATE_NODES_2):        # the staff's unlock talents (2026-12-11), after the dodge block
        nodeperk[nid] = f'{BLADESTAFF_NODES_2_FIRST_ID + i:06X}:{MOD}'
    for i, nid in enumerate(SORC_LATE_NODES_3):        # Shatter Step as a talent (2026-12-11), after the scaled-spell block
        nodeperk[nid] = f'{BLADESTAFF_NODES_3_FIRST_ID + i:06X}:{MOD}'
    for i, nid in enumerate(SORC_LATE_NODES_4):        # the Sorcerer's Wand (2026-12-29), after Druidcraft's block
        nodeperk[nid] = f'{WAND_NODES_FIRST_ID + i:06X}:{MOD}'
    for i, nid in enumerate(OCCULT_NODES):             # the Occult orb's talents (2026-12-31), after the orb's records
        nodeperk[nid] = f'{OCCULT_NODES_FIRST_ID + i:06X}:{MOD}'
    for i, nid in enumerate(OCCULT_NODES_2):           # Spectral Step, Soul Reap, the Occult stat talents (20:55), after the ready-time globals
        nodeperk[nid] = f'{OCCULT_NODES_2_FIRST_ID + i:06X}:{MOD}'
    for nid in GADGETS_LATE_NODES_3:                   # the droid's pick-one talents (2026-12-11), in the battery block
        nodeperk[nid] = gadget_battery(nid)
    for nid in GADGETS_LATE_NODES_4:                   # Landmines, Cryo Grenade (2026-12-11), in the mines block
        nodeperk[nid] = gadget_mines(nid)
    for nid in DRUID_LATE_NODES_3:                     # the Aspects + Full Moon (2026-12-26), in the aspects block
        nodeperk[nid] = aspect(nid)
    for nid in DRUID_LATE_NODES_4:                     # Entangle (2026-12-27), in its own block
        nodeperk[nid] = entangle(nid)
    for nid in DRUID_LATE_NODES_5:                     # Tornado (2026-12-27), in its own block
        nodeperk[nid] = tornado(nid)
    for nid in SHADOW_LATE_NODES_3:                    # Shadow Clone (2026-12-26), in the clone block
        nodeperk[nid] = shadow_clone(nid)
    sorc = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SORC_RECORDS)}; nxt += len(SORC_RECORDS)
    # Rage (2026-10-27): the same layout
    assert nxt == RAGE_FIRST_ID, f'Rage would not start at 0x{RAGE_FIRST_ID:03X} (0x{nxt:03X})'
    for nid in rage_all:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    for nid in rage_all:
        if nid in STAT: statab[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    rage = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(RAGE_RECORDS)}; nxt += len(RAGE_RECORDS)
    # Sorcery, later (2026-10-27): Mana Burn's and Drowning Orb's Mana restore, and the orb's drain. Append new ones LAST
    assert nxt == SORC_LATE_FIRST_ID, f'Sorcery late records would not start at 0x{SORC_LATE_FIRST_ID:03X} (0x{nxt:03X})'
    sorc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SORC_LATE_RECORDS)}); nxt += len(SORC_LATE_RECORDS)
    # Arcane Archery, later (2026-10-28): Ice Shot's shout and word. Append new ones LAST
    arc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(ICE_LATE_RECORDS)}); nxt += len(ICE_LATE_RECORDS)
    # Sorcery, later (2026-10-28): Shatterveil's tier abilities. Append new ones LAST
    sorc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SHVL_LATE_RECORDS)}); nxt += len(SHVL_LATE_RECORDS)
    sorc.update({k: bladestaff_dodge(k) for k in ('tierveil', 'tierveilme')})   # Veilstep's tier ability (2026-12-11), in the bladestaff block
    # Shadow, later (2026-10-28): Shade Veil's perk, then its records. Append new ones LAST
    assert nxt == 0xAE6, f'Shade Veil would not start at 0xAE6 (0x{nxt:03X})'
    for nid in SHADOW_LATE_NODES:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    shadow.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(SHADE_VEIL_RECORDS)}); nxt += len(SHADE_VEIL_RECORDS)
    shadow.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DARKNESS_RECORDS)}); nxt += len(DARKNESS_RECORDS)
    for nid in SHADOW_LATE_NODES_2:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    shadow.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DARK_SPELL_RECORDS)}); nxt += len(DARK_SPELL_RECORDS)
    shadow.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(NIGHTBLADE_RECORDS)}); nxt += len(NIGHTBLADE_RECORDS)
    # Martial Arts, later (2026-10-28): Dragon's Breath's perk, then its records. Append new ones LAST
    assert nxt == 0xAF5, f"Dragon's Breath would not start at 0xAF5 (0x{nxt:03X})"
    for nid in MARTIAL_LATE_NODES:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    dragon = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(DRAGON_RECORDS)}; nxt += len(DRAGON_RECORDS)
    # Flow State's chain lightning (2026-10-29): one spell on Dragon's Breath's chain lightning effect. Append LAST
    assert nxt == 0xB02, f"Flow State's chain lightning would not start at 0xB02 (0x{nxt:03X})"
    flowchain = f'{nxt:06X}:{MOD}'; nxt += 1
    # Blink Step's swoosh (2026-10-29): its sound, marker and play effect. Append LAST
    sorc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(BLINK_SWOOSH_RECORDS)}); nxt += len(BLINK_SWOOSH_RECORDS)
    # Druid, later (2026-10-29): Wolf Pack's and Nature's Way's perks, then The Hunt's records. Append LAST
    assert nxt == 0xB06, f"Wolf Pack would not start at 0xB06 (0x{nxt:03X})"
    for nid in DRUID_LATE_NODES_2:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    druid.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(HUNT_RECORDS)}); nxt += len(HUNT_RECORDS)
    # Firearms, later (2026-10-29): Ricochet Rounds' perk (the DLL does the rest). Append LAST
    assert nxt == 0xB0E, f"Ricochet Rounds would not start at 0xB0E (0x{nxt:03X})"
    for nid in FIREARMS_LATE_NODES:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    # The Hunt's howl (2026-10-29): its sound and marker. Append LAST
    assert nxt == 0xB0F, f"The Hunt's howl would not start at 0xB0F (0x{nxt:03X})"
    druid.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(HUNT_HOWL_RECORDS)}); nxt += len(HUNT_HOWL_RECORDS)
    # The Hunt's invisible summon art (2026-10-29). Append LAST
    assert nxt == 0xB11, f"The Hunt's summon art would not start at 0xB11 (0x{nxt:03X})"
    druid.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(HUNT_PORTAL_RECORDS)}); nxt += len(HUNT_PORTAL_RECORDS)
    # Firearms, later (2026-11-01): the pistol branch's five perks, then its records. Append LAST
    assert nxt == 0xB12, f"the pistol branch would not start at 0xB12 (0x{nxt:03X})"
    for nid in FIREARMS_LATE_NODES_2:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    pistol = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(PISTOL_RECORDS)}; nxt += len(PISTOL_RECORDS)
    # Arcane Arsenal's arrowhead art objects (2026-11-02). Append LAST
    assert nxt == 0xB23, f"Arcane Arsenal's arrow arts would not start at 0xB23 (0x{nxt:03X})"
    arc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(ARSENAL_ART_RECORDS)}); nxt += len(ARSENAL_ART_RECORDS)
    # The 50%-fever powers as shouts (2026-11-05): a Word + Shout per power. Append LAST
    assert nxt == 0xB26, f"the power shouts would not start at 0xB26 (0x{nxt:03X})"
    shouts = {}
    for nid, _, _, _ in POWER_SHOUTS:
        shouts[nid] = {'word': f'{nxt:06X}:{MOD}', 'shout': f'{nxt + 1:06X}:{MOD}'}; nxt += 2
    # each talent's own cooldown spell + effect (2026-11-05), Ice Shot's too. Append LAST
    assert nxt == 0xB30, f"the talent cooldowns would not start at 0xB30 (0x{nxt:03X})"
    for nid in [n for n, _, _, _ in POWER_SHOUTS] + ['arc3']:
        shouts.setdefault(nid, {}).update({'cdspell': f'{nxt:06X}:{MOD}', 'cdme': f'{nxt + 1:06X}:{MOD}'}); nxt += 2
    # Veil Wyrm's own cooldown (2026-11-05): three gate spells (one per word) + one cooldown. Append LAST
    assert nxt == 0xB3C, f"Veil Wyrm's gates would not start at 0xB3C (0x{nxt:03X})"
    sorc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(WYRM_GATE_RECORDS)}); nxt += len(WYRM_GATE_RECORDS)
    # Sounds on Fan the Hammer and Wrath of the Lightborn (curator's files, 2026-11-05). Append LAST
    assert nxt == 0xB44, f"the new power sounds would not start at 0xB44 (0x{nxt:03X})"
    psound2 = {}
    for key, _, _ in NEW_POWER_SOUNDS:
        psound2[key] = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(('sound', 'marker', 'mgef'))}; nxt += 3
    # Bleeding Shot's musket bleed relay (2026-11-08). Append LAST
    assert nxt == 0xB4A, f"the bleed relay would not start at 0xB4A (0x{nxt:03X})"
    gunhit_extra = {'bleedrelay': f'{nxt:06X}:{MOD}'}; nxt += 1
    # the respec confirm box (curator 2026-11-09; ZP_ProphecyMenu looks it up by this ID). Append LAST
    assert nxt == RESPEC_MSG, f"the respec message would not be 0x{RESPEC_MSG:03X} (0x{nxt:03X})"
    nxt += 1
    # the stagger lockout keyword (2026-11-13, for Zenderal - Enemy Threat's bosses). Append LAST
    assert nxt == STAGGER_LOCKOUT_KW, f"the stagger lockout keyword would not be 0x{STAGGER_LOCKOUT_KW:03X} (0x{nxt:03X})"
    nxt += 1

    # Centurion Armor (2026-11-13): its perk, then its records. Append LAST
    assert nxt == CENTURION_FIRST_ID, f"Centurion Armor would not start at 0x{CENTURION_FIRST_ID:03X} (0x{nxt:03X})"
    for nid in GADGETS_LATE_NODES_2:
        nodeperk[nid] = f'{nxt:06X}:{MOD}'; nxt += 1
    cent = {k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(CENTURION_RECORDS)}; nxt += len(CENTURION_RECORDS)
    # Orbit Ward's own shield (2026-11-14): the spell the talent raises instead of Shatterveil's. Append LAST
    assert nxt == ORBIT_SHIELD_FIRST_ID, f"Orbit Ward's shield would not start at 0x{ORBIT_SHIELD_FIRST_ID:03X} (0x{nxt:03X})"
    sorc.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(ORBIT_SHIELD_RECORDS)}); nxt += len(ORBIT_SHIELD_RECORDS)
    # Starling Power Armor's right-arm global (2026-11-15). Append LAST
    assert nxt == CENTURION_ARM_ID, f"the armor's right-arm global would not be 0x{CENTURION_ARM_ID:03X} (0x{nxt:03X})"
    cent['arm'] = f'{nxt:06X}:{MOD}'; nxt += 1
    # Nightblade as a passive (2026-11-16): the perk's ability and its effect. Append LAST
    assert nxt == NIGHTBLADE_ABILITY_FIRST_ID, f"Nightblade's ability would not start at 0x{NIGHTBLADE_ABILITY_FIRST_ID:03X} (0x{nxt:03X})"
    shadow.update({k: f'{nxt + i:06X}:{MOD}' for i, k in enumerate(NIGHTBLADE_ABILITY_RECORDS)}); nxt += len(NIGHTBLADE_ABILITY_RECORDS)

    assert nxt <= 0xFFF, 'out of ESL range'
    have = enderal_formkeys()
    bad = collections.Counter()

    def remap(t, where, vanilla_ok=False):
        def sub(m):
            r = f'{m.group(1)}:{m.group(2)}'
            if r in newid: return newid[r]
            if m.group(2) in (ORD, SOS) or (r in rec and not vanilla_ok):   # vanilla_ok: a base form Ordinator also overrides
                if r in rec and rec[r][0] == 'Perks': return NEVER
                bad[f'{r} (source record not copied) in {where}'] += 1; return r
            if m.group(2) == MOD: return r
            if r in SUBST: return SUBST[r] or '@@DROP@@'
            if r not in have: bad[f'{r} (not in Enderal) in {where}'] += 1
            return r
        t = FK.sub(sub, t)
        # drop whole YAML list items / lines that referenced a SUBST None
        t = re.sub(r'^- [A-Za-z]+: @@DROP@@\n(?:  .*\n)*', '', t, flags=re.M)
        t = re.sub(r'^.*@@DROP@@.*\n', '', t, flags=re.M)
        t = re.sub(r'^\w+:\n(?=[A-Za-z]|\Z)', '', t, flags=re.M)     # a list emptied by the drop
        return t

    # --- wipe generated folders (keep the prototype's hand-written 0x800-0x807 files)
    keep = {f'{i:06X}' for i in range(0x800, 0x808)} | {'000809', '00080D', '00080E'}     # + 809 PointsEarned, 80D ZP_ProphecyMenu, 80E ZP_ProphecyLevelWatch (hand-written quest)
    for p in glob.glob(os.path.join(ESP, '*', '*.yaml')):
        m = re.search(r' - ([0-9A-F]{6})_', os.path.basename(p))
        if m and m.group(1) not in keep: os.remove(p)
    for p in glob.glob(os.path.join(ESP, '*', '*ZP_Prophecy_TestPerk*')): os.remove(p)

    def write(ty, t):
        t = marksman(t)
        for script_from, script_to in SCRIPT_SWAP.get(ed(t), ()):
            assert t.count(f'- Name: {script_from}\n') == 1, (ed(t), script_from)
            t = t.replace(f'- Name: {script_from}\n', f'- Name: {script_to}\n')
        for pat, repl, want in COPY_EDITS.get(ed(t), ()):
            t, n = re.subn(pat, repl, t, flags=re.M)
            assert n == want, (ed(t), pat, n)
        fk = re.search(r'^FormKey: (.+?)\s*$', t, re.M).group(1)
        h = fk.split(':')[0]
        os.makedirs(os.path.join(ESP, ty), exist_ok=True)
        open(os.path.join(ESP, ty, f'{ed(t)} - {h}_{fk.split(":", 1)[1]}.yaml'), 'w', encoding='utf-8', newline='\r\n').write(t)

    def setstr(t, key, val):
        val = val.replace("'", "''")
        block = f"{key}:\n  TargetLanguage: English\n  Value: '{val}'\n"
        pat = re.compile(rf'^{key}:\n(?:  .*\n)+', re.M)
        if pat.search(t): return pat.sub(lambda m: block, t, count=1)
        return t.replace('\nEditorID: ', f'\nEditorID: ', 1).replace(f'EditorID: {ed(t)}\n', f'EditorID: {ed(t)}\n{block}', 1)

    def lore(t):
        # display strings only ("Value:"/"String:" lines) - never FormKeys or EditorIDs
        def fix(m):
            line = m.group(0)
            for a, b in LORE: line = line.replace(a, b)
            return line
        return re.sub(r'^\s*(?:Value|String): .*$', fix, t, flags=re.M)

    def prereq(parents):
        if not parents: return ''
        out = 'Conditions:\n'
        for i, pnode in enumerate(parents):
            flag = '  Flags:\n  - OR\n' if i < len(parents) - 1 else ''
            out += ('- MutagenObjectType: ConditionFloat\n' + flag +
                    '  Data:\n    MutagenObjectType: HasPerkConditionData\n'
                    f'    Perk: {nodeperk[pnode]}\n  ComparisonValue: 1\n')
        return out

    models, scripts = set(), set()
    # --- copied records
    for fk in copy:
        ty, _, t = rec[fk]
        t = t.replace('\r\n', '\n')
        for f in re.findall(r'^\s+File: (.+?)\s*$', t, re.M): models.add((owner(fk), f.strip("'\"").lower()))
        for n in re.findall(r'^\s+- Name: (\S+)\s*$', t, re.M): scripts.add((owner(fk), n.lower()))
        if ty == 'Perks': continue                       # perks are written per node below
        t = remap(t, ed(t))
        t = re.sub(r'^EditorID: (?:ZP_)?', 'EditorID: ZP_', t, count=1, flags=re.M)
        t = lore(t)
        for old, new in RENAME.items():
            t = re.sub(rf'^(\s*Value: ){re.escape(old)}\s*$', lambda m: m.group(1) + new, t, flags=re.M)
        if ty == 'ConstructibleObjects':
            # Bear Traps' forge recipes stay copied (IDs) but can no longer unlock: Utility Droid owns that perk now
            t = t.replace(nodeperk[DROID_NODE], NEVER)
            if ed(t).startswith('ZP_ORD_Smh_DwarvenAutocannon_Recipe'):
                # the Clockwork Turret's forge recipe neither (2026-12-11): the battery deploys the turret, no item
                assert nodeperk['gad4'] in t, ed(t)
                t = t.replace(nodeperk['gad4'], NEVER)
        if '- Name: ORD_DwarvenAutocannon_Script\n' in t:
            # Clockwork Turret aims itself (curator 2026-10-23): our rebuild of Ordinator's script, same properties
            # (both turrets: the main effect and Overclock's Firing Line one)
            t = t.replace('- Name: ORD_DwarvenAutocannon_Script\n', '- Name: ZP_ClockworkTurretEffect\n')
            t = t.replace('It tracks your line of sight for <dur> seconds', 'It shoots the nearest enemy for <dur> seconds')
        write(ty, t)

    # --- perks, one per node
    for nid, n in nodes.items():
        _, name, desc, seed, folded, parents = n
        if seed:
            t = rec[seed][2].replace('\r\n', '\n')
            # effects of folded perks are appended to this node's
            for a in folded:
                ft = rec[a][2].replace('\r\n', '\n')
                m = re.search(r'^Effects:\n((?:[- ].*\n)*)', ft, re.M)
                if m:
                    if re.search(r'^Effects:\n', t, re.M):
                        t = re.sub(r'^(Effects:\n(?:[- ].*\n)*)', lambda mm: mm.group(1) + m.group(1), t, count=1, flags=re.M)
                    else:
                        t += 'Effects:\n' + m.group(1)
            t = remap(t, name)
        else:
            t = f'FormKey: {nodeperk[nid]}\nEditorID: x\nNumRanks: 1\nPlayable: True\n'
        t = re.sub(r'^FormKey: .*$', f'FormKey: {nodeperk[nid]}', t, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', 'EditorID: ' + perk_edid(n), t, count=1, flags=re.M)
        t = re.sub(r'^NextPerk: .*\n', '', t, flags=re.M)
        t = re.sub(r'^Conditions:\n(?:[- ].*\n)*', '', t, count=1, flags=re.M)
        t = re.sub(r'^(NumRanks: .*\n)', lambda m: prereq(parents) + m.group(1), t, count=1, flags=re.M) if 'NumRanks:' in t else t + prereq(parents)
        t = setstr(t, 'Name', name)
        if desc: t = setstr(t, 'Description', desc)
        elif 'Description:' in t: t = lore(t)
        for vn, ep, old, new in VALUE_EDITS:
            if vn == nid:
                t2 = re.sub(rf'(EntryPoint: {ep}\n(?:  .*\n)*?  Value: ){re.escape(old)}\n', lambda m: m.group(1) + new + '\n', t, count=1)
                assert t2 != t, (nid, ep); t = t2
        if nid == 'ma1':     # Dust Pit Brawler set (2026-11-19): a second entry, +5% of Stamina while it is worn
            ent = re.search(r'^- MutagenObjectType: PerkEntryPointModifyActorValue\n(?:  .*\n)*', t, re.M)
            assert ent and 'EntryPoint: ModAttackDamage\n' in ent.group(0) and '  - RunOnTabIndex: 2\n' in ent.group(0), 'Iron Fist entry'
            e = ent.group(0).replace('  - RunOnTabIndex: 2\n', set_cond('MartialArts', pad='    ') + '  - RunOnTabIndex: 2\n', 1)
            e, n = re.subn(r'^  Value: .*$', f'  Value: {IRON_FIST_SET}', e, count=1, flags=re.M)
            assert n == 1, 'Iron Fist set entry value'
            t = t[:ent.end()] + e + t[ent.end():]
        if nid == 'ma3':     # Stunning Blows: Saboteur restricted to unarmed (right hand item type 0)
            t = add_unarmed(t)
        if nid == 'ma4':     # Breaking Waves: Ordinator's crit damage also needed SpeedMult > 100, which no
            # description mentions; the 40% of Stamina now always applies (curator 2026-11-03)
            speed = ('    - MutagenObjectType: ConditionFloat\n      CompareOperator: GreaterThan\n      Data:\n'
                     '        MutagenObjectType: GetActorValueConditionData\n        ActorValue: SpeedMult\n'
                     '      ComparisonValue: 100\n')
            assert t.count(speed) == 1, ('Breaking Waves speed condition', t.count(speed))
            t = t.replace(speed, '')
        if nid in ('gun2', 'gun3'):   # muskets only (item type 12 on the owner tab, 2026-11-17)
            t = t.rstrip('\n') + '\n' + gun_hit_effect(gunhit, 12)
        if nid == 'gad7':    # Centurion Armor: the power, granted by the menu (perk_powers finds the LesserPower)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + cent['power'] + '\n'
        if nid == 'ma5':
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + flowab + '\n'
        # Sharpshooter, muskets only (curator 2026-10-23): item type 12 on the owner tab
        if nid == 'gun1':   # Quick Reload: its own copy of PerkAbQuickShot (crossbow-type effect only) + the flag gated
            t, n = re.subn(r'  Ability: 106642:Skyrim\.esm\n', f"  Ability: {sharp['qrab']}\n", t)
            assert n == 1, 'Quick Reload ability'
            t, n = re.subn(r'(- MutagenObjectType: PerkEntryPointSelectText\n)(  EntryPoint: SetBooleanGraphVariable\n)',
                           lambda m: m.group(1) + '  Conditions:\n  - Conditions:\n' + MUSKET_TAB_COND + m.group(2), t)
            assert n == 1, 'Quick Reload graph flag'
        if nid == 'gun4':   # Run and Gun: next to its IsSneaking check
            sneak = '        MutagenObjectType: IsSneakingConditionData\n'
            assert t.count(sneak) == 1, 'Run and Gun condition'
            t = t.replace(sneak, sneak + MUSKET_TAB_COND)
        if nid == 'gun5':   # Deadeye: crit/damage entries gated; the enchantment entries lose their "or a bow"
            vats = '  - Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: GetVATSModeConditionData\n'
            assert t.count(vats) == 3, ('Deadeye tab-0 entries', t.count(vats))
            t = t.replace(vats, vats + MUSKET_TAB_COND)
            bow_or = ('    - MutagenObjectType: ConditionFloat\n      Flags:\n      - OR\n      Data:\n'
                      '        MutagenObjectType: GetEquippedItemTypeConditionData\n      ComparisonValue: 7\n')
            assert t.count(bow_or) == 2, ('Deadeye bow-or entries', t.count(bow_or))
            t = t.replace(bow_or, '')
            hit_entry = '- MutagenObjectType: PerkEntryPointSelectSpell\n  Priority: 146\n  Conditions:\n  - RunOnTabIndex: 1\n'
            assert t.count(hit_entry) == 1, ('Deadeye hit-spell entry', t.count(hit_entry))
            t = t.replace(hit_entry, '- MutagenObjectType: PerkEntryPointSelectSpell\n  Priority: 146\n  Conditions:\n' + owner_item_type(12) + '  - RunOnTabIndex: 1\n')
        # Arcane Archery: the hit-spell perks point at the shared gun hit spell (one ApplyCombatHitSpell per hit)
        if nid in ('arc1', 'arc3', 'arc4'):   # bows only (item type 7 on the owner tab, 2026-11-17)
            t = t.rstrip('\n') + '\n' + gun_hit_effect(gunhit, 7)
        if nid in ARC_ABILITY:
            if 'Effects:' not in t: t = t.rstrip('\n') + '\nEffects:\n'
            t = t.rstrip('\n') + '\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + arc[ARC_ABILITY[nid]] + '\n'
        if nid == 'arc3':   # Ice Shot's watcher (records ice shots, puts the old ammo back) - always on with the perk
            t = t.rstrip('\n') + '\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + sharp['icewatchab'] + '\n'
        if nid == 'nec1':   # Corpse Fever: +1 to the summon limit at each FeverStep of Arcane Fever (LastFlattered, negated)
            t = t.rstrip('\n') + '\nEffects:\n' + ''.join(
                '- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
                '    - MutagenObjectType: ConditionFloat\n      CompareOperator: LessThanOrEqualTo\n      Data:\n'
                '        MutagenObjectType: GetActorValueConditionData\n        ActorValue: LastFlattered\n'
                f'      ComparisonValue: {-step}\n  EntryPoint: ModCommandedActorLimit\n  PerkConditionTabCount: 2\n'
                '  Modification: Add\n  Value: 1\n' for step in range(NEC['FeverStep'], 101, NEC['FeverStep']))
        if nid in NEC_ABILITY:   # the two powers (Dark Effigy is a spell: write_menu grants it)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + nec[NEC_ABILITY[nid]] + '\n'
        if nid in OCCULT_SHOUT_NODES:   # the Occult shout talents' powers (convert_powers_to_shouts turns them into shouts)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + occult_shout(nid, 'power') + '\n'
        if nid == 'occ1':               # Soulglass: the Soul Offering power (perk_powers: the menu AddSpells it)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + occult_offering('power') + '\n'
        if nid in FAITH_NEW:      # the 2026-10-25 Faith rework: the old talent's entry points and script out
            t = re.sub(r'^Effects:\n(?:[- ].*\n)*', '', t, count=1, flags=re.M)
            t = re.sub(r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
            assert 'Effects:' not in t and 'VirtualMachineAdapter' not in t, f'{nid}: old perk body left'
            t = t.rstrip('\n') + '\n' + FAITH_NEW[nid](faith)
        if nid == DROID_NODE:      # Bear Traps' (and Lockjaw's) entry points out, the Utility Droid power in
            t, n_eff = re.subn(r'^Effects:\n(?:[- ].*\n)*', '', t, count=1, flags=re.M)
            assert n_eff == 1 and 'Effects:' not in t, 'Bear Traps perk effects not where expected'
            # ...and its perk-script fragment (the "pick up a bear trap" activate entry it hooked is gone)
            t, n_vm = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
            assert n_vm == 1 and 'PRKF_ORD' not in t, 'Bear Traps perk script not where expected'
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + droid['power'] + '\n'
        if nid == 'shd6':      # Shade Veil: the mist while sneaking, and harder to detect (Enderal's own entry point)
            t = t.rstrip('\n') + ('\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + shadow['veilab'] +
                                  '\n- MutagenObjectType: PerkEntryPointModifyValue\n  EntryPoint: ModDetectionSneakSkill\n'
                                  f'  PerkConditionTabCount: 2\n  Modification: Add\n  Value: {SHADE_VEIL_DETECT}\n')
        if nid == 'shd3':      # Nightblade (2026-11-16): the dash listener as a constant ability, no spell to cast
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + shadow['nbab'] + '\n'
        if nid == 'shd1':      # Gather Shadows: the Darkness ability (the DLL writes the count into its magnitude)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + shadow['darkab'] + '\n'
        if nid == 'shd5':      # Nightfall: the power (the four spells are granted by the menu, SHADOW_GRANTS)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + shadow['power'] + '\n'
        if nid == 'dru2':      # The Hunt: the power (the menu AddSpells perk powers)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + druid['huntpower'] + '\n'
        if nid == 'dru9':      # Wolf Pack: room for the second wolf while the first is out (The Hunt's script calls it)
            t = t.rstrip('\n') + '\n' + summon_room('HasMagicEffectConditionData', 'MagicEffect', druid['wolfme1'])
        if nid == 'dru10':     # Nature's Way: one more summon while a totem stands (totems are summons)
            t = t.rstrip('\n') + '\n' + summon_room('HasMagicEffectKeywordConditionData', 'Keyword', TOTEM_KEYWORD)
        if nid in ASPECT_NODES:   # an Aspect: its constant ability (ZP_AspectEffect)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + aspect(ASPECT_NODES[nid] + 'ab') + '\n'
        if nid == 'shd8':      # Shadow Clone: its constant ability on the player (ZP_ShadowClonePlayerEffect, 01:00)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + shadow_clone('cloneplab') + '\n'
        if nid == 'dru16':     # Entangle: the ability that hears the player's hits (ZP_EntangleEffect)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + entangle('vineab') + '\n'
        if nid == 'dru15':     # Full Moon: the power (a shout after convert_powers_to_shouts)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + aspect('moonpower') + '\n'
        if nid == 'dru7':      # Force of Nature: the power, and room for the familiars while the form lasts
            t = t.rstrip('\n') + '\n' + druid_perk(druid)
        if nid == 'sor11':     # Arcane Bladestaff: the attune power (the menu AddSpells perk abilities)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + bladestaff('power') + '\n'
        if nid == 'gad10':     # Landmines: the power (menu-granted, as every gadget power)
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + gadget_mines('minepower') + '\n'
        if nid == 'gad11':     # Cryo Grenade: the power
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + gadget_mines('cryopower') + '\n'
        if nid == 'sor10':     # Drowning Orb: the ability that restores the player's Mana inside the orb
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + sorc['orbwatch'] + '\n'
        if nid == 'sor9':      # Veil Wyrm: Mana Burn's half-cost spells while the shout's marker is on
            t = t.rstrip('\n') + '\n' + sorc_perk(sorc)
        if nid == 'sor2':      # Orbit Ward: the ability that raises it while casting
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + sorc['orbitab'] + '\n'
        if nid in SHVL_TIERS:  # Bursting Effigy: the ability that gives the Psionics tier
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + sorc[SHVL_TIERS[nid][0]] + '\n'
        if nid in ('rge1', 'rge9'):      # Rage: the stack damage bonus / Vehemence's free power attacks
            t = t.rstrip('\n') + '\n' + rage_perk(nid, rage)
        if nid in GLORY_ABILITY:
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + glory[GLORY_ABILITY[nid]] + '\n'
        if nid in STAT:
            t = t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + statab[nid] + '\n'
        if nid == 'glo1':      # the player keeps full speed in Seismic Stomp's slow time (as Ordinator's Quick Reflexes)
            t += ('- MutagenObjectType: PerkEntryPointModifyValue\n  Conditions:\n  - RunOnTabIndex: 1\n    Conditions:\n'
                  '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: EPMagic_SpellHasKeywordConditionData\n'
                  f"        Keyword: {glory['slowkw']}\n      ComparisonValue: 1\n  EntryPoint: ModPlayerMagicSlowdown\n"
                  '  PerkConditionTabCount: 2\n  Value: 1\n')
        if nid in ('gun9', 'gun11'):
            t = t.rstrip('\n') + '\n' + pistol_perk(nid, pistol, glory)
        if nid == 'dru19':     # 20:45: every wind spell x (1 + WIND_SCALING x Elementalism), Arcane Might's entry shape with the AV multiplier
            t = (t.rstrip('\n') + '\nEffects:\n- MutagenObjectType: PerkEntryPointModifyActorValue\n  Conditions:\n  - RunOnTabIndex: 1\n    Conditions:\n'
                 '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: EPMagic_SpellHasKeywordConditionData\n'
                 f"        Keyword: {tornado('windkw')}\n      ComparisonValue: 1\n  EntryPoint: ModSpellMagnitude\n  PerkConditionTabCount: 3\n"
                 f'  ActorValue: Destruction\n  Value: {WIND_SCALING}\n  Modification: MultiplyOnePlusAVMult\n')
        write('Perks', t)

    # --- hand-built records
    write_gunhit(gunhit, newid, nodeperk, write, deadeye, bleedsnd, arc, sharp, glory, gunhit_extra)
    write_flow(flowab, flowme, newid, write, nova, flowchain, dragon['Shockme'])
    write_droid(droid, write)
    write_centurion(cent, write, nova)
    write_never(write)
    write_dummies(write)
    # add_fever(newid, write, rec) - off since 2026-10-25 (curator): Faith's free heals no longer raise Arcane Fever
    add_tripwire_blast(newid, write, blast)
    write_glory(glory, write, droid['stg'])
    write_arcane(arc, newid, write, sharp)
    write_necro(nec, nodeperk, write)
    # Quick Reload's own weapon-speed ability: PerkAbQuickShot 106642 (Enderal SE - Crossbows' winning copy, shared with
    # Enderal's Rapid Shot) minus its bow half - Sharpshooter is muskets only
    write('Spells', f"FormKey: {sharp['qrab']}\nEditorID: ZP_Prophecy_QuickReload_Ability\nName:\n  TargetLanguage: English\n"
                    "  Value: Quick Reload\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Type: Ability\nCastType: ConstantEffect\nEffects:\n- BaseEffect: 105F17:Skyrim.esm\n  Data:\n    Magnitude: 1.3\n"
                    "  Conditions:\n  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetEquippedItemTypeConditionData\n"
                    "      ItemSource: Right\n    ComparisonValue: 12\n")
    write('SoundDescriptors', f"""FormKey: {pointsnd['sound']}
EditorID: ZP_Prophecy_PointGainedSound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {POINT_SOUND}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    write('SoundMarkers', f"FormKey: {pointsnd['marker']}\nEditorID: ZP_Prophecy_PointGainedMarker\nSoundDescriptor: {pointsnd['sound']}\n")
    for k, fk in enumerate(notes, 1):     # UI category + 2D output: heard while the menu pauses the game
        write('SoundDescriptors', f"""FormKey: {fk}
EditorID: ZP_Prophecy_SelectNote_{k:02d}
Type: Standard
Category: 064451:Skyrim.esm
SoundFiles:
- Data\\Sound\\FX\\Zenderal\\Prophecy\\ZEN_ProphecyNote_{k:02d}.wav
OutputModel: 0B75FB:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    for key, spell_src, name, wav in POWER_SOUNDS:
        add_power_sound(newid, write, psound[key], key, spell_src, name, wav)
    add_smoke_invisibility(newid)
    fix_smoke_blind(nodeperk['gad6'])
    write_gadget_battery(write, nodeperk, droid, cent)    # after the power sounds and the smoke's invisibility: it moves those effects
    write_gadget_mines(write, blast, glory, arc, sharp)   # after write_arcane (its explosion is read back) and write_gadget_battery
    write_gadget_sunder(write)
    write_stats(nodes, statab, ratemgef, write)
    write_holy(hidx, hcopy, remap, write, faith)
    write_faith(faith, newid, write)
    write_shadow(shadow, write, nodeperk)
    write_shadow_clone(write, shadow, nodeperk)      # after write_shadow: it adds an effect to the written Nightblade proc
    write_druid(druid, write)
    write_hunt(druid, write, nodeperk)
    write_aspects(write, druid)
    write_entangle(write)
    write_tornado(write)
    write_sorcerer(sorc, write)
    write_unsold_tomes(write)
    write_dragons_breath(dragon, write, sharp, arc)
    write_pistols(pistol, nodeperk, write, glory)
    write_rage(rage, nodeperk, write, dragon, flowchain, pistol, droid['stg'], arc, sorc, cent, (glory['bleedspell'], glory['bleedme']))
    write_occult(write, nodeperk)                     # before convert_powers_to_shouts: its powers become the Occult shouts
    shout_grants = convert_powers_to_shouts(shouts, nodeperk, write, {'faith4': newid[htm('000829')]})
    shouts['dru15'] = {'word': aspect('moonword'), 'shout': aspect('moonshout'), 'cdspell': aspect('mooncd'), 'cdme': aspect('mooncdme')}
    shout_grants.update(convert_powers_to_shouts(shouts, nodeperk, write, {}, entries=FULL_MOON_SHOUT))
    for nid in OCCULT_SHOUT_NODES:
        shouts[nid] = {k: occult_shout(nid, k) for k in ('word', 'shout', 'cdspell', 'cdme')}
    shout_grants.update(convert_powers_to_shouts(shouts, nodeperk, write, {}, entries=[(n, e, c, f) for n, e, _, c, f in OCCULT_SHOUTS], native_cooldown=True))
    add_talent_cooldown('ZP_Prophecy_IceShot', 'Ice Shot', arc['icepower'], ARC['IceCooldown'], shouts['arc3'], write)
    for key, name, wav in NEW_POWER_SOUNDS:
        add_sound_to_spell(write, psound2[key], key, {'Fan the Hammer': pistol['fanpower'],
                                                      'Wrath of the Lightborn': newid[htm('000829')]}[name], name, wav)

    if bad:
        for k, v in sorted(bad.items()): print('UNRESOLVED', v, k)
        sys.exit('unresolved references - fix SPEC or the source trees')
    copy_assets(models, scripts)
    copy_holy_assets(hidx, hcopy)
    copy_centurion_assets()
    write_bladestaff(write, nodeperk)                 # before the menu: the staff is the root's gift (GIFTS)
    write_bladestaff_models(write)                    # the other ten looks + the forge recipes between them (2027-01-01)
    write_elemental_sunder(write)                     # Elemental Rounds' armor strip (2027-01-01 20:30)
    write_menu(nodes, nodeperk, write, {'nec2': nec['effspell'],      # spells: AddPerk would not teach them
                                        'faith1': newid[htm('000826')], 'faith4': newid[htm('000829')],
                                        **SHADOW_GRANTS, 'shd7': shadow['dspell'], **DRUID_GRANTS, 'dru1': druid['craftspell'],
                                        **{nid: s[1] for nid, s in SORC_SPELLS.items()},
                                        'arc3': arc['iceshout'],                # a shout: the menu teaches its word
                                        'sor9': WYRM_SHOUT,                     # Veil Wyrm: all three words
                                        **shout_grants})                        # the 50%-fever powers, as shouts (replaces faith4's spell)
    guard_staggers(write)
    write_set_counters(write)
    write_smite_sunder(write, faith)
    write_smite_empowered(write, faith)
    write_effigy_ai(write)
    write_player_allies(write)
    # the fixed IDs sit after everything allocated in sequence: a new record appended above must start past them
    assert nxt <= SET_COUNTER_FIRST, f'allocated records reach 0x{nxt:03X}, into the set counters at 0x{SET_COUNTER_FIRST:03X}'
    nxt = TORNADO_FIRST_ID + len(TORNADO_RECORDS)
    assert TORNADO_FIRST_ID == ENTANGLE_FIRST_ID + len(ENTANGLE_RECORDS), 'Tornado sits right after the Entangle block (now closed)'
    assert ENTANGLE_FIRST_ID == ASPECT_TOTEM_FIRST_ID + len(ASPECT_TOTEM_RECORDS), 'Entangle sits right after the totem block (now closed)'
    assert ASPECT_TOTEM_FIRST_ID == SHADOW_CLONE_FIRST_ID + len(SHADOW_CLONE_RECORDS), 'the totem lists sit right after the Shadow Clone block'
    print(f'records copied {len(copy)}, perks {len(nodes)}, next free ID 0x{nxt:03X}, models {len(models)}, scripts {len(scripts)}')


def write_stats(nodes, statab, ratemgef, write):
    """One constant ability per stat talent, plus the Health/Mana regen MGEFs (AbFortifyStaminaRate's copies)."""
    src = open(os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', 'AbFortifyStaminaRate - 105F21_Skyrim.esm.yaml'),
               encoding='utf-8').read().replace('\r\n', '\n')
    for key, edid, name, av in STAT_RATE_MGEFS:
        t = re.sub(r'^FormKey: .*$', f'FormKey: {ratemgef[key]}', src, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        t = re.sub(r'^Name:\n(?:  .*\n)+', f'Name:\n  TargetLanguage: English\n  Value: {name}\n', t, count=1, flags=re.M)
        t = re.sub(r'^Description:\n(?:  .*\n)+', "Description:\n  TargetLanguage: English\n  Value: ''\n", t, count=1, flags=re.M)
        t, n = re.subn(r'^  ActorValue: StaminaRateMult$', f'  ActorValue: {av}', t, flags=re.M)
        assert n == 1, edid
        write('MagicEffects', t)
    for nid, ab in statab.items():
        kind, mag = STAT[nid]
        name = nodes[nid][1].replace("'", "''")
        effs = ''.join(f'- BaseEffect: {ratemgef[e[1:]] if e.startswith("@") else e + ":Skyrim.esm"}\n  Data:\n    Magnitude: {mag}\n'
                       for e in STAT_FX[kind][0])
        write('Spells', f"FormKey: {ab}\nEditorID: {perk_edid(nodes[nid])}_Ability\nName:\n  TargetLanguage: English\n"
                        f"  Value: '{name}'\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                        f"Type: Ability\nCastType: ConstantEffect\nEffects:\n{effs}")


# ------------------------------------------------------------------------------------------------ Faith rework
# (curator 2026-10-25) Allocated after the Holy Templar block, 0xA63+. Append new ones LAST.
FAITH_RECORDS = ('rpab', 'rpme', 'rpvis', 'smitespell', 'smiteme',
                 'rparmo', 'rparma',     # Righteous Path's visible ward (curator 2026-10-25)
                 'wrathgate', 'wrathcloak', 'wrathfever')   # Wrath of the Lightborn's cast-time fever gate (wrath_split)
WEAPMATERIALSILVER = '10AA1A:Skyrim.esm'
SMITE_CHANCE = 15
# Righteous Path's conditions: blocking, with a spell or nothing in the left hand (Dual Wield Parrying blocks that way)
RP_BLOCKING = ('  Conditions:\n'
               '  - MutagenObjectType: ConditionFloat\n    Flags:\n    - OR\n    Data:\n'
               '      MutagenObjectType: GetEquippedItemTypeConditionData\n      ItemSource: Left\n    ComparisonValue: 0\n'
               '  - MutagenObjectType: ConditionFloat\n    Data:\n'
               '      MutagenObjectType: GetEquippedItemTypeConditionData\n      ItemSource: Left\n    ComparisonValue: 9\n'
               '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsBlockingConditionData\n'
               '    ComparisonValue: 1\n')
def smite_entry(empowered, spell):
    """faith3's ApplyCombatHitSpell entry: silver melee weapons, with (1) or without (0) ZP_SmiteEmpowered on the
    weapon. The two entries are exclusive, so which one the engine reads first never matters. Tab 2 (the target) must
    be alive (curator 2026-12-07: Smite proc'd on corpses)."""
    def kw(keyword, value):
        return ('    - MutagenObjectType: ConditionFloat\n      Data:\n'
                f'        MutagenObjectType: HasKeywordConditionData\n        Keyword: {keyword}\n'
                f'      ComparisonValue: {value}\n')
    alive = ('  - RunOnTabIndex: 2\n    Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n'
             '        MutagenObjectType: GetDeadConditionData\n      ComparisonValue: 0\n')
    return ('- MutagenObjectType: PerkEntryPointSelectSpell\n  Conditions:\n  - RunOnTabIndex: 1\n    Conditions:\n'
            + kw(WEAPMATERIALSILVER, 1) + kw(WEAPTYPEBOW, 0) + kw(smite_empowered('kw'), empowered) + alive
            + f'  EntryPoint: ApplyCombatHitSpell\n  PerkConditionTabCount: 3\n  Spell: {spell}\n')


FAITH_NEW = {
    'faith1': lambda f: '',      # Consecrate Dead: the spell is granted by the menu (write_menu grants)
    'faith2': lambda f: f"Effects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: {f['rpab']}\n",
    # Smite: its own combat hit spell, on melee hits only (bows and muskets keep the shared gun hit spell: one
    # ApplyCombatHitSpell per hit)
    # (2026-12-05) two exclusive entries: a weapon with ZP_SmiteEmpowered (Relentless) takes the empowered copy
    'faith3': lambda f: ('Effects:\n' + smite_entry(0, f['smitespell'])
                         + smite_entry(1, smite_empowered('hitspell'))),
    'faith4': lambda f: '',      # Wrath of the Lightborn: granted by the menu
}


def write_faith(f, newid, write):
    """Righteous Path (Kittytails' Sunlight Targe as a passive block ward, without the summoned shield: equipping it
    would push a spell out of the left hand) and Smite (Hallowed Flare's sky-bolt on a silver hit)."""
    def mgef(fk, edid, name, desc, extra, cast='ConstantEffect', target='', shader=''):
        write('MagicEffects', f"""FormKey: {fk}
EditorID: {edid}
{extra}Name:
  TargetLanguage: English
  Value: {name}
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Painless
{'' if desc else '- HideInUI' + chr(10)}{shader}Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: {cast}
{target}DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: '{desc}'
""")
    mgef(f['rpme'], 'ZP_Prophecy_RighteousPath_Effect', 'Righteous Path',
         'While you block with a spell or nothing in your left hand, each attacker you block is struck by a beam of light, for 10 Mana.',
         'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_RighteousPathEffect\n    Properties:\n'
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CounterSpell\n      Object: {newid[htm('000863')]}\n"
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: HitSFX\n      Object: {newid[htm('00085D')]}\n"
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: ExplosionArtEffect\n      Object: {newid[htm('00085E')]}\n"
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: WardShield\n      Object: {f['rparmo']}\n")
    # The ward's trigger (2026-10-25; was the first version's body glow): condition-gated on the ability like the
    # resistances, so the engine starts it for any block - Dual Wield Parrying's forced block raises no block events.
    mgef(f['rpvis'], 'ZP_Prophecy_RighteousPath_WardEffect', 'Righteous Path', '',
         'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_RighteousPathWard\n    Properties:\n'
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: WardShield\n      Object: {f['rparmo']}\n")
    # The ward you see: Kittytails' Sunlight Targe shield (its mesh carries Prn = SHIELD, so it sits on the left
    # forearm), copied into the FX01 slot (61) so wearing it leaves the left hand - and a spell in it - alone.
    # ZP_RighteousPathEffect puts it on while the ward is up. No enchantment, rating, shield flag or block keyword.
    path = lambda ty, fk: glob.glob(os.path.join(ESP, ty, f"* - {fk.split(':')[0]}_*"))[0]
    def sub1(t, pat, rep, what):
        t, n = re.subn(pat, rep, t, count=1, flags=re.M)
        assert n == 1, f'Righteous Path ward: {what}'
        return t
    a = open(path('ArmorAddons', newid[htm('000846')]), encoding='utf-8').read().replace('\r\n', '\n')
    a = sub1(a, r'^FormKey: .*$', f"FormKey: {f['rparma']}", 'ARMA FormKey')
    a = sub1(a, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_RighteousPath_WardAA', 'ARMA EditorID')
    a = sub1(a, r'^  - Shield$', '  - FX01', 'ARMA slot')
    fp1 = f'    File: Lightpower\\{HOLY_WARD_1ST}\n    Data: 0x020000000000000000000000\n'
    a = sub1(a, r'^(WorldModel:\n(?:  .*\n)*)', lambda m: m.group(1) + 'FirstPersonModel:\n  Male:\n' + fp1 + '  Female:\n' + fp1,
             'ARMA first-person model')
    write('ArmorAddons', a)
    o = open(path('Armors', newid[htm('00082D')]), encoding='utf-8').read().replace('\r\n', '\n')
    o = sub1(o, r'^FormKey: .*$', f"FormKey: {f['rparmo']}", 'ARMO FormKey')
    o = sub1(o, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_RighteousPath_Ward', 'ARMO EditorID')
    o = sub1(o, r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', 'ARMO script')
    o = sub1(o, r'^ObjectEffect: .*\n', '', 'ARMO enchantment')
    o = sub1(o, r'^  - Shield$', '  - FX01', 'ARMO slot')
    o = sub1(o, r'^EquipmentType: .*\n', '', 'ARMO equip type')
    o = sub1(o, r'^Keywords:\n- 0965B2:Skyrim\.esm\n', '', 'ARMO shield keyword')
    o = sub1(o, r'^Armature:\n- .*$', f"Armature:\n- {f['rparma']}", 'ARMO armature')
    o = sub1(o, r'^ArmorRating: .*$', 'ArmorRating: 0', 'ARMO rating')
    o = sub1(o, r'^- Shield\n', '', 'ARMO shield flag')
    write('Armors', o)
    write('Spells', f"""FormKey: {f['rpab']}
EditorID: ZP_Prophecy_RighteousPath_Ability
Name:
  TargetLanguage: English
  Value: Righteous Path
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {f['rpme']}
  Data: {{}}
- BaseEffect: 053124:Skyrim.esm
  Data:
    Magnitude: 25
""" + RP_BLOCKING + """- BaseEffect: 0E40D3:Skyrim.esm
  Data:
    Magnitude: 100
""" + RP_BLOCKING + f"""- BaseEffect: {f['rpvis']}
  Data: {{}}
""" + RP_BLOCKING)
    # Smite: the hit places Hallowed Flare's own explosion on the target, which drops the player's sky-bolt there
    mgef(f['smiteme'], 'ZP_Prophecy_Smite_Effect', 'Smite', '',
         'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_HolyPlaceExplosion\n    Properties:\n'
         f"    - MutagenObjectType: ScriptObjectProperty\n      Name: ExplosionRef\n      Object: {newid[htm('000841')]}\n",
         cast='FireAndForget', target='TargetType: Touch\n')
    write('Spells', f"""FormKey: {f['smitespell']}
EditorID: ZP_Prophecy_Smite_HitSpell
Name:
  TargetLanguage: English
  Value: Smite
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
CastType: FireAndForget
TargetType: Touch
Effects:
""" + ''.join(f"""- BaseEffect: {f['smiteme']}
  Data: {{}}
  Conditions:
  - MutagenObjectType: ConditionFloat
    CompareOperator: LessThan
    Data:
      MutagenObjectType: GetRandomPercentConditionData
    ComparisonValue: {chance}
""" + set_cond('Faith', worn) for chance, worn in ((SMITE_CHANCE, False), (SMITE_CHANCE * 2, True))))
    # (Set of the Lightborn Penitent, 2026-11-19: the second effect, twice the chance, while the set is worn in full;
    # the two are exclusive, so one hit never drops two bolts)


def wrath_split(t, ty, faith, write):
    """Wrath of the Lightborn (fixed 2026-10-25). Its first version carried "Arcane Fever below 50%" as a condition on
    every effect - but the engine re-checks an active effect's conditions, and the cast's own +50% fever then failed
    them, so the cloak stopped after one volley. Now the learned spell (this record, 0xA43, no Mana) holds only the gate
    effect: ZP_WrathGate checks the fever ONCE, at cast, then casts the real cloak (wrathcloak, no conditions, runs its
    full 60 s) and the fever spell (wrathfever, Enderal's 11A4B6 at HOLY_WRATH_FEVER). Returns the gate spell's text."""
    cloak = re.sub(r'^FormKey: .*$', f"FormKey: {faith['wrathcloak']}", t, count=1, flags=re.M)
    cloak = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Holy_WrathoftheLightborn_Cloak', cloak, count=1, flags=re.M)
    assert 'Conditions:' not in cloak, 'Wrath cloak must carry no conditions'
    write(ty, cloak)
    write('Spells', f"""FormKey: {faith['wrathfever']}
EditorID: ZP_Holy_WrathoftheLightborn_Fever
Name:
  TargetLanguage: English
  Value: Wrath of the Lightborn
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
CastType: FireAndForget
Effects:
- BaseEffect: {FEVER}
  Data:
    Magnitude: {HOLY_WRATH_FEVER}
    Duration: 1
""")
    write('MagicEffects', f"""FormKey: {faith['wrathgate']}
EditorID: ZP_Holy_WrathoftheLightborn_Gate
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_WrathGate
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: CloakSpell
      Object: {faith['wrathcloak']}
    - MutagenObjectType: ScriptObjectProperty
      Name: FeverSpell
      Object: {faith['wrathfever']}
    - MutagenObjectType: ScriptFloatProperty
      Name: MaxFever
      Data: {float(HOLY_WRATH_FEVER)}
Name:
  TargetLanguage: English
  Value: Wrath of the Lightborn
MenuDisplayObject: 1097CA:Skyrim.esm
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Painless
MagicSkill: Restoration
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
CastingArt: 01C859:Skyrim.esm
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: 'For 60 seconds, bolts of sunlight strike enemies within 20 feet of you for 40 damage each. Undead take double damage. Costs {HOLY_WRATH_FEVER}% Arcane Fever; cannot be cast at {HOLY_WRATH_FEVER}% or more.'
""")
    t, n = re.subn(r'^Effects:\n(?:[- ].*\n)*', f"Effects:\n- BaseEffect: {faith['wrathgate']}\n  Data: {{}}\n", t,
                   count=1, flags=re.M)
    assert n == 1, 'Wrath effects block'
    return t


def write_holy(hidx, hcopy, remap, write, faith):
    """Holy Templar Magic's records, rebalanced (HOLY_COST/HOLY_EDITS) and repointed at Enderal forms."""
    hits = collections.Counter()
    for fk in hcopy:
        ty, _, t = hidx[fk]
        t = t.replace('\r\n', '\n')
        for sp, eff, field, old, new in HOLY_EDITS:
            if fk == htm(sp):
                pat = rf'(- BaseEffect: {eff}:{re.escape(HTM)}\n  Data:\n(?:    .*\n)*?    {field}: ){re.escape(old)}\n'
                t, n = re.subn(pat, lambda m: m.group(1) + new + '\n', t)
                assert n == 1, ('Holy edit', sp, eff, field, old)
                hits['edit'] += 1
        if fk in HOLY_COST:
            t, n = re.subn(r'^BaseCost: .*$', f'BaseCost: {HOLY_COST[fk]}', t, count=1, flags=re.M)
            assert n == 1 and 'ManualCostCalc' in t, ('Holy cost', fk)
            hits['cost'] += 1
        # magicPlaceExplosionScript / MagicPlaceHazard are vanilla scripts Enderal does not ship (triage 2026-10-25):
        # the first is re-written as ZP_HolyPlaceExplosion; Sanctuary's hazard already comes from its SpawnHazard
        # archetype (as Enderal's own Circle of Protection), so its MagicPlaceHazard goes. AshPileObject named a
        # Dragonborn form: without it the script's AttachAshPile uses the default pile.
        t, n = re.subn(r'^  - Name: magicPlaceExplosionScript$', '  - Name: ZP_HolyPlaceExplosion', t, flags=re.M)
        hits['explosion script'] += n
        t, n = re.subn(r'^  - Name: MagicPlaceHazard\n    Properties:\n(?:    .*\n)*', '', t, flags=re.M)
        hits['hazard script'] += n
        t, n = re.subn(r'^    - MutagenObjectType: ScriptObjectProperty\n      Name: AshPileObject\n      Object: .*\n', '', t, flags=re.M)
        hits['ash pile'] += n
        # Consecrate Dead on skeletons (curator 2026-11-08: "doesn't work on skeletons"): the corpse effect refused any
        # body whose race carries MagicNoReanimate 06F6FB, which Enderal's SkeletonRace and Mihail's skeleton race do;
        # the condition goes (the undead damage/stagger parts key on ActorTypeUndead, which skeletons have)
        if ed(t) == '_LIP_ConsecrateMGEF':
            t, n = re.subn(r'- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: HasKeywordConditionData\n'
                           r'    Keyword: 06F6FB:Skyrim\.esm\n', '', t)
            assert n == 1, ('Consecrate MagicNoReanimate condition', n)
            hits['consecrate skeletons'] += 1
        t = remap(t, ed(t), vanilla_ok=True)
        t = re.sub(r'^EditorID: _LIP_', 'EditorID: ZP_Holy_', t, count=1, flags=re.M)
        def rename(m):
            line = m.group(0)
            for a, b in HOLY_RENAME: line = line.replace(a, b)
            return line
        t = re.sub(r'^\s*(?:Value|String): .*$', rename, t, flags=re.M)
        if fk == htm('000829'):
            t = wrath_split(t, ty, faith, write)
            hits['wrath'] += 1
        # 2026-11-20 (AmiableGlobe: "Consecrate Dead only restores Health and Mana"): the Magicka effect restores Stamina
        # as its second value, and Kittytail's record carries no SecondActorValueWeight (the engine's default is 0)
        if re.search(r'^EditorID: ZP_Holy_ConsecrateHealMagickaStaminaMGEF\s*$', t, re.M):
            t, n = re.subn(r'^SecondActorValue: Stamina\n', 'SecondActorValue: Stamina\nSecondActorValueWeight: 1\n', t, count=1, flags=re.M)
            assert n == 1, 'Consecrate second value'
            hits['consecrate stamina'] += 1
        if re.search(r'^EditorID: ZP_Holy_ConsecrateDeadHeal\s*$', t, re.M):   # Lightborn Penitent set: +50%
            t = set_bonus_effects(t, 'Faith', 0.5, 'Consecrate Dead heal')
            hits['set bonus'] += 1
        write(ty, t)
    assert hits == {'edit': len(HOLY_EDITS), 'cost': len(HOLY_COST), 'explosion script': 4, 'hazard script': 1,
                    'ash pile': 1, 'wrath': 1, 'consecrate skeletons': 1, 'consecrate stamina': 1, 'set bonus': 1}, hits


def copy_holy_assets(hidx, hcopy):
    """The mod's loose meshes, sound and scripts that the copied records name (vanilla paths stay in Enderal's BSAs)."""
    assets = os.path.join(PATCH, 'assets')
    shutil.rmtree(os.path.join(assets, 'sound'), ignore_errors=True)
    n = 0
    for fk in hcopy:
        t = hidx[fk][2]
        for f in re.findall(r'^\s+File: (.+?\.nif)\s*$', t, re.M | re.I):
            src = os.path.join(HTM_RAW, 'meshes', f.strip("'\"").replace('\\', os.sep))
            if os.path.isfile(src):
                dst = os.path.join(assets, 'meshes', f.strip("'\"").lower().replace('\\', os.sep))
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); n += 1
        for f in re.findall(r'^- (data\\sound\\.+?\.wav)\s*$', t, re.M | re.I):
            src = os.path.join(HTM_RAW, f[5:].replace('\\', os.sep))
            if os.path.isfile(src):
                dst = os.path.join(assets, f[5:].lower().replace('\\', os.sep))
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); n += 1
        for s in re.findall(r'^  - Name: (_LIP_\w+)\s*$', t, re.M | re.I):
            src = os.path.join(HTM_RAW, 'scripts', s.lower() + '.pex')
            assert os.path.isfile(src), f'Holy Templar script {s} not in {HTM_RAW}'
            shutil.copyfile(src, os.path.join(PATCH, 'Scripts', 'compiled', s.lower() + '.pex')); n += 1
    # Righteous Path's ward in first person (curator 2026-10-25: "a white mesh in the effect"): HolyShield:0 is a disc
    # drawn with textures\white.dds that the effect shader softens by view angle - a glow from the third-person camera,
    # a white sheet at first person's close, grazing angle. The first-person model is the same mesh with that shape
    # DETACHED: its entry in its parent's child list set to -1 (rewritten in place, file size unchanged). The first
    # version only set the shape's hidden flag and it still drew in game (2026-10-26) - attaching armor 3D can re-show
    # culled shapes. The glow spot (HolyShield:1) and particles stay.
    sys.path.insert(0, os.path.join(REPO, 'src', 'HorseCloakFluffFix', 'tools'))
    import nif
    src = os.path.join(assets, 'meshes', 'lightpower', 'holyshield.nif')
    m = nif.Nif(src)
    disc = [i for i, (typ, p, _) in enumerate(m.blocks)
            if typ == 'BSTriShape' and m.string(struct.unpack_from('<i', m.data, p)[0]) in HOLY_WARD_1ST_DROP]
    assert len(disc) == len(HOLY_WARD_1ST_DROP), f'{HOLY_WARD_1ST_DROP} not all found once in holyshield.nif'
    hit = 0
    for typ, p, _ in m.blocks:
        if typ not in ('NiNode', 'BSFadeNode'):
            continue
        q = p + 8 + 4 * struct.unpack_from('<I', m.data, p + 4)[0] + 4 + 4 + 12 + 36 + 4 + 4   # NiAVObject -> children
        for k in range(struct.unpack_from('<I', m.data, q)[0]):
            if struct.unpack_from('<i', m.data, q + 4 + 4 * k)[0] in disc:
                struct.pack_into('<i', m.data, q + 4 + 4 * k, -1)
                hit += 1
    assert hit == len(disc), f'{hit} parent entries for {len(disc)} shapes'
    open(os.path.join(assets, 'meshes', 'lightpower', HOLY_WARD_1ST.lower()), 'wb').write(bytes(m.data))
    print(f'  Holy Templar Magic: {len(hcopy)} records, {n} asset copies, + {HOLY_WARD_1ST} (first-person ward)')


def add_unarmed(t):
    cond = ('  Conditions:\n  - Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n'
            '        MutagenObjectType: GetEquippedItemTypeConditionData\n        ItemSource: Right\n'
            '      ComparisonValue: 0\n')
    out, n = re.subn(r'(- MutagenObjectType: PerkEntryPointSelectSpell\n)(  EntryPoint: ApplyCombatHitSpell\n)',
                     lambda m: m.group(1) + cond + m.group(2), t)
    assert n == 1, 'Saboteur hit-spell entry not found'
    # the damage bonus vs staggered enemies: the same unarmed condition on its owner tab (tab 0)
    tab0 = ('  - Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n'
            '        MutagenObjectType: GetEquippedItemTypeConditionData\n        ItemSource: Right\n'
            '      ComparisonValue: 0\n')
    out, n = re.subn(r'(- MutagenObjectType: PerkEntryPointModifyValue\n  Conditions:\n)(  - RunOnTabIndex: 2\n)',
                     lambda m: m.group(1) + tab0 + m.group(2), out, count=1)
    assert n == 1, 'Saboteur damage entry not found'
    return out


def owner_item_type(item_type):
    """Perk-entry owner-tab (tab 0) condition: the perk owner's right-hand item type (12 = crossbow-type, Ordo's
    muskets; 7 = bow). Curator 2026-11-17 ("the talents on Firearms need an 'is musket' condition"): Elemental Rounds'
    fire landed on bow hits although the hit spell's effect carried the same check on PlayerRef, so the talent's own
    ApplyCombatHitSpell entry now refuses the hit before the spell is ever applied."""
    return ('  - Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n'
            '        MutagenObjectType: GetEquippedItemTypeConditionData\n        ItemSource: Right\n'
            f'      ComparisonValue: {item_type}\n')


def gun_hit_effect(spell, item_type):
    return ('Effects:\n- MutagenObjectType: PerkEntryPointSelectSpell\n  Conditions:\n' + owner_item_type(item_type)
            + '  - RunOnTabIndex: 1\n'
            '    Conditions:\n    - MutagenObjectType: ConditionFloat\n      Data:\n'
            f'        MutagenObjectType: HasKeywordConditionData\n        Keyword: {WEAPTYPEBOW}\n'
            '      ComparisonValue: 1\n  EntryPoint: ApplyCombatHitSpell\n  PerkConditionTabCount: 3\n'
            f'  Spell: {spell}\n')


def write_gunhit(gunhit, newid, nodeperk, write, deadeye, bleedsnd, arc, late, glory, extra):
    """One hit spell for both gun perks (ApplyCombatHitSpell applies a single spell per hit): Monk's bleed
    effect gated on Bleeding Shot, Enderal's weapon fire-enchant effect gated on Elemental Rounds."""
    monk_spell = newid[f'000879:{SOS}']
    t = open(glob.glob(os.path.join(ESP, 'Spells', f'* - {monk_spell.split(":")[0]}_*'))[0], encoding='utf-8').read().replace('\r\n', '\n')
    bleed = re.search(r'^  - BaseEffect: (.+?)\s*$|^- BaseEffect: (.+?)\s*$', t, re.M)
    be = (bleed.group(1) or bleed.group(2))
    t = re.sub(r'^FormKey: .*$', f'FormKey: {gunhit}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_GunHitSpell', t, count=1, flags=re.M)
    t = re.sub(r'^(Name:\n  TargetLanguage: English\n  Value: ).*$', r'\1Firearms', t, count=1, flags=re.M)
    def gate(perk):
        # MutagenObjectType must be the first key under Data or Spriggit fails to read it. Run on Target = the
        # caster = the perk owner (Ordinator gates its on-hit effects this way), not an explicit PlayerRef (2026-11-17)
        return ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: HasPerkConditionData\n'
                '      RunOnType: Target\n'
                f'      Perk: {perk}\n    ComparisonValue: 1\n')
    eff = re.search(r'^Effects:\n((?:[- ].*\n)*)', t, re.M)
    assert eff, 'Monk spell has no Effects'
    body = eff.group(1)
    # Bleeding Shot's bleed (2026-11-08, GreaseLord: the bleed stopped when the player switched weapons, muskets
    # only): the Monk bleed sat here gated on MUSKET_IN_HAND, and the engine re-checks an active effect's conditions,
    # so the 5 s bleed died with the musket unequipped. Now a 1 s relay effect carries those conditions and its script
    # (ZP_CastOnTargetEffect) casts Seismic Stomp's bleed spell - the one the pistol branch applies, no conditions -
    # on the target. The Monk bleed effect leaves this spell.
    first = re.match(r'- BaseEffect: .*\n(?:  Data:\n(?:    .*\n)*)?', body)
    assert first and be in first.group(0), 'the Monk bleed is not the first effect'
    body = body[first.end():]
    write('MagicEffects', f"FormKey: {extra['bleedrelay']}\nEditorID: ZP_Prophecy_BleedingShot_Relay\n"
                          "VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_CastOnTargetEffect\n    Properties:\n"
                          f"    - MutagenObjectType: ScriptObjectProperty\n      Name: SpellToCast\n      Object: {glory['bleedspell']}\n"
                          "Name:\n  TargetLanguage: English\n  Value: Bleeding Shot\nFlags:\n- NoMagnitude\n- NoArea\n- HideInUI\n- Painless\n"
                          "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\nCastType: FireAndForget\nTargetType: Touch\n"
                          "DualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: ''\n")
    # 2027-01-01 (curator: "Bleeding shot doesn't apply its Damage over time" - the relay never showed in game): the relay
    # effect leaves the hit spell; ZenProphecyRage.dll 1.73.0 casts the bleed spell itself on the musket hit event (JSON
    # 'muskets', write_rage). The relay MGEF record stays written (its ID is spent), unused.
    be = glory['bleedme']       # the bleed now running on the target: Seismic Stomp's (the proc sound's "not while one runs")
    body += (f'- BaseEffect: {FIRE_ENCH}\n  Data:\n    Magnitude: {ELEMENTAL_FIRE}\n    Duration: 0\n' + gate(nodeperk['gun2']) + MUSKET_IN_HAND)
    # Deadeye shares this spell (2026-10-23). ApplyCombatHitSpell applies one spell per hit and owning Deadeye means
    # owning both gun perks, so Ordinator's own Deadeye hit spell competed with this one. Its other 11 effects are all
    # gated on ZP_Prophecy_Never; only Snipe Blocker + Snipe (in Ordinator's order) carry over.
    by_edid = lambda ty, e: [x for x in glob.glob(os.path.join(ESP, ty, '*.yaml')) if os.path.basename(x).startswith(e + ' - ')]
    fk_of = lambda x: re.search(r'^FormKey: (.+?)\s*$', open(x, encoding='utf-8').read(), re.M).group(1)
    snipe = fk_of(by_edid('MagicEffects', 'ZP_ORD_Arc_ArcheryOnHit_Effect_Snipe')[0])
    blocker = fk_of(by_edid('MagicEffects', 'ZP_ORD_Arc_ArcheryOnHit_Effect_Snipe_Blocker')[0])
    ord_path = by_edid('Spells', 'ZP_ORD_Arc_ArcheryOnHit_Spell')[0]
    ot = open(ord_path, encoding='utf-8').read().replace('\r\n', '\n')
    blocks = re.findall(r'^- BaseEffect: .*\n(?:  .*\n)*', ot, re.M)
    keep = [b for b in blocks if b.split('\n')[0].split(': ')[1] in (blocker, snipe)]
    assert [b.split('\n')[0].split(': ')[1] for b in keep] == [blocker, snipe], 'Snipe effects missing or reordered'
    # the curator's rocket-launcher blast when Deadeye triggers: a target without Snipe takes the triple crit
    # (Ordinator's Blocker only lands when Snipe is already on). First in the list, so Snipe is not on it yet.
    sound_records(write, deadeye, 'DeadeyeShot', 'Deadeye', DEADEYE_WAV, on_caster=True)
    lacks = lambda me: ('  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: HasMagicEffectConditionData\n'
                        f'      MagicEffect: {me}\n')
    # Bleeding Shot's proc (curator's file, 2026-10-23): a bloody knife on the victim when a bleed starts - the
    # bleed's own GetDead == 0, and not while one runs (it is NoRecast). Before the bleed in the list.
    sound_records(write, bleedsnd, 'BleedingShot', 'Bleeding Shot', BLEED_WAV, touch=True)
    # Sharpshooter is muskets only (MUSKET_IN_HAND), Snipe's markers included, so a bow hit cannot spend Deadeye
    keep = [b + '  Conditions:\n' + MUSKET_IN_HAND for b in keep]
    assert all(b.count('Conditions:') == 1 for b in keep), 'Snipe effect gained its own conditions - merge them'
    body = (f"- BaseEffect: {deadeye['mgef']}\n  Data: {{}}\n" + gate(nodeperk['gun5']) + lacks(snipe) + MUSKET_IN_HAND
            + f"- BaseEffect: {bleedsnd['mgef']}\n  Data: {{}}\n" + gate(nodeperk['gun3'])
            + '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetDeadConditionData\n'
            + lacks(be) + MUSKET_IN_HAND
            + body + arcane_hits(arc, late, nodeperk, gate, lacks) + ''.join(keep) + ghostblade_hit())
    t = t[:eff.start(1)] + body + t[eff.end(1):]
    write('Spells', t)
    pp = glob.glob(os.path.join(ESP, 'Perks', f"* - {nodeperk['gun5'].split(':')[0]}_*"))[0]
    pt = open(pp, encoding='utf-8').read().replace('\r\n', '\n')
    ord_fk = fk_of(ord_path)
    assert pt.count(f'  Spell: {ord_fk}\n') == 1, 'Deadeye hit-spell entry not found'
    open(pp, 'w', encoding='utf-8', newline='\r\n').write(pt.replace(f'  Spell: {ord_fk}\n', f'  Spell: {gunhit}\n'))


# Enderal's Ghostblade affinity (evLRise, 2026-11-14: "After learning the Arcane Arsenal trait ... the apparition no
# longer teleports to enemies when you sneak attack"): its listener perk `02A042` casts `02A046` through
# ApplyCombatHitSpell (player sneaking, target not detecting the player), and the engine applies ONE such spell per
# hit - Arcane Arsenal's / Deadeye's entry (every bow or musket hit) took the slot. So the same effect `02A044` (the
# script that moves the apparition, SureAI's, needs nothing of its own spell) rides in this spell too, under the
# perk's conditions plus "the player has the affinity's Ambush effect `02A043`".
GHOSTBLADE_ME = '02A044:Enderal - Forgotten Stories.esm'
GHOSTBLADE_AB = '02A043:Enderal - Forgotten Stories.esm'


def ghostblade_hit():
    return (f'- BaseEffect: {GHOSTBLADE_ME}\n  Data: {{}}\n  Conditions:\n'
            '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: HasMagicEffectConditionData\n'
            f'      RunOnType: Reference\n      Reference: 000014:Skyrim.esm\n      MagicEffect: {GHOSTBLADE_AB}\n    ComparisonValue: 1\n'
            '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsSneakingConditionData\n'
            '      RunOnType: Reference\n      Reference: 000014:Skyrim.esm\n    ComparisonValue: 1\n'
            '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetDetectedConditionData\n'
            '      TargetNpc: 000014:Skyrim.esm\n')


def write_flow(ab, me, newid, write, nova, chain, chainme):
    slow = newid[f'07B101:{ORD}']
    write('Spells', f"""FormKey: {ab}
EditorID: ZP_Prophecy_FlowStateAbility
Name:
  TargetLanguage: English
  Value: Flow State
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {me}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {me}
EditorID: ZP_Prophecy_FlowStateEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_FlowStateEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: SlowTime
      Object: {slow}
    - MutagenObjectType: ScriptObjectProperty
      Name: Nova
      Object: {nova['novaexp']}
    - MutagenObjectType: ScriptFloatProperty
      Name: NovaSpacing
      Data: {FLOW_NOVA['Cooldown']}
    - MutagenObjectType: ScriptFloatProperty
      Name: SlowEvery
      Data: {FLOW_NOVA['SlowCooldown']}
    - MutagenObjectType: ScriptObjectProperty
      Name: ChainLightning
      Object: {chain}
Name:
  TargetLanguage: English
  Value: Flow State
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # Shock Nova (curator, 2026-10-23): Enderal's shock-mass blast at the player's feet on a combat dodge, own cooldown.
    # The explosion drops its full-screen ISM (the list strips screen flashes) and gets a wider radius; its damage is a
    # copy of the weapon shock enchantment (shared, so not edited in place) at FLOW_NOVA['Damage'], gated to actors
    # hostile to the player so the player and followers standing in the blast are spared.
    t = open(SHOCK_MASS_EXP, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {nova['novaexp']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_FlowStateNova', t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    t, n = re.subn(r'^(?:ImageSpaceModifier|ISRadius): .*\n', '', t, flags=re.M)
    assert n == 2, 'shock-mass explosion ISM lines not where expected'
    t, n1 = re.subn(r'^ObjectEffect: .*$', f"ObjectEffect: {nova['novaench']}", t, count=1, flags=re.M)
    t, n2 = re.subn(r'^Radius: .*$', f"Radius: {FLOW_NOVA['Radius']}", t, count=1, flags=re.M)
    assert n1 == n2 == 1, 'shock-mass explosion fields not where expected'
    write('Explosions', t)
    t = open(SHOCK_DAMAGE_ENCH, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {nova['novaench']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_FlowStateNovaEnch', t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    t, n1 = re.subn(r'^Name:\n(?:  .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: Shock Nova\n', t, count=1, flags=re.M)
    t, n2 = re.subn(r'^(    Magnitude: )20$', lambda m: m.group(1) + str(FLOW_NOVA['Damage']), t, count=1, flags=re.M)
    assert n1 == n2 == 1 and t.count('- BaseEffect:') == 1, 'shock enchantment not as expected'
    t = t.rstrip('\n') + ('\n  Conditions:\n  - MutagenObjectType: ConditionFloat\n    Data:\n'
                          '      MutagenObjectType: IsHostileToActorConditionData\n      TargetNpc: 000014:Skyrim.esm\n'
                          '    ComparisonValue: 1\n')
    write('ObjectEffects', t)
    # the nova's chain lightning (curator 2026-10-29: "add a chain lightning to the Shock Nova"): vanilla Chain
    # Lightning on Dragon's Breath's copy of its effect (no screen flash), at the nova's damage and Chain Lightning's
    # 13 ft; the script casts it from the player at their combat target as the nova goes off
    write('Spells', f"""FormKey: {chain}
EditorID: ZP_Prophecy_FlowStateChainLightning
Name:
  TargetLanguage: English
  Value: Shock Nova
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: Aimed
Effects:
- BaseEffect: {chainme}
  Data:
    Magnitude: {FLOW_NOVA['Damage']}
    Area: 13
""")
    # Twin Effigies' copy (EFFIGY_CHAIN_ID): the same bolt, landing only on actors hostile to the player
    write('Spells', f"""FormKey: {EFFIGY_CHAIN_ID:06X}:{MOD}
EditorID: ZP_Prophecy_EffigyChainLightning
Name:
  TargetLanguage: English
  Value: Twin Effigies
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: Aimed
Effects:
- BaseEffect: {chainme}
  Data:
    Magnitude: {FLOW_NOVA['Damage']}
    Area: 13
  Conditions:
  - MutagenObjectType: ConditionFloat
    Data:
      MutagenObjectType: IsHostileToActorConditionData
      TargetNpc: 000014:Skyrim.esm
    ComparisonValue: 1
""")


# ---------------------------------------------------------------- Centurion Armor (curator 2026-11-13)
APA = 'AshihitoPowerArmor.esp'
APA_DIR = os.path.join(REF, 'mods', 'AshihitoPowerArmor')             # serialized for lookup (reference-only)
APA_RAW = os.path.join(REF, 'mods', '_raw', 'AshihitoPowerArmor')     # the extracted archive (+ the skeleton fix's nif)
CENTURION_FIRST_ID = 0xB4D       # after Enemy Threat's stagger keyword (0xB4C); the perk, then CENTURION_RECORDS
# Orbit Ward's shield (2026-11-14; evLRise: Shatterveil's wards made a pistol caster "literally immune to damage while
# reloading", curator: "nerf the talent in general to only block X amount of damage instead of negate it completely ...
# only block 1 or 2 hits and only mitigate some of the damage"): the talent no longer casts Shatterveil's Orbit Ward
# (its DLL zeroes a whole hit per glass ward, no setting for less). ZP_CastWardEffect casts this spell instead, and
# ZenProphecyRage.dll (1.8.0, a detour on the engine's hit processing, ID 38586) takes ORBIT_SHIELD['Fraction'] off
# each of the next ORBIT_SHIELD['Hits'] weapon / arrow / claw hits on the player while the effect is on, then dispels
# it. The look is the vanilla ward's hand art. After Centurion Armor's records
ORBIT_SHIELD_FIRST_ID = 0xB76
ORBIT_SHIELD_RECORDS = ('wardshield', 'wardshieldme')
CENTURION_RECORDS = ('race', 'skin', 'aa', 'npc', 'list', 'gear', 'power', 'powerme', 'ride', 'rideme', 'control', 'controlme',
                     'abarmor', 'cool', 'coolme', 'getoff', 'getoffme', 'paperk', 'paab', 'paspell', 'pame', 'paexp',
                     'flames', 'sparks', 'frost', 'spelllist', 'menu', 'coolmsg', 'runoutmsg', 'duration', 'cooldown',
                     'jetvfx', 'jetshader', 'jetart', 'floor', 'beepsnd', 'beepmark', 'equipsnd', 'equipmark', 'actmark')
# the mod's record -> ours (every own-plugin reference inside the copied records must be in this map)
APA_MAP = {'2A7E0A': 'race', '2A7E0C': 'skin', '2A7E0B': 'aa', '2A7E0E': 'ride', '2A7E0D': 'rideme', '2DA84A': 'control',
           '2DA849': 'controlme', '2DF94C': 'abarmor', '31237B': 'cool', '31237A': 'coolme', '2B2017': 'getoff',
           '2B2018': 'getoffme', '2E4A4D': 'paperk', '31747C': 'paab', '31C585': 'paspell', '31C584': 'pame',
           '31C586': 'paexp', '47EBF2': 'flames', '47EBF3': 'sparks', '47EBF4': 'frost', '47EBF5': 'spelllist',
           '2DF94B': 'menu', '31747E': 'coolmsg', '321689': 'runoutmsg', '2CB540': 'duration', '31C587': 'cooldown',
           '2EEC53': 'jetvfx', '27F5C4': 'jetshader', '2E9B4F': 'jetart', '27F5BC': 'floor', '006F5A': 'beepsnd',
           '006F59': 'beepmark', '006F53': 'equipsnd', '00499C': 'equipmark', '2D0642': 'actmark'}
APA_TYPES = {'race': 'Races', 'skin': 'Armors', 'aa': 'ArmorAddons', 'ride': 'Spells', 'rideme': 'MagicEffects',
             'control': 'Spells', 'controlme': 'MagicEffects', 'abarmor': 'Spells', 'cool': 'Spells', 'coolme': 'MagicEffects',
             'getoff': 'Spells', 'getoffme': 'MagicEffects', 'paperk': 'Perks', 'paab': 'Spells', 'paspell': 'Spells',
             'pame': 'MagicEffects', 'paexp': 'Explosions', 'flames': 'Spells', 'sparks': 'Spells', 'frost': 'Spells',
             'spelllist': 'FormLists', 'menu': 'Messages', 'coolmsg': 'Messages', 'runoutmsg': 'Messages',
             'duration': 'Globals', 'cooldown': 'Globals', 'jetvfx': 'VisualEffects', 'jetshader': 'EffectShaders',
             'jetart': 'ArtObjects', 'floor': 'Activators', 'beepsnd': 'SoundDescriptors', 'beepmark': 'SoundMarkers',
             'equipsnd': 'SoundDescriptors', 'equipmark': 'SoundMarkers', 'actmark': 'SoundMarkers'}
CENTURION_EDID = {'race': 'ZP_Centurion_Race', 'skin': 'ZP_Centurion_Skin', 'aa': 'ZP_Centurion_SkinAA', 'ride': 'ZP_Centurion_RideOn',
                  'rideme': 'ZP_Centurion_RideOnEffect', 'control': 'ZP_Centurion_Control', 'controlme': 'ZP_Centurion_ControlEffect',
                  'abarmor': 'ZP_Centurion_Ability', 'cool': 'ZP_Centurion_Cooldown', 'coolme': 'ZP_Centurion_CooldownEffect',
                  'getoff': 'ZP_Centurion_Dismount', 'getoffme': 'ZP_Centurion_DismountEffect', 'paperk': 'ZP_Centurion_PowerAttackPerk',
                  'paab': 'ZP_Centurion_PowerAttackAbility', 'paspell': 'ZP_Centurion_PowerAttackSpell', 'pame': 'ZP_Centurion_PowerAttackEffect',
                  'paexp': 'ZP_Centurion_PowerAttackExplosion', 'flames': 'ZP_Centurion_Flames', 'sparks': 'ZP_Centurion_Sparks',
                  'frost': 'ZP_Centurion_Frost', 'spelllist': 'ZP_Centurion_SpellList', 'menu': 'ZP_Centurion_SpellMenu',
                  'coolmsg': 'ZP_Centurion_CooldownMsg', 'runoutmsg': 'ZP_Centurion_RunoutMsg', 'duration': 'ZP_Centurion_Duration',
                  'cooldown': 'ZP_Centurion_CooldownSeconds', 'jetvfx': 'ZP_Centurion_JetVFX', 'jetshader': 'ZP_Centurion_JetShader',
                  'jetart': 'ZP_Centurion_JetArt', 'floor': 'ZP_Centurion_MovingFloor', 'beepsnd': 'ZP_Centurion_BeepSD',
                  'beepmark': 'ZP_Centurion_Beep', 'equipsnd': 'ZP_Centurion_EquipSD', 'equipmark': 'ZP_Centurion_Equip',
                  'actmark': 'ZP_Centurion_Activate', 'arm': 'ZP_Centurion_RightArm'}
CENTURION_NPC_BASE = os.path.join(REF, 'mods', 'EGO - Enderal Gameplay Overhaul', 'Npcs', '_00E_MQ13c_SC04_Centurion - 100CD1_Skyrim.esm.yaml')
CENTURION_NO_FALL = '006F57:AshihitoPowerArmor.esp'     # aaaAbNOfalldamage: its effect is Dragonborn's 01E801, null in Enderal
# the mod's own files the records name; everything else they reference is vanilla, in Enderal's archives
# (CenturionArmor.nif itself is written by tools/09-build-starling-armor.py: the mod's mesh with its texture paths on
# our gold set; run it after this script)
CENTURION_ASSETS = ['meshes/actors/AshihitoPArace/CenturionArmor/CenturionSkeleton.nif',    # the Skeleton Fix's copy
                    'meshes/Magic/AshihitoPArace/CenturionFire.nif', 'meshes/Magic/AshihitoPArace/MovingFloor.nif',
                    'textures/Armor/AshihitoPA/glowball.dds', 'sound/fx/AshihitoPArace/beep.wav']


def apa_load(key):
    hid = {v: k for k, v in APA_MAP.items()}[key]
    fs = [f for f in glob.glob(os.path.join(APA_DIR, APA_TYPES[key], '*.yaml')) if f' - {hid}_' in os.path.basename(f)]
    assert len(fs) == 1, ('Ashihito Power Armor record', key, hid, fs)
    return open(fs[0], encoding='utf-8').read().replace('\r\n', '\n')


def write_centurion(c, write, nova):
    """Starling Power Armor (Gadgets' second capstone; "Centurion Armor" until 2026-11-15, EditorIDs kept). The power (ZP_CenturionPowerEffect) summons a Centurion of our copy of
    the mod's armor race, a teammate on SureAI's follow package (one at a time; cast again = recall; while boarded =
    climb out). Activating it (ZP_CenturionActor) puts the player inside: gear remembered in a FormList, race switched to
    the armor race in its steam suit (ZP_CenturionRideOn), the mod's key-driven control effect added (ZP_CenturionControl:
    both arms, power-attack hold, breath spells, flight), the companion disabled meanwhile and re-enabled beside the
    player when the ride ends. Since the Gadget Battery (2026-12-11) the armor costs a full battery and lasts
    BATTERY['Armor'] (5 minutes; then it comes apart), a ride lasts what is left of that, and no cooldown follows
    (CENTURION['Cooldown'] = 0; the cooldown records stay). Sneak-activate dismisses. Every record is the mod's, under our ID, with English names; see APA_MAP."""
    def name(txt, value):
        value = value.replace("'", "''")
        return re.sub(r'^Name:\n(?:  .*\n|\n)*', f"Name:\n  TargetLanguage: English\n  Value: '{value}'\n", txt, count=1, flags=re.M)

    def desc(txt, value):
        value = value.replace("'", "''")
        if re.search(r'^Description:', txt, re.M):
            return re.sub(r'^Description:\n(?:  .*\n|\n)*', f"Description:\n  TargetLanguage: English\n  Value: '{value}'\n", txt, count=1, flags=re.M)
        return txt

    def vmad(txt, script, props):
        block = f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {script}\n    Properties:\n' + ''.join(
            f'    - MutagenObjectType: ScriptObjectProperty\n      Name: {k}\n      Object: {v}\n' for k, v in props)
        txt2, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)*', block, txt, count=1, flags=re.M)
        assert n == 1, ('no VMAD to replace', script)
        return txt2

    def take(key, title=None, description=None, script=None, props=()):
        txt = apa_load(key)
        txt = re.sub(r'^FormKey: .*$', f'FormKey: {c[key]}', txt, count=1, flags=re.M)
        txt = re.sub(r'^EditorID: .*$', f'EditorID: {CENTURION_EDID[key]}', txt, count=1, flags=re.M)
        txt = txt.replace(f'- BaseEffect: {CENTURION_NO_FALL}\n  Data: {{}}\n', '')
        if script:
            txt = vmad(txt, script, props)       # the mod's script block (with its own refs) goes first
        for hid, k in APA_MAP.items():
            txt = txt.replace(f'{hid}:{APA}', c[k])
        left = re.findall(r'[0-9A-F]{6}:' + re.escape(APA), txt)
        assert not left, ('Ashihito reference left in', key, sorted(set(left)))
        if title is not None: txt = name(txt, title)
        if description is not None: txt = desc(txt, description)
        return txt

    A = 'Starling Power Armor'
    # the race: the mod's (a modified Dwarven Centurion skeleton on the vanilla Steam Centurion graph), minus its Nord
    # HeadData (default head parts / presets that are placed refs or absent in Enderal; the player enters by SetRace,
    # never through the race menu) and minus the control ability (added to the player by the ride, not to the companion)
    t = take('race', A, '')
    t, n = re.subn(r'^HeadData:\n(?:  .*\n|  - .*\n)*', '', t, count=1, flags=re.M)
    assert n == 1, 'race HeadData'
    t = t.replace(f"ActorEffect:\n- {c['control']}\n- {c['abarmor']}\n", f"ActorEffect:\n- {c['abarmor']}\n")
    assert t.count(c['control']) == 0 and 'HeadData' not in t
    # melee x2 (CENTURION_MELEE, curator 2026-12-11): every attack's damage multiplier, piloted or as an ally
    t, n = re.subn(r'^(    DamageMult: )([0-9.]+)$', lambda m: f"{m.group(1)}{float(m.group(2)) * CENTURION_MELEE['DamageMult']:g}", t, flags=re.M)
    assert n == 11, f'armor race attacks: {n}'
    write('Races', t)
    write('Armors', take('skin', A, ''))
    write('ArmorAddons', take('aa'))
    # the ride: the mod's lesser power + script effect; the companion's script sets the duration and casts it
    write('Spells', take('ride', A, 'You pilot the Starling Power Armor for <dur> seconds.'))
    t = take('rideme', A, '', 'ZP_CenturionRideOn', [('CenturionRace', c['race']), ('SteamArmor', c['skin']), ('Gear', c['gear']),
                                       ('Duration', c['duration']), ('Cooldown', c['cooldown']), ('RunoutMsg', c['runoutmsg']),
                                       ('AlertSound', c['beepmark']), ('CoolSpell', c['cool']), ('ControlSpell', c['control']),
                                       ('CenturionList', c['list'])])
    write('MagicEffects', t)
    write('Spells', take('control', A + ' controls', ''))
    t = take('controlme', A + ' controls', '', 'ZP_CenturionControl', [('SpellList', c['spelllist']), ('Fire', '0248DD:Skyrim.esm'), ('FireEffect', c['jetvfx']),
                                        ('FXDwarvenCenturion', '030B3B:Skyrim.esm'), ('FXDwarvenCenturionArm01', '04BB4E:Skyrim.esm'),
                                        ('FXDwarvenCenturionArm02', '04BB51:Skyrim.esm'), ('MovingFloor', c['floor']),
                                        ('PowerAttackPerk', c['paperk']), ('PowerAttackSpell', c['paspell']), ('SelectMenu', c['menu']),
                                        ('RideSpell', c['ride']),
                                        # 2026-11-15: the piloted power blows' effects (see CENTURION_ARM_ID)
                                        ('ShockNova', nova['novaexp']), ('RightArm', c['arm'])])
    write('MagicEffects', t)
    write('Spells', take('abarmor', A, ''))
    write('Spells', take('cool', A + ' cooling', ''))
    write('MagicEffects', take('coolme', A + ' cooling', 'The Starling Power Armor cannot be boarded for <dur> seconds.'))
    write('Spells', take('getoff', 'Dismount ' + A, 'Climb out of the Starling Power Armor.'))
    write('MagicEffects', take('getoffme', 'Dismount ' + A, '', 'ZP_CenturionGetOff', [('RideSpell', c['ride'])]))
    write('Perks', take('paperk', A + ' power attack', ''))
    write('Spells', take('paab', A + ' power attack', ''))
    write('Spells', take('paspell', A + ' power attack', ''))
    write('MagicEffects', take('pame', A + ' power attack', ''))
    write('Explosions', take('paexp', A + ' power attack'))
    write('Spells', take('flames', 'Starling Flames', ''))
    write('Spells', take('sparks', 'Starling Sparks', ''))
    write('Spells', take('frost', 'Starling Frost', ''))
    write('FormLists', take('spelllist'))
    # the Favorites-key menu: one button per SpellList entry, in its order (steam breath, flames, sparks, frost, dismount)
    t = take('menu', A, 'Choose what the armor breathes.')
    t = re.sub(r'^MenuButtons:\n(?:- .*\n|  .*\n)*', 'MenuButtons:\n' + ''.join(
        f'- Text:\n    TargetLanguage: English\n    Value: {b}\n' for b in ('Steam', 'Flames', 'Sparks', 'Frost', 'Climb out')), t, count=1, flags=re.M)
    assert t.count('- Text:') == 5
    write('Messages', t)
    write('Messages', take('coolmsg', A, 'The Starling Power Armor is still cooling down. It cannot be boarded yet.'))
    write('Messages', take('runoutmsg', A, "The Starling Power Armor is winding down. It will come apart soon."))
    t = take('duration'); t = re.sub(r'^Data: .*$', f"Data: {CENTURION['Duration']}", t, count=1, flags=re.M); write('Globals', t)
    t = take('cooldown'); t = re.sub(r'^Data: .*$', f"Data: {CENTURION['Cooldown']}", t, count=1, flags=re.M); write('Globals', t)
    write('VisualEffects', take('jetvfx'))
    write('EffectShaders', take('jetshader'))
    write('ArtObjects', take('jetart'))
    write('Activators', take('floor'))
    for k in ('beepsnd', 'equipsnd'): write('SoundDescriptors', take(k))
    for k in ('beepmark', 'equipmark', 'actmark'): write('SoundMarkers', take(k))
    # two FormLists: the live companion (one at a time), and the gear worn when boarding
    write('FormLists', f"FormKey: {c['list']}\nEditorID: ZP_Centurion_List\nItems: []\n")
    write('FormLists', f"FormKey: {c['gear']}\nEditorID: ZP_Centurion_Gear\nItems: []\n")
    # the right arm's power swing (2026-11-15): 1 from the swing until its hit (the Rage DLL clears it) or 2 s
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {c['arm']}\nEditorID: ZP_Centurion_RightArm\nData: 0\n")
    # destroyed (2026-12-07): the rebuild cost's flag; unused since the Gadget Battery (2026-12-11), kept for its ID
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {CENTURION_DESTROYED}\nEditorID: ZP_Centurion_Destroyed\nData: 0\n")
    # the companion: Enderal's Starling Centurion (EGO's record: its stats, combat style, sounds, steam-breath ability)
    # on our armor race, a teammate on SureAI's follow package; no template, no EP on death, no loot
    t = open(CENTURION_NPC_BASE, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {c['npc']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Centurion_Companion', t, count=1, flags=re.M)
    t = vmad(t, 'ZP_CenturionActor', [('RideSpell', c['ride']), ('CoolEffect', c['coolme']), ('CoolMsg', c['coolmsg']),
                                      ('Gear', c['gear']), ('Duration', c['duration']), ('EquipSound', c['equipmark']),
                                      ('CenturionList', c['list']), ('Destroyed', CENTURION_DESTROYED)])
    for pat, repl in [
            (r'^  TemplateFlags:\n  - Factions\n', '  Flags:\n  - Protected\n  - DoesNotBleed\n'),
            (r'^Factions:\n(?:- .*\n(?:  .*\n)*)', f'Factions:\n- Faction: {PLAYER_FACTION}\n  Fluff: 0x000000\n'),
            (r'^DeathItem: .*\n', ''),
            (r'^Template: .*\n', ''),
            (r'^Race: .*$', f"Race: {c['race']}"),
            (r'^AIData:\n(?:  .*\n)*', 'AIData:\n  Aggression: Aggressive\n  Confidence: Foolhardy\n  EnergyLevel: 50\n'
                                       '  Responsibility: NoCrime\n  Assistance: HelpsFriendsAndAllies\n'),
            (r'^Packages:\n(?:- .*\n)*', f'Packages:\n- {FOLLOW_PLAYER}\n'),
            (r'^Name:\n(?:  .*\n)*', f'Name:\n  TargetLanguage: English\n  Value: {A}\n')]:
        t, n = re.subn(pat, repl, t, count=1, flags=re.M)
        assert n == 1, f'Starling Centurion record changed: {pat}'
    write('Npcs', t)
    # the power: a lesser power whose script effect summons / recalls / dismounts
    write('Spells', f"""FormKey: {c['power']}
EditorID: ZP_Centurion_Power
Name:
  TargetLanguage: English
  Value: {A}
MenuDisplayObject: 0A6459:Skyrim.esm
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: 'Calls your Starling Power Armor to your side, or recalls it. While you pilot it, climbs out.'
Flags:
- ManualCostCalc
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {c['powerme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {c['powerme']}
EditorID: ZP_Centurion_PowerEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_CenturionPowerEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: CompanionBase
      Object: {c['npc']}
    - MutagenObjectType: ScriptObjectProperty
      Name: CenturionList
      Object: {c['list']}
    - MutagenObjectType: ScriptObjectProperty
      Name: RideSpell
      Object: {c['ride']}
    - MutagenObjectType: ScriptObjectProperty
      Name: RideEffect
      Object: {c['rideme']}
    - MutagenObjectType: ScriptObjectProperty
      Name: ActivateSound
      Object: {c['actmark']}
    - MutagenObjectType: ScriptFloatProperty
      Name: BatteryCost
      Data: {BATTERY['Armor'][0]}
    - MutagenObjectType: ScriptFloatProperty
      Name: BatterySeconds
      Data: {BATTERY['Armor'][1]}
Name:
  TargetLanguage: English
  Value: {A}
MenuDisplayObject: 0A6459:Skyrim.esm
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")


def copy_centurion_assets():
    """The mod's own files the Centurion records name, from the extracted archive (reference/mods/_raw)."""
    assets = os.path.join(PATCH, 'assets')
    for rel in CENTURION_ASSETS:
        src = os.path.join(APA_RAW, rel.replace('/', os.sep))
        assert os.path.isfile(src), f'Centurion asset missing: {src}'
        dst = os.path.join(assets, rel.lower().replace('/', os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    mesh = os.path.join(assets, 'meshes', 'actors', 'ashihitoparace', 'centurionarmor', 'centurionarmor.nif')
    if not os.path.isfile(mesh):
        print('NOTE: the armor mesh is missing - run tools/09-build-starling-armor.py (gold textures + mesh)')


def write_droid(d, write):
    """Utility Droid (Gadgets node 3, curator 2026-10-23; replaced Bear Traps). A lesser power deploys a mechanical
    spider - Enderal's own Starling Spider (the friendly Starship-cave spider, DwarvenSpiderRace) - that follows the
    player on SureAI's _DefaultFollowPlayer package, heals them and staggers enemies around it, until it is destroyed.
    Since 2026-12-11 the Gadget Battery pays (BATTERY['Droid']: a full battery at once; the droid lasts 5 minutes, then
    comes apart); the Spare Parts cost and the free first droid are gone (d['free'] stays, unused). One droid at a
    time: casting while it lives calls it back. The live droid is remembered in FormList d['list']. Its ability turns
    it into the Juggernaut Chassis or the Silent Mender when the player has that talent (DROID_VARIANT)."""
    # --- the droid: the Starling Spider record, re-purposed
    t = open(DROID_BASE_NPC, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {d['npc']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_UtilityDroid', t, count=1, flags=re.M)
    for pat, rep in [
            (r'^Factions:\n(?:- .*\n(?:  .*\n)*)', f'Factions:\n- Faction: {PLAYER_FACTION}\n  Fluff: 0x000000\n'),
            (r'^DeathItem: .*\n', ''),                                   # no farmable loot
            (r'^AIData:\n(?:  .*\n)*', 'AIData:\n  Aggression: Aggressive\n  Confidence: Brave\n  EnergyLevel: 50\n'
                                       '  Responsibility: NoCrime\n  Assistance: HelpsFriendsAndAllies\n'),
            (r'^Packages:\n(?:- .*\n)*', f'Packages:\n- {FOLLOW_PLAYER}\n'),
            (r'^Name:\n(?:  .*\n)*', 'Name:\n  TargetLanguage: English\n  Value: Utility Droid\n')]:
        t, n = re.subn(pat, rep, t, count=1, flags=re.M)
        assert n == 1, f'Starling Spider record changed: {pat}'
    t = re.sub(r'^(Race: .*\n)', lambda m: m.group(1) + f"ActorEffect:\n- {d['ab']}\n", t, count=1, flags=re.M)
    assert 'ActorEffect:' in t and t.count('ActorEffect:') == 1
    write('Npcs', t)

    # --- its ability: heal the player, stagger nearby enemies (script on the droid)
    write('Spells', f"""FormKey: {d['ab']}
EditorID: ZP_Prophecy_UtilityDroid_Ability
Name:
  TargetLanguage: English
  Value: Utility Droid
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {d['abme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {d['abme']}
EditorID: ZP_Prophecy_UtilityDroid_Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_UtilityDroidEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: StaggerSpell
      Object: {d['stg']}
    - MutagenObjectType: ScriptObjectProperty
      Name: HealSpell
      Object: {d['healspell']}
    - MutagenObjectType: ScriptFloatProperty
      Name: HealAmount
      Data: {DROID['HealAmount']}
    - MutagenObjectType: ScriptIntProperty
      Name: HealInterval
      Data: {DROID['HealInterval']}
    - MutagenObjectType: ScriptFloatProperty
      Name: HealRadius
      Data: {DROID['HealRadius']}
    - MutagenObjectType: ScriptIntProperty
      Name: StaggerInterval
      Data: {DROID['StaggerInterval']}
    - MutagenObjectType: ScriptFloatProperty
      Name: StaggerRadius
      Data: {DROID['StaggerRadius']}
    - MutagenObjectType: ScriptObjectProperty
      Name: SpareParts
      Object: 0773ED:Skyrim.esm
    - MutagenObjectType: ScriptIntProperty
      Name: ScavengeInterval
      Data: {DROID['ScavengeInterval']}
    - MutagenObjectType: ScriptFloatProperty
      Name: ScavengeChance
      Data: {DROID['ScavengeChance']}
    - MutagenObjectType: ScriptFloatProperty
      Name: ScavengeHours
      Data: {DROID['ScavengeHours']}
    - MutagenObjectType: ScriptIntProperty
      Name: ScavengeCount
      Data: {DROID['ScavengeCount']}
    - MutagenObjectType: ScriptObjectProperty
      Name: JuggernautPerk
      Object: {gadget_battery('gad8')}
    - MutagenObjectType: ScriptObjectProperty
      Name: SilentPerk
      Object: {gadget_battery('gad9')}
    - MutagenObjectType: ScriptObjectProperty
      Name: JuggernautAbility
      Object: {gadget_battery('jugab')}
    - MutagenObjectType: ScriptObjectProperty
      Name: SilentAbility
      Object: {gadget_battery('silentab')}
    - MutagenObjectType: ScriptFloatProperty
      Name: JuggernautScale
      Data: {DROID_VARIANT['JuggernautScale']}
    - MutagenObjectType: ScriptFloatProperty
      Name: JuggernautHealthMult
      Data: {DROID_VARIANT['JuggernautHealthMult']}
    - MutagenObjectType: ScriptFloatProperty
      Name: SilentHealMult
      Data: {DROID_VARIANT['SilentHealMult']}
    - MutagenObjectType: ScriptIntProperty
      Name: VariantHealInterval
      Data: {DROID_VARIANT['VariantHealInterval']}
    - MutagenObjectType: ScriptObjectProperty
      Name: JuggernautNova
      Object: {JUG_NOVA_ID:06X}:{MOD}
    - MutagenObjectType: ScriptObjectProperty
      Name: JuggernautChain
      Object: {EFFIGY_CHAIN_ID:06X}:{MOD}
    - MutagenObjectType: ScriptObjectProperty
      Name: ChainSource
      Object: 0B79FF:Skyrim.esm
    - MutagenObjectType: ScriptIntProperty
      Name: NovaEvery
      Data: {DROID_VARIANT['NovaEvery']}
    - MutagenObjectType: ScriptFloatProperty
      Name: NovaRadius
      Data: {DROID_VARIANT['NovaRadius']}
    - MutagenObjectType: ScriptIntProperty
      Name: ChainEvery
      Data: {DROID_VARIANT['ChainEvery']}
    - MutagenObjectType: ScriptFloatProperty
      Name: ChainRange
      Data: {DROID_VARIANT['ChainRange']}
Name:
  TargetLanguage: English
  Value: Utility Droid
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")

    # --- the stagger it casts: Enderal's contact stagger (StaggerAttackFFContact 07809B) as a target-actor effect,
    # so a script can apply it to each enemy (Seismic Stomp's bleed pattern). Magnitude 0.5 (Stunning Blows uses 0.25).
    t = open(STAGGER_CONTACT_MGEF, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {d['stgme']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_UtilityDroid_StaggerEffect', t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    t, n1 = re.subn(r'^Name:\n(?:  .*\n)*', 'Name:\n  TargetLanguage: English\n  Value: Utility Droid\n', t, count=1, flags=re.M)
    t, n2 = re.subn(r'^TargetType: Touch$', 'TargetType: TargetActor', t, count=1, flags=re.M)
    t = re.sub(r'^Description:\n(?:  .*\n)*', "Description:\n  TargetLanguage: English\n  Value: ''\n", t, count=1, flags=re.M)
    assert n1 == n2 == 1 and 'Type: Stagger' in t, 'StaggerAttackFFContact not as expected'
    write('MagicEffects', t)
    write('Spells', f"""FormKey: {d['stg']}
EditorID: ZP_Prophecy_UtilityDroid_Stagger
Name:
  TargetLanguage: English
  Value: Utility Droid
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: {d['stgme']}
  Data:
    Magnitude: {DROID['StaggerMagnitude']}
""")

    # --- the power: deploy (on a full Gadget Battery) or call the living droid back
    write('Spells', f"""FormKey: {d['power']}
EditorID: ZP_Prophecy_UtilityDroid_Power
Name:
  TargetLanguage: English
  Value: Utility Droid
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {d['powerme']}
  Data:
    Duration: 1
""")
    write('MagicEffects', f"""FormKey: {d['powerme']}
EditorID: ZP_Prophecy_UtilityDroid_PowerEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_UtilityDroidPowerEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: ThrowSpell
      Object: {d['throwspell']}
    - MutagenObjectType: ScriptObjectProperty
      Name: SwingSound
      Object: 07BB93:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: DroidList
      Object: {d['list']}
    - MutagenObjectType: ScriptFloatProperty
      Name: BatteryCost
      Data: {BATTERY['Droid'][0]}
    - MutagenObjectType: ScriptFloatProperty
      Name: BatterySeconds
      Data: {BATTERY['Droid'][1]}
Name:
  TargetLanguage: English
  Value: Utility Droid
Flags:
- NoMagnitude
- NoArea
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    write('FormLists', f"FormKey: {d['list']}\nEditorID: ZP_Prophecy_UtilityDroid_Current\n")
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {d['free']}\nEditorID: ZP_Prophecy_UtilityDroid_FreeUsed\nData: 0\n")

    # --- the throw (curator 2026-10-23): Enderal's Starling Dummy talent chain, copied. Its aimed spell's lobbed
    # projectile (the curled-up Starling spider, gravity 0.7) bursts on landing; the burst places an invisible activator
    # whose script places the droid (ZP_UtilityDroidPlacerScript). Each record is SureAI's with its links re-pointed.
    def sub1(t, pat, rep, what):
        t2, k = re.subn(pat, rep, t, count=1, flags=re.M)
        assert k == 1, f'{what}: {pat}'
        return t2
    names = {'throwspell': 'ZP_Prophecy_UtilityDroid_ThrowSpell', 'throwme': 'ZP_Prophecy_UtilityDroid_ThrowEffect',
             'throwproj': 'ZP_Prophecy_UtilityDroid_ThrowProjectile', 'throwexp': 'ZP_Prophecy_UtilityDroid_ThrowExplosion',
             'placer': 'ZP_Prophecy_UtilityDroid_Placer'}
    folder = {'throwspell': 'Spells', 'throwme': 'MagicEffects', 'throwproj': 'Projectiles', 'throwexp': 'Explosions',
              'placer': 'Activators'}
    for key, src in STARLING_DUMMY.items():
        t = open(src, encoding='utf-8').read().replace('\r\n', '\n')
        t = sub1(t, r'^FormKey: .*$', f'FormKey: {d[key]}', key)
        t = sub1(t, r'^EditorID: .*$', f'EditorID: {names[key]}', key)
        for block in ('Name', 'Description'):          # SureAI's localized strings -> one English line
            t = re.sub(rf'^{block}:\n(?:  .*\n)*', f"{block}:\n  TargetLanguage: English\n  Value: {'Utility Droid' if block == 'Name' else chr(39) * 2}\n",
                       t, count=1, flags=re.M)
        if key == 'throwspell':
            t = sub1(t, r'^- BaseEffect: 0F64A6:Skyrim\.esm$', f"- BaseEffect: {d['throwme']}", key)
        elif key == 'throwme':
            t = sub1(t, r'^Projectile: 0697F1:Skyrim\.esm$', f"Projectile: {d['throwproj']}", key)
        elif key == 'throwproj':
            t = sub1(t, r'^Explosion: 069836:Skyrim\.esm$', f"Explosion: {d['throwexp']}", key)
        elif key == 'throwexp':
            t = sub1(t, r'^PlacedObject: 06983E:Skyrim\.esm$', f"PlacedObject: {d['placer']}", key)
            t = sub1(t, r'^ImageSpaceModifier: .*\n', '', key)        # MAGShockExpImod's flash (curator: no screen effects)
        elif key == 'placer':
            t = sub1(t, r'^VirtualMachineAdapter:\n(?:  .*\n)*',
                     'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_UtilityDroidPlacerScript\n    Properties:\n'
                     f"    - MutagenObjectType: ScriptObjectProperty\n      Name: Droid\n      Object: {d['npc']}\n"
                     f"    - MutagenObjectType: ScriptObjectProperty\n      Name: DroidList\n      Object: {d['list']}\n"
                     '    - MutagenObjectType: ScriptObjectProperty\n      Name: DustExplosion\n      Object: 0EEFB1:Skyrim.esm\n'
                     f"    - MutagenObjectType: ScriptFloatProperty\n      Name: BaseHealth\n      Data: {DROID['BaseHealth']}\n"
                     f"    - MutagenObjectType: ScriptFloatProperty\n      Name: HealthPerLevel\n      Data: {DROID['HealthPerLevel']}\n", key)
            t = sub1(t, r'^Destructible:\n(?:  .*\n)*', '', key)    # SureAI's self-destroying placer; ours deletes itself
        assert not re.search(r'0F64A6|0697F1|069836|06983E|_00E_A2_', t), f'{key} still links SureAI\'s chain'
        write(folder[key], t)

    # --- the heal's look (curator 2026-10-23: "an effect for when the droid heals me"): the droid casts this at the
    # player instead of restoring Health silently. Enderal's own heal-other effect RestoreHealthFFActor 01CEA7 (as in
    # HealOther 012FD2): the healing shimmer (HitShader 012FD9 + HitEffectArt 03F1B4), no Arcane Fever.
    write('Spells', f"""FormKey: {d['healspell']}
EditorID: ZP_Prophecy_UtilityDroid_Heal
Name:
  TargetLanguage: English
  Value: Utility Droid
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: 01CEA7:Skyrim.esm
  Data:
    Magnitude: {DROID['HealAmount']}
""" + set_gate(f"- BaseEffect: 01CEA7:Skyrim.esm\n  Data:\n    Magnitude: {DROID['HealAmount']}\n", 'Gadgets'))
    # (Set of the Starling Tinker, 2026-11-19: the same heal again while the set is worn in full = twice as much)


def write_dummies(write):
    write('Quests', f"FormKey: {DUMMY_QUEST}\nEditorID: ZP_Prophecy_DummyQuest\nNextAliasID: 0\n")
    write('Locations', f"FormKey: {DUMMY_LOC}\nEditorID: ZP_Prophecy_DummyLocation\n")
    write('Spells', f"FormKey: {DUMMY_SPELL}\nEditorID: ZP_Prophecy_DummySpell\nEquipmentType: 013F44:Skyrim.esm\nType: Ability\nCastType: ConstantEffect\n")


def write_never(write):
    write('Perks', f"""FormKey: {NEVER}
EditorID: ZP_Prophecy_Never
Name:
  TargetLanguage: English
  Value: ''
NumRanks: 1
Hidden: True
""")


TRIPWIRE_PROC = f'0379A1:{ORD}'      # ORD_Sne_Tripwire_Spell_Proc - Ordinator's script remote-casts it on whoever trips
FIREBALL_EXP = os.path.join(REF, 'base', 'Skyrim', 'Explosions', 'FireBallExp01 - 0439C0_Skyrim.esm.yaml')
TRIPWIRE_DAMAGE = 40
# Flow State's Shock Nova (curator, 2026-10-23): Enderal's shock-mass blast + its weapon shock-damage enchantment, copied
SHOCK_MASS_EXP = os.path.join(REF, 'base', 'Skyrim', 'Explosions', 'ExplosionShockMass01ShockDamage - 03BC85_Skyrim.esm.yaml')
SHOCK_DAMAGE_ENCH = os.path.join(REF, 'base', 'Skyrim', 'ObjectEffects', 'EnchWeaponShockDamage06 - 045F9E_Skyrim.esm.yaml')
FLOW_NOVA = {'Damage': 40, 'Radius': 300, 'Cooldown': 12.0, 'SlowCooldown': 8.0}   # slow 8 s (curator 2026-10-29); nova + lightning 8 -> 12 s (balance pass 2026-11-12)


def add_tripwire_blast(newid, write, blast):
    """Tripwire (Gadgets): a snap by an enemy also sets off a fireball explosion at their feet (curator's request
    2026-10-21). Enderal's FireBallExp01 copied with Damage set and its full-screen flash (ISM 0439C1) removed - the
    list strips screen flashes (NoScreenFlashes). Placed by ZP_TripwireBlastEffect, an extra effect on Tripwire Snap
    gated to actors hostile to the player; Ordinator's own tripwire script is untouched."""
    t = open(FIREBALL_EXP, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f'FormKey: {blast["exp"]}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_TripwireBlast', t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    t = re.sub(r'^(?:ImageSpaceModifier|ISRadius): .*\n', '', t, flags=re.M)
    t2 = re.sub(r'^(Force: .*\n)', lambda m: m.group(1) + f'Damage: {TRIPWIRE_DAMAGE}\n', t, count=1, flags=re.M)
    assert t2 != t, 'FireBallExp01 has no Force line'
    write('Explosions', t2)
    write('Globals', f'MutagenObjectType: GlobalFloat\nFormKey: {blast["glob"]}\nEditorID: ZP_Prophecy_TripwireBlastTime\nData: 0\n')
    write('MagicEffects', f"""FormKey: {blast['mgef']}
EditorID: ZP_Prophecy_TripwireBlastEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_TripwireBlastEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Blast
      Object: {blast['exp']}
    - MutagenObjectType: ScriptObjectProperty
      Name: LastBlast
      Object: {blast['glob']}
    - MutagenObjectType: ScriptObjectProperty
      Name: BlastDamage
      Object: {gadget_sunder('minedmg')}
    - MutagenObjectType: ScriptFloatProperty
      Name: DamagePerLevel
      Data: {MINES['DamagePerLevel']}
    - MutagenObjectType: ScriptFloatProperty
      Name: Radius
      Data: {MINES['BlastRadius']}
Name:
  TargetLanguage: English
  Value: Tripwire Blast
Flags:
- Hostile
- Detrimental
- NoMagnitude
- NoDuration
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
Conditions:
- MutagenObjectType: ConditionFloat
  Data:
    MutagenObjectType: IsHostileToActorConditionData
    TargetNpc: 000014:Skyrim.esm
  ComparisonValue: 1
""")
    h = newid[TRIPWIRE_PROC].split(':')[0]
    p = glob.glob(os.path.join(ESP, 'Spells', f'* - {h}_*'))[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    assert blast['mgef'] not in t
    t = t.rstrip('\n') + f"\n- BaseEffect: {blast['mgef']}\n  Data:\n    Area: 8\n"
    assert re.search(r'^Effects:\n(?:[- ].*\n)+- BaseEffect: ' + re.escape(blast['mgef']), t + '\n', re.M), 'Effects is not the last block'
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t)


# Sounds on using a power that ships silent (curator's files, 2026-10-22): (key, source power, display name, file).
# The .wav files are loose and not committed - tools/03-install-sounds.py. Append new entries LAST (IDs follow order).
# Deadeye's trigger sound (curator's file, 2026-10-23), carried by the gun hit spell - see write_gunhit
DEADEYE_WAV = r'Data\Sound\FX\Zenderal\ZEN_DeadeyeShot_01.wav'
BLEED_WAV = r'Data\Sound\FX\Zenderal\ZEN_BleedingShot_01.wav'     # Bleeding Shot's proc, same spell

SELECT_NOTES = 18     # v3: notes of the curator's piano melody (src/ProphecyV3/tools/03-split-piano.py; not committed)
POINT_SOUND = r'Data\Sound\FX\Zenderal\ZEN_ProphecyPoint_01.wav'   # a Prophecy point is gained; not committed: tools/03
POWER_SOUNDS = [
    ('Tripwire_Ratchet', f'0379A4:{ORD}', 'Explosive Tripwire', r'Data\Sound\FX\Zenderal\ZEN_TripwireRatchet_01.wav'),
    ('Smokescreen_Burst', f'036EB3:{ORD}', 'Smokescreen', r'Data\Sound\FX\Zenderal\ZEN_SmokescreenBurst_01.wav'),
]


# Sounds on our own powers (curator's files, 2026-11-05; tools/07 converts them, not committed): (key, power, file)
NEW_POWER_SOUNDS = [
    ('FanTheHammer_Cast', 'Fan the Hammer', r'Data\Sound\FX\ZenProphecy\ZP_FanTheHammerCast.wav'),
    ('WrathoftheLightborn_Bells', 'Wrath of the Lightborn', r'Data\Sound\FX\ZenProphecy\ZP_WrathBells.wav'),
]


def add_power_sound(newid, write, r, key, spell_src, name, wav):
    """A sound when a power is used (Explosive Tripwire's ratchet as the player kneels, Smokescreen's burst; both
    ship silent from Ordinator). An extra effect on the power whose script plays one sound - Ordinator's own scripts
    stay untouched."""
    add_sound_to_spell(write, r, key, newid[spell_src], name, wav)


def add_sound_to_spell(write, r, key, spell_fk, name, wav):
    """sound_records + the sound effect appended to the (already written) spell's effects."""
    sound_records(write, r, key, name, wav)
    h = spell_fk.split(':')[0]
    p = glob.glob(os.path.join(ESP, 'Spells', f'* - {h}_*'))[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    assert r['mgef'] not in t
    t = t.rstrip('\n') + f"\n- BaseEffect: {r['mgef']}\n  Data: {{}}\n"
    assert re.search(r'^Effects:\n(?:[- ].*\n)+- BaseEffect: ' + re.escape(r['mgef']), t + '\n', re.M), 'Effects is not the last block'
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t)


def add_smoke_invisibility(newid):
    """Smokescreen's power also turns the player invisible (SMOKE_INVISIBLE, curator 2026-10-23): one more effect on
    the power spell, after the burst sound, so Ordinator's cloud script stays untouched."""
    h = newid[f'036EB3:{ORD}'].split(':')[0]                 # ORD_Sne_SmokeCurtain_Spell
    p = glob.glob(os.path.join(ESP, 'Spells', f'* - {h}_*'))[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    assert SMOKE_INVISIBLE not in t and 'Type: Power' in t
    t = t.rstrip('\n') + f'\n- BaseEffect: {SMOKE_INVISIBLE}\n  Data:\n    Duration: {SMOKE_INVISIBLE_SECONDS}\n'
    assert re.search(r'^Effects:\n(?:[- ].*\n)+- BaseEffect: ' + re.escape(SMOKE_INVISIBLE), t + '\n', re.M), 'Effects is not the last block'
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t)


def fix_smoke_blind(chaff):
    """Smokescreen blinds Enderal's enemies (curator 2026-10-26: "still detected immediately with maxed stealth").
    Every 0.5 s Ordinator's cloud script RemoteCasts Smoke Curtain from the cloud: Blindness 100 for 2 s (an engine AV
    that works here - Enderal's own Arps carry AbBlind 052FF3 via AbFalmer) plus ORD_Alert_Script, SetAlert(True) on
    every hostile inside. Two changes: (1) the blindness also takes undead - Ordinator skipped ActorTypeUndead/IsUndead,
    which in Enderal is most enemies (Lost Ones, skeletons); automatons (ActorTypeDwarven) stay immune; (2) the alert
    effect comes off the pulse - it put everyone in the cloud on alert twice a second, sharpening their hearing.
    Blind enemies still HEAR (armour, running), as Arps do."""
    by = lambda ty, e: [x for x in glob.glob(os.path.join(ESP, ty, '*.yaml')) if os.path.basename(x).startswith(e + ' - ')]
    p = by('MagicEffects', 'ZP_ORD_Sne_SmokeCurtain_Effect_Ping')[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    undead = ['- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: HasKeywordConditionData\n'
              '    Keyword: 013796:Skyrim.esm\n',
              '- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: IsUndeadConditionData\n']
    for c in undead:
        assert t.count(c) == 1, ('Smoke Curtain blindness: undead condition not found once', c[:80])
        t = t.replace(c, '')
    # Chaff (2026-10-26): automatons too when the player has it - "not ActorTypeDwarven OR the player has Chaff"
    dwarven = ('- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: HasKeywordConditionData\n'
               '    Keyword: 01397A:Skyrim.esm\n')
    assert t.count(dwarven) == 1, 'Smoke Curtain blindness: automaton condition not found once'
    t = t.replace(dwarven, '- MutagenObjectType: ConditionFloat\n  Flags:\n  - OR\n' + dwarven[len('- MutagenObjectType: ConditionFloat\n'):] +
                  '- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: HasPerkConditionData\n'
                  '    RunOnType: Reference\n    Reference: 000014:Skyrim.esm\n'
                  f'    Perk: {chaff}\n  ComparisonValue: 1\n')
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t)
    alert = re.search(r'^FormKey: (.+?)\s*$', open(by('MagicEffects', 'ZP_ORD_Sne_SmokeCurtain_Effect_PingScript')[0],
                                                   encoding='utf-8').read(), re.M).group(1)
    p = by('Spells', 'ZP_ORD_Sne_SmokeCurtain_Spell_Ping')[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    t, n = re.subn(rf'^- BaseEffect: {re.escape(alert)}\n(?:  .*\n)*', '', t, flags=re.M)
    assert n == 1 and 'BaseEffect:' in t, 'Smoke Curtain pulse: alert effect not removed once'
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t)


def sound_records(write, r, key, name, wav, on_caster=False, touch=False, descriptor=None):
    """SoundDescriptor + marker + a hidden Script effect (ZP_PlaySoundEffect) that plays it once. touch: the effect
    rides a Touch hit spell (target = the enemy); on_caster (implies touch) plays the sound on the shooter instead.
    descriptor: an existing SoundDescriptor for the marker instead of a new one from wav (r['sound'] unused)"""
    caster = ('    - MutagenObjectType: ScriptBoolProperty\n      Name: PlayOnCaster\n      Data: True\n'
              if on_caster else '')
    touch = 'TargetType: Touch\n' if on_caster or touch else ''
    if descriptor is None:
        write('SoundDescriptors', f"""FormKey: {r['sound']}
EditorID: ZP_Prophecy_{key}Sound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {wav}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    write('SoundMarkers', f"FormKey: {r['marker']}\nEditorID: ZP_Prophecy_{key}Marker\n"
                          f"SoundDescriptor: {descriptor or r['sound']}\n")
    write('MagicEffects', f"""FormKey: {r['mgef']}
EditorID: ZP_Prophecy_{key}Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_PlaySoundEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: SoundToPlay
      Object: {r['marker']}
{caster}Name:
  TargetLanguage: English
  Value: {name}
Flags:
- NoMagnitude
- NoArea
- NoDuration
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
{touch}DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")


def add_fever(newid, write, rec):
    """Arcane Fever on the two free heals (Enderal's rule: ~26 HP per fever point)."""
    for spell_src, mag in [(f'000E0F:{SOS}', 1), (f'000E37:{SOS}', 4)]:   # Healing Presence / Templar heals
        h = newid[spell_src].split(':')[0]
        p = glob.glob(os.path.join(ESP, 'Spells', f'* - {h}_*'))[0]
        t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
        assert 'TargetType:' not in t, 'heal spell is not self-delivered'
        assert FEVER not in t
        t = t.rstrip('\n') + f'\n- BaseEffect: {FEVER}\n  Data:\n    Magnitude: {mag}\n    Duration: 1\n'
        assert re.search(r'^Effects:\n(?:[- ].*\n)+- BaseEffect: ' + re.escape(FEVER), t + '\n', re.M), 'Effects is not the last block'
        open(p, 'w', encoding='utf-8', newline='\r\n').write(t)


def copy_assets(models, scripts):
    import struct
    comp = os.path.join(PATCH, 'Scripts', 'compiled')
    for f in glob.glob(os.path.join(comp, '*.pex')):
        if not os.path.basename(f).lower().startswith('zp_'): os.remove(f)
    assets = os.path.join(PATCH, 'assets')
    for sub in ('meshes', 'textures'):   # interface/ProphecyPics comes from 02-convert-thumbnails.py - keep it
        shutil.rmtree(os.path.join(assets, sub), ignore_errors=True)
    for plugin, bsas in BSAS.items():
        lst = {}
        for b in bsas:
            d, l = _bsa.listing(os.path.join(RAW[plugin], b))
            for k, v in l.items(): lst[k] = (d, v)
        want_pex = {n for p, n in scripts if p == plugin}
        # script dependencies: any other script of this mod named in a pex string table
        allpex = {k.split('\\')[-1][:-4]: k for k in lst if k.endswith('.pex')}
        todo = [n for n in want_pex if n in allpex]; done = set()
        while todo:
            n = todo.pop()
            if n in done: continue
            done.add(n); data = _bsa.read(*lst[allpex[n]])
            for other in allpex:
                if other not in done and other.encode() in data.lower(): todo.append(other)
        for n in done:
            open(os.path.join(comp, n + '.pex'), 'wb').write(_bsa.read(*lst[allpex[n]]))
        missing = [n for n in want_pex if n not in allpex and not n.startswith('zp_')]
        if missing: print(f'  scripts not in {plugin} BSA (engine/base scripts?):', sorted(missing))
        # meshes + every texture they name
        todo = ['meshes\\' + m.replace('/', '\\') for p, m in models if p == plugin]
        for k in todo:
            if k not in lst: continue
            data = _bsa.read(*lst[k])
            out = os.path.join(assets, k.replace('\\', os.sep)); os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'wb').write(data)
            for tex in set(re.findall(rb'[\w\\/ .-]+?\.dds', data, re.I)):
                tk = tex.decode('latin1').lower().replace('/', '\\').lstrip('\\')
                if not tk.startswith('textures\\'): tk = 'textures\\' + tk
                if tk in lst:
                    o2 = os.path.join(assets, tk.replace('\\', os.sep)); os.makedirs(os.path.dirname(o2), exist_ok=True)
                    open(o2, 'wb').write(_bsa.read(*lst[tk]))


# ------------------------------------------------------------------------------------------------ Glory
# 'shout', 'word', 'dashspell', 'dashme' (0x91A-0x91D) were Gap Closer's; retired 2026-10-22 for Seismic Stomp and
# kept as unused names so the later Glory records keep their IDs. Never reuse them: older saves still point at them.
GLORY_RECORDS = ('shout', 'word', 'dashspell', 'dashme', 'swab', 'swme', 'dsab', 'banner', 'bannerme', 'cdspell', 'cdme')
GLORY_RECORDS_2 = ('hornsound', 'hornmarker')     # added 2026-10-22, after the Tripwire scene block
GLORY_RECORDS_3 = ('stompspell', 'stompme', 'stompexp', 'stompsound', 'bleedspell', 'bleedme', 'stompcd', 'stompcdme')
GLORY_RECORDS_4 = ('slowspell', 'slowme')     # Seismic Stomp's slow time, added 2026-10-22
STOMP_SLOW = (0.3, 10)                         # world speed, seconds
GLORY_RECORDS_5 = ('slowkw',)                  # the stomp slow time's own keyword, added 2026-10-22
GLORY_RECORDS_6 = ('surab', 'surme')           # Surrounded's ability + effect, after the late glo5 perk (0x93B-0x93C)
FLOW_NOVA_RECORDS = ('novaexp', 'novaench')     # Flow State's Shock Nova explosion + enchantment (0x93D-0x93E), 2026-10-23
# Utility Droid (Gadgets node 3, curator 2026-10-23), 0x93F-0x947: the droid NPC, its heal/stagger ability, the stagger
# spell it casts, the power and its effect, the one-droid list and the free-first-droid flag.
DROID_NODE = 'gad3'
DROID_RECORDS = ('npc', 'ab', 'abme', 'stgme', 'stg', 'power', 'powerme', 'list', 'free')
# the throw (2026-10-23), allocated after Necromancy: Enderal's Starling Dummy talent chain, copied (write_droid)
DROID_THROW_RECORDS = ('throwspell', 'throwme', 'throwproj', 'throwexp', 'placer')
DROID_HEAL_RECORDS = ('healspell',)    # the heal as a spell, for Enderal's heal look (2026-10-23)
STARLING_DUMMY = {k: os.path.join(REF, 'base', 'Skyrim', d, f) for k, d, f in [
    ('throwspell', 'Spells', '_00E_A2_StarlingdummyProjSP - 0F64A7_Skyrim.esm.yaml'),
    ('throwme', 'MagicEffects', '_00E_A2_StarlingdummyProjME - 0F64A6_Skyrim.esm.yaml'),
    ('throwproj', 'Projectiles', '_00E_A2_StarlingdummyProjectile - 0697F1_Skyrim.esm.yaml'),
    ('throwexp', 'Explosions', '_00E_A2_StarlingdummyExp - 069836_Skyrim.esm.yaml'),
    ('placer', 'Activators', '_00E_A2_StarlingdummyPlacer - 06983E_Skyrim.esm.yaml')]}
DROID = {'Cost': 10, 'HealAmount': 15.0, 'HealInterval': 4, 'HealRadius': 640.0, 'StaggerInterval': 6,
         'StaggerRadius': 300.0, 'StaggerMagnitude': 0.5, 'BaseHealth': 100.0, 'HealthPerLevel': 10.0,
         'ScavengeInterval': 60, 'ScavengeChance': 15.0, 'ScavengeHours': 3.0, 'ScavengeCount': 1}
# Spare Parts found for the player (2026-11-05, curator: "random but limited to only 1 per 3 hours"): a roll every
# ScavengeInterval s out of combat, ScavengeChance %, never twice within ScavengeHours game hours
DROID_BASE_NPC = os.path.join(REF, 'mods', 'EGO - Enderal Gameplay Overhaul', 'Npcs',
                              '_00E_StarshipCaveHelpfulSpiderPatrol01 - 130AE8_Skyrim.esm.yaml')   # Starling Spider
STAGGER_CONTACT_MGEF = os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', 'StaggerAttackFFContact - 07809B_Skyrim.esm.yaml')
SPARE_PARTS = '0773ED:Skyrim.esm'           # _00E_CraftingPieces, "Spare Parts"
FOLLOW_PLAYER = '04B037:Skyrim.esm'         # _DefaultFollowPlayer (Follow template, target PlayerRef; SureAI's scenes)
PLAYER_FACTION = '000DB1:Skyrim.esm'
STOMP_SOUND = r'Data\Sound\FX\Zenderal\ZEN_SeismicStomp_01.wav'    # loose, not committed: tools/03-install-sounds.py
SHOCKWAVE = os.path.join(REF, 'mods', 'Apocalypse - Magic of Skyrim', 'Explosions',
                         'WB_AlterationEarth_Explosion_ThrummingStone_Shockwave - 07FE7C_Apocalypse - Magic of Skyrim.esp.yaml')
WARHORN = r'Data\Sound\FX\Zenderal\ZEN_WarBannerHorn_01.wav'    # loose, not committed: tools/03-install-sounds.py
GLORY_ABILITY = {'glo1': 'stompspell', 'glo2': 'swab', 'glo3': 'dsab', 'glo4': 'banner', 'glo5': 'surab'}     # perk -> record its PerkAbilityEffect grants
TRIUMVIRATE = 'Triumvirate - Mage Archetypes.esp'


ARC_RECORDS = ('arspell', 'arme', 'armsg', 'arglob',                       # Arcane Arsenal
               'ndab', 'ndme', 'wardab', 'wardme', 'armorme',             # No Distractions
               'icepower', 'iceme', 'icecd', 'icecdme', 'icearrow', 'iceproj', 'iceball', 'iceballproj',
               'iceexp', 'iceench', 'freezeme',                           # Ice Shot (iceball*: reserved, bows only)
               'ravenme', 'ravenlist')                                    # Send a Raven
# Arcane Arsenal's elemental arrows (2026-11-02): an art object on the arrowhead while it is nocked and in flight,
# placed by ZenProphecyRage.dll 1.6.0. The models are the vanilla spell-menu orbs (looping, no behavior graph), shrunk by
# the DLL to ARSENAL_ART_SCALE. 1.5.0's enchantment shaders covered the whole player, not the arrow (curator's test).
ARSENAL_ART_RECORDS = ('arsfire', 'arsfrost', 'arsshock')
ARSENAL_ARTS = {'arsfire': ('ZP_Prophecy_ArcaneArrow_Fire', r'Magic\FireballInvArt.nif'),
                'arsfrost': ('ZP_Prophecy_ArcaneArrow_Frost', r'Magic\MAGINVIceSpellArt.nif'),
                'arsshock': ('ZP_Prophecy_ArcaneArrow_Shock', r'Magic\MAGINVShockSpellArt.nif')}
ARSENAL_ART_SCALE = 0.3
ARC_ABILITY = {'arc1': 'arspell', 'arc2': 'ndab'}   # node -> what its perk grants (Ice Shot's shout: the menu, grants)
ICE_LATE_RECORDS = ('iceshout', 'iceword')       # Ice Shot as a talent (2026-10-28), allocated after Sorcery's late records
# Arcane Archery is bows only (curator 2026-10-23): the player's right-hand item type is 7 (crossbows/muskets: 12).
# As a condition on a hit-spell effect (subject = the target) it runs on PlayerRef.
# Sharpshooter is muskets only (curator 2026-10-23): crossbow-type weapons, item type 12 - Ordo's muskets, and the
# list's 4 Xion crossbows, which only Enderal SE - Crossbows' own keyword 00081B tells apart (Prophecy masters
# Skyrim.esm alone). Hit-spell form (on PlayerRef) and perk-tab form.
# Hit-spell effect form: run on Target = the caster (the perk owner), as Ordinator's on-hit effects do; the explicit
# PlayerRef form let Elemental Rounds' fire through on bow hits (curator 2026-11-17; mechanism open, see Prophecy.md)
MUSKET_IN_HAND = ('  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetEquippedItemTypeConditionData\n'
                  '      RunOnType: Target\n      ItemSource: Right\n    ComparisonValue: 12\n')
MUSKET_TAB_COND = ('    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: GetEquippedItemTypeConditionData\n'
                   '        ItemSource: Right\n      ComparisonValue: 12\n')
# Quick Reload (gun1) and Run and Gun (gun4) work through SetBooleanGraphVariable perk entries (bPerkQuickdraw: the
# fast bow draw / crossbow reload; bPerkQuickShot: full speed while aiming), and the engine evaluates that entry
# point's conditions ONCE, in the actor's animation-graph initialisation (SkyrimSE 1.7.104: the only call of
# BGSEntryPoint::HandleEntryPoint with entry point 54 is in function 37982, disassembled 2026-11-16). So the item-type
# 12 condition above only decided whether the flag was set when the player's 3D loaded: a musket in hand at load left
# both flags on, and the player's bows drew and aimed with the Firearms perks (curator 2026-11-16). ZenProphecyRage.dll
# 1.13.0 owns the flags instead: every tick, unless the player has Enderal's own perk for the flag (Rapid Shot
# 069CD5 / Ranger 069CD4: the engine's value stands), flag = our perk AND a crossbow-type weapon in the right hand.
GRAPH_FLAGS = (('bPerkQuickdraw', 'gun1', '069CD5'), ('bPerkQuickShot', 'gun4', '069CD4'))
# Records added after Arcane Archery's block (2026-10-23), in order - append new ones LAST: Quick Reload's own ability
# (Sharpshooter, muskets only), then the raven's own ability + its effect (Send a Raven stays until killed)
SHARP_RECORDS = ('qrab', 'ravenab', 'ravenabme', 'ravennpc', 'cawsound', 'cawmarker',
                 'owlarmo', 'owlarma', 'owlperk', 'owlhit', 'owlhitme',
                 # Ice Shot delivered by the hit, not the explosion (bears, 2026-10-23)
                 'icewatchab', 'icewatchme', 'icetrig', 'icefrz', 'icefrost', 'icelast', 'icepending', 'iceold',
                 # the shatter's two explosions without their screen blur (curator 2026-10-23)
                 'iceshat1', 'iceshat2',
                 # ice shots left from the last cast (the watcher cleans up at zero)
                 'iceremain')
# Andrasta's Owl's bird: Triumvirate's Call Raven creature as Triumvirate - Enderal Patch wins it (serialized into
# reference/mods/TriumvirateEnderalPatch) - its chaurus-flyer skeleton and graph move and fight in Enderal - minus its
# looping "conscious" crow call, wearing Mihail's Barn Owl mesh owl1go.nif (the one rigged to that skeleton; owl1.nif
# is a baked flight path). Mihail's Barn Owls itself is only ambient scenery (an animated Activator).
TVR = 'Triumvirate - Mage Archetypes.esp'
_TVR_REF = os.path.join(REF, 'mods', 'TriumvirateEnderalPatch')
RAVEN_SRC = os.path.join(_TVR_REF, 'Npcs', f'TVR_Primal_Actor_CallRaven - 14F4E2_{TVR}.yaml')
RAVEN_ARMO_SRC = os.path.join(_TVR_REF, 'Armors', f'TVR_Primal_Armor_CallRaven - 000851_{TVR}.yaml')
RAVEN_ARMA_SRC = os.path.join(_TVR_REF, 'ArmorAddons', f'TVR_Primal_Addon_CallRaven - 000850_{TVR}.yaml')
OWL_MODEL = r'Zenderal\Prophecy\BarnOwl.nif'   # owl1go.nif re-rigged onto the raven skeleton - tools/05-build-owl-mesh.py
OWL_SPAWN_WAV = r'Data\Sound\FX\Zenderal\ZEN_OwlSpawn_01.wav'      # the curator's file - tools/03-install-sounds.py
BOW_IN_HAND = ('  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetEquippedItemTypeConditionData\n'
               '      RunOnType: Target\n      ItemSource: Right\n    ComparisonValue: 7\n')
SPELL_WARD_RANK2 = '085654:Skyrim.esm'   # _10E_SpellSpellWard; Levin's Spell Ward Rework's shell version wins in the list
ARC_SEEDS = [o('014E7B')]          # ORD_Res_MageWard_Art - the first No Distractions build's shell; unused, kept so Lion's Arrow's IDs stay put
FROST_ENCH = '04605B:Skyrim.esm'   # EnchFrostDamageFFContact
SHOCK_ENCH = '04605C:Skyrim.esm'   # EnchShockDamageFFContact
ICE_EXPLOSION_SRC = os.path.join(REF, 'base', 'Skyrim', 'Explosions', 'MAGIceSpikeVolleyExplosion - 0D6C63_Skyrim.esm.yaml')
# Ice Shot's frost damage: EnchFrostDamageFFContact 04605B (base Enderal's copy: Skyrim.esm references only), made
# target-delivered for the freeze spell the hit trigger casts
FROST_DAMAGE_SRC = os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', 'EnchFrostDamageFFContact - 04605B_Skyrim.esm.yaml')
# SureAI's shatter explosions (ShatterEnemy), as they win: Forgotten Stories overrides 066897, 066895 is base Enderal's.
# Both carry ImageSpaceModifier 04408A at ISRadius 1024 - the blur on a shatter; Ice Shot uses copies without it.
SHATTER_SRC = [('iceshat1', os.path.join(REF, 'base', 'EnderalFS', 'Explosions', '_00E_FrostShatteringExplosion - 066897_Skyrim.esm.yaml')),
               ('iceshat2', os.path.join(REF, 'base', 'Skyrim', 'Explosions', '_00E_FrostShatteringExplosion02 - 066895_Skyrim.esm.yaml'))]


def friendly_immune(entry_point):
    """A perk entry on the owl: x0 incoming damage / spell strength when the attacker (tab 1: the attacker for
    ModIncomingDamage, the caster for ModIncomingSpellMagnitude) is the player, a teammate or a PlayerFaction member
    (curator 2026-10-23: "immune to all friendly fire"). Same shape as Triumvirate's TVR_Primal_Perk_ExtraDamageTaken
    181F3A, which sat on this very creature."""
    cond = lambda fn, extra, last=False: ('    - MutagenObjectType: ConditionFloat\n' + ('' if last else '      Flags:\n      - OR\n')
                                          + f'      Data:\n        MutagenObjectType: {fn}ConditionData\n' + extra
                                          + '      ComparisonValue: 1\n')
    return (f'- MutagenObjectType: PerkEntryPointModifyValue\n  Conditions:\n  - RunOnTabIndex: 1\n    Conditions:\n'
            + cond('GetIsID', '        Object: 000007:Skyrim.esm\n')
            + cond('GetPlayerTeammate', '')
            + cond('GetInFaction', f'        Faction: {PLAYER_FACTION}\n', last=True)
            + f'  EntryPoint: {entry_point}\n  PerkConditionTabCount: 3\n  Modification: Multiply\n  Value: 0\n')


def arcane_hits(a, late, nodeperk, gate, lacks):
    """Arcane Archery's effects on the gun hit spell: Arcane Arsenal's element (one contact-damage effect per element,
    gated on the perk and its global) and Send a Raven (living target, no raven of ours on it yet). Bows only (curator
    2026-10-23): the player's right-hand item type must be 7 - crossbows and Ordo's muskets are 12, and they carry
    WeapTypeBow too, so the perk entries' keyword check lets them through."""
    out = ''
    for value, me in ((1, FIRE_ENCH), (2, FROST_ENCH), (3, SHOCK_ENCH)):
        # the second pass: Starseer Ranger set (2026-11-19), half the damage again while it is worn in full
        for mag, worn in ((ARC['ElementDamage'], False), (ARC['ElementDamage'] // 2, True)):
            out += (f"- BaseEffect: {me}\n  Data:\n    Magnitude: {mag}\n    Duration: 0\n" + gate(nodeperk['arc1'])
                    + '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetGlobalValueConditionData\n'
                    + f"      Global: {a['arglob']}\n    ComparisonValue: {value}\n" + BOW_IN_HAND
                    + (set_cond('ArcaneArchery') if worn else ''))
    # Send a Raven: a 1 s spawn/redirect effect. No "not already on the target" condition: a hit-spell effect's
    # conditions are re-checked while it runs, and that one ended the first build's effect - and raven - after 2 s.
    out += (f"- BaseEffect: {a['ravenme']}\n  Data:\n    Duration: 1\n" + gate(nodeperk['arc4'])
            + '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: GetDeadConditionData\n'
            + BOW_IN_HAND)
    # Ice Shot: a 1 s trigger; its script decides whether this hit was an ice arrow (the watcher's record) and casts
    # the freeze spell on the target - the explosion's enchantment missed big creatures (bears, 2026-10-23)
    out += (f"- BaseEffect: {late['icetrig']}\n  Data:\n    Duration: 1\n" + gate(nodeperk['arc3']) + BOW_IN_HAND)
    return out


def write_arcane(a, newid, write, late):
    """Arcane Archery's hand-built records (curator's design, 2026-10-23). Values in ARC.
    - Arcane Arsenal: a lesser power whose message box sets a global (0 none, 1 fire, 2 frost, 3 lightning); the gun
      hit spell carries the three contact-damage effects, each gated on the perk and the global (write_gunhit).
    - No Distractions: an ability whose script adds the ward on Bow Draw and removes it on release/sheathe. The ward is
      Spell Ward (Rank II)'s 55 ward + 55 armor as plain value modifiers (Ordinator's Mage Ward shape) with Ordinator's
      Mage Ward art - a concentration ward only works while cast, and Enderal's ward art sits in the casting hands.
    - Ice Shot: Flame Shot's pattern (lesser power -> ammo handed out and equipped, old ammo back after) with ice
      arrows, bows only, whose explosion (Enderal's ice-spike burst, no image space) carries frost damage and a
      GetRandomPercent-gated freeze; the freeze is Arctic Wind's frozen ability, the shatter SureAI's (see the script).
    - Send a Raven: a script effect on the gun hit spell; the raven is Triumvirate's, read at runtime."""
    def mgef(fk, edid, name, desc, flags, archetype, cast='FireAndForget', vmad='', extra='', after=''):
        return (f'FormKey: {fk}\nEditorID: {edid}\n' + vmad +
                f"Name:\n  TargetLanguage: English\n  Value: {name}\n" + extra +
                'Flags:\n' + ''.join(f'- {x}\n' for x in flags) +
                f'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n{archetype}' + after +
                f'CastType: {cast}\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n'
                f"Description:\n  TargetLanguage: English\n  Value: '{desc}'\n")
    def touch(t):
        return t.replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Touch\n', 1)
    def script(name, props):
        out = f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {name}\n    Properties:\n'
        for pn, kind, val in props:
            key = 'Object' if kind == 'Object' else 'Data'
            out += f'    - MutagenObjectType: Script{kind}Property\n      Name: {pn}\n      {key}: {val}\n'
        return out
    def spell(fk, edid, name, typ, cast, effects, equip='013F44:Skyrim.esm', extra=''):
        t = (f'FormKey: {fk}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
             f'MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: {equip}\n'
             "Description:\n  TargetLanguage: English\n  Value: ''\n" + extra)
        if typ: t += f'Type: {typ}\n'
        return t + f'CastType: {cast}\nEffects:\n' + effects
    hidden = ['NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI', 'Painless']

    # --- Arcane Arsenal
    write('Spells', spell(a['arspell'], 'ZP_Prophecy_ArcaneArsenal_Power', 'Arcane Arsenal', 'LesserPower', 'FireAndForget',
                          f"- BaseEffect: {a['arme']}\n  Data: {{}}\n", equip='025BEE:Skyrim.esm',
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(a['arme'], 'ZP_Prophecy_ArcaneArsenal_Effect', 'Arcane Arsenal', '', hidden, '  Type: Script\n',
                               vmad=script('ZP_ArcaneArsenalEffect', [('Menu', 'Object', a['armsg']), ('Element', 'Object', a['arglob'])])))
    btn = lambda s: f'- Text:\n    TargetLanguage: English\n    Value: {s}\n'
    write('Messages', f"FormKey: {a['armsg']}\nEditorID: ZP_Prophecy_ArcaneArsenal_Menu\nDescription:\n  TargetLanguage: English\n"
                      '  Value: Which element will your arrows carry?\nINAM: 0x00000000\nFlags:\n- MessageBox\nMenuButtons:\n' +
                      btn('Fire') + btn('Frost') + btn('Lightning') + btn('None'))
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {a['arglob']}\nEditorID: ZP_Prophecy_ArcaneArsenal_Element\nData: 0\n")

    # --- No Distractions
    write('Spells', spell(a['ndab'], 'ZP_Prophecy_NoDistractions_Ability', 'No Distractions', 'Ability', 'ConstantEffect',
                          f"- BaseEffect: {a['ndme']}\n  Data: {{}}\n"))
    write('MagicEffects', mgef(a['ndme'], 'ZP_Prophecy_NoDistractions_Effect', 'No Distractions', '', hidden, '  Type: Script\n',
                               cast='ConstantEffect', vmad=script('ZP_NoDistractionsEffect', [('Ward', 'Object', SPELL_WARD_RANK2),
                                                                        ('MagicWard', 'Object', '01EA69:Skyrim.esm')])))
    # The ward is the list's own Spell Ward (Rank II), cast by the script - Levin's Enderal Spell Ward Rework makes it a
    # fire-and-forget shell ward (curator 2026-10-23: 'use the spell ward'). 'wardab'/'wardme'/'armorme' (the first
    # build's hand-made value-modifier ward) stay reserved and unwritten; a save that has the old ability drops it.

    # --- Ice Shot: a talent like Flame Shot (curator 2026-10-28): the spell is a Voice spell, the shout's one word
    # carries the cooldown (ARC['IceCooldown'], Fire Arrow's EGO RecoveryTime), shaped like _00E_A1_Firearrow 05C233 /
    # _00E_A1_FirearrowWord01 05C274. The menu grants the shout (TeachWord + UnlockWord + AddShout) and takes back the
    # spell a 2026-10-23..27 save got as a lesser power. 'icecd'/'icecdme' (the first build's cooldown) stay unwritten.
    write('Spells', spell(a['icepower'], 'ZP_Prophecy_IceShot_Power', 'Ice Shot', 'Voice', 'FireAndForget',
                          f"- BaseEffect: {a['iceme']}\n  Data:\n    Duration: {ARC['IceSeconds']}\n", equip='013F44:Skyrim.esm',
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('WordsOfPower', f"FormKey: {a['iceword']}\nEditorID: ZP_Prophecy_IceShot_Word\nName:\n  TargetLanguage: English\n"
                          "  Value: Ice Shot\nTranslation:\n  TargetLanguage: English\n  Value: Ice Shot\n")
    write('Shouts', f"FormKey: {a['iceshout']}\nEditorID: ZP_Prophecy_IceShot\nName:\n  TargetLanguage: English\n  Value: Ice Shot\n"
                    "MenuDisplayObject: 04E264:Skyrim.esm\nDescription:\n  TargetLanguage: English\n"
                    f"  Value: 'Adds {ARC['IceArrows']} ice arrows to your quiver: {ARC['IceDamage']} frost damage, and the target freezes"
                    f" for {ARC['FreezeSeconds']} seconds until your next arrow shatters it.'\n"
                    f"WordsOfPower:\n- Word: {a['iceword']}\n  Spell: {a['icepower']}\n  RecoveryTime: {SHOUT_RECOVERY}\n")   # its own timer: the cooldown spell
    write('MagicEffects', mgef(a['iceme'], 'ZP_Prophecy_IceShot_Effect', 'Ice Shot', '', ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'],
                               '  Type: Script\n', vmad=script('ZP_IceShotEffect', [
                                   ('IceArrow', 'Object', a['icearrow']),
                                   ('AmmoList', 'Object', '13E955:Skyrim.esm'),          # _00E_A1_FirearrowAmmoFormlist
                                   ('OldAmmo', 'Object', late['iceold']),
                                   ('Remaining', 'Object', late['iceremain']),
                                   ('ArrowCount', 'Int', ARC['IceArrows']),
                                   ('MagickaCost', 'Float', ARC['IceMagicka'])])))
    # --- the ammo: an arrow (the fire arrow's shape) and a musket ball (Flame Shot's cleaned copy of Ordo's)
    write('Ammunitions', f"""FormKey: {a['icearrow']}
EditorID: ZP_Prophecy_IceArrow
Name:
  TargetLanguage: English
  Value: Ice Arrow
Model:
  File: Weapons\\Steel\\SteelArrow.nif
  Data: 0x020000000000000000000000
PickUpSound: 03E7B7:Skyrim.esm
PutDownSound: 03E877:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Keywords:
- 01CEAD:Skyrim.esm
Projectile: {a['iceproj']}
Flags:
- NonBolt
Damage: 7
Weight: 0.1
""")
    # an exploding ARROW (Flame Shot ranks 2/3's _00E_A1_FireArrow_ProjectileL02 0670DA shape): the hit is a real weapon
    # hit, which the hit trigger needs. The first build copied rank 1's Missile type, whose hits never reach
    # ApplyCombatHitSpell (in game 2026-10-23: no freeze once the trigger replaced the explosion's enchantment)
    write('Projectiles', f"""FormKey: {a['iceproj']}
EditorID: ZP_Prophecy_IceArrowProjectile
Model:
  File: Weapons\\Steel\\SteelArrowFlight.nif
  Data: 0x020000000000000000000000
Flags:
- Explosion
- DisableCombatAimCorrection
Type: Arrow
Gravity: 0.35
Speed: 3600
Range: 60000
Light: 020BF4:Skyrim.esm
Explosion: {a['iceexp']}
Sound: 03F2B4:Skyrim.esm
FadeDuration: 5
ImpactForce: 1
CollisionRadius: 0.5
RelaunchInterval: 0.25
MuzzleFlashModel: ''
SoundLevel: 1
""")
    # 'iceball'/'iceballproj' stay reserved and unwritten: Ice Shot is bows only (curator 2026-10-23)
    # --- the burst: Enderal's ice-spike volley explosion, visuals only (no physical damage, no enchantment). It carried
    # the frost + freeze enchantment until 2026-10-23; that missed big creatures (bears), so the hit delivers them now
    t = open(ICE_EXPLOSION_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^Name:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
    for pat, rep in [(r'^FormKey: .*$', f"FormKey: {a['iceexp']}"), (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_IceShot_Explosion'),
                     (r'^Damage: .*$', 'Damage: 0'), (r'^Force: .*$', 'Force: 10')]:
        t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, pat
    assert 'ImageSpaceModifier' not in t and 'ObjectEffect' not in t
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    write('Explosions', t)
    # 'iceench' (the explosion's enchantment) stays reserved and unwritten
    # --- the freeze, cast on the arrow's target by ZP_IceShotTriggerEffect: frost damage + the freeze, target-delivered
    write('Spells', spell(late['icefrz'], 'ZP_Prophecy_IceShot_FreezeSpell', 'Ice Shot', None, 'FireAndForget',
                          f"- BaseEffect: {late['icefrost']}\n  Data:\n    Magnitude: {ARC['IceDamage']}\n"
                          f"- BaseEffect: {a['freezeme']}\n  Data:\n    Duration: {ARC['FreezeSeconds']}\n",
                          extra='Flags:\n- NoAbsorbOrReflect\n').replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n'))
    t = open(FROST_DAMAGE_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    for pat, rep in [(r'^FormKey: .*$', f"FormKey: {late['icefrost']}"), (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_IceShot_FrostDamage'),
                     (r'^TargetType: Touch$', 'TargetType: TargetActor')]:
        t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, pat
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    assert re.search(r':(?!Skyrim\.esm)[^\s:]+\.es[mp]', t) is None, 'frost damage copy names another plugin'
    write('MagicEffects', t)
    write('MagicEffects', mgef(a['freezeme'], 'ZP_Prophecy_IceShot_FreezeEffect', 'Frozen', '',
                               ['Hostile', 'Detrimental', 'NoMagnitude', 'NoArea', 'HideInUI'], '  Type: Script\n',
                               vmad=script('ZP_IceShotFreezeEffect', [
                                   ('MagicNoFreeze', 'Object', '0EEE66:Skyrim.esm'),
                                   ('IceShader', 'Object', '0DC20E:Skyrim.esm'),         # FrostIceFormFXShader02 (_00E_Frozen_ME's)
                                   ('FreezeSound', 'Object', '10A6A0:Skyrim.esm'),       # _00E_A1_ArcticWindFreezeM
                                   ('ActorTypeNPC', 'Object', '013794:Skyrim.esm'),
                                   ('DraugrRace', 'Object', '000D53:Skyrim.esm'),
                                   ('ShatterExplosion', 'Object', late['iceshat1']),
                                   ('ShatterExplosion02', 'Object', late['iceshat2']),
                                   ('IceGoreExplosion', 'Object', '033468:Skyrim.esm'),
                                   ('ShatteredPile', 'Object', '0671F3:Skyrim.esm'),
                                   ('ImpactIce', 'Object', '02398B:Skyrim.esm')])).replace(
                                       'CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n'))
    for key, src in SHATTER_SRC:   # SureAI's shatter explosions minus their screen blur (04408A, ISRadius 1024)
        t = open(src, encoding='utf-8').read().replace('\r\n', '\n')
        edid = re.search(r'^EditorID: (.+?)\s*$', t, re.M).group(1)
        for pat, rep in [(r'^FormKey: .*$', f"FormKey: {late[key]}"), (r'^EditorID: .*$', f'EditorID: ZP_Prophecy_IceShot{edid[4:]}')]:
            t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, pat
        t, n = re.subn(r'^(?:ImageSpaceModifier|ISRadius): .*\n', '', t, flags=re.M)
        assert n == 2, (src, 'image space lines', n)
        if key == 'iceshat2':   # the one the shatter still places: no push, so nearby clutter (logs) stays put
            t, n = re.subn(r'^Force: .*$', 'Force: 0', t, count=1, flags=re.M)
            assert n == 1, 'shatter burst force'
        t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
        t = re.sub(r'^Name:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
        write('Explosions', t)
    # --- the hit trigger (on the gun hit spell, arcane_hits) and the watcher ability (from the perk) that records ice shots
    globals_ = [('icelast', 'ZP_Prophecy_IceShot_LastShot'), ('icepending', 'ZP_Prophecy_IceShot_Pending'),
                ('iceremain', 'ZP_Prophecy_IceShot_Remaining')]
    for k, edid in globals_:
        write('Globals', f"MutagenObjectType: GlobalFloat\nFormKey: {late[k]}\nEditorID: {edid}\nData: 0\n")
    write('FormLists', f"FormKey: {late['iceold']}\nEditorID: ZP_Prophecy_IceShot_OldAmmo\n")
    write('MagicEffects', touch(mgef(late['icetrig'], 'ZP_Prophecy_IceShot_HitTrigger', 'Ice Shot', '',
                               ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_IceShotTriggerEffect', [
                                   ('Freeze', 'Object', late['icefrz']), ('FreezeEffect', 'Object', a['freezeme']),
                                   ('LastShot', 'Object', late['icelast']), ('Pending', 'Object', late['icepending']),
                                   ('IceArrow', 'Object', a['icearrow'])]))))   # strips ice arrows off the target
    write('Spells', spell(late['icewatchab'], 'ZP_Prophecy_IceShot_Watcher', 'Ice Shot', 'Ability', 'ConstantEffect',
                          f"- BaseEffect: {late['icewatchme']}\n  Data: {{}}\n"))
    write('MagicEffects', mgef(late['icewatchme'], 'ZP_Prophecy_IceShot_WatcherEffect', 'Ice Shot', '', hidden,
                               '  Type: Script\n', cast='ConstantEffect',
                               vmad=script('ZP_IceShotWatcherEffect', [
                                   ('IceArrow', 'Object', a['icearrow']), ('OldAmmo', 'Object', late['iceold']),
                                   ('LastShot', 'Object', late['icelast']), ('Pending', 'Object', late['icepending']),
                                   ('Remaining', 'Object', late['iceremain'])])))

    # --- Andrasta's Owl (was Send a Raven; curator 2026-10-23): the hit effect only spawns or redirects; the bird's own
    # ability (RavenBrain) flies it and cleans up when it dies - it stays until killed. The bird is Triumvirate's Call
    # Raven creature (chaurus-flyer skeleton + graph, which move and fight in Enderal) wearing Mihail's owl1go.nif,
    # with no sound types; its strikes drain Magicka to the player.
    write('MagicEffects', touch(mgef(a['ravenme'], 'ZP_Prophecy_SendRaven_Effect', "Andrasta's Owl", '',
                               ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_SendRavenEffect', [('Ravens', 'Object', a['ravenlist']),
                                                                  ('PlayerFaction', 'Object', PLAYER_FACTION),
                                                                  ('RavenBrain', 'Object', late['ravenab']),
                                                                  ('BirdBase', 'Object', late['ravennpc']),
                                                                  ('SpawnSound', 'Object', late['cawmarker']),
                                                                  ('CooldownEffect', 'Object', owl_cooldown('cdme'))]))))
    # its time out and cooldown (curator 2026-12-07: "10 second active, 20 second cooldown" - enemies fought the owl, a
    # ghost in their face while the bow was drawn, and ignored the player): RavenBrain removes the owl after OwlActive
    # seconds and casts the cooldown spell on the player (on its death too); the send effect refuses while its effect is
    # on. Fixed IDs after Relentless's Smite block.
    cooldown_records(write, 'ZP_Prophecy_SendOwl', "Andrasta's Owl", {'cdspell': owl_cooldown('cdspell'), 'cdme': owl_cooldown('cdme')},
                     ARC['OwlCooldown'])
    # the owl: Triumvirate's raven record (its winning copy) with no sound types - its only one was the looping crow
    # call TVR_Primal_Descriptor_Crow_Conscious 000853 - named Barn Owl, wearing the owl skin, with the owl's
    # Magicka-drain perk in place of Triumvirate's TVR_Primal_Perk_ExtraDamageTaken 181F3A
    t = open(RAVEN_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    for pat, rep in [(r'^FormKey: .*$', f"FormKey: {late['ravennpc']}"), (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_SendOwl_Owl'),
                     (r'^WornArmor: .*$', f"WornArmor: {late['owlarmo']}"),
                     (r'^Perks:\n(?:- .*\n(?:  .*\n)*)', f"Perks:\n- Perk: {late['owlperk']}\n  Rank: 1\n  Fluff: 0x000000\n"),
                     (r'^(Name:\n(?:  TargetLanguage: English\n)?  Value: ).*$', r'\1Barn Owl')]:
        t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, pat
    t, n = re.subn(r'^Sound:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
    assert n == 1 and f'000853:{TVR}' not in t and f'181F3A:{TVR}' not in t, "raven's sound block / perk not where expected"
    t = re.sub(r'^(?:IsCompressed|MajorRecordFlagsRaw): .*\n', '', t, flags=re.M)
    t = re.sub(r'^SkyrimMajorRecordFlags:\n- Compressed\n', '', t, flags=re.M)
    write('Npcs', t)
    # the owl skin: Triumvirate's crow skin (armor + addon on the raven race) with Mihail's owl1go.nif as its model
    for src, key, edid, extra in [(RAVEN_ARMA_SRC, 'owlarma', 'ZP_Prophecy_SendOwl_SkinAddon', []),
                                  (RAVEN_ARMO_SRC, 'owlarmo', 'ZP_Prophecy_SendOwl_Skin',
                                   [(r'^(Name:\n(?:  TargetLanguage: English\n)?  Value: ).*$', r'\1Barn Owl'),
                                    (r'^Armature:\n- .*$', f"Armature:\n- {late['owlarma']}")])]:
        t = open(src, encoding='utf-8').read().replace('\r\n', '\n')
        for pat, rep in [(r'^FormKey: .*$', f"FormKey: {late[key]}"), (r'^EditorID: .*$', f'EditorID: {edid}')] + extra:
            t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, (edid, pat)
        if key == 'owlarma':
            t, n = re.subn(r'^(    File: ).*basecrow\.nif\s*$', lambda m: m.group(1) + OWL_MODEL, t, count=1, flags=re.M | re.I)
            assert n == 1, 'crow skin model not where expected'
        write('ArmorAddons' if key == 'owlarma' else 'Armors', t)
    # its strikes: a perk on the owl applies the drain as a combat-hit spell
    write('Perks', f"FormKey: {late['owlperk']}\nEditorID: ZP_Prophecy_SendOwl_StrikePerk\nName:\n  TargetLanguage: English\n"
                   "  Value: Andrasta's Owl\nNumRanks: 1\nEffects:\n- MutagenObjectType: PerkEntryPointSelectSpell\n"
                   f"  EntryPoint: ApplyCombatHitSpell\n  PerkConditionTabCount: 3\n  Spell: {late['owlhit']}\n"
                   + ''.join(friendly_immune(ep) for ep in ('ModIncomingDamage', 'ModIncomingSpellMagnitude')))
    write('Spells', spell(late['owlhit'], 'ZP_Prophecy_SendOwl_StrikeSpell', "Andrasta's Owl", None, 'FireAndForget',
                          f"- BaseEffect: {late['owlhitme']}\n  Data: {{}}\n"
                          # Starseer Ranger set (2026-11-19): the drain script runs twice while it is worn in full
                          + set_gate(f"- BaseEffect: {late['owlhitme']}\n  Data: {{}}\n", 'ArcaneArchery'),
                          extra='Flags:\n- NoAbsorbOrReflect\n').replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Touch\n'))
    write('MagicEffects', touch(mgef(late['owlhitme'], 'ZP_Prophecy_SendOwl_StrikeEffect', 'Magicka Drain', '',
                               ['Hostile', 'Detrimental', 'NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI'], '  Type: Script\n',
                               vmad=script('ZP_OwlAbsorbEffect', [('Amount', 'Float', ARC['OwlDrain'])]),
                               after='HitShader: 057C67:Skyrim.esm\n')))       # AbsorbMagickaConstant's shader
    # the spawn sound (the curator's file), played once; the bird is silent after it
    write('SoundDescriptors', f"""FormKey: {late['cawsound']}
EditorID: ZP_Prophecy_SendOwl_SpawnSound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {OWL_SPAWN_WAV}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    write('SoundMarkers', f"FormKey: {late['cawmarker']}\nEditorID: ZP_Prophecy_SendOwl_SpawnMarker\nSoundDescriptor: {late['cawsound']}\n")
    write('FormLists', f"FormKey: {a['ravenlist']}\nEditorID: ZP_Prophecy_SendRaven_Current\n")
    write('Spells', spell(late['ravenab'], 'ZP_Prophecy_SendRaven_RavenAbility', "Andrasta's Owl", 'Ability', 'ConstantEffect',
                          f"- BaseEffect: {late['ravenabme']}\n  Data: {{}}\n"))
    write('MagicEffects', mgef(late['ravenabme'], 'ZP_Prophecy_SendRaven_RavenEffect', "Andrasta's Owl", '',
                               hidden + ['NoDeathDispel'], '  Type: Script\n', cast='ConstantEffect',
                               vmad=script('ZP_RavenBrainEffect', [('Ravens', 'Object', a['ravenlist']),
                                                                   ('PlayerMagickaPerSecond', 'Float', ARC['OwlRegen']),
                                                                   ('ActiveSeconds', 'Float', ARC['OwlActive']),
                                                                   ('Cooldown', 'Object', owl_cooldown('cdspell'))])))

    # --- Lion's Arrow, bows only: its in-combat effect (ORD_LionsArrow_Script, OnPlayerBowShot) only with a bow
    p = [x for x in glob.glob(os.path.join(ESP, 'Spells', '*.yaml')) if os.path.basename(x).startswith('ZP_ORD_Arc_LionsArrow_Spell_Ab - ')]
    assert len(p) == 1, "Lion's Arrow ability moved"
    t = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    incombat = '      MutagenObjectType: IsInCombatConditionData\n    ComparisonValue: 1\n'
    assert t.count(incombat) == 1, "Lion's Arrow in-combat condition not where expected"
    t = t.replace(incombat, incombat + '  - MutagenObjectType: ConditionFloat\n    Data:\n'
                  '      MutagenObjectType: GetEquippedItemTypeConditionData\n      ItemSource: Right\n    ComparisonValue: 7\n')
    open(p[0], 'w', encoding='utf-8', newline='\r\n').write(t)


def write_glory(g, write, stagger):
    """Glory's records (curator's design, 2026-10-21; Gap Closer became Seismic Stomp 2026-10-22).
    Seismic Stomp follows Enderal's own stomp beat (_00E_MQ15_Functions.TealorBreakWall: PlayIdle _00E_IdleStomp,
    wait 0.5 s, PlaceAtMe a shockwave, ShakeCamera) - the idle is Enderal's FNIS basic idle "Stomp" (stomp.hkx in
    FNIS_Enderal_Behavior, which Pandora's 0_Master links) and Enderal plays it on the player too (Theriantrophist).
    The shockwave is Apocalypse's Thrumming Stone shockwave explosion copied with its model (Apocalypse's BSA mesh),
    without its ISM, with the curator's stomp sound and Enderal's FXDragonTailstompImpactSet. Knockback is the script's
    PushActorAway on every hostile in range; the bleed is a target-delivered copy of Bleeding Shot's (Monk) bleed.
    War Banner is a lesser power with Templar's cooldown pattern (a script-less effect checked by HasMagicEffect).
    Its chains are Triumvirate's Stave of Binding proc (TVR_Shaman_Spell_StaveBinding_Proc 423DA8), read at runtime
    with GetFormFromFile, so the plugin does not master Triumvirate."""
    def mgef(fk, edid, name, desc, flags, archetype, cast='FireAndForget', vmad='', extra=''):
        return (f'FormKey: {fk}\nEditorID: {edid}\n' + vmad +
                f"Name:\n  TargetLanguage: English\n  Value: {name}\n" + extra +
                'Flags:\n' + ''.join(f'- {x}\n' for x in flags) +
                f'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n{archetype}'
                f'CastType: {cast}\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n'
                f"Description:\n  TargetLanguage: English\n  Value: '{desc}'\n")
    def script(name, props):
        out = f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {name}\n    Properties:\n'
        for pn, kind, val in props:
            key = 'Object' if kind == 'Object' else 'Data'
            out += f'    - MutagenObjectType: Script{kind}Property\n      Name: {pn}\n      {key}: {val}\n'
        return out
    def spell(fk, edid, name, typ, cast, effects, equip='013F44:Skyrim.esm', extra=''):
        t = (f'FormKey: {fk}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
             f'MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: {equip}\n'
             "Description:\n  TargetLanguage: English\n  Value: ''\n" + extra)
        if typ: t += f'Type: {typ}\n'
        return t + f'CastType: {cast}\nEffects:\n' + effects

    # --- Seismic Stomp: lesser power -> scripted stomp (idle, shockwave, knockback, bleed); 60 s cooldown effect
    write('Spells', spell(g['stompspell'], 'ZP_Prophecy_SeismicStomp_Power', 'Seismic Stomp', 'LesserPower', 'FireAndForget',
                          f'- BaseEffect: {g["stompme"]}\n  Data:\n    Duration: 8\n', equip='025BEE:Skyrim.esm',   # outlasts the script's waits (3 s stagger hold), even slowed
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(g['stompme'], 'ZP_Prophecy_SeismicStomp_Effect', 'Seismic Stomp', '',
                               ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_SeismicStompEffect', [
                                   ('StompIdle', 'Object', '146675:Skyrim.esm'),        # _00E_IdleStomp
                                   ('Shockwave', 'Object', g['stompexp']),
                                   ('Bleed', 'Object', g['bleedspell']),
                                   ('SlowTime', 'Object', g['slowspell']),
                                   ('Cooldown', 'Object', g['stompcd']),
                                   ('CooldownEffect', 'Object', g['stompcdme']),
                                   # level gate (2026-10-31): enemies above the player's level or unique are held in
                                   # the Utility Droid's stagger (Enderal's contact stagger) instead of launched
                                   ('Stagger', 'Object', stagger)])))
    t = open(SHOCKWAVE, encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f'FormKey: {g["stompexp"]}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_SeismicStomp_Explosion', t, count=1, flags=re.M)
    t = re.sub(r'^(?:ImageSpaceModifier|ISRadius): .*\n', '', t, flags=re.M)
    t = re.sub(r'^Sound1: .*$', f'Sound1: {g["stompsound"]}', t, count=1, flags=re.M)
    t = re.sub(r'^ImpactDataSet: .*$', 'ImpactDataSet: 03F819:Skyrim.esm', t, count=1, flags=re.M)   # FXDragonTailstompImpactSet
    assert 'Apocalypse' not in t and 'AlterationEarth_Explosion_Massive.nif' in t, 'shockwave copy still names Apocalypse'
    write('Explosions', t)
    write('SoundDescriptors', f"""FormKey: {g['stompsound']}
EditorID: ZP_Prophecy_SeismicStomp_Sound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {STOMP_SOUND}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    bleed_src = glob.glob(os.path.join(ESP, 'MagicEffects', '* - 000829_*'))
    assert len(bleed_src) == 1 and 'Monk' in os.path.basename(bleed_src[0]), "Bleeding Shot's bleed MGEF moved"
    t = open(bleed_src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f'FormKey: {g["bleedme"]}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_SeismicStomp_BleedEffect', t, count=1, flags=re.M)
    t2 = re.sub(r'^TargetType: Touch$', 'TargetType: TargetActor', t, count=1, flags=re.M)
    assert t2 != t, 'bleed MGEF is no longer Touch'
    write('MagicEffects', t2)
    write('Spells', spell(g['bleedspell'], 'ZP_Prophecy_SeismicStomp_Bleed', 'Seismic Stomp', None, 'FireAndForget',
                          f'- BaseEffect: {g["bleedme"]}\n  Data:\n    Magnitude: 10\n    Duration: 5\n',
                          extra='Flags:\n- NoAbsorbOrReflect\n') .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n'))
    # slow time: Quick Reflexes' self effect (Flow State's) copied, its dispel-after-delay script set to STOMP_SLOW[1]
    src = glob.glob(os.path.join(ESP, 'MagicEffects', f"* - {g['quickreflexes_me'].split(':')[0]}_*"))
    assert len(src) == 1 and 'QuickReflexes_Effect_Self' in os.path.basename(src[0]), 'Quick Reflexes self effect moved'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t = t.replace(g['quickreflexes_me'], g['slowme'])                 # FormKey + its own no-recast condition
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_SeismicStomp_SlowTimeEffect', t, count=1, flags=re.M)
    # its own keyword, not PerkQuickReflexesKeyword 046BB3: Enderal's Keeper perks (Fast Reflexes, Steadfast) set
    # the player's slowdown to 0.5 for anything carrying 046BB3, and Flow State keeps 046BB3 for itself
    assert t.count('- 046BB3:Skyrim.esm\n') == 1, 'Quick Reflexes keyword not where expected'
    t = t.replace('- 046BB3:Skyrim.esm\n', f"- {g['slowkw']}\n")
    # no screen blur (curator, 2026-10-22): drop Quick Reflexes' MagicImodBasicScript, which applies QuickReflexesImod
    # 10C761 (radial blur, double vision, depth of field) for the whole effect. Flow State keeps it.
    t, n = re.subn(r'^  - Name: MagicImodBasicScript\n    Properties:\n(?:    .*\n)+?(?=  - Name: )', '', t, count=1, flags=re.M)
    assert n == 1 and '10C761' not in t, 'Quick Reflexes blur script not found on the slow-time copy'
    t2 = re.sub(r'(Name: ORD_DelayUntilDispel\n      Data: )\S+', lambda m: m.group(1) + str(STOMP_SLOW[1]), t, count=1)
    assert t2 != t and t2.count(g['slowme']) == 2, 'slow-time copy not as expected'
    write('MagicEffects', t2)
    write('Keywords', f"FormKey: {g['slowkw']}\nEditorID: ZP_Prophecy_SeismicStompSlowKeyword\nColor: '#00000000'\n")
    write('Spells', spell(g['slowspell'], 'ZP_Prophecy_SeismicStomp_SlowTime', 'Seismic Stomp', None, 'FireAndForget',
                          f'- BaseEffect: {g["slowme"]}\n  Data:\n    Magnitude: {STOMP_SLOW[0]}\n    Duration: {STOMP_SLOW[1]}\n',
                          extra='Flags:\n- NoAbsorbOrReflect\n'))
    write('Spells', spell(g['stompcd'], 'ZP_Prophecy_SeismicStomp_Cooldown', 'Seismic Stomp', None, 'FireAndForget',
                          f'- BaseEffect: {g["stompcdme"]}\n  Data:\n    Duration: {STOMP_COOLDOWN}\n', extra='Flags:\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(g['stompcdme'], 'ZP_Prophecy_SeismicStomp_CooldownEffect', 'Seismic Stomp',
                               'Seismic Stomp can be used again in <dur> seconds.', ['Recover'], '  Type: Script\n'))

    # --- Second Wind: an ability whose script restores Stamina on hits taken at half Health or less
    write('Spells', spell(g['swab'], 'ZP_Prophecy_SecondWind_Ability', 'Second Wind', 'Ability', 'ConstantEffect',
                          f'- BaseEffect: {g["swme"]}\n  Data: {{}}\n'))
    write('MagicEffects', mgef(g['swme'], 'ZP_Prophecy_SecondWind_Effect', 'Second Wind',
                               'While at or below half Health, every hit you take restores 20 Stamina. Poison never drains your Stamina.',
                               ['NoMagnitude', 'NoArea', 'NoDuration', 'Painless'], '  Type: Script\n', cast='ConstantEffect',
                               vmad=script('ZP_SecondWindEffect', [('Stamina', 'Float', 20), ('HealthThreshold', 'Float', 0.5)])))

    # --- Surrounded: an ability whose script restores Stamina each second while enough enemies are close
    write('Spells', spell(g['surab'], 'ZP_Prophecy_Surrounded_Ability', 'Surrounded', 'Ability', 'ConstantEffect',
                          f'- BaseEffect: {g["surme"]}\n  Data: {{}}\n'))
    write('MagicEffects', mgef(g['surme'], 'ZP_Prophecy_Surrounded_Effect', 'Surrounded',
                               'While 3 or more enemies are close to you, your Stamina regenerates 2 points per second.',
                               ['NoMagnitude', 'NoArea', 'NoDuration', 'Painless'], '  Type: Script\n', cast='ConstantEffect',
                               vmad=script('ZP_SurroundedEffect', [('Radius', 'Float', SURROUNDED['Radius']),
                                                                   ('MinEnemies', 'Int', SURROUNDED['MinEnemies']),
                                                                   ('StaminaPerSecond', 'Float', SURROUNDED['StaminaPerSecond'])])))

    # --- Dragon Scale: Enderal's own resist abilities' effects at 25
    write('Spells', spell(g['dsab'], 'ZP_Prophecy_DragonScale_Ability', 'Dragon Scale', 'Ability', 'ConstantEffect',
                          ''.join(f'- BaseEffect: {fx}\n  Data:\n    Magnitude: 25\n'
                                  for fx in ('024314:Skyrim.esm', '024315:Skyrim.esm', '024318:Skyrim.esm'))))  # AbResistFire/Frost/Shock

    # --- War Banner: lesser power -> 15 s scripted banner; 300 s cooldown effect
    write('Spells', spell(g['banner'], 'ZP_Prophecy_WarBanner_Power', 'War Banner', 'LesserPower', 'FireAndForget',
                          f'- BaseEffect: {g["bannerme"]}\n  Data:\n    Duration: 15\n', equip='025BEE:Skyrim.esm',
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(g['bannerme'], 'ZP_Prophecy_WarBanner_Effect', 'War Banner',
                               'Near your banner you heal 20 Health per second; enemies who come close are bound in chains.',
                               ['NoMagnitude', 'NoArea', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_WarBannerEffect', [
                                   ('Banner', 'Object', '060165:Skyrim.esm'),          # CivilWarBanner02: Enderal's camp banner frame (no cloth)
                                   ('Cloth', 'Object', '0EAC23:Skyrim.esm'),           # _00E_BannerNehrimesian, hung from the frame's crossbar
                                   ('HornSound', 'Object', g['hornmarker']),
                                   ('Cooldown', 'Object', g['cdspell']),
                                   ('CooldownEffect', 'Object', g['cdme']),
                                   ('Radius', 'Float', 400), ('HealPerSecond', 'Float', 20)])))
    write('SoundDescriptors', f"""FormKey: {g['hornsound']}
EditorID: ZP_Prophecy_WarBanner_HornSound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {WARHORN}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    write('SoundMarkers', f"FormKey: {g['hornmarker']}\nEditorID: ZP_Prophecy_WarBanner_HornMarker\nSoundDescriptor: {g['hornsound']}\n")
    write('Spells', spell(g['cdspell'], 'ZP_Prophecy_WarBanner_Cooldown', 'War Banner', None, 'FireAndForget',
                          f'- BaseEffect: {g["cdme"]}\n  Data:\n    Duration: 300\n',
                          extra='Flags:\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(g['cdme'], 'ZP_Prophecy_WarBanner_CooldownEffect', 'War Banner',
                               'War Banner can be raised again in <dur> seconds.', ['Recover'], '  Type: Script\n'))


# Necromancy's records (2026-10-23), in order - append new ones LAST
NEC_RECORDS = ('effspell', 'effme', 'armorspell', 'armorme',                                     # Dark Effigy
               'wspower', 'wsme', 'wsblast', 'wsblastme', 'wsvisual', 'wscd', 'wscdme',          # A Willing Sacrifice
               'legpower', 'legme', 'legwar', 'legarch', 'legmage', 'legab', 'legabme', 'leglist')   # Legion of the Damned
NEC_ABILITY = {'nec3': 'wspower', 'nec5': 'legpower'}   # node -> the power its perk grants
# Base Enderal's player skeleton summon ("Fleshless Lost One"). EGO's winning copy adds FS/EGO forms (a health-bar
# script, perks) the plugin does not master, so the Legion is built from Skyrim.esm's.
SKELETON_SRC = os.path.join(REF, 'base', 'Skyrim', 'Npcs', '_07E_SummonableSkeleton_Player - 11C391_Skyrim.esm.yaml')
SUMMON_SPELL_SRC = os.path.join(REF, 'mods', 'EGO', 'Spells', '_07E_SpellSummonSkeleton - 11C383_Skyrim.esm.yaml')
CORPSE_EXP_SRC = os.path.join(REF, 'base', 'EnderalFS', 'Explosions',
                              '_00E_FS_Entropy_CorpseExplosionEXP - 02F27D_Enderal - Forgotten Stories.esm.yaml')


def write_necro(n, nodeperk, write):
    """Necromancy's hand-built records (curator's design, 2026-10-23). Values in NEC.
    - Corpse Fever: entry points on the perk itself (main()).
    - Dark Effigy: an Entropy spell (Summon Ancestor's casting look, copied) whose script plants a hagraven goat pole
      and once a second gives allies near it ArmorSpell and heals the player's undead summons (ZP_DarkEffigyEffect).
    - A Willing Sacrifice: a lesser power whose script explodes every commanded actor and Legion skeleton (Forgotten
      Stories' Corpse Explosion look and damage rule); The Dead Don't Forget is a perk that script checks.
    - Legion of the Damned: a lesser power that adds Arcane Fever and places six skeleton copies of base Enderal's
      player summon, with their own lifetime ability."""
    def mgef(fk, edid, name, desc, flags, archetype, cast='FireAndForget', vmad='', extra='', after=''):
        return (f'FormKey: {fk}\nEditorID: {edid}\n' + vmad +
                f"Name:\n  TargetLanguage: English\n  Value: {name}\n" + extra +
                'Flags:\n' + ''.join(f'- {x}\n' for x in flags) +
                f'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n{archetype}' + after +
                f'CastType: {cast}\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n'
                f"Description:\n  TargetLanguage: English\n  Value: '{desc}'\n")
    def script(name, props):
        out = f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {name}\n    Properties:\n'
        for pn, kind, val in props:
            key = 'Object' if kind == 'Object' else 'Data'
            out += f'    - MutagenObjectType: Script{kind}Property\n      Name: {pn}\n      {key}: {val}\n'
        return out
    def spell(fk, edid, name, typ, cast, effects, equip='013F44:Skyrim.esm', extra=''):
        t = (f'FormKey: {fk}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
             f'MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: {equip}\n'
             "Description:\n  TargetLanguage: English\n  Value: ''\n" + extra)
        if typ: t += f'Type: {typ}\n'
        return t + f'CastType: {cast}\nEffects:\n' + effects
    def target_actor(t):
        return t.replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1)
    hidden = ['NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI', 'Painless']
    def sub1(t, pat, rep, what):
        t2, k = re.subn(pat, rep, t, count=1, flags=re.M)
        assert k == 1, f'{what}: {pat}'
        return t2

    # --- Dark Effigy: Summon Ancestor's spell (EGO's winning copy) re-aimed at the caster
    t = open(SUMMON_SPELL_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t = sub1(t, r'^FormKey: .*$', f"FormKey: {n['effspell']}", 'effigy spell')
    t = sub1(t, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_DarkEffigy_Spell', 'effigy spell')
    t = sub1(t, r'^Name:\n(?:  .*\n)*', 'Name:\n  TargetLanguage: English\n  Value: Dark Effigy\n', 'effigy spell')
    t = sub1(t, r'^EquipmentType: .*$', 'EquipmentType: 013F44:Skyrim.esm', 'effigy spell')     # either hand
    t = sub1(t, r'^BaseCost: .*$', f"BaseCost: {NEC['EffigyCost']}", 'effigy spell')
    t = sub1(t, r'^ChargeTime: .*$', 'ChargeTime: 1.5', 'effigy spell')
    t = sub1(t, r'^TargetType: TargetLocation\n', 'TargetType: Self\n', 'effigy spell')
    t = sub1(t, r'^Range: .*\n', '', 'effigy spell')
    t = sub1(t, r'^Effects:\n(?:[- ].*\n)*', f"Effects:\n- BaseEffect: {n['effme']}\n  Data:\n    Duration: {NEC['EffigySeconds']}\n", 'effigy spell')
    assert '14181F' not in t and 'Skyrim.esm' in t
    write('Spells', t)
    # its effect: Summon Ancestor's (14181F) casting art, light and sounds and skill; a script instead of the summon
    write('MagicEffects', f"""FormKey: {n['effme']}
EditorID: ZP_Prophecy_DarkEffigy_Effect
{script('ZP_DarkEffigyEffect', [
        ('Totem', 'Object', '0ACAFD:Skyrim.esm'),              # HagravenDeadGoatPole01
        ('PlantVisual', 'Object', n['wsvisual']),
        ('ArmorSpell', 'Object', n['armorspell']),
        ('ActorTypeUndead', 'Object', '013796:Skyrim.esm'),
        ('MagicSummonUndead', 'Object', '02482B:Skyrim.esm'),  # on every reanimate effect: a raised corpse carries it
        ('LegionList', 'Object', n['leglist']),
        ('Radius', 'Float', NEC['EffigyRadius']),
        ('HealPerSecond', 'Float', NEC['EffigyHeal'])])}Name:
  TargetLanguage: English
  Value: Dark Effigy
Keywords:
- 1076F4:Skyrim.esm
Flags:
- NoMagnitude
- NoArea
- PowerAffectsDuration
- NoHitEffect
BaseCost: 15
MagicSkill: Conjuration
CastingLight: 03BA90:Skyrim.esm
SpellmakingCastingTime: 0.5
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: Self
CastingArt: 03CDFC:Skyrim.esm
SkillUsageMultiplier: 0.6
DualCastScale: 1
Sounds:
- Sound: 03F269:Skyrim.esm
- Type: Charge
  Sound: 03C8F9:Skyrim.esm
- Type: Ready
  Sound: 03C8FA:Skyrim.esm
- Type: Release
  Sound: 03F2B1:Skyrim.esm
Description:
  TargetLanguage: English
  Value: A dark totem stands for <dur> seconds. You and your undead summons near it heal {NEC['EffigyHeal']} Health per second, and you and your allies near it gain {NEC['EffigyArmor']} armor.
""")
    # 2026-11-20 (AmiableGlobe: "Dark Effigy can stack the armour buff"): the +250 was a 2 s fire-and-forget spell
    # re-cast on each ally every second, and the re-casts stacked. Now an ability (one instance per actor, ever) that
    # ZP_DarkEffigyEffect adds while the actor is near the totem and removes when it leaves or the totem ends.
    write('Spells', spell(n['armorspell'], 'ZP_Prophecy_DarkEffigy_Armor', 'Dark Effigy', 'Ability', 'ConstantEffect',
                          f"- BaseEffect: {n['armorme']}\n  Data:\n    Magnitude: {NEC['EffigyArmor']}\n",
                          extra='Flags:\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(n['armorme'], 'ZP_Prophecy_DarkEffigy_ArmorEffect', 'Dark Effigy',
                               'Armor rating increased by <mag>.', ['Recover', 'NoArea', 'NoDuration'], '  ActorValue: DamageResist\n',
                               cast='ConstantEffect'))

    # --- A Willing Sacrifice
    write('Spells', spell(n['wspower'], 'ZP_Prophecy_WillingSacrifice_Power', 'A Willing Sacrifice', 'LesserPower', 'FireAndForget',
                          f"- BaseEffect: {n['wsme']}\n  Data:\n    Duration: 30\n", equip='025BEE:Skyrim.esm',   # outlasts the chain of blasts
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(n['wsme'], 'ZP_Prophecy_WillingSacrifice_Effect', 'A Willing Sacrifice', '',
                               ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_WillingSacrificeEffect', [
                                   ('Blast', 'Object', n['wsblast']),
                                   ('BlastVisual', 'Object', n['wsvisual']),
                                   ('LegionList', 'Object', n['leglist']),
                                   ('DeadDontForget', 'Object', nodeperk['nec4']),
                                   ('Cooldown', 'Object', n['wscd']),
                                   ('CooldownEffect', 'Object', n['wscdme']),
                                   ('Radius', 'Float', NEC['SacrificeRadius']),
                                   ('HealthFraction', 'Float', NEC['SacrificeFraction']),
                                   ('MagickaPerEnemy', 'Float', NEC['DeadMagicka'])])))
    # the blast: plain damage to Health (its magnitude set per summon by the script), blamed on the player - Enderal's
    # BlameSpellKeyword so a kill pays EP (_00E_EPOnDeath) - with Corpse Explosion's eldritch hit shader
    write('Spells', target_actor(spell(n['wsblast'], 'ZP_Prophecy_WillingSacrifice_Blast', 'A Willing Sacrifice', None, 'FireAndForget',
                                       f"- BaseEffect: {n['wsblastme']}\n  Data:\n    Magnitude: 1\n",
                                       extra='Flags:\n- NoAbsorbOrReflect\n')))
    write('MagicEffects', target_actor(mgef(n['wsblastme'], 'ZP_Prophecy_WillingSacrifice_BlastEffect', 'A Willing Sacrifice', '',
                                            ['Hostile', 'Detrimental', 'NoArea', 'NoDuration'], '  ActorValue: Health\n',
                                            extra='MenuDisplayObject: 0435A5:Skyrim.esm\nKeywords:\n- 05BD16:Skyrim.esm\n- 1076F4:Skyrim.esm\n')
                                       .replace('Archetype:\n', 'HitShader: 06A07B:Skyrim.esm\nArchetype:\n', 1)))
    # its burst: Corpse Explosion's eldritch explosion, without its damage enchantment, screen effect or push
    t = open(CORPSE_EXP_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t = sub1(t, r'^FormKey: .*$', f"FormKey: {n['wsvisual']}", 'corpse explosion')
    t = sub1(t, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_WillingSacrifice_Explosion', 'corpse explosion')
    t = sub1(t, r'^Name:\n(?:  .*\n)*', 'Name:\n  TargetLanguage: English\n  Value: A Willing Sacrifice\n', 'corpse explosion')
    for line in ('ObjectEffect', 'ImageSpaceModifier', 'ISRadius'):
        t = sub1(t, rf'^{line}: .*\n', '', 'corpse explosion')
    t = sub1(t, r'^Force: .*$', 'Force: 0', 'corpse explosion')
    t = sub1(t, r'^Radius: .*$', f"Radius: {NEC['SacrificeRadius']}", 'corpse explosion')
    assert 'Forgotten Stories.esm' not in t and 'EldritchShockExplosion.nif' in t, 'corpse explosion copy still names FS'
    write('Explosions', t)
    write('Spells', spell(n['wscd'], 'ZP_Prophecy_WillingSacrifice_Cooldown', 'A Willing Sacrifice', None, 'FireAndForget',
                          f"- BaseEffect: {n['wscdme']}\n  Data:\n    Duration: {NEC['SacrificeCooldown']}\n",
                          extra='Flags:\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(n['wscdme'], 'ZP_Prophecy_WillingSacrifice_CooldownEffect', 'A Willing Sacrifice',
                               'A Willing Sacrifice can be used again in <dur> seconds.', ['Recover'], '  Type: Script\n'))

    # --- Legion of the Damned
    write('Spells', spell(n['legpower'], 'ZP_Prophecy_LegionDamned_Power', 'Legion of the Damned', 'LesserPower', 'FireAndForget',
                          f"- BaseEffect: {n['legme']}\n  Data:\n    Duration: 6\n", equip='025BEE:Skyrim.esm',
                          extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', mgef(n['legme'], 'ZP_Prophecy_LegionDamned_Effect', 'Legion of the Damned', '',
                               ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                               vmad=script('ZP_LegionEffect', [
                                   ('Warrior', 'Object', n['legwar']),
                                   ('Archer', 'Object', n['legarch']),
                                   ('Mage', 'Object', n['legmage']),
                                   ('FeverMessage', 'Object', '036F95:Skyrim.esm'),     # _00E_Player_sArcaneFeverIncreased
                                   ('FeverImod', 'Object', '103755:Skyrim.esm'),        # _00E_ArkanistenfieberIMOD
                                   ('MentalExpert', 'Object', '069D07:Skyrim.esm'),     # _00E_Class_Thaumaturge_P07_MentalExpert
                                   ('LegionList', 'Object', n['leglist']),
                                   ('SummonArt', 'Object', '107D96:Skyrim.esm'),        # DA07SummonTargetFX (RFCT of art SummonTargetFX 03F811;
                                                                                         # an ARTO does not bind to VisualEffect)
                                   ('RaiseSound', 'Object', '14C018:Skyrim.esm'),       # MAGConjurePortalOpenM
                                   ('FeverCost', 'Float', NEC['LegionFever']),
                                   ('BaseHealth', 'Float', NEC['LegionHealth']),
                                   ('HealthPerLevel', 'Float', NEC['LegionHealthPerLevel'])])))
    write('Spells', spell(n['legab'], 'ZP_Prophecy_LegionDamned_Ability', 'Legion of the Damned', 'Ability', 'ConstantEffect',
                          f"- BaseEffect: {n['legabme']}\n  Data: {{}}\n"))
    write('MagicEffects', mgef(n['legabme'], 'ZP_Prophecy_LegionDamned_SkeletonEffect', 'Legion of the Damned', '', hidden,
                               '  Type: Script\n', cast='ConstantEffect',
                               vmad=script('ZP_LegionSkeletonEffect', [('LegionList', 'Object', n['leglist']),
                                                                       ('LifeSeconds', 'Float', NEC['LegionSeconds'])])))
    write('FormLists', f"FormKey: {n['leglist']}\nEditorID: ZP_Prophecy_LegionDamned_Current\n")
    # the skeletons: base Enderal's player summon, levelled with the player, in the player's faction, following,
    # no loot (no bone meal; their gear is removed when they die)
    weapon = '- Item:\n    Item: 0672D9:Skyrim.esm\n    Count: 1\n'                        # 01E_MOB_SkelettWeapon01
    kinds = [('legwar', 'ZP_Prophecy_LegionDamned_Warrior', 'Legion Warrior', weapon, '000D0D:Skyrim.esm', [], 0),
             ('legarch', 'ZP_Prophecy_LegionDamned_Archer', 'Legion Archer',
              '- Item:\n    Item: 07C97F:Skyrim.esm\n    Count: 1\n- Item:\n    Item: 08659D:Skyrim.esm\n    Count: 99\n',  # Oak Bow, Old Rune Arrows
              '038A23:Skyrim.esm', [], 0),                                                     # csDraugrMissile (LostOneArcherAmmo's fixes)
             ('legmage', 'ZP_Prophecy_LegionDamned_Mage', 'Legion Mage', weapon,
              '038A24:Skyrim.esm', ['048006:Skyrim.esm'], 200)]                                # csDraugrMagic + the Lost Mage's fire bolt
    for key, edid, name, items, combat, spells, magicka in kinds:
        t = open(SKELETON_SRC, encoding='utf-8').read().replace('\r\n', '\n')
        t = sub1(t, r'^FormKey: .*$', f'FormKey: {n[key]}', edid)
        t = sub1(t, r'^EditorID: .*$', f'EditorID: {edid}', edid)
        t = sub1(t, r'^  Flags:\n  - Summonable\n', '', edid)                      # placed actors, not summons
        t = sub1(t, r'^  Level:\n    MutagenObjectType: NpcLevel\n    Level: 7\n',
                 ('  MagickaOffset: %d\n' % magicka if magicka else '') +
                 '  Level:\n    MutagenObjectType: PcLevelMult\n    LevelMult: 1\n  CalcMinLevel: 1\n  CalcMaxLevel: 100\n', edid)
        t = sub1(t, r'^Factions:\n(?:- .*\n(?:  .*\n)*)', f'Factions:\n- Faction: {PLAYER_FACTION}\n  Fluff: 0x000000\n', edid)
        t = sub1(t, r'^(Race: .*\n)', lambda m: m.group(1) + 'ActorEffect:\n' + ''.join(f'- {x}\n' for x in [n['legab']] + spells), edid)
        t = sub1(t, r'^Items:\n(?:- .*\n(?:  .*\n)*)*', 'Items:\n' + items, edid)
        t = sub1(t, r'^AIData:\n(?:  .*\n)*', 'AIData:\n  Aggression: Aggressive\n  Confidence: Foolhardy\n  EnergyLevel: 50\n'
                                             '  Responsibility: NoCrime\n  Assistance: HelpsFriendsAndAllies\n'
                                             f'Packages:\n- {FOLLOW_PLAYER}\n', edid)
        t = sub1(t, r'^Name:\n(?:  .*\n)*', f'Name:\n  TargetLanguage: English\n  Value: {name}\n', edid)
        t = sub1(t, r'^CombatStyle: .*$', f'CombatStyle: {combat}', edid)
        assert t.count('ActorEffect:') == 1 and t.count('Packages:') == 1 and '034CDD' not in t
        write('Npcs', t)


# ------------------------------------------------------------------------------------------------ Shadow
# (curator 2026-10-27) Triumvirate's Shadow Mage spells, used as they are (Prophecy masters Triumvirate; Magic Patches
# prices them for Enderal): the menu teaches four of them (SHADOW_GRANTS). Nightfall is a lesser power instead of its
# 1245-Mana master spell: the power's gate effect (ZP_WrathGate, as Wrath of the Lightborn) checks Arcane Fever once,
# then casts Triumvirate's Nightfall and the fever cost. A scripted cast is free and ignores the spell's skill level.
# Nightfall's own script (TVR_CastAllTheThings_Script) casts each Shadow buff the caster HasSpell - so the talents'
# spells, plus Shadow Stride/Shadow Dance if bought from a tome. Allocated after every older block. Append new ones LAST.
SHADOW = 'Shadow'
SHADOW_FIRST_ID = 0xA6E
SHADOW_RECORDS = ('power', 'gate', 'fever')
SHADE_VEIL_RECORDS = ('veilab', 'veilme', 'veilfxs')     # Shade Veil (2026-10-28), after Shatterveil's records
DARKNESS_RECORDS = ('darkglobal', 'darkab', 'darkabme')   # Darkness (2026-10-28): the count, shown as the ability's magnitude
# the Darkness talent's spell (2026-10-28): our copy of Triumvirate's Darkness 3727C3 (Magic Patches' winning record)
# down to its hazard, whose model is vanilla's dark low mist - FXMistLowSwirls01Dark, about 900 units across, the
# size of the darkness light's 426-unit radius. Triumvirate's own records stay as they are (its tome is unsold)
DARK_SPELL_RECORDS = ('dspell', 'dme', 'dimpset', 'dimpact', 'dhazard')
NIGHTBLADE_RECORDS = ('nbspell', 'nbme')   # Nightblade's Darkness damage (2026-10-28), cast by the DLL
NIGHTBLADE_PROC = '335B4F'                 # TVR_Shadow_Spell_Nightblade_Proc: owned by Prophecy (no other plugin of ours)
NIGHTBLADE_DRAIN = '335B52'                # its TVR_Shadow_Rift_Effect_Nightblade_Debuff_SelfDamage (the Mana drain)
SHROUD_CLOAK = '31C5BE'                    # TVR_Shadow_Spell_DrainingShroud_CloakProc (owned: no Magicka absorb)
SHROUD_ABSORB_MAGICKA = '31C5BD'           # its TVR_Shadow_Rift_Effect_DrainingShroud_CloakProc_AbsorbMagicka
SHROUD_EFFECT = '31C5C0'                   # TVR_Shadow_Rift_Effect_DrainingShroud (owned: its description)
SHADOW_DANCE_EFFECT = '308189'             # TVR_Shadow_Walk_Effect_ShadowDance (owned: its description)
SHADOW_DANCE_DASHES = ('30818C', '30818D', '30818E', '30818F', '30D293', '30D294',   # its proc's 12 dash effects
                       '30D295', '30D296', '30D297', '30D298', '30D299', '30D29A')   # (owned: no Magicka)
NIGHTBLADE_BUFF = '335B49'                # TVR_Shadow_Rift_Effect_Nightblade: the 60 s buff (owned: its description)
NIGHTBLADE_DAMAGE = '335B51'             # its 45 magic damage effect: the look and resist our damage copies
# 2026-11-16 (Kenir: "you're still unable to sneak attack with the nightblade ability ... maybe the effect put on the
# enemy"): every effect the proc lands on the enemy was flagged Hostile, and a hostile effect on an unaware enemy
# alerts it before the blade arrives. Our copies of the six without Hostile (the four Blink dashes, the 0-damage
# debuff with the hit look, the short-range debuff); nothing else changed.
NIGHTBLADE_PROC_EFFECTS = ('335B4B', '335B4C', '335B4D', '335B4E', NIGHTBLADE_DAMAGE, '381AFB')
DARK_SPELL_SRC = {'dspell': os.path.join(REPO, 'src', 'MagicPatches', 'MagicPatchesESP', 'Spells',
                                         'TVR_Shadow_I025_Spell_Darkness - 3727C3_Triumvirate - Mage Archetypes.esp.yaml'),
                  'dme': ('MagicEffects', '395F16'), 'dimpset': ('ImpactDataSets', '395F14'),
                  'dimpact': ('Impacts', '395F15'), 'dhazard': ('Hazards', '38BD03')}
DARK_SPELL_FK = {'dspell': '3727C3', 'dme': '395F16', 'dimpset': '395F14', 'dimpact': '395F15', 'dhazard': '38BD03'}
DARK_MIST_MODEL = r'ZenProphecy\DarknessMist.nif'   # vanilla's FXMistLowSwirls01Dark tinted black (tools/08; drew light grey)
DARK_MIST_SECONDS = 30                                # the spell's duration: the mist impact lasts as long
DARKNESS_JSON = os.path.join(PATCH, 'data', 'SKSE', 'Plugins', 'ZenProphecyDarkness.json')
# Shade Veil's mist: Enderal's DA02ArmorShadow (the vanilla Ebony Armor's black and grey smoke: inky particles, dark
# membrane; its textures ship in Skyrim - Textures4/5) minus its ambient sound, which would sound on every crouch
SHADE_VEIL_FXS = os.path.join(REF, 'base', 'Skyrim', 'EffectShaders', 'DA02ArmorShadow - 081180_Skyrim.esm.yaml')
SHADOW_GRANTS = {'shd1': f'3727BF:{TRIUMVIRATE}',    # TVR_Shadow_I000_Spell_GatherShadows
                 'shd2': f'31C5C1:{TRIUMVIRATE}',    # TVR_Shadow_D075_Spell_DrainingShroud
                 'shd4': f'30D2A4:{TRIUMVIRATE}'}    # TVR_Shadow_A075_Spell_PullThroughShadows
NIGHTBLADE_SPELL = f'330A43:{TRIUMVIRATE}'           # TVR_Shadow_D050_Spell_Nightblade: granted until 2026-11-16, now retired (DLL removes it)
NIGHTFALL_SPELL = f'31C5B8:{TRIUMVIRATE}'            # TVR_Shadow_I100_Spell_Nightfall
SHADOW_ICON = f'381AEB:{TRIUMVIRATE}'                # Triumvirate's Shadow menu art and hand art
SHADOW_CAST_ART = f'381AEC:{TRIUMVIRATE}'


def write_dark_spell(sh, write):
    """The Darkness talent's spell: Triumvirate's records copied (the Triumvirate Enderal patch's where it has them),
    each pointing at the next copy; the hazard keeps its own model, the impact adds the black mist."""
    tvr = lambda h: f'{h}:{TRIUMVIRATE}'
    swap = {tvr(DARK_SPELL_FK[k]): sh[k] for k in DARK_SPELL_RECORDS}
    names = {'dspell': 'ZP_Prophecy_Darkness_Spell', 'dme': 'ZP_Prophecy_Darkness_SpellEffect',
             'dimpset': 'ZP_Prophecy_Darkness_ImpactSet', 'dimpact': 'ZP_Prophecy_Darkness_Impact',
             'dhazard': 'ZP_Prophecy_Darkness_MistHazard'}
    for k in DARK_SPELL_RECORDS:
        src = DARK_SPELL_SRC[k]
        if isinstance(src, tuple):
            folder, h = src
            hits = [f for d in ('TriumvirateEnderalPatch', 'Triumvirate')
                    for f in glob.glob(os.path.join(REF, 'mods', d, folder, f'* - {h}_*.yaml'))]
            assert hits, f'Darkness spell: {folder} {h} not found'
            src = hits[0]
        y = open(src, encoding='utf-8').read().replace('\r\n', '\n')
        for a, b in swap.items():
            y = y.replace(a, b)
        y, n = re.subn(r'^EditorID: .*$', f'EditorID: {names[k]}', y, count=1, flags=re.M)
        assert n == 1, k
        if k == 'dhazard':
            # the hazard keeps Triumvirate's own Blacklight model (curator 2026-10-28: "the original Darkness spell's
            # effect additional to the black smoke"); it is an LE nif, so the two can't be merged into one mesh
            y = y.replace('  Value: Blacklight Hazard', '  Value: Darkness')
        if k == 'dimpact':
            # the black mist rides the impact instead, its effect lasting the spell's 30 seconds (vanilla impacts
            # last 0.1-2 s: that a 30 s one holds its model that long is unverified in game)
            y, n = re.subn(r'^(EditorID: .*\n)', lambda m: m.group(1) + f'Model:\n  File: {DARK_MIST_MODEL}\n', y,
                           count=1, flags=re.M)
            assert n == 1, 'Darkness impact model'
            y, n = re.subn(r'^Duration: .*$', f'Duration: {DARK_MIST_SECONDS}', y, count=1, flags=re.M)
            assert n == 1, 'Darkness impact duration'
        if k == 'dme':
            y = y.replace('Creates a <10> foot source of darkness that sticks where it strikes for <dur> seconds.',
                          'Leaves a pool of black mist and darkness where it strikes for <dur> seconds.')
        assert sh[k] in y, k
        ty = {'dspell': 'Spells', 'dme': 'MagicEffects', 'dimpset': 'ImpactDataSets', 'dimpact': 'Impacts',
              'dhazard': 'Hazards'}[k]
        write(ty, y)


def tvr_record(folder, h):
    """A Triumvirate record as the list loads it: the Triumvirate Enderal patch's copy where it has one."""
    hits = [f for d in ('TriumvirateEnderalPatch', 'Triumvirate')
            for f in glob.glob(os.path.join(REF, 'mods', d, folder, f'* - {h}_*.yaml'))]
    assert hits, f'{folder} {h} not found'
    return open(hits[0], encoding='utf-8').read().replace('\r\n', '\n')


def write_shadow_no_mana(write):
    # curator 2026-10-30: "Shadow / Darkness spells should not have any ties to mana". Besides Nightblade's drain
    # (write_nightblade), the Shadow spells' records touch Magicka in two places (their scripts never do: Shockwave,
    # ShadowDance, Flash, Pull, BlinkStrikes disassembled). For everyone, since no other plugin overrides these.
    # Draining Shroud's cloak absorbs Health and Magicka: the Magicka absorb goes
    y = tvr_record('Spells', SHROUD_CLOAK)
    entry = f'- BaseEffect: {SHROUD_ABSORB_MAGICKA}:{TRIUMVIRATE}\n  Data:\n    Magnitude: 10\n    Duration: 1\n'
    assert y.count(entry) == 1, 'Draining Shroud cloak: Magicka absorb entry'
    y = y.replace(entry, '')
    # 2026-12-09 (tester: the shroud "pulls aggro" and spoils sneak attacks, Nightfall's too): the proc's Absorb Health
    # 31C5BC is Hostile, and the cloak lands it on every enemy in reach while the player is still hidden, so they
    # detect the player before the blade arrives. Nightfall's TVR_CastAllTheThings_Script casts every known Shadow
    # spell, Draining Shroud 31C5C1 among them: the same cause. Both proc effects (absorb + its keyword holder) now ask
    # the caster (Run on Target = the caster) to be in combat; out of combat nothing lands, so no hit event either and
    # no Darkness tick (the DLL counts the proc's hit events).
    combat = ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    Data:\n'
              '      MutagenObjectType: IsInCombatConditionData\n      RunOnType: Target\n    ComparisonValue: 1\n')
    entries = re.findall(r'^- BaseEffect: .*\n  Data:\n(?:    .*\n)+', y, flags=re.M)
    assert len(entries) == 2 and 'Conditions:' not in y, 'Draining Shroud cloak: expected 2 effects, no conditions'
    for e in entries:
        y = y.replace(e, e + combat, 1)
    assert y.count('IsInCombatConditionData') == 2, 'Draining Shroud cloak: combat gates'
    write('Spells', y)
    me = tvr_record('MagicEffects', SHROUD_EFFECT)
    old = '  Value: Absorbs <mag> points of Health and Magicka per second from nearby enemies for <dur> seconds.\n'
    assert me.count(old) == 1, 'Draining Shroud: description'
    write('MagicEffects', me.replace(old, '  Value: Absorbs <mag> points of Health per second from nearby enemies while you are in combat, for <dur> '
          f'seconds. Every <{SHROUD_DARKNESS["TicksPerPoint"]}> seconds of draining an enemy builds 1 Darkness.\n'))
    # Shadow Dance (Nightfall casts it): each of its 12 dash effects needs 10 Magicka and takes it (a Magicka value
    # modifier). Now a script effect without the Magicka condition: the dash script is the whole effect
    for h in SHADOW_DANCE_DASHES:
        me = tvr_record('MagicEffects', h)
        arch = 'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  ActorValue: Magicka\n'
        cond = ('- MutagenObjectType: ConditionFloat\n  CompareOperator: GreaterThanOrEqualTo\n  Data:\n'
                '    MutagenObjectType: GetActorValueConditionData\n    ActorValue: Magicka\n  ComparisonValue: 10\n')
        assert me.count(arch) == 1 and me.count(cond) == 1, f'Shadow Dance dash {h}'
        write('MagicEffects', me.replace(arch, 'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\n')
              .replace(cond, ''))
    me = tvr_record('MagicEffects', SHADOW_DANCE_EFFECT)
    old = '  Value: Able to perform a <20> foot dash for <10> Magicka by jumping, if the path is clear. Lasts <dur> seconds.\n'
    assert me.count(old) == 1, 'Shadow Dance: description'
    write('MagicEffects', me.replace(old, '  Value: Able to perform a <20> foot dash by jumping, if the path is clear. Lasts <dur> seconds.\n'))


def write_nightblade(sh, write, nodeperk):
    # the proc without its Mana drain, for everyone (curator 2026-10-30: "Shadow / Darkness spells should not have any
    # ties to mana"; the drain never fed the damage - Triumvirate's damage is a flat 45)
    y = tvr_record('Spells', NIGHTBLADE_PROC)
    entry = f'- BaseEffect: {NIGHTBLADE_DRAIN}:{TRIUMVIRATE}\n  Data: {{}}\n'
    assert y.count(entry) == 1, 'Nightblade proc: drain entry'
    y = y.replace(entry, '')
    if not NIGHTBLADE['Damage']:   # 2026-11-15: no damage at all; the effect stays for its hit look
        dmg = f'- BaseEffect: {NIGHTBLADE_DAMAGE}:{TRIUMVIRATE}\n  Data:\n    Magnitude: 45\n'
        assert y.count(dmg) == 1, 'Nightblade proc: damage entry'
        y = y.replace(dmg, dmg.replace('Magnitude: 45', 'Magnitude: 0'))
    if NIGHTBLADE['FullOnly']:   # 2026-11-16: no effect of the proc applies below a full meter - no dash
        # Same day (Kenir: "it still triggers on normal attacks"): Triumvirate's TVR_BlinkStrikes_Script casts the proc
        # on the animation event PowerAttack_Start_End, which SIGMA's and JellyFish's FIRST-PERSON light-attack clips
        # carry too (grep of the list's .hkx, 2026-11-16). So every effect also asks the player (IsPowerAttacking)
        # for a real power attack; the DLL (1.5.2) asks the same before it spends.
        gate = ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    CompareOperator: GreaterThanOrEqualTo\n'
                '    Data:\n      MutagenObjectType: GetGlobalValueConditionData\n'
                f"      Global: {sh['darkglobal']}\n    ComparisonValue: {DARKNESS['Max']}\n"
                '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsPowerAttackingConditionData\n'
                '      RunOnType: Reference\n      Reference: 000014:Skyrim.esm\n    ComparisonValue: 1\n')
        y, n = re.subn(r'^(- BaseEffect: [0-9A-F]{6}:[^\n]*\n  Data:(?: \{\}\n|\n(?:    [^\n]*\n)+))',
                       lambda m: m.group(1) + gate, y, flags=re.M)
        assert n == 6, f'Nightblade proc: {n} effects gated, expected 6'
    write('Spells', y)
    # the proc's six effects without Hostile (2026-11-16, see NIGHTBLADE_PROC_EFFECTS)
    for mid in NIGHTBLADE_PROC_EFFECTS:
        e = tvr_record('MagicEffects', mid)
        assert e.count('\n- Hostile\n') == 1, f'Nightblade effect {mid}: Hostile flag'
        e = e.replace('\n- Hostile\n', '\n')
        assert not re.search(r'^Flags:\n(?!- )', e, flags=re.M), f'Nightblade effect {mid}: empty flag list'
        write('MagicEffects', e)
    # the buff's description: Triumvirate's says the dash converts 50% of the Magicka into damage
    me = tvr_record('MagicEffects', NIGHTBLADE_BUFF)
    old = ('  Value: Able to melee attack from up to <50> feet to perform a dash attack, converting <50>% of your Magicka '
           'into bonus magic damage on hit. Lasts <dur> seconds. (<mag> damage)\n')
    assert me.count(old) == 1, 'Nightblade buff: description'
    desc = ('  Value: While your Darkness meter is full, power attacks reach targets up to <50> feet away, dashing you to them '
            'and spending the meter. Kill the enemy you dashed to within '
            f'<{NIGHTBLADE["Window"]:.0f}> seconds to regain <{NIGHTBLADE["Refund"]}> Darkness.\n')
    write('MagicEffects', me.replace(old, desc.replace('Darkness.\n', 'Darkness. Lasts <dur> seconds.\n')))
    # the passive (2026-11-16): our copy of the buff effect as a constant effect - script and its proc property kept,
    # the buff's keyword (Triumvirate dispels by it), arts, sounds and duration flags dropped - on a perk ability
    ab = tvr_record('MagicEffects', NIGHTBLADE_BUFF)
    ab = re.sub(r'^FormKey: .*$', f"FormKey: {sh['nbabme']}", ab, count=1, flags=re.M)
    ab = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Nightblade_Ability_Effect', ab, count=1, flags=re.M)
    for pat, what in ((r'^Keywords:\n(?:- .*\n)+', 'keywords'), (r'^CastingArt: .*\n', 'casting art'), (r'^HitEffectArt: .*\n', 'hit art'),
                      (r'^CastingLight: .*\n', 'casting light'), (r'^Sounds:\n(?:[- ] .*\n)+', 'sounds'),
                      (r'^- DispelWithKeywords\n', 'dispel flag'), (r'^- FXPersist\n', 'fxpersist'), (r'^- PowerAffectsDuration\n', 'duration flag')):
        ab, n = re.subn(pat, '', ab, count=1, flags=re.M)
        assert n == 1, f'Nightblade ability effect: {what}'
    assert 'TVR_BlinkStrikes_Script' in ab and f'Object: {NIGHTBLADE_PROC}:{TRIUMVIRATE}' in ab, 'Nightblade ability effect: script'
    ab, n = re.subn(r'^CastType: FireAndForget$', 'CastType: ConstantEffect', ab, count=1, flags=re.M)
    assert n == 1, 'Nightblade ability effect: cast type'
    ab = re.sub(r'^Description:\n  TargetLanguage: English\n  Value: .*\n', 'Description:\n  TargetLanguage: English\n' + desc, ab, count=1, flags=re.M)
    assert 'While your Darkness meter is full' in ab, 'Nightblade ability effect: description'
    write('MagicEffects', ab)
    write('Spells', f"""FormKey: {sh['nbab']}
EditorID: ZP_Prophecy_Nightblade_Ability
Name:
  TargetLanguage: English
  Value: Nightblade
MenuDisplayObject: {SHADOW_ICON}
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {sh['nbabme']}
  Data: {{}}
""")
    # the Darkness damage: Triumvirate's damage effect (its hit shader, resist, look) without the dash-keyword
    # condition, in a spell the DLL casts from the player with the magnitude it computes
    me = tvr_record('MagicEffects', NIGHTBLADE_DAMAGE)
    me = re.sub(r'^FormKey: .*$', f"FormKey: {sh['nbme']}", me, count=1, flags=re.M)
    me = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Nightblade_DarknessDamage', me, count=1, flags=re.M)
    me, n = re.subn(r'^Conditions:\n(?:[- ].*\n)*', '', me, count=1, flags=re.M)
    assert n == 1, 'Nightblade damage: conditions'
    me = me.replace('  Value: <mag> magic damage and pulls the caster to the target.', '  Value: <mag> magic damage from Darkness.')
    me = me.replace('  Value: Magic Damage\n', '  Value: Nightblade\n', 1)
    write('MagicEffects', me)
    write('Spells', f"""FormKey: {sh['nbspell']}
EditorID: ZP_Prophecy_Nightblade_DarknessDamage
Name:
  TargetLanguage: English
  Value: Nightblade
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: {sh['nbme']}
  Data:
    Magnitude: 1
    Duration: 1
""")


def write_shadow(sh, write, nodeperk):
    # Darkness: the global (saved with the game), the ability that shows the count, and the DLL's config
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {sh['darkglobal']}\nEditorID: ZP_Darkness\nData: 0\n")
    write('Spells', f"FormKey: {sh['darkab']}\nEditorID: ZP_Prophecy_Darkness_Ability\nName:\n  TargetLanguage: English\n"
                    "  Value: Darkness\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    f"Type: Ability\nCastType: ConstantEffect\nEffects:\n- BaseEffect: {sh['darkabme']}\n  Data: {{}}\n")
    write('MagicEffects', f"""FormKey: {sh['darkabme']}
EditorID: ZP_Prophecy_Darkness_Effect
Name:
  TargetLanguage: English
  Value: Darkness
Flags:
- Recover
- NoDuration
- NoArea
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: You have <mag> Darkness.
""")
    write_dark_spell(sh, write)
    write_nightblade(sh, write, nodeperk)
    write_shadow_no_mana(write)
    hexid = lambda fk: fk.split(':')[0]
    spells = ([(nid, SHADOW_GRANTS[nid]) for nid in ('shd1', 'shd2', 'shd4')] + [('shd3', NIGHTBLADE_SPELL), ('shd5', sh['power'])] +
              [('shd7', sh['dspell'])])
    cfg = {
        '$comment': 'Generated by src/Prophecy/tools/01-build-trees.py (write_shadow) - never hand-edit. FormIDs are '
                    'local to their plugin (hex). See arch-docs/patches/Prophecy.md, Darkness.',
        'plugin': MOD, 'darknessGlobal': hexid(sh['darkglobal']), 'darknessEffect': hexid(sh['darkabme']),
        'veilEffect': hexid(sh['veilme']), 'perks': {'root': hexid(nodeperk['shd1'])},
        'max': DARKNESS['Max'], 'fill': [{'lightAtMost': l, 'secondsPerPoint': s} for l, s in DARKNESS['Fill']],
        'veilMult': DARKNESS['VeilMult'], 'drainEvery': DARKNESS['DrainEvery'],
        'refusal': 'Not enough Darkness.',
        'retiredSpells': [{'name': 'Nightblade (spell)', 'plugin': TRIUMVIRATE, 'id': hexid(NIGHTBLADE_SPELL)}]   # 1.5.0: taken off the player at every load
                          + [{'name': n, 'plugin': fk.split(':')[1], 'id': hexid(fk)} for n, fk in RETIRED_SORC_SPELLS]   # Starlight's (2026-12-11)
                          + [{'name': 'Twister (Abyssal Wind)', 'plugin': AERO, 'id': hexid(TWISTER)}],   # 2026-12-27: Twister is Prophecy's own spell now
        'spells': [{'name': next(n[1] for _, _, ns in TREES for n in ns if n[0] == nid), 'plugin': fk.split(':', 1)[1],
                    'id': hexid(fk), 'cost': DARKNESS['Cost'][nid],
                    'freeFollowUps': nid == 'shd5'} for nid, fk in spells],   # Nightfall's script casts the buffs (1.3.1)
        'meter': DARKNESS['Meter'],
        'nightblade': {'procPlugin': TRIUMVIRATE, 'procId': NIGHTBLADE_PROC,
                       'fraction': NIGHTBLADE['Fraction'],                                 # each dash spends this share (1.4.1: always)
                       'fullOnly': NIGHTBLADE['FullOnly'],                                 # 1.4.2: a hit below a full meter spends nothing (the proc's effects are gated the same)
                       'dashArtPlugin': TRIUMVIRATE, 'dashArt': NIGHTBLADE_DASH_FX['Art'],      # 1.5.1: the buff's look and sound, on each dash
                       'dashArtSeconds': NIGHTBLADE_DASH_FX['ArtSeconds'],
                       'dashSoundPlugin': TRIUMVIRATE, 'dashSound': NIGHTBLADE_DASH_FX['Sound'],
                       'refund': NIGHTBLADE['Refund'], 'window': NIGHTBLADE['Window'],   # the kill refund (1.4.0)
                       'cloneWindow': CLONE['HitWindow'], 'cloneSneakOnly': False,           # 1.8.0: Shadow Clone's hit event; 20:45 (curator: "remove the requirement for stealth / crouch"): any dash's blow
                       # no damageSpell = the DLL never damages on a dash (2026-11-15)
                       **({'damageSpell': hexid(sh['nbspell']), 'perPoint': NIGHTBLADE['PerPoint']}
                          if NIGHTBLADE['Damage'] else {})},
        'shroud': {'procPlugin': TRIUMVIRATE, 'procId': SHROUD_CLOAK, 'ticksPerPoint': SHROUD_DARKNESS['TicksPerPoint']},
        # Set of the Veilwalker (Prophecy Armor Sets, 2026-11-19, DLL 1.6.0): Darkness gathers 50% faster
        'set': {'global': hexid(set_count('Shadow')), 'pieces': SET_FULL_PIECES.get('Shadow', 4),
                'gatherMult': SET_DLL['DarknessGather']},
    }
    os.makedirs(os.path.dirname(DARKNESS_JSON), exist_ok=True)
    with open(DARKNESS_JSON, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cfg, fh, indent=1)
    fx = open(SHADE_VEIL_FXS, encoding='utf-8').read().replace('\r\n', '\n')
    for a, b in ((r'^FormKey: .*$', f"FormKey: {sh['veilfxs']}"),
                 (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_ShadeVeil_FXS'),
                 (r'^AmbientSound: .*\n', '')):
        fx, n = re.subn(a, b, fx, count=1, flags=re.M)
        assert n == 1, f'Shade Veil shader: {a}'
    write('EffectShaders', fx)
    write('Spells', f"""FormKey: {sh['veilab']}
EditorID: ZP_Prophecy_ShadeVeil_Ability
Name:
  TargetLanguage: English
  Value: Shade Veil
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {sh['veilme']}
  Data: {{}}
  Conditions:
  - MutagenObjectType: ConditionFloat
    Data:
      MutagenObjectType: IsSneakingConditionData
    ComparisonValue: 1
""")
    # the mist is played by the effect's script (a HitShader on this conditioned effect did not show in game)
    write('MagicEffects', f"""FormKey: {sh['veilme']}
EditorID: ZP_Prophecy_ShadeVeil_Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_ShaderWhileActiveEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Shader
      Object: {sh['veilfxs']}
Name:
  TargetLanguage: English
  Value: Shade Veil
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: 'You are {SHADE_VEIL_DETECT}% harder to detect while sneaking.'
""")
    write('Spells', f"""FormKey: {sh['power']}
EditorID: ZP_Prophecy_Nightfall_Power
Name:
  TargetLanguage: English
  Value: Nightfall
MenuDisplayObject: {SHADOW_ICON}
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {sh['gate']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {sh['gate']}
EditorID: ZP_Prophecy_Nightfall_Gate
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_WrathGate
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: CloakSpell
      Object: {NIGHTFALL_SPELL}
    - MutagenObjectType: ScriptFloatProperty
      Name: MaxFever
      Data: 1000.0
    - MutagenObjectType: ScriptStringProperty
      Name: Refusal
      Data: Your Arcane Fever is too high to call down Nightfall.
Name:
  TargetLanguage: English
  Value: Nightfall
MenuDisplayObject: {SHADOW_ICON}
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Painless
MagicSkill: Illusion
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
CastingArt: {SHADOW_CAST_ART}
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: 'For 60 seconds, a pool of darkness follows you and every Shadow spell you know is cast on you at once. Costs a full Darkness meter.'
""")
    write('Spells', f"""FormKey: {sh['fever']}
EditorID: ZP_Prophecy_Nightfall_Fever
Name:
  TargetLanguage: English
  Value: Nightfall
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
CastType: FireAndForget
Effects:
- BaseEffect: {FEVER}
  Data:
    Magnitude: {NIGHTFALL_FEVER}
    Duration: 1
""")


# ------------------------------------------------------------------------------------------------ Druid
# (curator 2026-10-27) Triumvirate's Druid and Shaman spells, used as they are (Magic Patches prices them): the menu
# teaches Parasitic Growth, Bramble Growth and the three totems (DRUID_GRANTS) and our Druidcraft - Triumvirate's
# spell (Magic Patches' price) plus a heal on a dead target. Force of Nature is a lesser power, not the 105-Mana spell:
# ZP_ForceOfNatureEffect takes the fever as Legion of the Damned does, casts Triumvirate's Force of Nature (the player
# becomes its Horned Lord race 000837 through TVR_Wildshape_Script) and then the familiars: our FireAndForget copies
# of Triumvirate's Call Raven / Snow Leopard / Rattlesnakes summon effects without TVR_SummonCost_Script (the Mana
# drain that ends them with the concentration). The perk raises the summon limit by ExtraSummons while the form is
# on, and the script dispels the familiars when the form ends early. Allocated after Shadow. Append new ones LAST.
DRUID_TREE = 'Druidic'
DRUID_FIRST_ID = 0xA82
DRUID_RECORDS = ('craftspell', 'crafthealme', 'power', 'powerme', 'familiars', 'raven', 'leopard', 'snake1', 'snake2')
DRUID_LATE_NODES = ('dru8',)
DRUID_LATE_NODES_2 = ('dru9', 'dru10')       # Wolf Pack, Nature's Way (2026-10-29): after Blink Step's swoosh
DRUID_LATE_NODES_3 = ('dru11', 'dru12', 'dru13', 'dru14', 'dru15')   # the Aspects + Full Moon (2026-12-26): fixed IDs, write_aspects
DRUID_LATE_NODES_4 = ('dru16',)              # Entangle (2026-12-27): fixed IDs, write_entangle
DRUID_LATE_NODES_5 = ('dru17', 'dru18', 'dru19')   # Tornado, Storm Cloud, Gust (2026-12-27): fixed IDs, write_tornado
HUNT_RECORDS = ('huntpower', 'huntme', 'wolfspell1', 'wolfme1', 'wolfspell2', 'wolfme2')
# The Hunt's howl (curator 2026-10-29, "that wolf sound to the Gray Wolves as they spawn in"): Motion Array's wolf howl
# (tools/07, converted only), played by ZP_TheHuntEffect on the player once the wolf is called. Allocated after
# Ricochet Rounds' perk
HUNT_HOWL_RECORDS = ('howlsnd', 'howlmarker')
# The wolves' summon art (2026-10-29): the effect needs a HitEffectArt or the summon is created but never shown nor
# commanded until a reload; Triumvirate's portal still looked like conjuration, so a copy of it with vanilla's empty
# effect model (Effects\FXEmptyObject.nif, also used by Enderal's own placers). Allocated after the howl
HUNT_PORTAL_RECORDS = ('huntportal',)
HUNT_PORTAL_SRC = os.path.join(REF, 'mods', 'Triumvirate', 'ArtObjects', 'TVR_Primal_Portal - 11F22F_Triumvirate - Mage Archetypes.esp.yaml')
HUNT_HOWL_FILE = r'Data\Sound\FX\ZenProphecy\ZP_TheHuntHowl.wav'
GOODBERRY = f'2844D3:{TRIUMVIRATE}'                  # TVR_Healing_Potion_Goodberry
WOLF_EFFECT = 'TVR_Druid_Primal_Effect_CallWolf - 16391F'   # Triumvirate's Enderal patch's copy
WOLF_ICON = f'14F4DC:{TRIUMVIRATE}'
TOTEM_KEYWORD = f'3E706A:{TRIUMVIRATE}'              # TVR_Totem_Keyword_LevelScaling: on all three totem effects
AERO = 'Aero.esl'                                    # Abyssal Wind Magic (Kittytails), installed with src/KittytailsPacksClean
WAND_PLUGIN = 'Dovapotter.esp'                       # lSmoothl's Hogwarts in Skyrim (Nexus 70654): the Sorcerer's Wand gift (2026-12-29), resolved in game - NOT a master (it loads after Prophecy, and the testing profiles do not carry it)
TWISTER = f'00086F:{AERO}'                           # _AV_PLAYER_WindBallSpawnTornado_75: retired off saves by the Darkness DLL since 2026-12-27
# Twister + Tornado (2026-12-27): fixed IDs right after the Entangle block (asserted in main). Append new keys LAST.
TORNADO_RECORDS = ('dru17', 'twspell', 'twme', 'gustspell', 'gustme', 'gustkbme', 'gustproj',
                   'tnspell', 'tnme', 'tnacti', 'tnhit', 'tnhitme', 'tnfire', 'tnfireme', 'tnburnme', 'tnfrost', 'tnfrostme',
                   'tnshock', 'tnshockme', 'tnmagme', 'tnlightf', 'tnlighti', 'tnlights',
                   'vinepoisonme',   # Entangle's poison (curator 2026-12-27 evening), appended here: the Entangle block is closed
                   'windsnd', 'windloop',   # the curator's five severe-twister wind clips
                   'dru18', 'stspell', 'stme', 'stacti', 'stbolt', 'stboltme',   # Storm Cloud (18:10)
                   'thundersnd',   # Storm Cloud's release thunderclap (18:40, curator's clip, tools/07)
                   'dru19', 'gcspell', 'gcme', 'gcstagme', 'gcproj', 'gcloopsnd',   # Gust (18:45)
                   'stcloudart',   # Storm Cloud's cloud as hit-effect art on the player (19:50)
                   'tnrelsnd',   # Tornado's release whoosh over the wind (20:20, curator's clip, tools/07)
                   'windchargesnd',   # the wind spells' charge: flag flapping, looped while charging (20:25, curator's clip, tools/07)
                   'windkw',   # ZP_WindMagic on every wind damage effect: the Gust node's Elementalism scaling and the tier half-cost perks key on it (20:45): the line's novice channel spell, see write_tornado: the third spell of the line, see write_tornado (17:55, tools/07): a random one on each cast's release, the first looping on the tornado
                   'craftme', 'craftingr')   # Druidcraft's own corpse effect + the 24 ingredients its plants yielded (21:10): no fern pile, a bare ingredient drops
TORNADO_FIRST_ID = 0xC40
AERO_ICON = f'000879:{AERO}'                         # _AV_MAGINVWind, the old Twister's menu art
GUST_MESH = 'Zenderal\\Prophecy\\TornadoGust.nif'     # tools/17: Aero's hazard funnel at 0.12, written into Patch Collection


def tornado(key):
    return f'{TORNADO_FIRST_ID + TORNADO_RECORDS.index(key):06X}:{MOD}'


DRUID_GRANTS = {'dru8': tornado('twspell'), 'dru17': tornado('tnspell'), 'dru18': tornado('stspell'), 'dru19': tornado('gcspell'),   # 2026-12-27: Prophecy's own Twister, Tornado, Storm Cloud, Gust
                'dru3': f'27F3B4:{TRIUMVIRATE}',     # TVR_Druid_R075_Spell_BrambleGrowth
                'dru4': f'3BE79F:{TRIUMVIRATE}',     # TVR_Shaman_C000_Spell_CreateWaterTotem
                'dru5': f'3C38C5:{TRIUMVIRATE}',     # TVR_Shaman_C025_Spell_CreateTreeTotem
                'dru6': f'35E36E:{TRIUMVIRATE}'}     # TVR_Shaman_C075_Spell_CreateEarthTotem
TOTEM_EFFECTS = ('3BE79E', '3C89CF', '35E36C')   # the three totem spells' effects: Elementalism, not Conjuration
DRUIDCRAFT_EFFECT = f'2ACD21:{TRIUMVIRATE}'          # TVR_Druid_Verdant_Effect_Druidcraft
DRUIDCRAFT_ICON = f'191249:{TRIUMVIRATE}'
FON_SPELL = f'28E6EB:{TRIUMVIRATE}'                  # TVR_Druid_A025_Spell_ForceOfNature
DRUIDCRAFT_SPELL = f'28E6E9:{TRIUMVIRATE}'           # TVR_Druid_A000_Spell_Druidcraft (our copy is the talent's)
FON_EFFECT = f'191250:{TRIUMVIRATE}'                 # TVR_Druid_Verdant_Effect_ForceOfNature (TVR_Wildshape_Script)
# the Horned Lord race's skin: the player's actor base wears it during the form (its own SkinNaked 000D64 wins over
# the race's, which left the player with no body; ZP_ForceOfNatureEffect.FormSkin, 2026-10-28)
FON_SKIN = f'000839:{TRIUMVIRATE}'                   # TVR_Verdant_Armor_ForceOfNature
_TVR_PATCH_MGEF = os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'MagicEffects')
FAMILIARS = [('raven', 'TVR_Druid_Primal_Effect_CallRaven - 15460C', 'Raven'),          # Triumvirate's Enderal patch's copies
             ('leopard', 'TVR_Druid_Primal_Effect_CallSnowLeopard - 168A21', 'Snow Leopard'),
             ('snake1', 'TVR_Druid_Primal_Effect_CallSnakes - 02A226', 'Rattlesnake'),
             ('snake2', 'TVR_Druid_Primal_Effect_CallSnakes - 02A226', 'Rattlesnake')]


def summon_room(cond_type, field, form):
    """+1 to the summon limit while the player has the given effect / an effect with the keyword."""
    return ('Effects:\n- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
            f'    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: {cond_type}\n'
            f'        {field}: {form}\n      ComparisonValue: 1\n  EntryPoint: ModCommandedActorLimit\n'
            '  PerkConditionTabCount: 2\n  Modification: Add\n  Value: 1\n')


def write_hunt(d, write, nodeperk):
    """The Hunt (curator 2026-10-29): a lesser power that summons Triumvirate's Gray Wolf (and, with Wolf Pack, a second)
    for HUNT['Berries'] Goodberries. Each wolf effect is one copy of Triumvirate's Call Gray Wolf summon effect, made
    FireAndForget and without TVR_SummonCost_Script (Force of Nature's familiars' shape), lasting HUNT['Seconds'].
    The summons sit on the power itself (the player's cast, so the engine applies the summon limit; summons cast from
    a script ignore it - 6 wolves in game), each conditioned on carrying the Goodberries; ZP_TheHuntEffect only takes
    the berries and plays the howl. The scripted entrance (hidden wolves leaping in from behind) was reverted the same
    day: Papyrus took 5-7 s in the list ("too janky and heavy"). Its empty summon art 'huntportal' 0xB11 and the two
    wolf spells 'wolfspell1/2' are retired and unwritten - never reuse."""
    # the howl (2026-10-29): sound + marker, played from the script (Sound.Play) once the wolf is called
    write('SoundDescriptors', f"""FormKey: {d['howlsnd']}
EditorID: ZP_Prophecy_TheHuntHowlSound
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- {HUNT_HOWL_FILE}
OutputModel: 0B6463:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    write('SoundMarkers', f"FormKey: {d['howlmarker']}\nEditorID: ZP_Prophecy_TheHuntHowlMarker\n"
                          f"SoundDescriptor: {d['howlsnd']}\n")
    write('Spells', f"""FormKey: {d['huntpower']}
EditorID: ZP_Prophecy_TheHunt_Power
Name:
  TargetLanguage: English
  Value: The Hunt
MenuDisplayObject: {WOLF_ICON}
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {d['huntme']}
  Data:
    Duration: 1
- BaseEffect: {d['wolfme1']}
  Data:
    Duration: {HUNT['Seconds']}
  Conditions:
  - MutagenObjectType: ConditionFloat
    CompareOperator: GreaterThanOrEqualTo
    Data:
      MutagenObjectType: GetItemCountConditionData
      ItemOrList: {GOODBERRY}
    ComparisonValue: {HUNT['Berries']}
- BaseEffect: {d['wolfme2']}
  Data:
    Duration: {HUNT['Seconds']}
  Conditions:
  - MutagenObjectType: ConditionFloat
    CompareOperator: GreaterThanOrEqualTo
    Data:
      MutagenObjectType: GetItemCountConditionData
      ItemOrList: {GOODBERRY}
    ComparisonValue: {HUNT['Berries']}
  - MutagenObjectType: ConditionFloat
    Data:
      MutagenObjectType: HasPerkConditionData
      Perk: {nodeperk['dru9']}
    ComparisonValue: 1
""")
    write('MagicEffects', f"""FormKey: {d['huntme']}
EditorID: ZP_Prophecy_TheHunt_Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_TheHuntEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Goodberry
      Object: {GOODBERRY}
    - MutagenObjectType: ScriptIntProperty
      Name: Cost
      Data: {HUNT['Berries']}
    - MutagenObjectType: ScriptObjectProperty
      Name: Howl
      Object: {d['howlmarker']}
    - MutagenObjectType: ScriptObjectProperty
      Name: WolfBase
      Object: 17CE35:Triumvirate - Mage Archetypes.esp
Name:
  TargetLanguage: English
  Value: The Hunt
MenuDisplayObject: {WOLF_ICON}
Flags:
- NoMagnitude
- NoArea
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    p = glob.glob(os.path.join(_TVR_PATCH_MGEF, f'{WOLF_EFFECT}_*.yaml'))
    assert len(p) == 1, WOLF_EFFECT
    src = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    for i in (1, 2):
        me = d[f'wolfme{i}']
        t = re.sub(r'^FormKey: .*$', f'FormKey: {me}', src, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: ZP_Prophecy_TheHunt_Wolf{i}', t, count=1, flags=re.M)
        t, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
        assert n == 1 and 'TVR_SummonCost_Script' not in t, 'wolf: summon cost script'
        t = re.sub(r'^Name:\n(?:  .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: Gray Wolf\n', t, count=1, flags=re.M)
        t = re.sub(r'^Description:\n(?:  .*\n)+', "Description:\n  TargetLanguage: English\n  Value: ''\n", t, count=1, flags=re.M)
        t, n = re.subn(r'^CastType: Concentration$', 'CastType: FireAndForget', t, flags=re.M)
        assert n == 1, 'wolf: cast type'
        t = re.sub(r'^- Type: ConcentrationCastLoop\n  Sound: .*\n', '', t, flags=re.M)
        t = re.sub(r'^MinimumSkillLevel: .*\n', '', t, flags=re.M)
        t = re.sub(r'^Conditions:\n(?:[- ].*\n)*', '', t, count=1, flags=re.M)
        assert 'MagicEffectSummonCreatureArchetype' in t
        write('MagicEffects', t)


def druid_perk(d):
    return ('Effects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + d['power'] + '\n'
            '- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
            '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: HasMagicEffectConditionData\n'
            f'        MagicEffect: {FON_EFFECT}\n      ComparisonValue: 1\n  EntryPoint: ModCommandedActorLimit\n'
            f"  PerkConditionTabCount: 2\n  Modification: Add\n  Value: {DRUID['ExtraSummons']}\n")


def write_druid(d, write):
    # Force of Nature's Horned Lord race, male skeleton: Triumvirate gives men Mihail's skeletonoldgod.nif, an LE file
    # with LE Havok ragdoll data, and the male player got no body at all (no shadow; a plain player.setrace too) while
    # a female NPC - XPMSE's SE skeletonBeast_female.nif - showed the form (curator, 2026-10-28). XPMSE's male
    # skeletonBeast.nif carries all 21 bones the body mesh is skinned to. The winning record (Triumvirate - Enderal
    # Patch's copy of the .esp) verbatim, only that path changed.
    src = glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'Races', '* - 000837_Triumvirate - Mage Archetypes.esp.yaml'))
    assert len(src) == 1, 'serialize Triumvirate - Enderal Patch into reference/mods/TriumvirateEnderalPatch'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t, n = re.subn(r'(?i)^    File: mihail monsters and animals\\dwarven centurion\\old god\\skeletonoldgod\.nif$',
                   lambda m: r'    File: Actors\Character\Character Assets\skeletonBeast.nif', t, flags=re.M)
    assert n == 1, 'Horned Lord race: male skeleton path'
    write('Races', t)
    # The three totems are Elementalism (curator, 2026-10-28): Triumvirate makes them Conjuration (Enderal's Entropy).
    # The school sits on each spell's effect; Magic Patches owns the spells (prices), so Prophecy overrides only the
    # effects - the winning records (Triumvirate - Enderal Patch's), verbatim but for MagicSkill. Their
    # MagicSummonFamiliar keyword stays (Sinistrope's Mystical Call reads it).
    for eid in TOTEM_EFFECTS:
        src = glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'MagicEffects', f'* - {eid}_Triumvirate - Mage Archetypes.esp.yaml'))
        assert len(src) == 1, eid
        t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
        t, n = re.subn(r'^MagicSkill: Conjuration$', 'MagicSkill: Destruction', t, flags=re.M)
        assert n == 1, f'{eid}: school'
        # 2026-12-27 (curator: the hands looked like standard conjuration): swirling leaves and a green hand light
        t, n = re.subn(r'^CastingArt: .*$', f"CastingArt: {aspect_totem('totemhands')}", t, flags=re.M)
        assert n == 1, f'{eid}: casting art'
        t, n = re.subn(r'^CastingLight: .*$', f'CastingLight: {TOTEM_HANDS_LIGHT}', t, flags=re.M)
        assert n == 1, f'{eid}: casting light'
        write('MagicEffects', t)
    # Twister priced for Enderal (an override of Aero.esl's record: Prophecy is its only patcher), and without its
    # Dragonborn menu art (Dragonborn.esm is an empty stub in Enderal)
    src = glob.glob(os.path.join(REF, 'mods', 'AbyssalWindMagic', 'Spells', '* - 00086F_Aero.esl.yaml'))
    assert len(src) == 1, 'reference/mods/AbyssalWindMagic: serialize the cleaned Aero.esl there'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t, n = re.subn(r'^BaseCost: 409$', f'BaseCost: {TWISTER_COST}', t, flags=re.M)
    assert n == 1 and '- ManualCostCalc' in t, 'Twister cost'
    t, n = re.subn(r'^MenuDisplayObject: .*:Dragonborn\.esm\n', '', t, flags=re.M)
    assert n == 1, 'Twister menu art'
    write('Spells', t)
    # Druidcraft: Magic Patches' winning spell (its price) with the heal added.
    # 2026-11-12 (AmiableGlobe: "on any dead body does not heal 20 health or make a goodberry, instead it makes a random
    # plant"): the heal effect is flagged Hostile + Detrimental like Triumvirate's own corpse effect (and vanilla's
    # Reanimate). A corpse only takes hostile effects; a friendly one is dropped before its script starts, and
    # NoDeathDispel alone only keeps a running effect through a death [community]. The script still acts only on a
    # dead target, so a living one gets nothing from it.
    src = glob.glob(os.path.join(REPO, 'src', 'MagicPatches', '*', 'Spells', '* - 28E6E9_*.yaml'))
    assert len(src) == 1, 'Magic Patches Druidcraft'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {d['craftspell']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Druidcraft_Spell', t, count=1, flags=re.M)
    # 2026-12-27 21:10 (curator: the mushroom pile's ground mesh "never sits right on the floor"): the corpse effect is our
    # own fork of Triumvirate's (ZP_DruidcraftEffect): same crumble, but no "Remains" fern pile and no plant - one bare
    # ingredient drops where the ground hazard landed, picked from the ingredients Triumvirate's plants yield.
    t, n = re.subn(r'^(Effects:\n)- BaseEffect: ' + re.escape(DRUIDCRAFT_EFFECT) + r'\n  Data: \{\}\n',
                   lambda m: m.group(1) + f"- BaseEffect: {tornado('craftme')}\n  Data: {{}}\n"
                             f"- BaseEffect: {d['crafthealme']}\n  Data:\n    Magnitude: {DRUID['CraftHeal']}\n",
                   t, flags=re.M)
    assert n == 1, 'Druidcraft effects'
    write('Spells', t)
    # the corpse effect: Triumvirate's record verbatim (look, sounds, conditions) under our FormKey, with our script and
    # its properties (the plant list and ash pile swapped for the ingredient list)
    src = glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'MagicEffects', '* - 2ACD21_Triumvirate - Mage Archetypes.esp.yaml'))
    assert len(src) == 1, 'Triumvirate Druidcraft effect'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f"FormKey: {tornado('craftme')}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Druidcraft_Effect', t, count=1, flags=re.M)
    t, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)+(?=Name:\n)', f'''VirtualMachineAdapter:
  Scripts:
  - Name: ZP_DruidcraftEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: DisintegrationMainImmunityList
      Object: 0F6534:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: TVR_FXS
      Object: 01E198:{TRIUMVIRATE}
    - MutagenObjectType: ScriptObjectProperty
      Name: TVR_Imod
      Object: 124ED9:{TRIUMVIRATE}
    - MutagenObjectType: ScriptObjectProperty
      Name: TVR_Verdant_Explosion_Druidcraft
      Object: 2ACD27:{TRIUMVIRATE}
    - MutagenObjectType: ScriptObjectProperty
      Name: TVR_Verdant_Hazard_Druidcraft
      Object: 2ACD24:{TRIUMVIRATE}
    - MutagenObjectType: ScriptObjectProperty
      Name: Ingredients
      Object: {tornado('craftingr')}
''', t, flags=re.M)
    assert n == 1 and 'TVR_Druidcraft_Script' not in t and 'AshPileObject' not in t, 'Druidcraft effect script'
    write('MagicEffects', t)
    # the ingredient list: each plant in Triumvirate - Enderal Patch's TVR_Verdant_FormList_Ingredients (TREE/FLOR records of
    # Enderal's Skyrim.esm) mapped to the ingredient it is harvested for
    src = glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'FormLists', '* - 2ACD22_Triumvirate - Mage Archetypes.esp.yaml'))
    assert len(src) == 1, 'Triumvirate plant list'
    plants = re.findall(r'^- ([0-9A-F]{6}:Skyrim\.esm)$', open(src[0], encoding='utf-8').read(), re.M)
    assert len(plants) == 24, f'Druidcraft plants: {len(plants)}'
    ingrs = []
    for fk in plants:
        hit = glob.glob(os.path.join(REF, 'base', 'Skyrim', 'Trees', f'* - {fk[:6]}_Skyrim.esm.yaml')) + \
              glob.glob(os.path.join(REF, 'base', 'Skyrim', 'Florae', f'* - {fk[:6]}_Skyrim.esm.yaml'))
        assert len(hit) == 1, f'Druidcraft plant {fk}'
        m = re.search(r'^Ingredient: (\S+)$', open(hit[0], encoding='utf-8').read(), re.M)
        assert m, f'Druidcraft plant {fk}: no ingredient'
        ingrs.append(m.group(1))
    assert len(set(ingrs)) == 24, 'Druidcraft ingredients'
    write('FormLists', f"FormKey: {tornado('craftingr')}\nEditorID: ZP_Druidcraft_Ingredients\nItems:\n" + ''.join(f'- {i}\n' for i in ingrs))
    write('MagicEffects', f"""FormKey: {d['crafthealme']}
EditorID: ZP_Prophecy_Druidcraft_Heal
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_DruidcraftHealEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Goodberry
      Object: {GOODBERRY}
    - MutagenObjectType: ScriptIntProperty
      Name: Berries
      Data: {DRUID['CraftBerries']}
Name:
  TargetLanguage: English
  Value: Druidcraft
MenuDisplayObject: {DRUIDCRAFT_ICON}
Flags:
- Hostile
- Detrimental
- NoDuration
- NoArea
- HideInUI
- NoHitEffect
- NoDeathDispel
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: TargetActor
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # Force of Nature: the power and its effect
    write('Spells', f"""FormKey: {d['power']}
EditorID: ZP_Prophecy_ForceOfNature_Power
Name:
  TargetLanguage: English
  Value: Force of Nature
MenuDisplayObject: {DRUIDCRAFT_ICON}
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {d['powerme']}
  Data:
    Duration: {DRUID['FamiliarSeconds'] + 10}
""")
    write('MagicEffects', f"""FormKey: {d['powerme']}
EditorID: ZP_Prophecy_ForceOfNature_Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_ForceOfNatureEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: FormSpell
      Object: {FON_SPELL}
    - MutagenObjectType: ScriptObjectProperty
      Name: FormEffect
      Object: {FON_EFFECT}
    - MutagenObjectType: ScriptObjectProperty
      Name: Familiars
      Object: {d['familiars']}
    - MutagenObjectType: ScriptObjectProperty
      Name: FeverMessage
      Object: 036F95:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: FeverImod
      Object: 103755:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: MentalExpert
      Object: 069D07:Skyrim.esm
    - MutagenObjectType: ScriptFloatProperty
      Name: FeverCost
      Data: {float(DRUID['FormFever'])}
    - MutagenObjectType: ScriptBoolProperty
      Name: StripArmor
      Data: True
    - MutagenObjectType: ScriptObjectProperty
      Name: FormSkin
      Object: {FON_SKIN}
    - MutagenObjectType: ScriptFloatProperty
      Name: PollSeconds
      Data: 0.25
Name:
  TargetLanguage: English
  Value: Force of Nature
MenuDisplayObject: {DRUIDCRAFT_ICON}
Flags:
- NoMagnitude
- NoArea
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # the familiars: one spell, four summon effects
    write('Spells', f"FormKey: {d['familiars']}\nEditorID: ZP_Prophecy_ForceOfNature_Familiars\nName:\n  TargetLanguage: English\n"
                    "  Value: Force of Nature\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Flags:\n- ManualCostCalc\n- IgnoreResistance\n- NoAbsorbOrReflect\nCastType: FireAndForget\nEffects:\n" +
                    ''.join(f"- BaseEffect: {d[k]}\n  Data:\n    Duration: {DRUID['FamiliarSeconds']}\n" for k, _, _ in FAMILIARS))
    for k, base, name in FAMILIARS:
        write('MagicEffects', tame_summon_effect(base, d[k], f'ZP_Prophecy_ForceOfNature_{k.capitalize()}', name))


def tame_summon_effect(base, fk, edid, name):
    """One of Triumvirate's Call <creature> summon effects (the Enderal patch's copy, by file stem) as a plain
    FireAndForget summon under our FormKey: no TVR_SummonCost_Script, no skill level, no Twin Souls / dual-cast gates.
    Force of Nature's familiars (2026-10-27) and the Aspects' creatures (2026-12-26)."""
    p = glob.glob(os.path.join(_TVR_PATCH_MGEF, f'{base}_*.yaml'))
    assert len(p) == 1, base
    t = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
    t = re.sub(r'^FormKey: .*$', f'FormKey: {fk}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
    t, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)*', '', t, count=1, flags=re.M)
    assert n == 1 and 'TVR_SummonCost_Script' not in t, f'{base}: summon cost script'
    t = re.sub(r'^Name:\n(?:  .*\n)+', f'Name:\n  TargetLanguage: English\n  Value: {name}\n', t, count=1, flags=re.M)
    t = re.sub(r'^Description:\n(?:  .*\n)+', "Description:\n  TargetLanguage: English\n  Value: ''\n", t, count=1, flags=re.M)
    t, n = re.subn(r'^CastType: Concentration$', 'CastType: FireAndForget', t, flags=re.M)
    assert n == 1, f'{base}: cast type'
    t = re.sub(r'^- Type: ConcentrationCastLoop\n  Sound: .*\n', '', t, flags=re.M)
    t = re.sub(r'^MinimumSkillLevel: .*\n', '', t, flags=re.M)
    t = re.sub(r'^Conditions:\n(?:[- ].*\n)*', '', t, count=1, flags=re.M)     # Twin Souls / dual-cast gates
    assert 'MagicEffectSummonCreatureArchetype' in t, base
    if 'CallRaven' in base:      # our flying copy of the raven (write_aspects)
        t = _sub1(t, r'^  Association: 14F4E2:Triumvirate - Mage Archetypes\.esp$', f"  Association: {aspect_totem('flyraven')}", 'raven summon')
    return t


# ------------------------------------------------------------------------------------------------ Sorcerer
# (curator 2026-10-27) Kittytails' Obscure Magic (KittySpellPack01.esl), Elemental Mastery Magic (KittySpellPack02.esl)
# and Constellation Magic (Supernova.esl), installed and mastered, cleaned by src/KittytailsPacksClean. The menu grants
# six of their spells; Prophecy overrides each (it is their only patcher) with an Enderal name (the curator: lore
# friendly - no Aetherius, Psijics; Magicka is Mana in Enderal's text) and a price on EGO's FireAndForget ladder
# (tier 50: 77, tier 75: 97; the packs use Skyrim's scale), and renames the effects the player sees. Damage is the
# packs'. Shatterveil (2026-10-28, installed and mastered; its DLL runs the effigies, the dash and the wyrm) gives
# Blink Step, the two tiered effigy lines (SHVL_TIERS) and the capstone shout - its SkyPatcher tome list is not
# installed, and its ini has the wyrm's songs off. Drowning Orb: its hazard re-casts the pack's "Wade" spell
# 000828 on everyone inside every 0.2 s; Prophecy's override adds an Absorb Mana (enemies only). The hazard never
# applies its spell to its own caster (a player-only restore added there did nothing in game, 2026-10-27), so the
# player's restore inside the orb is the Drowning Orb talent's ability, ZP_DrowningOrbWatch: after an orb cast it
# looks for the hazard within 320 units twice a second. Allocated after Druid. Append LAST.
SORC_TREE = 'Sorcery'
SORC_FIRST_ID = 0xA9F
SORC_RECORDS = ('marker', 'markerme', 'power', 'powerme')   # Mana Burn's; marker/power retired 2026-10-28, never reuse
SORC_LATE_FIRST_ID = 0xAD3
SORC_LATE_RECORDS = ('regen', 'orbdrain', 'orbwatch', 'orbwatchme', 'burnfxs')   # regen, burnfxs: Mana Burn's
ORB_WADE = '000828:KittySpellPack01.esl'           # _K01_PsijicWaterGlobeHazardEffect, the orb's hazard spell
ORB_HAZARD = '000853:KittySpellPack01.esl'         # _K01_PsijicWaterGlobeHazard
# Drowning Orb is water: its effects move from Mentalism (Alteration) to Elementalism (Destruction) - the skill lowers
# its cost and gains from it - and carry MagicDamageFrost, the keyword Enderal's Elementalist talents boost (Arcane
# Might 069D0B, Elemental Frenzy 069D0E: ModSpellMagnitude on spells with fire/frost/shock keywords). Curator 2026-10-27
ORB_EFFECTS = ('000812:KittySpellPack01.esl', '000811:KittySpellPack01.esl', '000813:KittySpellPack01.esl')
FROST_KW = '01CEAE:Skyrim.esm'                      # MagicDamageFrost
K01, K02, SNV, SHVL = 'KittySpellPack01.esl', 'KittySpellPack02.esl', 'Supernova.esl', 'Shatterveil.esp'
SORC_REF = {K01: 'ObscureMagic', K02: 'ElementalMasteryMagic', SNV: 'ConstellationMagic',
            SHVL: 'Shatterveil'}   # reference/mods/, serialized
# node -> (pack's player spell, Enderal name, Mana cost). Shatterveil's costs on EGO's FireAndForget ladder
# (30/53/76/97/124 by tier; the mod's own run 45-1300)
SORC_SPELLS = {'sor3': ('Diamond Splash', f'000825:{K02}', 'Frost Spires', 97),
               'sor10': ('Water Globe', f'000829:{K01}', 'Drowning Orb', 39),      # half the tier-50 price (curator)
               'sor4': ('Flare Storm', f'000829:{K02}', 'Wildfire', 97),
               'sor1': ('Blink Step', f'000E52:{SHVL}', 'Blink Step', 20),        # the root since 2026-10-28 (was sor6)
               'sor7': ('Celestial Vortex', f'000827:{K01}', 'Gravity Well', 97)}
# 2026-12-11: the fourth attunement is gone (Starlight: Supernova's smoke under Bottled Shaders; then Shatterveil's Veil for
# two hours: "not feeling it") and F4 / no stance is plain melee. Its spell talents are retired spells (the Darkness DLL
# takes them off saves): Starlance / Falling Star (Supernova), Binding Cage and the four Veilstep tiers (Shatterveil).
# sor15 / sor5 / sor8 (+ sor16-18) are now the staff's per-element UNLOCK talents (curator: "add the different spells from
# the combos as additional talent unlocks"): the casts are gated by perk in ZenProphecyRage.bladestaff.json (overlay tool).
# Supernova.esl stays a master (Gravity Well's tune, the retired starfire trail record)
RETIRED_SORC_SPELLS = (('Starlance', f'000814:{SNV}'), ('Falling Star', f'000815:{SNV}'), ('Binding Cage', f'000E59:{SHVL}'),
                       ('Veilstep', f'000E5F:{SHVL}'), ('Adept Veilstep', f'000E60:{SHVL}'), ('Expert Veilstep', f'000E61:{SHVL}'),
                       ('Master Veilstep', f'000E62:{SHVL}'))
# Shatterveil's tiered lines (curator 2026-10-28): the talent's ability (ZP_SpellTierWatch) gives the tier the player's
# Psionics (Illusion) reaches and takes back the lower ones - the apprentice tier from the start, the mod's own
# MinimumSkillLevel for the others. The menu grants nothing for these nodes. node -> (record key, [(spell, cost, skill)])
SHVL_TIERS = {'sor6': ('tiertwin', [(f'000F10:{SHVL}', 53, 0), (f'000F11:{SHVL}', 76, 50),
                                    (f'000F12:{SHVL}', 97, 75), (f'000F13:{SHVL}', 124, 100)])}
# tierveil / tierveilme (0xBB8-0xBB9) carried Veilstep's tiers for two hours on 2026-12-11: retired, never reuse
# curator 2026-12-10: "the twin effigies die almost instantly, give them the same HP / duration as the Storm atronach would":
# the elementals the other attunements call last 80 s (Fire) / 90 s (Ice), the effigies 30-60 s; now 80/90/100/120 s by tier.
# Their Health is Shatterveil's ini (fHealth*TwinEffigies, % of the player's max Health): SorceryBladestaff tools/01 raises it
SHVL_TIER_SECONDS = (80, 90, 100, 120)
# tierburst/tierburstme: Bursting Effigy's tier ability (sor1 on 2026-10-28), retired - never reuse. tiertwin/tiertwinme
# are Twin Effigies' again (sor2 first, then sor6, both 2026-10-28)
SHVL_LATE_RECORDS = ('tierburst', 'tierburstme', 'tiertwin', 'tiertwinme', 'orbitab', 'orbitme',   # after Ice Shot's
                     'wyrmsnd', 'blinkme', 'gwabsorb', 'blinksnd', 'blinkmarker', 'blinkplay')
# Orbit Ward (sor2, curator 2026-10-28: "an effect while casting spells that drops afterward, like Arcane Archery's
# ward"): the talent's ability runs ZP_CastWardEffect, which casts Shatterveil's own Orbit Ward spell on the player at
# BeginCastRight/Left (no Mana: Spell.Cast) and dispels it when the cast ends. The DLL starts the orbiting wards on the
# effect's apply event; whether a dispel also takes them away is the DLL's (unverified)
ORBIT_WARD = f'000E55:{SHVL}'      # shvl_PrismWardSpell
WYRM_SHOUT = f'000E6A:{SHVL}'      # shvl_GlassWyrmShout, Sorcery's capstone (sor9); the menu teaches all three words
WYRM_WORD_SPELLS = [f'000E6B:{SHVL}', f'000E6C:{SHVL}', f'000E6D:{SHVL}']    # shvl_GlassWyrmWord1-3, its words' spells
WYRM_GATE_RECORDS = ('wyrmgate1', 'wyrmgateme1', 'wyrmgate2', 'wyrmgateme2', 'wyrmgate3', 'wyrmgateme3', 'wyrmcdspell', 'wyrmcdme')
# The shout's slow time is Shatterveil's spell shvl_VeilWyrmSlowTime, whose effect is vanilla VoiceSlowTime 048ACD -
# not in Enderal, so the engine dropped it (0 effects in game, 2026-10-28 probe) and the DLL skipped slow time. Prophecy
# overrides the spell onto Enderal's own SlowTime effect (_00E_Game_SlowTimeME, its slow-time ability's); the DLL sets
# the magnitude from fShoutSlowTime itself
WYRM_SLOW = (f'000F26:{SHVL}', '048ACD:Skyrim.esm', '13FB41:Skyrim.esm')
# The shout's own sound (curator 2026-10-28): Shatterveil's wyrm sounds all report "playing" at the player and are
# silent on 1.7.104 (cause open, see ShatterveilAE.md), so the curator's Motion Array glass impact (converted to 16-bit
# PCM, loose, not committed; tools/07-build-sounds.py mixes it with a whale clip) plays as the Release sound of the three word effects - the engine's own spell sound, no
# DLL involved. Stereo output (SOMStereo) so it is never attenuated.
WYRM_WORD_MGEFS = (f'000E6E:{SHVL}', f'000E6F:{SHVL}', f'000E70:{SHVL}')
WYRM_WORD_SPELLS = (f'000E6B:{SHVL}', f'000E6C:{SHVL}', f'000E6D:{SHVL}')   # each word's Voice spell: + Mana Burn's buff
BURN_NAME = 'Mana Burn'
# Mana Burn's look: Enderal's Onslaught talent cloak shader (flames thrown off the body, a glowing edge), copied and
# turned Mana-blue through a palette, with the vanilla shock cloak's arcs around the player
ONSLAUGHT_FXS = os.path.join(REF, 'base', 'Skyrim', 'EffectShaders', '_00E_A1_OnslaughtCloakFXS - 033478_Skyrim.esm.yaml')
BURN_ART = '05B1BC:Skyrim.esm'                      # FXShockCloak01
WYRM_SOUND_FILE = r'Data\Sound\FX\ZenProphecy\ZP_VeilWyrmGlassImpact.wav'
SORC_LORE = [('Magicka', 'Mana'), ('from the Aetherius', 'from the night sky'), ('mystic water', 'water'),
             ('meteorite', 'falling star')]


def sorc_perk(s):
    return ('Effects:\n- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
            '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: HasMagicEffectConditionData\n'
            f"        MagicEffect: {s['markerme']}\n      ComparisonValue: 1\n  EntryPoint: ModSpellCost\n"
            f"  PerkConditionTabCount: 2\n  Modification: Multiply\n  Value: {SORC['CostMult']}\n")


def blink_power(t, s):
    """Blink Step as a lesser power that costs BLINK_MANA (see BLINK_MANA)"""
    t, n = re.subn(r'^EquipmentType: .*$', 'EquipmentType: 025BEE:Skyrim.esm', t, count=1, flags=re.M)
    assert n == 1, 'Blink Step: equip type'
    t, n = re.subn(r'^CastType: FireAndForget$', 'Type: LesserPower\nCastType: FireAndForget', t, count=1, flags=re.M)
    assert n == 1 and t.count('Type: LesserPower') == 1, 'Blink Step: type'
    t = re.sub(r'^HalfCostPerk: .*\n', '', t, flags=re.M)
    cond = ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    CompareOperator: GreaterThanOrEqualTo\n'
            '    Data:\n      MutagenObjectType: GetActorValueConditionData\n      ActorValue: Magicka\n'
            f'    ComparisonValue: {BLINK_MANA}\n')
    # The Set of the Eclipse made Blink Step free (2026-11-19 to 2026-12-11: blink and sounds [Mana >= cost OR the
    # set], cost [Mana >= cost AND not the set]); the curator dropped that for its Bladestaff ward (2026-12-11:
    # "fever discount is fine, remove the blink step"), so every effect needs Mana >= cost again
    free = pay = cond
    t, n = re.subn(r'^(- BaseEffect: 000E51:Shatterveil\.esp\n  Data: \{\}\n)', lambda m: m.group(1) + free, t, flags=re.M)
    assert n == 1, 'Blink Step: effect'
    return (t.rstrip('\n') + f"\n- BaseEffect: {s['blinkme']}\n  Data:\n    Magnitude: {BLINK_MANA}\n" + pay +
            f"- BaseEffect: {s['blinkplay']}\n  Data: {{}}\n" + free +
            f"- BaseEffect: {s['swooshplay']}\n  Data: {{}}\n" + free)


def sorc_record(fk):
    hexid, plugin = fk.split(':')
    p = glob.glob(os.path.join(REF, 'mods', SORC_REF[plugin], '*', f'* - {hexid}_{plugin}.yaml'))
    assert len(p) == 1, f'{fk} not in reference/mods/{SORC_REF[plugin]}: serialize the cleaned pack there'
    return os.path.basename(os.path.dirname(p[0])), open(p[0], encoding='utf-8').read().replace('\r\n', '\n')


MARKSMAN_ENUM_LINE = re.compile(r'^\s*(?:- )?(?:Key|Skill|ActorValue|SecondActorValue|Teaches|MagicSkill|ResistValue|'
                                r'CastingSkill|AssociatedItem|EditorID|Name|Object)\s*:\s*\S*Archery')


def marksman(t):
    """The skill is "Marksman" in Enderal's own interface (translate_english.txt: $Archery = Marksman), so every
    shown "Archery" that names the skill becomes Marksman (curator 2026-10-29). Not the tree "Arcane Archery", not
    actor-value keys (Key/Skill/ActorValue: Archery), EditorIDs or script property names."""
    out = []
    for line in t.split('\n'):
        if not MARKSMAN_ENUM_LINE.match(line):
            line = re.sub(r'(?<!Arcane )\bArchery\b', 'Marksman', line)
        out.append(line)
    return '\n'.join(out)


def sorc_tune(fk, t):
    """SORC_TUNE's magnitudes on one record's text (each change asserted)"""
    for eff, nth, mag in SORC_TUNE.get(fk, []):
        blocks = [m for m in re.finditer(rf'^- BaseEffect: {re.escape(eff)}\n  Data:\n(?:    (?!Magnitude).*\n)*    Magnitude: ([\d.]+)$',
                                         t, re.M)]
        assert len(blocks) > nth, f'{fk}: effect {eff} #{nth} has no Magnitude'
        m = blocks[nth]
        t = t[:m.start(1)] + f'{mag:g}' + t[m.end(1):]
    return t


def write_sorcerer(s, write):
    def rename(t, name, what):
        t, n = re.subn(r'^Name:\n  TargetLanguage: English\n  Value: .*\n',
                       f"Name:\n  TargetLanguage: English\n  Value: '{name}'\n", t, count=1, flags=re.M)
        assert n == 1, f'{what}: name'
        return t

    def lore(t, desc=None):
        def fix(m):
            v = m.group(2)
            if desc is not None and v.strip("'") != '': v = "'" + desc.replace("'", "''") + "'"
            for a, b in SORC_LORE: v = v.replace(a, b)
            return m.group(1) + v
        return re.sub(r'^(Description:\n  TargetLanguage: English\n  Value: )(.*)$', fix, t, count=1, flags=re.M)

    def no_dlc(t, what):
        # a field naming a Dawnguard/Dragonborn form (empty stubs in Enderal: the pack's own record already resolves to
        # nothing there) is dropped, so Prophecy needs no DLC master - Constellation's ImpactData 01A3FB:Dawnguard.esm
        t = re.sub(r'^[A-Za-z]+: [0-9A-F]{6}:(?:Dawnguard|Dragonborn)\.esm\n', '', t, flags=re.M)
        assert not re.search(r':(?:Dawnguard|Dragonborn)\.esm', t), f'{what}: a DLC form left in a list'
        return t

    def elementalism(t, what):
        """Drowning Orb's effects: Elementalism (Destruction) and the frost keyword (ORB_EFFECTS)"""
        t, n = re.subn(r'^MagicSkill: Alteration$', 'MagicSkill: Destruction', t, flags=re.M)
        assert n == 1, f'{what}: school'
        if re.search(r'^Keywords:$', t, re.M):
            t, n = re.subn(r'^(Keywords:\n(?:- .*\n)*)', lambda m: m.group(1) + f'- {FROST_KW}\n', t, count=1, flags=re.M)
        else:
            t, n = re.subn(r'^Flags:$', f'Keywords:\n- {FROST_KW}\nFlags:', t, count=1, flags=re.M)
        assert n == 1, f'{what}: keyword'
        return t

    def effects(spell_text, plugin, name, desc=None):
        """the spell's own visible effects: the spell's Enderal name, lore-fixed text"""
        for e in re.findall(r'^- BaseEffect: (\S+)$', spell_text, re.M):
            if not e.endswith(':' + plugin): continue
            ty, t = sorc_record(e)
            if re.search(r'^- HideInUI$', t, re.M): continue
            t = no_dlc(lore(rename(t, name, e), desc), e)
            write(ty, elementalism(t, e) if e in ORB_EFFECTS else t)

    for nid, (old, fk, name, cost) in SORC_SPELLS.items():
        ty, t = sorc_record(fk)
        assert re.search(rf"^  Value: {re.escape(old)}$", t, re.M), f'{fk} is not {old}'
        t = rename(t, name, fk)
        t, n = re.subn(r'^BaseCost: \d+$', f'BaseCost: {cost}', t, flags=re.M)
        assert n == 1 and '- ManualCostCalc' in t, f'{fk}: cost'
        if nid == 'sor1':
            t = blink_power(t, s)
        t = sorc_tune(fk, t)
        write(ty, no_dlc(t, fk))
        effects(t, fk.split(':')[1], name)
    # Drowning Orb: the hazard's Wade spell, plus the Mana drain from enemies. The player's restore inside the orb is
    # ZP_DrowningOrbWatch's: a restore added here never reached the player (the hazard skips its own caster; in game)
    ty, t = sorc_record(ORB_WADE)
    assert t.rstrip('\n').endswith('Magnitude: 30'), f'{ORB_WADE}: Effects is not the last block'
    t = sorc_tune(ORB_WADE, t)
    write(ty, t.rstrip('\n') + f"""
- BaseEffect: {s['orbdrain']}
  Data:
    Magnitude: {SORC['OrbDrain']}
    Duration: 1
  Conditions:
  - MutagenObjectType: ConditionFloat
    Data:
      MutagenObjectType: IsHostileToActorConditionData
      TargetNpc: 000014:Skyrim.esm
    ComparisonValue: 1
""")
    for e in ORB_EFFECTS[1:]:
        ty, et = sorc_record(e)
        write(ty, elementalism(et, e))
    # the sub-spell that carries the damage (balance pass 2026-10-29): Wildfire's homing fire (Starlance's beam until 2026-12-11)
    for fk in ('000827:KittySpellPack02.esl',):
        ty, t = sorc_record(fk)
        write(ty, no_dlc(sorc_tune(fk, t), fk))
    write('MagicEffects', f"""FormKey: {s['orbdrain']}
EditorID: ZP_Prophecy_DrowningOrb_AbsorbMana
Name:
  TargetLanguage: English
  Value: Drowning Orb
MenuDisplayObject: 0435A5:Skyrim.esm
Keywords:
- {FROST_KW}
Flags:
- Hostile
- Detrimental
- NoArea
- FXPersist
- NoDeathDispel
- Painless
MagicSkill: Destruction
ResistValue: ResistMagic
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Magicka
  Type: Absorb
CastType: FireAndForget
TargetType: Touch
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Absorbs <mag> Mana per second.
""")
    write('Spells', f"""FormKey: {s['orbwatch']}
EditorID: ZP_Prophecy_DrowningOrb_Watch
Name:
  TargetLanguage: English
  Value: Drowning Orb
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- IgnoreResistance
- NoAbsorbOrReflect
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {s['orbwatchme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {s['orbwatchme']}
EditorID: ZP_Prophecy_DrowningOrb_WatchEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_DrowningOrbWatch
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: OrbSpell
      Object: {SORC_SPELLS['sor10'][1]}
    - MutagenObjectType: ScriptObjectProperty
      Name: OrbHazard
      Object: {ORB_HAZARD}
    - MutagenObjectType: ScriptFloatProperty
      Name: RestorePerSecond
      Data: {float(SORC['OrbRegen'])}
Name:
  TargetLanguage: English
  Value: Drowning Orb
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # Shatterveil's tiered lines: each spell on EGO's ladder, and the talent's ability that gives the tier
    for nid, (key, tiers) in SHVL_TIERS.items():
        for (fk, cost, _), secs in zip(tiers, SHVL_TIER_SECONDS):
            ty, st = sorc_record(fk)
            st, n = re.subn(r'^BaseCost: \d+$', f'BaseCost: {cost}', st, flags=re.M)
            assert n == 1 and '- ManualCostCalc' in st, f'{fk}: cost'
            if nid == 'sor6':   # the effigies' lifetime; Veilstep's two durations are the mod's
                st, n = re.subn(r'^    Duration: \d+$', f'    Duration: {secs}', st, flags=re.M)
                assert n == 1, f'{fk}: duration'
            write(ty, st)
        name = re.search(r'^  Value: (.+)$', sorc_record(tiers[0][0])[1], re.M).group(1)
        write('Spells', f"""FormKey: {s[key]}
EditorID: ZP_Prophecy_{name.replace(' ', '')}_Tiers
Name:
  TargetLanguage: English
  Value: {name}
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- IgnoreResistance
- NoAbsorbOrReflect
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {s[key + 'me']}
  Data: {{}}
""")
        write('MagicEffects', f"""FormKey: {s[key + 'me']}
EditorID: ZP_Prophecy_{name.replace(' ', '')}_TiersEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_SpellTierWatch
    Properties:
    - MutagenObjectType: ScriptObjectListProperty
      Name: Tiers
      Objects:
""" + ''.join(f'      - Object: {fk}\n' for fk, _, _ in tiers) + """    - MutagenObjectType: ScriptIntListProperty
      Name: MinSkill
      Data:
""" + ''.join(f'      - {sk}\n' for _, _, sk in tiers) + f"""Name:
  TargetLanguage: English
  Value: {name}
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")


    # the Veil Wyrm's slow time on Enderal's SlowTime effect (WYRM_SLOW)
    ty, st = sorc_record(WYRM_SLOW[0])
    st, n = re.subn(rf'^- BaseEffect: {WYRM_SLOW[1]}$', f'- BaseEffect: {WYRM_SLOW[2]}', st, flags=re.M)
    assert n == 1, 'Veil Wyrm slow time: effect'
    write(ty, st)
    # Mana Burn on the shout: its restore, its aura shader and marker effect, added to each word's Voice spell
    write('MagicEffects', f"""FormKey: {s['regen']}
EditorID: ZP_Prophecy_ManaBurn_Regen
Name:
  TargetLanguage: English
  Value: {BURN_NAME}
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- NoArea
- NoDeathDispel
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Magicka
CastType: FireAndForget
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Restores <mag> Mana per second.
""")
    fx = open(ONSLAUGHT_FXS, encoding='utf-8').read().replace('\r\n', '\n')
    for a, b in ((r'^FormKey: .*$', f"FormKey: {s['burnfxs']}"),
                 (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_ManaBurn_FXS'),
                 (r"^ParticlePaletteTexture: ''$", r'ParticlePaletteTexture: Effects\Gradients\GradBlueBright.dds'),
                 (r"^EdgeEffectColor: .*$", "EdgeEffectColor: '#002A6CFF'"),
                 (r"^FillColorKey1: .*$", "FillColorKey1: '#00050A1E'"),
                 (r'^MembraneSourceBlendMode:', 'Flags:\n- ParticleGrayscaleColor\nMembraneSourceBlendMode:')):
        fx, n = re.subn(a, lambda m, b=b: b, fx, count=1, flags=re.M)
        assert n == 1, f'Mana Burn shader: {a}'
    assert '\nFlags:' in fx and fx.count('Flags:') == 1, 'Mana Burn shader: Flags'
    write('EffectShaders', fx)
    write('MagicEffects', f"""FormKey: {s['markerme']}
EditorID: ZP_Prophecy_ManaBurn_MarkerEffect
Name:
  TargetLanguage: English
  Value: {BURN_NAME}
Flags:
- NoMagnitude
- NoArea
- Recover
- FXPersist
HitShader: {s['burnfxs']}
HitEffectArt: {BURN_ART}
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Your spells cost half as much Mana for <dur> seconds.
""")
    for fk in WYRM_WORD_SPELLS:
        ty, wt = sorc_record(fk)
        assert wt.rstrip('\n').endswith('  Data: {}'), f'{fk}: Effects is not the last block'
        write(ty, wt.rstrip('\n') + f"""
- BaseEffect: {s['markerme']}
  Data:
    Duration: {SORC['BurnSeconds']}
- BaseEffect: {s['regen']}
  Data:
    Magnitude: {SORC['RegenPerSecond']}
    Duration: {SORC['BurnSeconds']}
""")
    # Gravity Well's Health drain (GW_ABSORB)
    write('MagicEffects', f"""FormKey: {s['gwabsorb']}
EditorID: ZP_Prophecy_GravityWell_AbsorbHealth
Name:
  TargetLanguage: English
  Value: Gravity Well
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- Hostile
- Detrimental
- NoArea
- NoDuration
- NoDeathDispel
MagicSkill: Alteration
ResistValue: ResistMagic
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Health
  Type: Absorb
CastType: FireAndForget
TargetType: Touch
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Absorbs <mag> Health.
""")
    ty, gt = sorc_record(GW_HAZARD_SPELL)
    absorb = (f"- BaseEffect: {s['gwabsorb']}\n  Data:\n    Magnitude: {GW_ABSORB}\n  Conditions:\n"
              "  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: HasMagicEffectConditionData\n"
              f"      MagicEffect: {GW_COOLDOWN_MGEF}\n    ComparisonValue: 0\n"
              "  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsHostileToActorConditionData\n"
              "      TargetNpc: 000014:Skyrim.esm\n    ComparisonValue: 1\n")
    gt, n = re.subn(r'^Effects:\n', 'Effects:\n' + absorb, gt, count=1, flags=re.M)
    assert n == 1 and gt.index(s['gwabsorb']) < gt.index(GW_COOLDOWN_MGEF), 'Gravity Well: absorb first'
    write(ty, gt)
    # Blink Step's cast sound (BLINK_CAST_SOUND): a marker + a script effect, the spell's third effect
    sound_records(write, {'sound': s['blinksnd'], 'marker': s['blinkmarker'], 'mgef': s['blinkplay']}, 'BlinkStep',
                  'Blink Step', None, descriptor=BLINK_CAST_SOUND)
    sound_records(write, {'sound': s['swooshsnd'], 'marker': s['swooshmarker'], 'mgef': s['swooshplay']},
                  'BlinkStepSwoosh', 'Blink Step', BLINK_SWOOSH_FILE)
    # Blink Step's Mana price (blink_power)
    write('MagicEffects', f"""FormKey: {s['blinkme']}
EditorID: ZP_Prophecy_BlinkStep_ManaCost
Name:
  TargetLanguage: English
  Value: Blink Step
Flags:
- Detrimental
- NoArea
- NoDuration
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Magicka
CastType: FireAndForget
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # One 10-minute cooldown of its own (2026-11-05), the way the other talents have theirs: every word recovers in
    # SHOUT_RECOVERY (the shout clock is shared by all shouts), and each word's spell is a gate (ZP_WrathGate, no fever)
    # that refuses while the cooldown effect is on, else casts Shatterveil's word spell and the cooldown. Shatterveil's
    # word effects are Script-archetype with no Papyrus (its DLL reacts to them), so a script cast applies them alike.
    ty, sh = sorc_record(WYRM_SHOUT)
    olds = [int(x) for x in re.findall(r'^  RecoveryTime: (\d+)$', sh, re.M)]
    assert olds == [20, 35, 50], f'Veil Wyrm recovery times {olds}'
    sh = re.sub(r'^  RecoveryTime: (\d+)$', f'  RecoveryTime: {SHOUT_RECOVERY}', sh, flags=re.M)
    for i, word_spell in enumerate(WYRM_WORD_SPELLS, 1):
        assert sh.count(f'  Spell: {word_spell}\n') == 1, (word_spell, 'in the shout')
        sh = sh.replace(f'  Spell: {word_spell}\n', f"  Spell: {s[f'wyrmgate{i}']}\n")
        write('Spells', f"FormKey: {s[f'wyrmgate{i}']}\nEditorID: ZP_Prophecy_VeilWyrm_Word{i}_Gate\nName:\n  TargetLanguage: English\n"
                        f"  Value: Veil Wyrm\nMenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\n"
                        "Description:\n  TargetLanguage: English\n  Value: ''\nFlags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n"
                        f"Type: Voice\nCastType: FireAndForget\nEffects:\n- BaseEffect: {s[f'wyrmgateme{i}']}\n  Data: {{}}\n")
        write('MagicEffects', f"FormKey: {s[f'wyrmgateme{i}']}\nEditorID: ZP_Prophecy_VeilWyrm_Word{i}_GateEffect\n"
                              "VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_WrathGate\n    Properties:\n"
                              f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CloakSpell\n      Object: {word_spell}\n"
                              "    - MutagenObjectType: ScriptFloatProperty\n      Name: MaxFever\n      Data: 1000.0\n"
                              f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CooldownSpell\n      Object: {s['wyrmcdspell']}\n"
                              f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CooldownEffect\n      Object: {s['wyrmcdme']}\n"
                              "    - MutagenObjectType: ScriptStringProperty\n      Name: NotReady\n      Data: Veil Wyrm is not ready yet.\n"
                              "Name:\n  TargetLanguage: English\n  Value: Veil Wyrm\nFlags:\n- NoMagnitude\n- NoArea\n- NoDuration\n- Painless\n- HideInUI\n"
                              "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\n"
                              "CastType: FireAndForget\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n"
                              "Description:\n  TargetLanguage: English\n  Value: ''\n")
    write(ty, sh)
    cooldown_records(write, 'ZP_Prophecy_VeilWyrm', 'Veil Wyrm', {'cdspell': s['wyrmcdspell'], 'cdme': s['wyrmcdme']}, WYRM_COOLDOWN)
    # the shout's glass impact (WYRM_SOUND_FILE) as each word effect's Release sound
    write('SoundDescriptors', f"""FormKey: {s['wyrmsnd']}
EditorID: ZP_Prophecy_VeilWyrmGlassImpactSD
Type: Standard
Category: 0172A1:Skyrim.esm
SoundFiles:
- {WYRM_SOUND_FILE}
OutputModel: 07EDCA:Skyrim.esm
LoopAndRumble: {{}}
Priority: 128
""")
    for fk in WYRM_WORD_MGEFS:
        ty, mt = sorc_record(fk)
        mt, n = re.subn(r'^Sounds: \[\]$', f"Sounds:\n- Type: Release\n  Sound: {s['wyrmsnd']}", mt, flags=re.M)
        assert n == 1, f'{fk}: Sounds'
        write(ty, mt)
    # Orbit Ward while casting: the shield the script raises (2026-11-14, ORBIT_SHIELD; was Shatterveil's ORBIT_WARD)
    write('Spells', f"""FormKey: {s['wardshield']}
EditorID: ZP_Prophecy_OrbitWard_Shield
Name:
  TargetLanguage: English
  Value: Orbit Ward
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- IgnoreResistance
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: Self
Effects:
- BaseEffect: {s['wardshieldme']}
  Data:
    Duration: 60
""")
    write('MagicEffects', f"""FormKey: {s['wardshieldme']}
EditorID: ZP_Prophecy_OrbitWard_ShieldEffect
Name:
  TargetLanguage: English
  Value: Orbit Ward
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- NoMagnitude
- NoArea
- Painless
- NoRecast
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: Self
HitEffectArt: 018124:Skyrim.esm
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: 'A ward surrounds you while you cast: the next <{ORBIT_SHIELD["Hits"]}> weapon, arrow or claw hits deal {int(round((1 - ORBIT_SHIELD["Fraction"]) * 100))}% damage.'
""")
    write('Spells', f"""FormKey: {s['orbitab']}
EditorID: ZP_Prophecy_OrbitWard_Ability
Name:
  TargetLanguage: English
  Value: Orbit Ward
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- IgnoreResistance
- NoAbsorbOrReflect
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {s['orbitme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {s['orbitme']}
EditorID: ZP_Prophecy_OrbitWard_Effect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_CastWardEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Shield
      Object: {s['wardshield']}
Name:
  TargetLanguage: English
  Value: Orbit Ward
Flags:
- HideInUI
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
TargetType: Self
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")


# ------------------------------------------------------------------------------------------------ Unsold tomes
# (curator, 2026-10-28) A spell Prophecy grants is not for sale. Only Triumvirate's tomes reach shops: Triumvirate -
# Enderal Patch puts its TVR_Tomes_Litem_* bundles into three merchant lists (BibliothekarMarius 0302D2, Undercity
# fence 030307, Undercity wild mage 0302F0) and does no runtime distribution (its TVR_PopulateSpellBooks_Script says
# so). Kittytails' packs inject into vanilla tome lists Enderal does not have (0FDE79, 0A272F, ...) and Aero into a
# Dragonborn stub list, so theirs never sell. Prophecy overrides every bundle holding a granted spell's tome (the
# winning record, the Enderal patch's) minus those entries; merchant lists stay untouched.
def write_unsold_tomes(write):
    granted = set(SHADOW_GRANTS.values()) | set(DRUID_GRANTS.values()) | {NIGHTBLADE_SPELL}
    # + the two Druid talents that grant our own versions of Triumvirate spells (curator 2026-10-29: "remove any spells
    # unlocked via this talent tree from vendors"): Druidcraft's and Force of Nature's tomes teach Triumvirate's originals
    granted |= {DRUIDCRAFT_SPELL, FON_SPELL}
    # + the Triumvirate spells the Shadow talents are built on (curator 2026-10-30: no Prophecy spell for sale, and
    # that includes its Triumvirate equivalents): Darkness (the talent is our copy of it) and Nightfall (the power casts it)
    granted |= {f"{DARK_SPELL_FK['dspell']}:{TRIUMVIRATE}", NIGHTFALL_SPELL}
    granted = {g for g in granted if g.endswith(':' + TRIUMVIRATE)}
    tomes = set()
    for f in glob.glob(os.path.join(REF, 'mods', 'Triumvirate', 'Books', '*.yaml')):
        b = open(f, encoding='utf-8').read().replace('\r\n', '\n')
        sp = re.search(r'^  Spell: (.+)$', b, re.M)
        if sp and sp.group(1) in granted:
            tomes.add(re.search(r'^FormKey: (.+)$', b, re.M).group(1))
    assert len(tomes) == len(granted), f'{len(tomes)} tomes for {len(granted)} granted Triumvirate spells'
    lists = 0
    for f in sorted(glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'LeveledItems', 'TVR_Tomes_Litem_*.yaml'))):
        t = open(f, encoding='utf-8').read().replace('\r\n', '\n')
        if not any(tm in t for tm in tomes):
            continue
        before = t.count('    Reference: ')
        t, n = re.subn(r'^- Data:\n(?:    .*\n)*?    Reference: (?:' + '|'.join(map(re.escape, tomes)) + r')\n(?:    .*\n)*',
                       '', t, flags=re.M)
        assert n >= 1 and t.count('    Reference: ') == before - n and not any(tm in t for tm in tomes), f
        if t.count('    Reference: ') == 0:
            t = re.sub(r'^Entries:\n', '', t, flags=re.M)
        write('LeveledItems', t)
        lists += 1
    # Triumvirate - Enderal Conversion 2.0 (2026-11-25) also puts tomes straight into containers: the NQ29 boss chest
    # 14BECE:Skyrim.esm gets the full Shaman set, the three totems included. Same rule: the Enderal patch's record (the
    # winner; nothing else in the list overrides these chests) minus the granted tomes. Curator 2026-12-04: keep the
    # 2.0 distribution, except that no spell a Prophecy talent grants is obtainable.
    chests = 0
    for f in sorted(glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'Containers', '*.yaml'))):
        t = open(f, encoding='utf-8').read().replace('\r\n', '\n')
        if not any(tm in t for tm in tomes):
            continue
        before = t.count('\n- Item:\n')
        t, n = re.subn(r'^- Item:\n    Item: (?:' + '|'.join(map(re.escape, tomes)) + r')\n(?:    .*\n)*', '', t, flags=re.M)
        assert n >= 1 and t.count('\n- Item:\n') == before - n and not any(tm in t for tm in tomes), f
        write('Containers', t)
        chests += 1
    print(f'unsold tomes: {len(tomes)} tomes taken out of {lists} Triumvirate tome lists and {chests} containers')


# ------------------------------------------------------------------------------------------------ Rage
# (curator 2026-10-27) See the tree's comment. ZenProphecyRage.dll (src/Prophecy/rage) reads
# Data/SKSE/Plugins/ZenProphecyRage.json, written here: Prophecy's IDs plus A Dark Warrior's Tale's action spells
# (KittyClass_DarkWarrior.esp, by local ID; the DLL resolves them at load, so Prophecy needs no master for them - if the
# pack is missing, the actions are skipped and logged). Each action casts the pack's damage spell and its visual on the
# target from the player, as the pack's _CDW_MagicCastMultipleSpellsScript did - never its "rebound" Health cost
# (_CDW_ClassReboundDmg2/6, 2-6 Health per second on the player: the class's price; Rage is ours).
# Allocated after Sorcerer. Append new ones LAST.
RAGE_TREE = 'Rage'
RAGE_FIRST_ID = 0xAB9
RAGE_RECORDS = ('global', 'vehspell', 'vehme', 'rageab', 'rageabme')   # rageab: the stack count, shown as its magnitude
DW = 'KittyClass_DarkWarrior.esp'
RAGE_JSON = os.path.join(PATCH, 'data', 'SKSE', 'Plugins', 'ZenProphecyRage.json')
# node -> (trigger, [the pack's spells cast on the target]); triggers are the DLL's: sprint = a power attack while
# sprinting or within a second of it; the rest by the attack's PowerAttackType keyword (0914E5-0914E8)
RAGE_ACTIONS = {'rge2': ('sprint', ['000835', '00083D']),                # Heavenfall: _CDW_DarkWarriorBeamSlash_Upgraded + VFX
                'rge3': ('forward', ['000834', '00083C']),               # Shadow Carve: _CDW_DarkWarriorBeamSlash + VFX
                'rge4': ('back', ['000853', '000857']),                  # Dark Deluge: _CDW_DarkWarriorPierce + VFX
                'rge5': ('standing', ['000FAB', '000FAC']),              # Shadowbringer: _CDW_DarkWarriorBeamSlash2 + VFX
                'rge6': ('side', ['000832', '00083F', '00158A']),        # Bloodletter: _CDW_DarkWarriorSlash + VFX + FakeAbsorbRestoreHealth
                'rge7': ('side', ['000833', '00083E', '00158B'])}        # Soulrender: _CDW_DarkWarriorFlash + VFX + FakeAbsorbRestoreMagickaStamina
POWER_ATTACK_TYPES = {'standing': '0914E5', 'forward': '0914E6', 'side': '0914E7', 'back': '0914E8'}


def rage_perk(nid, r):
    if nid == 'rge1':    # the Rage ability (the DLL writes the stack count into its magnitude) and, per stack,
                         # attacks x(1 + DamagePerStack%), stacking (ZP_Rage >= k)
        return 'Effects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + r['rageab'] + '\n' + ''.join(
            '- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
            '    - MutagenObjectType: ConditionFloat\n      CompareOperator: GreaterThanOrEqualTo\n      Data:\n'
            f"        MutagenObjectType: GetGlobalValueConditionData\n        Global: {r['global']}\n      ComparisonValue: {k}\n"
            '  EntryPoint: ModAttackDamage\n  PerkConditionTabCount: 3\n  Modification: Multiply\n'
            f"  Value: {1 + RAGE['DamagePerStack'] / 100}\n" for k in range(1, RAGE['MaxUntempered'] + 1))
    if nid == 'rge9':    # Vehemence: power attacks cost no Stamina while it is on
        return ('Effects:\n- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
                '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: HasMagicEffectConditionData\n'
                f"        MagicEffect: {r['vehme']}\n      ComparisonValue: 1\n  EntryPoint: ModPowerAttackStamina\n"
                '  PerkConditionTabCount: 2\n  Modification: Multiply\n  Value: 0\n')
    return ''


# Twin Effigies cast the player's spells (curator 2026-10-29: "the Effigies need to be able to cast the spells I have
# equipped at the time of casting it" - Shatterveil copies weapons only, so a caster's effigies punched). Shatterveil's
# records: shvl_TwinDecoys{Apprentice,Adept,Expert,Master}Spell, shvl_DecoyFaction, shvl_DecoyBase.
# Then (curator 2026-10-29): "not cast our own spells but just chain lightning - infinitely casting any spell was terrible
# for balance": each effigy casts Flow State's Chain Lightning (flowchain, 40 Shock) every CastEvery s, nothing else
EFFIGY_CAST = {'Spells': ('000F10', '000F11', '000F12', '000F13'), 'Faction': '000800', 'Base': '000F01',
               'CastEvery': EFFIGY_EVERY, 'Range': 2048.0, 'SpawnWindow': 3.0}
DRAGON_ELEMENTS = ('Fire', 'Frost', 'Shock')
DRAGON_RECORDS = (tuple(f'{e}{k}' for e in DRAGON_ELEMENTS for k in ('spell', 'me', 'proj')) +
                  tuple(f'{e}expl' for e in DRAGON_ELEMENTS))   # the blasts' look (2026-10-28): appended last
# each element's spell (curator 2026-10-29: "Fire = Explosion, Frost = Freeze, Lightning = Chain lightning spell
# triggers on enemy"), cast by the DLL from the player at the punched enemy. Earlier builds (cones from Hissing Dragon
# / the breath shouts, bursts at the fist) are gone; their IDs stay allocated, unwritten:
# - Fire: vanilla's fireball - a copy of FireDamageFFAimedArea 01CEA1 (fireball missile 10FBED, kept) whose
#   explosion is a copy of FireBallExp01 0439C0 without its image-space flash
# - Frost: vanilla Ice Spike's frost damage (a copy of FrostDamageFFAimed 01CEA2, its spike 02F774) plus Ice Shot's
#   freeze (ZP_IceShotFreezeEffect: AI off, paralysed, iced over) in an Aimed copy, DRAGON_FREEZE_SECONDS. The first
#   build cast Ice Shot's TargetActor freeze spell and nothing froze in game (2026-10-29) while the two Aimed spells
#   worked, so frost is a projectile spell too. Its records use the Frost 'me' (damage) and 'proj' (freeze) IDs
# - Lightning: vanilla's Chain Lightning - a copy of ShockDamageFFAimedArea 05DBAE (bolt 0A9D92, kept) whose explosion
#   is a copy of ChainLightningExplosion 05DBAD (the Chain flag makes it leap), both without the image-space flash
DRAGON_SPELL_SRC = {'Fire': ('FireDamageFFAimedArea - 01CEA1_Skyrim.esm.yaml', 'FireBallExp01 - 0439C0_Skyrim.esm.yaml'),
                    'Shock': ('ShockDamageFFAimedArea - 05DBAE_Skyrim.esm.yaml',
                              'ChainLightningExplosion - 05DBAD_Skyrim.esm.yaml')}
DRAGON_AREA = {'Fire': 12, 'Shock': 13}       # feet: vanilla Fireball's and Chain Lightning's NPC spell's
DRAGON_FREEZE_SECONDS = 4


def write_dragons_breath(d, write, sharp, arc):
    """Dragon's Breath's three spells (see DRAGON_SPELL_SRC)."""
    def sub1(y, pat, new, what):
        y, n = re.subn(pat, new, y, count=1, flags=re.M)
        assert n == 1, what
        return y

    def base(folder, name):
        return open(os.path.join(REF, 'base', 'Skyrim', folder, name), encoding='utf-8').read().replace('\r\n', '\n')

    name = "Name:\n  TargetLanguage: English\n  Value: Invoker\n"

    def spell(fk, e, target, effects):
        return (f"FormKey: {fk}\nEditorID: ZP_Prophecy_DragonsBreath_Spell_{e}\n{name}EquipmentType: 013F44:Skyrim.esm\n"
                "Description:\n  TargetLanguage: English\n  Value: ''\nFlags:\n- ManualCostCalc\n- NoAbsorbOrReflect\n"
                f"CastType: FireAndForget\nTargetType: {target}\nEffects:\n{effects}")

    for e, (me_src, expl_src) in DRAGON_SPELL_SRC.items():
        me, expl = d[f'{e}me'], d[f'{e}expl']
        y = base('Explosions', expl_src)
        y = sub1(y, r'^FormKey: .*$', f'FormKey: {expl}', 'expl fk')
        y = sub1(y, r'^EditorID: .*$', f'EditorID: ZP_Prophecy_DragonsBreath_Blast_{e}', 'expl edid')
        y = re.sub(r'^Name:\n(?:  .*\n)*', '', y, flags=re.M)
        y = re.sub(r'^(?:ImageSpaceModifier|ISRadius|Version2): .*\n', '', y, flags=re.M)
        write('Explosions', y)
        y = base('MagicEffects', me_src)
        y = sub1(y, r'^FormKey: .*$', f'FormKey: {me}', 'me fk')
        y = sub1(y, r'^EditorID: .*$', f'EditorID: ZP_Prophecy_DragonsBreath_Effect_{e}', 'me edid')
        y = sub1(y, r'^Name:\n(?:  .*\n)*', name, 'me name')
        y = sub1(y, r'^Explosion: .*$', f'Explosion: {expl}', 'me explosion')
        y = re.sub(r'^(?:ImageSpaceModifier|Version2): .*\n', '', y, flags=re.M)
        y = re.sub(r'^Description:\n(?:  .*\n)*', '', y, flags=re.M)
        y = y.rstrip('\n') + "\nDescription:\n  TargetLanguage: English\n  Value: Invoker deals <mag> damage.\n"
        assert 'ImageSpaceModifier' not in y
        write('MagicEffects', y)
        write('Spells', spell(d[f'{e}spell'], e, 'Aimed', f"- BaseEffect: {me}\n  Data:\n"
                              f"    Magnitude: {DRAGONS_BREATH['Damage']}\n    Area: {DRAGON_AREA[e]}\n"))
    y = base('MagicEffects', 'FrostDamageFFAimed - 01CEA2_Skyrim.esm.yaml')
    y = sub1(y, r'^FormKey: .*$', f"FormKey: {d['Frostme']}", 'frost fk')
    y = sub1(y, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_DragonsBreath_Effect_Frost', 'frost edid')
    y = sub1(y, r'^Name:\n(?:  .*\n)*', name, 'frost name')
    y = re.sub(r'^(?:ImageSpaceModifier|Version2): .*\n', '', y, flags=re.M)
    y = re.sub(r'^Description:\n(?:  .*\n)*', '', y, flags=re.M)
    y = y.rstrip('\n') + "\nDescription:\n  TargetLanguage: English\n  Value: Invoker deals <mag> frost damage.\n"
    write('MagicEffects', y)
    # Ice Shot's freeze effect, delivered by the spike: the record as write_arcane wrote it, made Aimed
    hits = glob.glob(os.path.join(ESP, 'MagicEffects', f"* - {arc['freezeme'].split(':')[0]}_*.yaml"))
    assert len(hits) == 1, hits
    y = open(hits[0], encoding='utf-8').read().replace('\r\n', '\n')
    y = sub1(y, r'^FormKey: .*$', f"FormKey: {d['Frostproj']}", 'freeze fk')
    y = sub1(y, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_DragonsBreath_FreezeEffect', 'freeze edid')
    y = sub1(y, r'^TargetType: TargetActor$', 'TargetType: Aimed', 'freeze delivery')
    write('MagicEffects', y)
    write('Spells', spell(d['Frostspell'], 'Frost', 'Aimed',
                          f"- BaseEffect: {d['Frostme']}\n  Data:\n    Magnitude: {DRAGONS_BREATH['Damage']}\n"
                          f"- BaseEffect: {d['Frostproj']}\n  Data:\n    Duration: {DRAGON_FREEZE_SECONDS}\n"))


# The pistol branch's records (2026-11-01), in order - append new ones LAST: Hair Trigger's hit spell (Elemental Rounds'
# fire on its own target-delivered copy, Seismic Stomp's bleed), the extra damage (Point Blank, Coup de Grace), Blade
# and Barrel's marker ability, Fan the Hammer's power, gate, spell, slow time, marker and fever
PISTOL_RECORDS = ('pistolhit', 'pistolfire', 'bonusdmg', 'bonusdmgme', 'bbab', 'bbme',
                  'fanpower', 'fangate', 'fanspell', 'fanslowme', 'fanme', 'fanfever')
PISTOL_FIRE_SRC = os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', 'EnchFireDamageFFContact - 04605A_Skyrim.esm.yaml')


def pistol_perk(nid, p, glory):
    if nid == 'gun9':    # Blade and Barrel: melee attacks x BladeBonus while the DLL's marker ability is on
        return ('Effects:\n- MutagenObjectType: PerkEntryPointModifyValue\n  Priority: 100\n  Conditions:\n  - Conditions:\n'
                '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: HasMagicEffectConditionData\n'
                f"        MagicEffect: {p['bbme']}\n      ComparisonValue: 1\n  EntryPoint: ModAttackDamage\n"
                f"  PerkConditionTabCount: 3\n  Modification: Multiply\n  Value: {PISTOL['BladeBonus']}\n")
    if nid == 'gun11':   # Fan the Hammer: the power; the player keeps full speed in its slow time (Seismic Stomp's keyword)
        return ('Effects:\n- MutagenObjectType: PerkAbilityEffect\n  Ability: ' + p['fanpower'] + '\n'
                '- MutagenObjectType: PerkEntryPointModifyValue\n  Conditions:\n  - RunOnTabIndex: 1\n    Conditions:\n'
                '    - MutagenObjectType: ConditionFloat\n      Data:\n        MutagenObjectType: EPMagic_SpellHasKeywordConditionData\n'
                f"        Keyword: {glory['slowkw']}\n      ComparisonValue: 1\n  EntryPoint: ModPlayerMagicSlowdown\n"
                '  PerkConditionTabCount: 2\n  Value: 1\n')
    return ''


def write_pistols(p, nodeperk, write, glory):
    """The pistol branch's records (curator 2026-11-01). Pistols are staves firing the Flintlock Overhaul's shot
    enchantments, so weapon entry points never touch them: ZenProphecyRage.dll casts these on pistol hits."""
    gate = lambda perk: ('  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: HasPerkConditionData\n'
                         '      RunOnType: Reference\n      Reference: 000014:Skyrim.esm\n'
                         f'      Perk: {perk}\n    ComparisonValue: 1\n')
    # Hair Trigger: Elemental Rounds' fire and Bleeding Shot's bleed on pistol hits. The musket hit spell's effects are
    # Touch-delivered (ApplyCombatHitSpell); the DLL casts this one at the target, so both effects are target-delivered:
    # Seismic Stomp's bleed (already a target copy of Bleeding Shot's) and a target copy of EnchFireDamageFFContact
    write('Spells', f"""FormKey: {p['pistolhit']}
EditorID: ZP_Prophecy_HairTrigger_HitSpell
Name:
  TargetLanguage: English
  Value: Hair Trigger
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: {glory['bleedme']}
  Data:
    Magnitude: 10
    Duration: 5
  Conditions:
{gate(nodeperk['gun3'])}- BaseEffect: {p['pistolfire']}
  Data:
    Magnitude: {ELEMENTAL_FIRE}
    Duration: 0
  Conditions:
{gate(nodeperk['gun2'])}""")
    t = open(PISTOL_FIRE_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    for a, b in ((r'^FormKey: .*$', f"FormKey: {p['pistolfire']}"),
                 (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_HairTrigger_FireEffect'),
                 (r'^Version2: .*\n', ''),
                 (r'^Name:\n(?:  .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: Elemental Rounds\n'),
                 (r'^Description:\n(?:  .*\n)+', 'Description:\n  TargetLanguage: English\n  Value: Deals <mag> points of fire damage.\n'),
                 (r'^TargetType: Touch$', 'TargetType: TargetActor'),
                 # cast by the player's instant caster: no Destruction skill, so no Destruction perks or practice
                 (r'^MagicSkill: Destruction\n', ''), (r'^MinimumSkillLevel: .*\n', '')):
        t, n = re.subn(a, b, t, count=1, flags=re.M)
        assert n == 1, f'pistol fire effect: {a}'
    write('MagicEffects', t)
    # Point Blank / Coup de Grace: the DLL sets the magnitude (a fraction of the shot's own damage)
    write('Spells', f"""FormKey: {p['bonusdmg']}
EditorID: ZP_Prophecy_PistolBonusDamage
Name:
  TargetLanguage: English
  Value: Firearms
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: {p['bonusdmgme']}
  Data:
    Magnitude: 1
""")
    write('MagicEffects', f"""FormKey: {p['bonusdmgme']}
EditorID: ZP_Prophecy_PistolBonusDamageEffect
Name:
  TargetLanguage: English
  Value: Firearms
Flags:
- Hostile
- Detrimental
- NoArea
- NoDuration
- HideInUI
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Health
CastType: FireAndForget
TargetType: TargetActor
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: <mag> extra damage.
""")
    # Blade and Barrel: the DLL adds this ability on a pistol hit and removes it on the next melee hit (or after
    # BladeSeconds); gun9's perk entry multiplies attack damage while its effect is on
    write('Spells', f"""FormKey: {p['bbab']}
EditorID: ZP_Prophecy_BladeAndBarrel_Ability
Name:
  TargetLanguage: English
  Value: Blade and Barrel
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
- BaseEffect: {p['bbme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {p['bbme']}
EditorID: ZP_Prophecy_BladeAndBarrel_Effect
Name:
  TargetLanguage: English
  Value: Blade and Barrel
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Recover
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Your next melee hit deals {round((PISTOL['BladeBonus'] - 1) * 100)}% more damage.
""")
    # Fan the Hammer: Wrath of the Lightborn's gate (fever checked once at cast), then the spell: Seismic Stomp's slow
    # time (a copy with its own dispel delay) and the marker the reload script and the DLL look for
    write('Spells', f"""FormKey: {p['fanpower']}
EditorID: ZP_Prophecy_FanTheHammer_Power
Name:
  TargetLanguage: English
  Value: Fan the Hammer
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {p['fangate']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {p['fangate']}
EditorID: ZP_Prophecy_FanTheHammer_Gate
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_WrathGate
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: CloakSpell
      Object: {p['fanspell']}
    - MutagenObjectType: ScriptObjectProperty
      Name: FeverSpell
      Object: {p['fanfever']}
    - MutagenObjectType: ScriptFloatProperty
      Name: MaxFever
      Data: {float(PISTOL['FanFever'])}
    - MutagenObjectType: ScriptStringProperty
      Name: Refusal
      Data: Your Arcane Fever is too high to fan the hammer.
Name:
  TargetLanguage: English
  Value: Fan the Hammer
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- NoMagnitude
- NoArea
- NoDuration
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    write('Spells', f"""FormKey: {p['fanspell']}
EditorID: ZP_Prophecy_FanTheHammer_Spell
Name:
  TargetLanguage: English
  Value: Fan the Hammer
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
- IgnoreResistance
- NoAbsorbOrReflect
CastType: FireAndForget
Effects:
- BaseEffect: {p['fanslowme']}
  Data:
    Magnitude: {PISTOL['FanSlow']}
    Duration: {PISTOL['FanSeconds']}
- BaseEffect: {p['fanme']}
  Data:
    Duration: {PISTOL['FanSeconds']}
""")
    src = glob.glob(os.path.join(ESP, 'MagicEffects', f"* - {glory['slowme'].split(':')[0]}_*"))
    assert len(src) == 1, 'Seismic Stomp slow-time effect not written yet'
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    assert t.count(glory['slowme']) == 2, 'slow-time effect: FormKey + its own no-recast condition'
    t = t.replace(glory['slowme'], p['fanslowme'])
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_FanTheHammer_SlowTimeEffect', t, count=1, flags=re.M)
    t2 = re.sub(r'(Name: ORD_DelayUntilDispel\n      Data: )\S+', lambda m: m.group(1) + str(PISTOL['FanSeconds']), t, count=1)
    assert t2 != t, 'slow-time copy: no ORD_DelayUntilDispel'
    write('MagicEffects', t2)
    write('MagicEffects', f"""FormKey: {p['fanme']}
EditorID: ZP_Prophecy_FanTheHammer_Effect
Name:
  TargetLanguage: English
  Value: Fan the Hammer
Flags:
- NoMagnitude
- NoArea
- Recover
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Your pistols reload at once and every pistol hit ricochets into another enemy for <dur> seconds.
""")
    write('Spells', f"""FormKey: {p['fanfever']}
EditorID: ZP_Prophecy_FanTheHammer_Fever
Name:
  TargetLanguage: English
  Value: Fan the Hammer
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
CastType: FireAndForget
Effects:
- BaseEffect: {FEVER}
  Data:
    Magnitude: {PISTOL['FanFever']}
    Duration: 1
""")


def write_rage(r, nodeperk, write, dragon, flowchain, pistol, stagger, arc, sorc, cent, bleed):
    for k in ARSENAL_ART_RECORDS:
        edid, model = ARSENAL_ARTS[k]
        write('ArtObjects', f"FormKey: {arc[k]}\nEditorID: {edid}\nFormVersion: 44\nObjectBounds:\n  First: -8, -8, -8\n"
                            f"  Second: 8, 8, 8\nModel:\n  File: {model}\nType:\n- MagicHitEffect\n")
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {r['global']}\nEditorID: ZP_Rage\nData: 0\n")
    write('Spells', f"FormKey: {r['vehspell']}\nEditorID: ZP_Prophecy_Vehemence_Spell\nName:\n  TargetLanguage: English\n"
                    "  Value: Vehemence\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Flags:\n- ManualCostCalc\n- IgnoreResistance\n- NoAbsorbOrReflect\nCastType: FireAndForget\n"
                    f"Effects:\n- BaseEffect: {r['vehme']}\n  Data:\n    Duration: {RAGE['VehemenceSeconds']}\n")
    write('MagicEffects', f"""FormKey: {r['vehme']}
EditorID: ZP_Prophecy_Vehemence_Effect
Name:
  TargetLanguage: English
  Value: Vehemence
Flags:
- NoMagnitude
- NoArea
- Recover
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: Your power attacks cost no Stamina and their Rage actions spend no Rage for <dur> seconds.
""")
    write('Spells', f"FormKey: {r['rageab']}\nEditorID: ZP_Prophecy_Rage_Ability\nName:\n  TargetLanguage: English\n"
                    "  Value: Rage\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    f"Type: Ability\nCastType: ConstantEffect\nEffects:\n- BaseEffect: {r['rageabme']}\n  Data: {{}}\n")
    write('MagicEffects', f"""FormKey: {r['rageabme']}
EditorID: ZP_Prophecy_Rage_Effect
Name:
  TargetLanguage: English
  Value: Rage
Flags:
- Recover
- NoDuration
- NoArea
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: ConstantEffect
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: You have <mag> stacks of Rage.
""")
    hexid = lambda fk: fk.split(':')[0]
    cfg = {
        '$comment': 'Generated by src/Prophecy/tools/01-build-trees.py (write_rage) - never hand-edit. FormIDs are local '
                    'to their plugin (hex). See arch-docs/patches/Prophecy.md, Rage.',
        'plugin': MOD, 'actionPlugin': DW,
        'rageGlobal': hexid(r['global']), 'vehemenceSpell': hexid(r['vehspell']), 'vehemenceEffect': hexid(r['vehme']),
        'rageEffect': hexid(r['rageabme']),
        'perks': {'root': hexid(nodeperk['rge1']), 'untempered': hexid(nodeperk['rge8']), 'vehemence': hexid(nodeperk['rge9'])},
        'max': RAGE['Max'], 'maxUntempered': RAGE['MaxUntempered'],
        'fadeAfter': RAGE['FadeAfter'], 'fadeEvery': RAGE['FadeEvery'], 'combatGrace': RAGE['CombatGrace'],
        'sprintGrace': RAGE['SprintGrace'], 'hitDedupe': RAGE['HitDedupe'], 'swingWindow': RAGE['SwingWindow'], 'whiffDelay': RAGE['WhiffDelay'],
        'powerAttackTypes': POWER_ATTACK_TYPES, 'meter': RAGE['Meter'],
        # Dragon's Breath (Martial Arts, 2026-10-28): counted here with the other hit events, Rage or not
        'dragonsBreath': {'perk': hexid(nodeperk['ma6']), 'every': DRAGONS_BREATH['Every'],
                          'spells': [hexid(dragon[f'{e}spell']) for e in DRAGON_ELEMENTS]},   # no fist bursts
        # Hissing Dragon (2026-11-12): the chosen cone once per landed punch (DLL 1.7.0), see COPY_EDITS
        'hissingDragon': {'perk': hexid(nodeperk['ma2']), 'list': hexid(HISSING_LIST)},
        # Ricochet Rounds (Firearms, 2026-10-29): a pistol hit - the Flintlock Overhaul's shot enchantments all carry
        # PMPistolShot, tagged ZP_FlintlockShot - re-casts the same shot from the target at the next enemy
        'ricochet': {'perk': hexid(nodeperk['gun6']), 'chance': RICOCHET['Chance'],
                     'hairTriggerBonus': RICOCHET['HairTriggerBonus'], 'range': RICOCHET['Range'],
                     'cooldown': RICOCHET['Cooldown'], 'keywordPlugin': 'Zenderal - Flintlock Overhaul.esp',
                     'keyword': '00080C'},
        # the pistol branch (Firearms, 2026-11-01): pistol hits as Ricochet's; Hair Trigger's ricochet chance is in
        # 'ricochet' above; the instant
        # reloads are the Flintlock Overhaul's reload script (mod event ZP_FlintlockReload)
        'pistols': {'hairTrigger': hexid(nodeperk['gun7']), 'pointBlank': hexid(nodeperk['gun8']),
                    'bladeBarrel': hexid(nodeperk['gun9']), 'coup': hexid(nodeperk['gun10']),
                    'hitSpell': hexid(pistol['pistolhit']), 'bonusSpell': hexid(pistol['bonusdmg']),
                    'staggerSpell': hexid(stagger), 'bladeAbility': hexid(pistol['bbab']),
                    'fanEffect': hexid(pistol['fanme']),
                    'pointBlankRange': PISTOL['PointBlankRange'], 'pointBlankBonus': PISTOL['PointBlankBonus'],
                    'coupBonus': PISTOL['CoupBonus'], 'coupHealth': PISTOL['CoupHealth'],
                    'bladeSeconds': PISTOL['BladeSeconds'],
                    # 1.73.0 (2027-01-01): the Marksman curve on every pistol shot; the bleed effect, read back for the log
                    'marksmanMax': PISTOL['MarksmanMax'], 'marksmanPower': PISTOL['MarksmanPower'],
                    'bleedEffect': hexid(bleed[1])},
        # muskets (DLL 1.73.0, 2027-01-01): Bleeding Shot's bleed cast on the musket hit event (the gun hit spell's Papyrus
        # relay never showed in game); Elemental Rounds is only logged with each hit
        'muskets': {'bleedingShot': hexid(nodeperk['gun3']), 'elementalRounds': hexid(nodeperk['gun2']),
                    'bleedSpell': hexid(bleed[0]),
                    # 1.74.0 (20:30): Elemental Rounds' armor strip, cast on the musket hit with the talent owned
                    'sunderSpell': f'{ELEMENTAL_SUNDER_FIRST_ID + 1:06X}'},
        # Arcane Arsenal's elemental arrows (2026-11-02): the chosen element's art (global 1-3: fire, frost, lightning)
        # on the arrowhead while a bow's arrow is nocked (BowAttached/BowDrawn) and on the player's arrows in flight
        'arsenal': {'perk': hexid(nodeperk['arc1']), 'global': hexid(arc['arglob']),
                    'arts': [hexid(arc[k]) for k in ARSENAL_ART_RECORDS], 'scale': ARSENAL_ART_SCALE},
        # Orbit Ward's shield (Sorcery, 2026-11-14): while its effect is on the player, each of the next Hits
        # weapon / arrow / claw hits loses Fraction of its damage (DLL 1.8.0, hit-processing detour), then it is dispelled
        'orbitWard': {'effect': hexid(sorc['wardshieldme']), 'hits': ORBIT_SHIELD['Hits'], 'fraction': ORBIT_SHIELD['Fraction']},
        # Firearms' graph flags (2026-11-16, DLL 1.13.0): see GRAPH_FLAGS
        'graphFlags': [{'variable': var, 'perk': hexid(nodeperk[nid]), 'enderalPlugin': 'Skyrim.esm', 'enderalPerk': ep}
                       for var, nid, ep in GRAPH_FLAGS],
        # Second Wind (Glory, 2026-11-20, DLL 1.15.0; moved from Surrounded the same evening, curator): with its perk, no
        # poison-resisted effect changes the player's Stamina
        'poisonStaminaImmunity': {'perk': hexid(nodeperk['glo2'])},
        # Surrounded (Glory, DLL 1.15.1, curator 2026-11-20: "regen the stamina immediately"): paid by the DLL's tick, not
        # the ability's Papyrus OnUpdate (which only logs now)
        'surrounded': {'perk': hexid(nodeperk['glo5']), 'radius': SURROUNDED['Radius'], 'minEnemies': SURROUNDED['MinEnemies'],
                       'perSecond': SURROUNDED['StaminaPerSecond']},
        # Starling Power Armor (Gadgets, 2026-11-15): while armGlobal is 1 (the control script's right-arm power swing),
        # the player's next hit on an enemy casts chainSpell (Dragon's Breath's chain lightning) at it and clears the global
        'centurion': {'armGlobal': hexid(cent['arm']), 'chainSpell': hexid(dragon['Shockspell']),
                      # DLL 1.41.0 (2026-12-11): every melee blow an actor of this race lands casts the shockwave
                      'race': hexid(cent['race']), 'shockwave': hexid(gadget_battery('armwave')),
                      'swingSeconds': CENTURION_MELEE['SwingSeconds']},
        # Arcane Bladestaff (Sorcery, DLL 1.22.0, 2026-12-10): a TK Dodge start (the TKDodge* graph inputs) with the
        # keyworded staff in the right hand and an attunement casts Shatter Step on the player (the list's roll dodges
        # are Dynamic Dodge's clips, not the moveset's $DASd ones)
        'bladestaffDodge': {'keyword': hexid(bladestaff('kw')), 'global': hexid(bladestaff('glob')), 'spell': hexid(bladestaff_dodge('dodge')),
                            'perk': hexid(nodeperk['sor19']),   # 1.35.0: the shatter, veil, hidden staff and sprint dodge need the Shatter Step talent
                            # 1.33.0: placed damage the staff's casts cannot scale by effectiveness, scaled by the DLL's hook instead
                            'scaledSpells': [{'name': n, 'id': hexid(bladestaff_spell(k))} for n, k in BLADESTAFF_SCALED],
                            # the veil = the moveset's own dodge look since 2026-12-11 (was the plain veil 'veil')
                            'veil': hexid(bladestaff_dodge('mistspell')), 'veilDelay': 0.15, 'veilSeconds': 0.4, 'reformDelay': 0.6, 'events': ['TKDodge'],
                            # 1.38.2 diagnostic (2026-12-11 14:40, recording: the blizzard's storm gone ~6 s after a 30 s cast): the DLL logs
                            # these effects' arrival, every 2 s their elapsed/duration/flags, and their disappearance from the player
                            'watchEffects': [hexid(bladestaff_spell('blizzardhaz')), hexid(bladestaff_spell('blizzardfreeze'))],
                            # DLL 1.23.2: the DLL also lays Shatterveil's shaders on the player itself (ApplyEffectShader): a
                            # hit shader on a magic effect is stripped at load by Glow Be Gone Redone's RemoveActorFX unless
                            # listed in its toml, and the listed ones still showed nothing (curator 2026-12-10)
                            # DLL 1.25.0 (curator 2026-12-10 13:55, after Shatterveil's dash dodge 'lost all motion'): the TK roll
                            # stays; at its start the player is veiled (1 s of Enderal's Invisibility, no shader) under the attuned
                            # element's cloak shader for 1.2 s, and 0.45 s later the element's trail is laid on the ground from
                            # where the roll began to where it ended: 5 placed, scaled, gone after 2.5 s
                            # elements by attunement (global value). The cloaks (Xyn's arts) and the ground trails (wall hazards /
                            # Supernova's burning ground) came and went 2026-12-10/11 (curator: "remove the fire / frost / shock
                            # trails"); the records stay (0xBA7-0xBAD), an entry here with 'cloakArt' / 'trail' brings one back
                            'elements': {'1': {}, '2': {}, '3': {}, '4': {}},
                            # the four stances are the four attunements while the staff is in hand (curator 2026-12-10): F1 High =
                            # Flame, F2 Mid = Frost, F3 Low = Storm, F4 (no stance perk) = Veil (Starlight until 2026-12-11); a change sets the global
                            # if that attunement is learned (the Attune power still works too)
                            'stances': {'plugin': 'Stances - Dynamic Weapon Movesets SE.esp',
                                        'perks': {'042518': 1, '042519': 2, '04251A': 3}, 'none': 0,   # F4 / no stance = melee (curator 2026-12-11)
                                        'attunePerks': {str(i): hexid(nodeperk[k]) for i, k in ((1, 'sor12'), (2, 'sor13'), (3, 'sor14'))}},
                            # wall segments ~200 units wide, laid end to end (DLL: one per trailSpacing of the roll, 2 to trailCount)
                            'cloakSeconds': 1.0, 'hideStaffSeconds': 0.7, 'trailDelay': 0.7, 'trailCount': 8, 'trailSpacing': 90, 'trailSeconds': 3.0,   # overlapping: one line, not patches
                            # curator 2026-12-10: press -> shatter into invisibility -> travel -> shatter again as the body re-forms:
                            # Shatter Step at the press, the veil (1 s of Enderal's Invisibility) veilDelay later, Shatter Step
                            # once more reformDelay after the press, as the veil runs out
                            # DLL 1.23.0: the keyworded staff's 3D is moved onto WEAPON at weaponDraw and back onto its
                            # mesh's Prn node at the sheathe: on Pretty's staff mesh (Prn WeaponStaff, a two-handed record)
                            # the engine left it on the back through every swing (traced 2026-12-10)
                            'holdInHand': True},
        # Twin Effigies (Sorcery, 2026-10-29): Shatterveil's effigies cast the spells the player held when casting it
        # 1.44.0 (2026-12-26): the player's allies join this faction, an ally of itself, and never fight each other
        # and 1.45.0: their stray blows and spells take no Health off each other (curator, same day)
        'allies': {'faction': f'{PLAYER_ALLIES_ID:06X}', 'noDamage': True},
        # 1.46.0 (2026-12-26): these two powers are thrown (THROW): the DLL takes their shoutStart press, ZP_GadgetThrow plays the arm
        'throw': {'powers': [gadget_mines('minepower').split(':')[0], gadget_mines('cryopower').split(':')[0]], **THROW},
        'effigies': {'plugin': SHVL, 'spells': list(EFFIGY_CAST['Spells']), 'faction': EFFIGY_CAST['Faction'],
                     'base': EFFIGY_CAST['Base'], 'castEvery': EFFIGY_CAST['CastEvery'], 'range': EFFIGY_CAST['Range'],
                     'spawnWindow': EFFIGY_CAST['SpawnWindow'], 'castSpell': f'{EFFIGY_CHAIN_ID:06X}',
                     'staff': hexid(bladestaff('weap')),   # 1.36.0: equipped on every effigy; their staff swings cast the moveset's payloads
                     # 1.38.0: Shatterveil builds each effigy on the PLAYER's base (00000007, log 13:23), never on its decoy record, so the
                     # decoy override's package/style/items reach no effigy: the DLL hands each one the follow package and the melee style at runtime
                     'follow': hexid(bladestaff_spark('effigyfollow')), 'style': hexid(effigy_ai('style'))},
        # Prophecy Armor Sets (2026-11-19, DLL 1.14.0): the sets' last tiers that live in the DLL (SET_DLL)
        'sets': {'rage': {'global': hexid(set_count('Rage')), 'pieces': SET_FULL_PIECES.get('Rage', 4),
                          'bonus': SET_DLL['RageBonus']},
                 'firearms': {'global': hexid(set_count('Firearms')), 'pieces': SET_FULL_PIECES.get('Firearms', 4),
                              'ricochetBonus': SET_DLL['RicochetBonus']},
                 'martialArts': {'global': hexid(set_count('MartialArts')), 'pieces': SET_FULL_PIECES.get('MartialArts', 4),
                                 'invokerEvery': SET_DLL['InvokerEvery']}},
        # 1.40.0 (2026-12-11): the retired Sorcery talents come off a save at load, their points refunded (ZP_ProphecyPoints)
        # 1.42.0 (2026-12-11): lightning kills charge the Gadget Battery (its global), Clockwork Thunder's rifle + plugin count as lightning
        'batteryCharge': {'global': hexid(gadget_battery('glob')), 'perKill': LIGHTNING_KILL['PerKill'], 'window': LIGHTNING_KILL['Window'],
                          'perHit': LIGHTNING_HIT['PerHit'], 'hitGap': LIGHTNING_HIT['HitGap'], 'streamGap': LIGHTNING_HIT['StreamGap'],   # 1.43.0
                          'forms': [{'plugin': pl, 'id': fid} for pl, fid in LIGHTNING_KILL['Forms']], 'plugins': LIGHTNING_KILL['Plugins']},
        'retiredTalents': {'points': '000802',
                           'perks': [{'name': nid, 'id': hexid(nodeperk[nid])} for nid in SORC_RETIRED],
                           'spells': [{'name': n, 'plugin': fk.split(':')[1], 'id': hexid(fk)} for n, fk in SORC_RETIRED_SPELLS.values()],
                           'shouts': [{'name': 'Veil Wyrm', 'plugin': WYRM_SHOUT.split(':')[1], 'id': hexid(WYRM_SHOUT)}]},
        'actions': [{'name': nodes_name, 'perk': hexid(nodeperk[nid]), 'trigger': trig,
                     'cost': RAGE['Cost'][nodes_name], 'spells': spells}
                    for nid, (trig, spells) in RAGE_ACTIONS.items()
                    for nodes_name in [next(n[1] for _, _, ns in TREES for n in ns if n[0] == nid)]],
    }
    os.makedirs(os.path.dirname(RAGE_JSON), exist_ok=True)
    with open(RAGE_JSON, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cfg, fh, indent=1)


def perk_powers(esp, perk_fks):
    """(perk index, spell FormKey) for every perk whose PerkAbilityEffect is a Power/LesserPower. AddPerk from a
    script does not hand out power-type abilities (Explosive Tripwire, 2026-10-21), so the menu AddSpells them."""
    idx, spells = [], []
    for k, fk in enumerate(perk_fks):
        t = open(glob.glob(os.path.join(esp, 'Perks', f'* - {fk.split(":")[0]}_*'))[0], encoding='utf-8').read()
        for ab in re.findall(r'MutagenObjectType: PerkAbilityEffect\r?\n(?:  .*\r?\n)*?  Ability: ([^\r\n]+)', t):
            sp = glob.glob(os.path.join(esp, 'Spells', f'* - {ab.split(":")[0]}_*')) if ab.endswith(MOD) else []
            if sp and re.search(r'^Type: (Power|LesserPower|Voice)\s*$', open(sp[0], encoding='utf-8').read(), re.M):
                idx.append(k); spells.append(ab)
    assert len(idx) == len(set(idx)), 'a perk grants more than one power'
    return idx, spells


# Items handed out ONCE per save when a perk is owned (2026-10-22, curator: the turret power was useless until a
# turret was crafted from rare scrap). (perk node, item EditorID); the forge recipe stays for replacements.
# The turret's gift is retired (the Gadget Battery deploys it, 2026-12-11) but keeps its slot: ZP_ProphecyMenu's giftDone is
# saved by position. A None node writes perk index -1, which GiveGifts skips.
GIFTS = [(None, 'ZP_ORD_Smh_DwarvenAutocannon_Misc', 'MiscItems'),
         ('sor11', 'ZP_Prophecy_ArcaneBladestaff', 'Weapons'),    # the Arcane Bladestaff (2026-12-10)
         ('sor20', (WAND_PLUGIN, 0x894), None),
         (None, (MOD, 0xC75), None),                              # RETIRED slot: the Occult orb as a WEAPON (2026-12-31, built and handed out the same morning)
         ('occ1', 'ZP_Prophecy_Soulglass', 'Armors')]                 # Soulglass, the Occult orb, the worn item (2026-12-31): a NEW slot so saves that got the weapon get it                   # Hogwarts in Skyrim's Blue Wand 0_BlueWand (2026-12-30, curator: "the default wand the Sorcery tree grants is the Blue Wand"; the Magic Wand 0x8A0 until then): (plugin, id) of a plugin Prophecy does NOT master, resolved in game by GetFormFromFile (ZP_ProphecyMenu.GiftFile/GiftFormID), see gift_props


def gift_props(esp, perk_index):
    """(GiftPerk ints, GiftItem FormKeys, GiftFile names, GiftFormID ints) for the menu quest; items found by EditorID so v2 can
    call it too. A (plugin, id) tuple is a gift from a plugin Prophecy does not master: GiftItem holds PlayerRef as a filler and
    the menu resolves the item by GetFormFromFile (nothing happens while that plugin is not loaded)."""
    idx, items, files, ids = [], [], [], []
    for nid, edid, folder in GIFTS:
        idx.append(perk_index[nid] if nid else -1)
        if folder is None:
            items.append('000014:Skyrim.esm'); files.append(edid[0]); ids.append(edid[1]); continue
        files.append(''); ids.append(0)
        hit = [p for p in glob.glob(os.path.join(esp, folder, '*.yaml')) if os.path.basename(p).startswith(edid + ' - ')]
        assert len(hit) == 1, f'gift item {edid} not found'
        items.append(re.search(r'^FormKey: (.+?)\s*$', open(hit[0], encoding='utf-8').read(), re.M).group(1))
    return idx, items, files, ids


def cooldown_records(write, edid, name, ids, cooldown):
    """A talent's cooldown: a self spell whose Recover effect lasts `cooldown` s, shown in Active Effects with its
    timer (the shape of the writers' nested spell()/mgef() helpers, as A Willing Sacrifice's cooldown)."""
    write('Spells', f"FormKey: {ids['cdspell']}\nEditorID: {edid}_Cooldown\nName:\n  TargetLanguage: English\n  Value: {name}\n"
                    "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\n"
                    "Description:\n  TargetLanguage: English\n  Value: ''\nFlags:\n- NoAbsorbOrReflect\n"
                    f"CastType: FireAndForget\nEffects:\n- BaseEffect: {ids['cdme']}\n  Data:\n    Duration: {cooldown}\n")
    write('MagicEffects', f"FormKey: {ids['cdme']}\nEditorID: {edid}_CooldownEffect\nName:\n  TargetLanguage: English\n  Value: {name}\n"
                          "Flags:\n- Recover\nArchetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\n"
                          "CastType: FireAndForget\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n"
                          f'Description:\n  TargetLanguage: English\n  Value: "{name} can be used again in <dur> seconds."\n')   # double-quoted: Andrasta's


def add_talent_cooldown(edid, name, power, cooldown, ids, write):
    """The talent's own cooldown (2026-11-05): a self spell whose Recover effect lasts `cooldown` s (shown in Active
    Effects with its timer), and CooldownSpell / CooldownEffect / NotReady on the power effect's script, which refuses
    while the effect is on and casts it when the talent fires. Patches the written effect file."""
    cooldown_records(write, edid, name, ids, cooldown)
    sp = glob.glob(os.path.join(ESP, 'Spells', f'* - {power.split(":")[0]}_*'))[0]
    effect = re.search(r'^- BaseEffect: (.+?)\s*$', open(sp, encoding='utf-8').read(), re.M).group(1)
    mp = glob.glob(os.path.join(ESP, 'MagicEffects', f'* - {effect.split(":")[0]}_*'))[0]
    mt = open(mp, encoding='utf-8').read()
    m = re.search(r'^  - Name: (ZP_WrathGate|ZP_LegionEffect|ZP_ForceOfNatureEffect|ZP_IceShotEffect|ZP_FullMoonEffect|ZP_CastFromFileEffect)\n    Properties:\n', mt, re.M)
    assert m, (edid, 'no cooldown-aware script on the effect')
    assert '      Name: CooldownSpell\n' not in mt, (edid, 'cooldown already set')
    props = (f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CooldownSpell\n      Object: {ids['cdspell']}\n"
             f"    - MutagenObjectType: ScriptObjectProperty\n      Name: CooldownEffect\n      Object: {ids['cdme']}\n"
             f"    - MutagenObjectType: ScriptStringProperty\n      Name: NotReady\n      Data: {name} is not ready yet.\n")
    mt = mt[:m.end()] + props + mt[m.end():]
    open(mp, 'w', encoding='utf-8', newline='\r\n').write(mt)


def convert_powers_to_shouts(shouts, nodeperk, write, extra_powers, entries=None, native_cooldown=False):
    """POWER_SHOUTS: each lesser power becomes the one word of a shout with that cooldown (curator 2026-11-05), the way
    Enderal's own talents and Ice Shot are built (_00E_A1_Firearrow: a Voice spell on a word with RecoveryTime).
    On the written files: the perk loses its PerkAbilityEffect (perk_powers would AddSpell the Voice spell; the menu
    grants the shout instead, and Give() takes the old power back from a save), the power spell becomes Type Voice on
    the voice equip slot, and its effect's fever goes: ZP_WrathGate's FeverSpell dropped + MaxFever 1000 (Wrath, Fan),
    FeverCost 0 (Legion, Force of Nature; their scripts skip the fever at 0). Returns {node: shout FormKey}.
    native_cooldown (the Occult talents): no hidden cooldown spell is wired to the effect; the talent's ZP_CastFromFileEffect keeps
    its own ready time in a GlobalFloat (ReadyAt, game days) instead - 20:45, curator "they all have the same cooldown so if I use one
    i can't use the others". (20:30 tried the word's RecoveryTime as the cooldown on the strength of Enderal's _00E_Game_TalentCooldownSC,
    which saves/restores each shout's voice recovery on equip; in his game the shouts shared the one clock all the same.) The cooldown
    spell/effect records are still written (their FormIDs stay taken) but nothing references them."""
    names = {n[0]: (n[1], n[2]) for _, _, ns in TREES for n in ns}
    grants = {}
    for nid, edid, cooldown, fever in (entries or POWER_SHOUTS):
        # the perk: its power, then no PerkAbilityEffect
        pp = glob.glob(os.path.join(ESP, 'Perks', f'* - {nodeperk[nid].split(":")[0]}_*'))[0]
        pt = open(pp, encoding='utf-8').read()
        m = re.findall(r'- MutagenObjectType: PerkAbilityEffect\n  Ability: ([^\n]+)\n', pt)
        if not m and nid in extra_powers:        # Wrath: the perk never carried it; the menu granted the spell
            power = extra_powers[nid]
        else:
            assert len(m) == 1, (nid, 'perk abilities', m)
            power = m[0]
            pt = pt.replace(f'- MutagenObjectType: PerkAbilityEffect\n  Ability: {power}\n', '', 1)
        pt = re.sub(r'^Effects:\n(?=[A-Za-z]|\Z)', '', pt, flags=re.M)     # a list emptied (Legion's perk only had the power)
        open(pp, 'w', encoding='utf-8', newline='\r\n').write(pt)
        # the power: a Voice spell
        sp = glob.glob(os.path.join(ESP, 'Spells', f'* - {power.split(":")[0]}_*'))[0]
        st = open(sp, encoding='utf-8').read()
        if '\nType: LesserPower\n' in st:
            st = st.replace('\nType: LesserPower\n', '\nType: Voice\n')
        else:                                    # Wrath: a plain spell (no Type line = Spell)
            assert '\nType: ' not in st, (nid, 'spell type')
            st = st.replace('\nCastType: ', '\nType: Voice\nCastType: ', 1)
        st = st.replace('\nEquipmentType: 025BEE:Skyrim.esm\n', '\nEquipmentType: 013F44:Skyrim.esm\n')
        icon = re.search(r'^MenuDisplayObject: (.+?)\s*$', st, re.M).group(1)
        effect = re.search(r'^- BaseEffect: (.+?)\s*$', st, re.M).group(1)
        open(sp, 'w', encoding='utf-8', newline='\r\n').write(st)
        # its effect: no fever
        mp = glob.glob(os.path.join(ESP, 'MagicEffects', f'* - {effect.split(":")[0]}_*'))[0]
        mt = open(mp, encoding='utf-8').read()
        if '      Name: FeverSpell\n' in mt:
            if fever > 0:      # the fever spell's magnitude becomes the cost; refused where that cost would reach 100%
                fs = re.search(r'      Name: FeverSpell\n      Object: ([^\n]+)\n', mt).group(1)
                fp = glob.glob(os.path.join(ESP, 'Spells', f'* - {fs.split(":")[0]}_*'))[0]
                ft, n = re.subn(r'(    Magnitude: )[\d.]+\n', rf'\g<1>{fever}\n', open(fp, encoding='utf-8').read())
                assert n == 1, (nid, 'fever magnitude')
                open(fp, 'w', encoding='utf-8', newline='\r\n').write(ft)
                mt, n = re.subn(r'(      Name: MaxFever\n      Data: )[\d.]+\n', rf'\g<1>{float(100 - fever)}\n', mt)
            else:
                mt, n = re.subn(r'    - MutagenObjectType: ScriptObjectProperty\n      Name: FeverSpell\n      Object: [^\n]+\n', '', mt)
                assert n == 1, (nid, 'FeverSpell')
                mt, n = re.subn(r'(      Name: MaxFever\n      Data: )[\d.]+\n', r'\g<1>1000.0\n', mt)
            assert n == 1, (nid, 'MaxFever')
        elif '      Name: FeverCost\n' in mt:
            mt, n = re.subn(r'(      Name: FeverCost\n      Data: )[\d.]+\n', rf'\g<1>{float(fever)}\n', mt)
            assert n == 1, (nid, 'FeverCost')
        else:
            assert nid in ('glo1', 'dru15'), (nid, 'no fever property found')      # Seismic Stomp, Full Moon never cost fever
        open(mp, 'w', encoding='utf-8', newline='\r\n').write(mt)
        # the word and the shout
        name, text = names[nid]
        desc = text.split(': ', 1)[1] if ': ' in text else text
        desc = desc[:1].upper() + desc[1:]
        write('WordsOfPower', f"FormKey: {shouts[nid]['word']}\nEditorID: {edid}_Word\nName:\n  TargetLanguage: English\n"
                              f"  Value: {name}\nTranslation:\n  TargetLanguage: English\n  Value: {name}\n")
        write('Shouts', f"FormKey: {shouts[nid]['shout']}\nEditorID: {edid}_Shout\nName:\n  TargetLanguage: English\n  Value: {name}\n"
                        f"MenuDisplayObject: {icon}\nDescription:\n  TargetLanguage: English\n  Value: '{desc.replace(chr(39), chr(39) * 2)}'\n"
                        f"WordsOfPower:\n- Word: {shouts[nid]['word']}\n  Spell: {power}\n  RecoveryTime: {SHOUT_RECOVERY}\n")
        if native_cooldown:    # the talent's own ReadyAt global (20:45) is the cooldown; the cooldown spell/effect records stay, unreferenced
            cooldown_records(write, edid, name, shouts[nid], cooldown)
        elif nid != 'glo1':    # Seismic Stomp runs its own cooldown spell already (STOMP_COOLDOWN)
            add_talent_cooldown(edid, name, power, cooldown, shouts[nid], write)
        grants[nid] = shouts[nid]['shout']
    return grants


RESPEC_MSG = 0xB4B     # ZP_ProphecyRespecConfirm, read by ID in ZP_ProphecyMenu: never move it
# Piece counters of the Prophecy armor sets (curator 2026-11-19, src/ProphecySets): Enderal's _00E_ArmorSetScript on
# every set piece writes the number of that set's pieces the player wears into its __Config_SetGlobal. The globals
# live HERE, not in Zenderal - Prophecy Armor Sets.esp (which masters Prophecy), so Prophecy's own records and the
# Prophecy DLLs can test "the set is worn" (GetGlobalValue >= pieces) without a circular master. Fixed IDs, read by
# ID in ZenProphecyRage.dll / ZenProphecyDarkness.dll: never move them. Necromancy's is read by ZP_WillingSacrificeEffect (the Deathbinder, 2026-11-29).
SET_COUNTER_FIRST = 0xB7B
SET_COUNTER_TREES = ('Faith', 'Firearms', 'Gadgets', 'Shadow', 'MartialArts', 'Glory', 'Rage', 'Druidic',
                     'ArcaneArchery', 'Sorcery', 'Necromancy')     # 0xB7B-0xB85
# Twin Effigies' chain lightning (2026-11-20, evLRise: "the clones of Twin Effigies damage yourself with chain
# lightning"): a chain explosion leaps to every actor near the one struck, and the effigies' bolts are cast from the
# effigy, so the player and the other effigy were fair game. The effigies cast this copy of Flow State's chain
# lightning, whose effect lands only on actors hostile to the player. Fixed ID, read by ZenProphecyRage.json.
EFFIGY_CHAIN_ID = 0xB86
# Relentless (2026-12-05, curator: Zen's sword "makes smites 30% stronger"). A perk on the player can't raise Smite's
# damage: the 40-point pillar is a hazard the sky-bolt's script places with PlaceAtMe (no owner), and only the beams are
# RemoteCast blamed on the player (_LIP_LightshaftSkyboltActivatorScript, disassembled). So a silver weapon carrying
# keyword ZP_SmiteEmpowered (Zenderal - Relentless Sword.esp's Relentless, both forms; it masters Prophecy) takes
# faith3's second entry: the same rolls, placing a copy of the whole sky-bolt chain whose pillar and beams hit
# SMITE_EMPOWERED_MULT harder. The copies are made from this run's own records, so they never drift from Smite.
# Fixed IDs: the keyword is read by the sword's plugin, never move it.
SMITE_EMPOWERED_FIRST_ID = 0xB87
SMITE_EMPOWERED_MULT = 1.3
SMITE_EMPOWERED = ('kw', 'hitspell', 'effect', 'explosion', 'activator', 'hazard', 'pillar', 'beams')   # 0xB87-0xB8E
# Andrasta's Owl's cooldown spell + effect (2026-12-07), after the Smite block
OWL_COOLDOWN_FIRST_ID = SMITE_EMPOWERED_FIRST_ID + len(SMITE_EMPOWERED)                                 # 0xB8F-0xB90
OWL_COOLDOWN = ('cdspell', 'cdme')


def owl_cooldown(key):
    return f'{OWL_COOLDOWN_FIRST_ID + OWL_COOLDOWN.index(key):06X}:{MOD}'


# the Starling Power Armor's "destroyed" flag (2026-12-07): 1 once the companion has died, cleared when it is rebuilt for Spare Parts
CENTURION_DESTROYED_ID = OWL_COOLDOWN_FIRST_ID + len(OWL_COOLDOWN)                                     # 0xB91
CENTURION_DESTROYED = f'{CENTURION_DESTROYED_ID:06X}:{MOD}'
# Smite's sunder (2026-12-08, curator: "add to Smites, Reduce enemy armor by 50% and magic resistance by 25% when they
# hit enemies"): a script effect (ZP_SmiteSunderEffect) on the pillar hazard's spell and on the beams' spell - one effect
# each, since an effect's delivery must match its spell's (Touch / Aimed); each names the other so a target under both
# is cut once. Relentless's empowered copies inherit it (write_smite_empowered copies the spells after this runs).
SMITE_SUNDER_FIRST_ID = CENTURION_DESTROYED_ID + 1                                                     # 0xB92-0xB93
SMITE_SUNDER = ('pillar', 'beams')
SMITE_SUNDER_SECONDS = 10


def smite_sunder(key):
    return f'{SMITE_SUNDER_FIRST_ID + SMITE_SUNDER.index(key):06X}:{MOD}'


def write_smite_sunder(write, faith):
    """The two sunder effects, and both Smite damage spells on disk given one each (appended, Duration only: the
    empowered copy's damage-scaling regex counts Magnitude lines). Run before write_smite_empowered."""
    def read(fk):
        h = fk.split(':', 1)[0]
        ps = glob.glob(os.path.join(ESP, '*', f'* - {h}_{MOD}.yaml'))
        assert len(ps) == 1, (fk, ps)
        return os.path.basename(os.path.dirname(ps[0])), open(ps[0], encoding='utf-8').read().replace('\r\n', '\n')

    def field(t, pat, what):
        m = re.search(pat, t, re.M)
        assert m, f'Smite sunder: no {what}'
        return m.group(1)

    _, efft = read(faith['smiteme'])
    expl = field(efft, r'Name: ExplosionRef\n      Object: (.+?)\s*$', 'ExplosionRef on the Smite effect')
    _, explt = read(expl)
    acti = field(explt, r'^PlacedObject: (.+?)\s*$', "PlacedObject on Smite's explosion")
    _, actit = read(acti)
    hazd = field(actit, r'Name: DamageEffect\n      Object: (.+?)\s*$', 'DamageEffect on the sky-bolt')
    beams = field(actit, r'Name: LightshaftSpell\n      Object: (.+?)\s*$', 'LightshaftSpell on the sky-bolt')
    _, hazdt = read(hazd)
    pillar = field(hazdt, r'^Spell: (.+?)\s*$', 'Spell on the pillar hazard')
    for key, spell, target in (('pillar', pillar, 'Touch'), ('beams', beams, 'Aimed')):
        other = smite_sunder('beams' if key == 'pillar' else 'pillar')
        write('MagicEffects', f"""FormKey: {smite_sunder(key)}
EditorID: ZP_Prophecy_SmiteSunder_{key.capitalize()}
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_SmiteSunderEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Other
      Object: {other}
Name:
  TargetLanguage: English
  Value: Sundered
Flags:
- NoMagnitude
- NoArea
- Painless
- HideInUI
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: {target}
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
        ty, st = read(spell)
        assert st.count('- BaseEffect: ') >= 2 and smite_sunder(key) not in st, (spell, 'sunder already there')
        st = st.rstrip('\n') + f'\n- BaseEffect: {smite_sunder(key)}\n  Data:\n    Duration: {SMITE_SUNDER_SECONDS}\n'
        write(ty, st)
    print(f'Smite sunder: 2 effects 0x{SMITE_SUNDER_FIRST_ID:03X}+, armor x0.5 and magic resistance -25 for {SMITE_SUNDER_SECONDS} s on the pillar + beams')


# Twin Effigies fight with spells (2026-12-10, curator: "stop the effigies from using hand to hand combat and give them
# full spell priority"): Shatterveil's decoy base shvl_DecoyBase 000F01 has no combat style and no spells, and its DLL
# dresses each effigy in the player's weapons only, so a caster's effigies boxed between the Rage DLL's 6 s chain
# lightning. Prophecy overrides the base (it masters Shatterveil): a magic-only combat style (Enderal's Phasmalist style
# with the melee, unarmed, ranged and staff equipment scores at 0 and magic at 10, no Dueling) and the effigy bolt
# EFFIGY_CHAIN_ID as an AI spell (ManualCostCalc with no base cost: nothing to pay), so the combat AI casts between the
# DLL's own casts and never closes to punch. The DLL's loop (EffigyTick) is unchanged. After Smite's sunder.
EFFIGY_AI_FIRST_ID = SMITE_SUNDER_FIRST_ID + len(SMITE_SUNDER)                                         # 0xB94
EFFIGY_AI = ('style',)
EFFIGY_BASE = f'000F01:{SHVL}'
EFFIGY_STYLE_SCORES = {'Melee': 10, 'Magic': 2, 'Ranged': 0, 'Shout': 1, 'Unarmed': 0, 'Staff': 0}   # 2026-12-11: melee first, the Arcane Bladestaff in hand (its swings are the storm spells)
# 2026-12-11 (curator: "make them also use shock attuned bladestaffs ... and make the effigies follow the player when not
# fighting"): the decoy base carries the Arcane Bladestaff (the Rage DLL 1.36.0 equips it on every effigy it sees and casts
# the moveset's storm payloads from the effigy's right hand, blamed on the player; the overlay's storm folder plays the
# clips for the decoy base), and a copy of Enderal's Phasmalist apparition follow package minus its conditions
EFFIGY_FOLLOW_SRC = os.path.join(REF, 'base', 'EnderalFS', 'Packages', 'Phasmalist_ApparationFollowPackage - 01E94C_Enderal - Forgotten Stories.esm.yaml')


def effigy_ai(key):
    return f'{EFFIGY_AI_FIRST_ID + EFFIGY_AI.index(key):06X}:{MOD}'


def write_effigy_ai(write):
    """ZP_Prophecy_EffigyMagicStyle + the override of Shatterveil's decoy base carrying it and the effigy bolt."""
    ref = os.path.join(REF, 'mods', 'Shatterveil', 'Npcs', 'shvl_DecoyBase - 000F01_Shatterveil.esp.yaml')
    src = open(ref, encoding='utf-8').read().replace('\r\n', '\n')
    assert src.startswith(f'FormKey: {EFFIGY_BASE}\n'), ref
    assert 'CombatStyle:' not in src and 'ActorEffect:' not in src, 'the decoy base already fights by itself: re-read it'
    scores = ''.join(f'EquipmentScoreMult{k}: {v}\n' for k, v in EFFIGY_STYLE_SCORES.items())
    write('CombatStyles', f"""FormKey: {effigy_ai('style')}
EditorID: ZP_Prophecy_EffigyMagicStyle
Version2: 2
OffensiveMult: 1
DefensiveMult: 0.3
GroupOffensiveMult: 1
{scores}AvoidThreatChance: 0.2
Melee:
  AttackStaggeredMult: 1
  PowerAttackStaggeredMult: 1
  PowerAttackBlockingMult: 1
  BashMult: 1
  BashRecoilMult: 1
  BashAttackMult: 1
  BashPowerAttackMult: 1
  SpecialAttackMult: 0.1
CloseRange:
  CircleMult: 0.3
  FallbackMult: 0.5
  FlankDistance: 0.2
  StalkTime: 0.2
LongRangeStrafeMult: 0.2
Flight:
  HoverChance: 0.33
  DiveBombChance: 1
  GroundAttackChance: 0.5
  HoverTime: 0.5
  GroundAttackTime: 0.5
  PerchAttackChance: 0.5
  PerchAttackTime: 0.5
  FlyingAttackChance: 0.75
""")
    npc, n = re.subn(r'^(Race: .*\n)', lambda m: m.group(1) + f'ActorEffect:\n- {EFFIGY_CHAIN_ID:06X}:{MOD}\n', src, count=1, flags=re.M)
    assert n == 1, 'decoy base: Race line'
    npc, n = re.subn(r'^(Height: .*\n)', lambda m: f"CombatStyle: {effigy_ai('style')}\n" + m.group(1), npc, count=1, flags=re.M)
    assert n == 1, 'decoy base: Height line'
    follow = bladestaff_spark('effigyfollow')
    npc, n = re.subn(r'^(ActorEffect:\n- .*\n)', lambda m: m.group(1) + f"Items:\n- Item:\n    Item: {bladestaff('weap')}\n    Count: 1\n", npc, count=1, flags=re.M)
    assert n == 1, 'decoy base: ActorEffect block'
    npc, n = re.subn(r'^(Class: .*\n)', lambda m: f'Packages:\n- {follow}\n' + m.group(1), npc, count=1, flags=re.M)
    assert n == 1, 'decoy base: Class line'
    write('Npcs', npc)
    pk = open(EFFIGY_FOLLOW_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    pk = re.sub(r'^FormKey: .*$', f'FormKey: {follow}', pk, count=1, flags=re.M)
    pk = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Prophecy_EffigyFollowPlayer', pk, count=1, flags=re.M)
    pk, n = re.subn(r'^Conditions:\n(?:[- ] .*\n)*?(?=DataInputVersion:)', '', pk, count=1, flags=re.M)   # the apparition's Variable01 / teammate gates
    assert n == 1 and pk.count('Conditions:') == 3 and 'GetPlayerTeammate' not in pk, 'effigy follow: conditions'   # the 3 left are the procedure tree's
    write('Packages', pk)
    print(f"Twin Effigies' AI: style 0x{EFFIGY_AI_FIRST_ID:03X} (melee 10, magic 2) + bolt 0x{EFFIGY_CHAIN_ID:03X} + the Arcane Bladestaff + follow package {follow} on {EFFIGY_BASE}")


# ------------------------------------------------------------------------------------------------ Sorcery Bladestaff
# The Arcane Bladestaff (curator 2026-12-10): Sorcery's main talents become Surge101ex's Dragon Age Staff Moveset
# (Nexus 115496) on Shepiao's Ebony Bladestaff (Nexus 94750), both installed as their own MO2 mods with their plugins
# unticked. src/SorceryBladestaff/tools/01 writes the OAR overlay (one user.json per moveset folder, gated on the
# keyword and the attunement global) and the Payload Interpreter ini that maps the clips' $DAS* tags onto Enderal's
# spells, Mana paid per cast through the ini. These records: the staff (a warhammer on Shepiao's mesh BY PATH, never
# copied: the Bladestaff mod must stay installed), its first-person static, its keyword, the attunement global
# (0 none, 1 flame, 2 frost, 3 storm, 4 veil), the lesser power whose message box sets it, and a hidden perk making
# the staff's power attacks cost no Stamina (given by the power's script). Talent gating comes with the tree rewrite.
BLADESTAFF_FIRST_ID = EFFIGY_AI_FIRST_ID + len(EFFIGY_AI)                                             # 0xB95
BLADESTAFF = ('kw', 'weap', 'glob', 'power', 'powerme', 'msg', 'perk', 'stat')                       # 0xB95-0xB9C
# 2026-12-27 (curator: "reduce the melee damage of the Bladestaff for sorcery its still a little strong in the early game"):
# 8 at speed 0.8 out-hit Enderal's Iron Warhammer (12 x 0.6); 5 x 0.8 = the Iron Sword's pace (4 x 1.0). The staff's point
# is its spells; the swing is the delivery
BLADESTAFF_DAMAGE = 5
# Pretty Enderal Armory's Staff of Ice Spikes (Praedyth's 'alteration' concept staff: dark wedge head, blue orb), the
# curator's pick 2026-12-10 over Shepiao's Ebony Bladestaff; referenced by path, never copied (Pretty's loose files)
# ...as our own copies with the root `Prn` on WeaponBack (src/SorceryBladestaff/tools/02: on the staff node a warhammer-type
# weapon stayed on the back while the player swung, first test)
# Shepiao's Elven bladestaff (Bladestaff of Skyrim, Nexus 94750; the MO2 mod stays ticked, its plugin never loads):
# the curator's fallback 2026-12-10 13:15 after Pretty's Staff of Ice Spikes (Prn WeaponStaff) stayed on the back
# through every swing on this record; the DLL's hold-in-hand (1.23.0) is kept and is a no-op on a WeaponBack mesh
BLADESTAFF_MESH = 'Weapons' + chr(92) + 'Bladestaff' + chr(92) + 'Elven.nif'
BLADESTAFF_MESH_1ST = BLADESTAFF_MESH
BLADESTAFF_ELEMENTS = ('Flame', 'Frost', 'Storm')      # global 1..3 = the message box's buttons 0..2 (4 = Starlight, then Veil, both dropped 2026-12-11: F4 = melee)
BLADESTAFF_BOUNDS = ('-6, -69, -2', '6, 64, 2')                       # the Staff of Ice Spikes record's OBND (07C9AC)
BLADESTAFF_NODES_FIRST_ID = BLADESTAFF_FIRST_ID + len(BLADESTAFF)                             # 0xB9D
SORC_LATE_NODES = ('sor11', 'sor12', 'sor13', 'sor14', 'sor15')                            # 0xB9D-0xBA1, in order; append new ones last
BLADESTAFF_DASH_KEY = 118   # F24: Shatterveil's dash-dodge key the DLL presses (SorceryBladestaff tools/01 sets iDashKey)
BLADESTAFF_DODGE_FIRST_ID = BLADESTAFF_NODES_FIRST_ID + len(SORC_LATE_NODES)            # 0xBA2
SORC_LATE_NODES_2 = ('sor16', 'sor17', 'sor18')                                         # 0xBBA-0xBBC (Winter Skin, Storm Call, Lightning Cowl); append new ones last
BLADESTAFF_DODGE = ('dodge', 'shatter', 'glass', 'veil', 'veilfx', 'trailfire', 'trailfrost', 'trailshock', 'trailstar',
                    'cloakfire', 'cloakfrost', 'cloakshock',
                    'spellfire', 'spellfrost', 'spellshock', 'mgeffire', 'mgeffrost', 'mgefshock',
                    'mistshader', 'mistinvis', 'mistlight', 'mistspell',   # 0xBA2-0xBB7
                    'tierveil', 'tierveilme')     # 0xBB8-0xBB9: Veilstep's tier ability for two hours on 2026-12-11, retired
BLADESTAFF_NODES_2_FIRST_ID = BLADESTAFF_DODGE_FIRST_ID + len(BLADESTAFF_DODGE)          # 0xBBA
# the staff's own spell copies (2026-12-11): Winter Skin's blizzard without its camera shake / frost blur / white mist on the caster
BLADESTAFF_SPELLS = ('blizzard', 'blizzardhaz', 'blizzardfreeze', 'blizzardexp',         # 0xBBD-0xBC0
                     'aurafire', 'aurafrost', 'aurashock', 'blizzardhazd', 'blizzardhazspell')   # 0xBC1-0xBC5: the cloaks' aura spells and the blizzard's hazard + its spell, our own so the DLL can scale them by Elementalism
# the staff's damage that is dealt by a record the staff's cast only PLACES (cloak auras, the blizzard's hazard ticks): the Rage
# DLL (1.33.0) scales these spells' hostile value changes from the player by the same Elementalism curve as the casts
BLADESTAFF_SCALED = (('Fire Cloak aura', 'aurafire'), ('Frost Cloak aura', 'aurafrost'), ('Lightning Cowl aura', 'aurashock'),
                     ('Blizzard hazard', 'blizzardhazspell'))
BLADESTAFF_SPELLS_FIRST_ID = BLADESTAFF_NODES_2_FIRST_ID + len(SORC_LATE_NODES_2)          # 0xBBD


def bladestaff_spell(key):
    return f'{BLADESTAFF_SPELLS_FIRST_ID + BLADESTAFF_SPELLS.index(key):06X}:{MOD}'


SORC_LATE_NODES_3 = ('sor19',)                                                           # 0xBC6 (Misty Step, the magical dodge as its own talent off the root; curator 2026-12-11)
SORC_LATE_NODES_4 = ('sor20', 'sor21', 'sor22', 'sor23', 'sor24', 'sor25')               # 0xC6D-0xC72: the Sorcerer's Wand root + 5 talents (2026-12-29); append new ones last
WAND_NODES_FIRST_ID = 0xC6D                                                              # right after Druidcraft's 0xC6B-0xC6C
# The Occult orb (2026-12-31, curator: Necromancy -> Occult, Marvellite's Forbidden Witchcraft (MarVell117, Nexus 204590; the
# curator holds his permission) "to make them fit into our talent tree as abilities / spells", cast through "a floating Crystal
# ball / Orb shrouded in dark flames ... similar to how the Wand works with its combos but no need for much animation";
# "hunger tamed, orb-only, keep both legions"; the look "C" = Skyrim's Sigil Stone, violet). Fixed IDs after the wand block:
# ORB = the orb's keyword, first-person static and weapon (tools/20 builds the mesh from the game's own Sigil Stone; tools/21
# the OAR submod + cast table); then the nodes; then per shout talent its word, shout, cooldown spell + effect, Voice spell +
# effect (ZP_CastFromFileEffect casts the Forbidden Witchcraft spell by FormID in game: FW is NOT a master, as the wand's
# plugin is not); then Soul Offering, the root's lesser power. The strikes (Spear, Soul Reap, Spectral Step) and the four
# directional power attacks are ZenProphecyRage.dll 1.52.0's third cast table, ZenProphecyRage.orb.json (ORB_CASTS), gated on
# these perks. Custody of Souls (hold block) is not yet built; append it to OCCULT_NODES last.
ORB = ('kw', 'stat', 'weap')                                                              # 0xC73-0xC75: the keyword; 'stat' + 'weap' RETIRED 2026-12-31 (the weapon builds), never reused
ORB_FIRST_ID = WAND_NODES_FIRST_ID + len(SORC_LATE_NODES_4)                              # 0xC73
assert OCCULT_NODES == ('occ1', 'occ2', 'occ3', 'occ4', 'occ5', 'occ6', 'occ7', 'occ8', 'occ9', 'occ10')   # 0xC76-0xC7F (defined above weave_stats); append new ones last
OCCULT_NODES_FIRST_ID = ORB_FIRST_ID + len(ORB)                                          # 0xC76
OCCULT_SHOUT_NODES = ('occ6', 'occ7', 'occ8', 'occ9', 'occ10')                           # Marionette, Restless Legion, Death Pact, Procession, The Long Night
OCCULT_SHOUT_RECORDS = ('word', 'shout', 'cdspell', 'cdme', 'power', 'powerme')          # 6 per shout talent: 0xC80-0xC9D
OCCULT_SHOUTS_FIRST_ID = OCCULT_NODES_FIRST_ID + len(OCCULT_NODES)                       # 0xC80
OCCULT_OFFERING = ('power', 'powerme')                                                   # Soul Offering: 0xC9E-0xC9F
ORB_FOCUS = ('ench', 'enchme')                                                           # RETIRED 2026-12-31 (the staff build's enchantment): 0xCA0-0xCA1, never reused
ORB_WORN = ('armor', 'spell', 'spellme', 'art', 'whisper', 'swarmtell', 'bondtell', 'handstell', 'wavetell')   # the worn orb, its hidden left-hand spell + effect, the hand art: 0xCA2-0xCA5; the charge whisper SNDR 0xCA6, the tells: Ravenous Swarm 0xCA7, Cursed Bond 0xCA8, Hands of the Grave 0xCA9, Wave 0xCAA (2026-12-31 evening); then OCCULT_READY 0xCAB-0xCAF, OCCULT_NODES_2 0xCB0-0xCB5 + their abilities 0xCB6-0xCB9; next free 0xCBA
OCCULT_OFFERING_FIRST_ID = OCCULT_SHOUTS_FIRST_ID + len(OCCULT_SHOUT_NODES) * len(OCCULT_SHOUT_RECORDS)
FW_PLUGIN = 'Marvellite - Forbidden Witchcraft.esp'
# node -> (EditorID, the FW spell's object id, cooldown, fever): the shout talents (convert_powers_to_shouts entries + the spell)
OCCULT_SHOUTS = [('occ6', 'ZP_Prophecy_Marionette', 0x889, SHOUT_COOLDOWN, 0),
                 ('occ7', 'ZP_Prophecy_RestlessLegion', 0x88B, SHOUT_COOLDOWN, 0),
                 ('occ8', 'ZP_Prophecy_DeathPact', 0x8D5, SHOUT_COOLDOWN, 0),
                 ('occ9', 'ZP_Prophecy_ProcessionOfTheDead', 0x8D7, SHOUT_COOLDOWN, 0),
                 ('occ10', 'ZP_Prophecy_TheLongNight', 0x8DB, LONG_COOLDOWN, LONG_FEVER)]
OCCULT_OFFERING_SPELL = 0x901                                                            # MVL_FW_Ofrenda, Soul Offering
# the orb's cast table: payload tag -> (FW spell id, Mana, gating node). Spear/Reap/Step with the root; the directions each their talent
ORB_FROM_HAND = ('$Spear',)        # orb.json fromHand: unused since Rage 1.60.0 (kept for older DLLs). The hidden spell's ChargeTime 0.85 shows the
                                   # casting bar for a hold (the DLL's hold is 1.0 s, so a release at 1 s always finds the charge complete); a tap
                                   # released before the bar fills throws the Spear at once and the game cancels its own cast.
# 2026-12-31 evening (curator: "keep the spear as the light attack; everything else make a spell you normally select in the magic menu for the
# Right hand, they can only be cast when the Orb is in the left hand"; "make cursed bond be the charged spell for the left hand Orb"; "balance
# the mana cost of all the spells as they all seem a little too strong"): the orb's own casts are the tap (Spear) and the charged hold (Bond);
# ORB_RIGHT_HAND are Forbidden Witchcraft's own spells, granted by ZenProphecyRage.dll while the node is owned, their Mana overridden at
# load (FW's 8/10/12/3 were a fraction of Enderal's: EGO's aimed spells cost 39-85 Mana at the median tier, Firebolt I-VI 17-68)
# 19:50 (curator: "the mana cost is too low ... increase the casting cost of everything else by 50%"; "add a small health cost to the actual
# spells (not the orb light attack)"; "Spectral step ... trigger by sprinting and tapping left hand attack while holding the orb, like it was
# before"): (FW spell id, Mana, Health, node). The Wave's two costs are per second.
ORB_CASTS = {'$Spear': (0x881, 20, 0, 'occ1'), '$CursedBond': (0x88D, 90, 15, 'occ4'), '$SpectralStep': (0x8D3, 15, 0, 'occ11')}   # 20:05: the Step 15 Mana, no Health
ORB_RIGHT_HAND = {'$SoulReap': (0x887, 68, 12, 'occ12'), '$HandsOfTheGrave': (0x883, 83, 14, 'occ2'),
                  '$RavenousSwarm': (0x885, 105, 18, 'occ3'), '$Wave': (0x80A, 18, 3, 'occ5')}
# the Spear's leech (curator: "a small health leech from the damage dealt by the Spear on enemies effected by cursed bond, this should
# compensate the health cost"): the DLL remembers the Bond's victims (the aimed actor + FW's BindRadius round it, for BindTime) and for
# `window` s after a Spear heals the player `share` of every drop in their Health
FW_DAMAGE_KNOBS = [('SpearDamage', '1BB4BC', 15.0), ('PitDamage', '1BB4D4', 14.0), ('SwarmDamage', '1BB4E4', 6.0), ('ReapDamage', '1BB4F0', 35.0),
                   ('MarchDamage', '1BB528', 140.0), ('NightGuardDamage', '1BB554', 12.0)]   # 1.69.0: key, FW 1.0.6 global RVA, shipped ini value
ORB_BOND_LEECH = {'radius': 900, 'seconds': 20, 'share': 0.5, 'window': 2.0}
# 1.72.0 (curator 21:50: "rename this to Eldritch blast and also grant the same bonus synergy we had with Witchbolt"): Reversal Shadow's rule
# (src/ReversalShadow tools/02 WITCHBOLT_BONUS 20): a victim burning with Triumvirate's Witch Bolt takes 20 more from every Blast, flat
ORB_BLAST_BONUS = {'plugin': 'Triumvirate - Mage Archetypes.esp', 'id': '1BEBB6', 'name': 'TVR_Warlock_Balefire_Effect_WitchBolt', 'damage': 20, 'radius': 5000, 'window': 2.0}
assert ORB_CASTS['$Spear'][1:3] == (20, 0) and ORB_CASTS['$CursedBond'][1:3] == (90, 15) and ORB_BLAST_BONUS['damage'] == 20, 'the Soulglass / Cursed Bond card texts quote these numbers (TREES occ1/occ4)'
ORB_MESH = 'meshes' + chr(92) + 'zenderal' + chr(92) + 'prophecy' + chr(92) + 'orb' + chr(92) + 'soulglass.nif'   # tools/20 (src/Prophecy/orb)
# ORB_FLARE (the cast flare: two shells of the stone scaled up for 0.5 s) REMOVED 2026-12-31: curator "why does the Orb expand into a blob on firing? remove that"
ORB_BOUNDS = ('-5, -5, -5', '5, 5, 5')                                                  # the 0.36 stone centred (the inventory model; tools/20 ORB_SCALE)
ORB_HAND_MESH = ORB_MESH[:-4] + '_hand.nif'                                             # tools/20: the same stone seated over the palm in the hand magic node's frame
ORB_HAND_BOUNDS = ('-5, -12, -5', '5, -1, 5')


def orb(key):
    return f'{ORB_FIRST_ID + ORB.index(key):06X}:{MOD}'


def occult_shout(nid, key):
    return f'{OCCULT_SHOUTS_FIRST_ID + OCCULT_SHOUT_NODES.index(nid) * len(OCCULT_SHOUT_RECORDS) + OCCULT_SHOUT_RECORDS.index(key):06X}:{MOD}'


def occult_offering(key):
    return f'{OCCULT_OFFERING_FIRST_ID + OCCULT_OFFERING.index(key):06X}:{MOD}'


ORB_FOCUS_FIRST_ID = OCCULT_OFFERING_FIRST_ID + len(OCCULT_OFFERING)                   # 0xCA0


def orb_focus(key):
    return f'{ORB_FOCUS_FIRST_ID + ORB_FOCUS.index(key):06X}:{MOD}'


ORB_WORN_FIRST_ID = ORB_FOCUS_FIRST_ID + len(ORB_FOCUS)                                 # 0xCA2


def orb_worn(key):
    return f'{ORB_WORN_FIRST_ID + ORB_WORN.index(key):06X}:{MOD}'


# 20:45 (curator: "they all have the same cooldown so if I use one i can't use the others"): each Occult shout talent keeps its own
# ready time in a GlobalFloat (game days; ZP_CastFromFileEffect ReadyAt / CooldownSeconds / TimeScale), independent of the voice
# recovery (3 s again) and of any magic effect: 0xCAB-0xCAF, one per OCCULT_SHOUTS entry; next free 0xCB0
OCCULT_READY_FIRST_ID = ORB_WORN_FIRST_ID + len(ORB_WORN)                               # 0xCAB


def occult_ready(nid):
    return f'{OCCULT_READY_FIRST_ID + [s[0] for s in OCCULT_SHOUTS].index(nid):06X}:{MOD}'


OCCULT_NODES_2_FIRST_ID = OCCULT_READY_FIRST_ID + len(OCCULT_SHOUTS)                     # 0xCB0: occ11, occ12, ost1-4 (perks)
OCCULT_STATAB_FIRST_ID = OCCULT_NODES_2_FIRST_ID + len(OCCULT_NODES_2)                   # 0xCB6: the four stat abilities
# 2027-01-01 (curator: "lets allow user to reforge their wand and Bladestaff to the other models at a blacksmith forge"): the
# Arcane Bladestaff in each of Shepiao's eleven Bladestaff of Skyrim meshes (the mod is ticked; its plugin never loads). One
# STAT (first person) + one WEAP per extra material, copies of 0xB9C/0xB96 with the mesh, name and material keyword swapped
# (Nordic/Stalhrim/Dragonbone carry no material keyword: theirs live in the empty DLC stubs), and a forge recipe (COBJ at
# CraftingSmithingForge 088105) for every ordered pair: eats one staff, gives the other, shown only while the eaten one is
# carried. Free: the staff is worth 0 gold and only a Sorcery root owner has one. The original 0xB96 stays the Elven look.
BLADESTAFF_MODELS = (('Iron', 'Iron.nif', '01E718'), ('Steel', 'Steel.nif', '01E719'), ('Orcish', 'Orcish.nif', '01E71C'),
                     ('Dwarven', 'Dwarven.nif', '01E71A'), ('Glass', 'Glass.nif', '01E71D'), ('Ebony', 'Ebony.nif', '01E71E'),
                     ('Daedric', 'Daedric.nif', '01E71F'), ('Nordic', 'Nordic.nif', None), ('Stalhrim', 'Stahlrim.nif', None),
                     ('Dragonbone', 'Dragonbone.nif', None))
BLADESTAFF_MODELS_FIRST_ID = OCCULT_STATAB_FIRST_ID + 4                                   # 0xCBA: STAT, WEAP per model -> 0xCBA-0xCCD
BLADESTAFF_REFORGE_FIRST_ID = BLADESTAFF_MODELS_FIRST_ID + 2 * len(BLADESTAFF_MODELS)       # 0xCCE: 11 x 10 recipes -> 0xCCE-0xD3B
ELEMENTAL_SUNDER_FIRST_ID = BLADESTAFF_REFORGE_FIRST_ID + (len(BLADESTAFF_MODELS) + 1) * len(BLADESTAFF_MODELS)   # 0xD3C: MGEF, 0xD3D: spell; next free 0xD3E
assert ELEMENTAL_SUNDER_FIRST_ID == 0xD3C, hex(ELEMENTAL_SUNDER_FIRST_ID)


def bladestaff_model(i, kind):
    return f'{BLADESTAFF_MODELS_FIRST_ID + 2 * i + ("stat", "weap").index(kind):06X}:{MOD}'


def bladestaff_reforge(n):
    return f'{BLADESTAFF_REFORGE_FIRST_ID + n:06X}:{MOD}'
BLADESTAFF_NODES_3_FIRST_ID = BLADESTAFF_SPELLS_FIRST_ID + len(BLADESTAFF_SPELLS)         # 0xBC6
# the storm line's summon slot (curator 2026-12-11: "the twin effigies summon for the shock attunement breaks it, change it back
# to a storm atronach"): Enderal has no storm atronach summon, but its Soil Elemental IS the storm atronach (AtronachStormRace,
# SkinAtronachStorm, AbStormAtronach's shock cloak, the atronach's own lightning spells), so the slot casts a copy of the
# Fire Elemental summon (EGO's winning spell + effect) whose creature is a copy of EGO's summonable Soil Elemental named
# Storm Atronach, on the base game's two storm-atronach lightning spells (EGO's own is in a plugin Prophecy does not master)
BLADESTAFF_SPELLS_2 = ('stormsummon', 'stormsummonme', 'stormatronach')                  # 0xBC7-0xBC9 RETIRED, never reuse: a Storm Atronach
BLADESTAFF_SPELLS_2_FIRST_ID = BLADESTAFF_NODES_3_FIRST_ID + len(SORC_LATE_NODES_3)       # summon held the slot for 20 minutes on 2026-12-11 (the curator: Twin Effigies back)
# the storm bolts (2026-12-11, curator: "shock attunement doesn't work properly ... nothing casts while spamming light attacks"):
# every cast of a Blazing Spark (_18E/_28E/_48E_SpellBlazingSpark_NPC, all on ShockDamageFFAimed 01CEA8 -> beam ShockBoltAim
# 058E9C) launched NO projectile from the right-hand caster (log: player projectiles 1 -> 1, in every log since 1.23.0), while
# Chain Lightning (ShockDamageFFAimedArea -> ShockBoltAimChain 0A9D92, a record identical but for its explosion) and the Storm
# Call bolt launched every time. No plugin overrides either record; the cause is not in the data. Copies: the effect on the
# chain's beam, the three spells on the copy. EFFIGY follow: the effigies' follow-the-player package (write_effigy_ai)
BLADESTAFF_SPARKS = ('sparkme', 'spark1', 'spark2', 'spark5', 'effigyfollow')             # 0xBCA-0xBCE; then the Gadget Battery (GADGET_BATTERY_RECORDS)
BLADESTAFF_SPARKS_FIRST_ID = BLADESTAFF_SPELLS_2_FIRST_ID + len(BLADESTAFF_SPELLS_2)      # 0xBCA
FS_ESM = 'Enderal - Forgotten Stories.esm'


def bladestaff_spark(key):
    return f'{BLADESTAFF_SPARKS_FIRST_ID + BLADESTAFF_SPARKS.index(key):06X}:{MOD}'


# ------------------------------------------------------------------------------------------------ the Gadget Battery
# (curator 2026-12-11) One battery pays for every gadget (BATTERY): ZP_GadgetBattery on its own quest takes each gadget's cost,
# recharges it at once, times the droid's and the armor's uptime and draws the HUD gauge (src/Prophecy/widget/batterycharge.as, tools/11). Explosive Tripwire, Smokescreen and Clockwork
# Turret keep Ordinator's effects, moved onto a deploy spell that a gate effect casts on a full battery; the Utility Droid
# and the Starling Power Armor ask the battery in their own power scripts. Also the droid's two pick-one talents
# (GADGETS_LATE_NODES_3) and their abilities. Fixed IDs after the Bladestaff sparks; append new keys LAST.
GADGET_BATTERY_RECORDS = ('quest', 'glob', 'gatetrip', 'gatesmoke', 'gateturret', 'deploytrip', 'deploysmoke', 'deployturret',
                          'jugab', 'jugcloak', 'jugcloakdmg', 'silentab', 'silentinvis') + GADGETS_LATE_NODES_3 + (
                          'armwave',)   # 0xBCF-0xBDE (the armor's shockwave 0xBDE, appended later the same day); next free 0xBDF
GADGET_BATTERY_FIRST_ID = BLADESTAFF_SPARKS_FIRST_ID + len(BLADESTAFF_SPARKS)                   # 0xBCF
RIVALS = {'gad8': 'gad9', 'gad9': 'gad8'}     # learn one or the other (ZP_ProphecyMenu.Rival, the v3 window's "excludes"). The Arcane
                                              # Bladestaff and the Sorcerer's Wand were a pair for an hour on 2026-12-29: the curator wants both open
GADGET_PERKS_SHOWN = ('gad1', 'gad2', 'gad3', 'gad4', 'gad7', 'gad10', 'gad11')   # the gauge shows once any of these powers is learned
DUST_EXPLOSION = '0EEFB1:Skyrim.esm'          # _00E_FXDustExplosion: the droid lands in it; a spent gadget comes apart in it
AB_RESIST_DAMAGE, AB_RESIST_SHOCK = '0CAB90:Skyrim.esm', '024318:Skyrim.esm'
CLOAK_SRC = os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', 'AbAtronachCloakShock - 06D51E_Skyrim.esm.yaml')
CLOAK_DAMAGE_MGEF = '10FDD2:Skyrim.esm'       # crShockDamageConcAimed, the Storm Atronach cloak's damage (base 06445D)


def gadget_battery(key):
    return f'{GADGET_BATTERY_FIRST_ID + GADGET_BATTERY_RECORDS.index(key):06X}:{MOD}'


# Landmines + Cryo Grenade (2026-12-11), right after the battery block: 0xBDF-0xBF2; next free 0xBF3. Append new keys LAST.
GADGET_MINES_RECORDS = ('gad10', 'gad11', 'minepower', 'minegate', 'minecharges', 'minethrow', 'minethrowme', 'mineproj', 'mineexp',
                        'mine', 'minelist', 'cryopower', 'cryogate', 'cryothrow', 'cryothrowme', 'cryoproj', 'cryoexp', 'cryoburst',
                        'cryofrz', 'cryofrzme')
GADGET_MINES_FIRST_ID = GADGET_BATTERY_FIRST_ID + len(GADGET_BATTERY_RECORDS)


def gadget_mines(key):
    return f'{GADGET_MINES_FIRST_ID + GADGET_MINES_RECORDS.index(key):06X}:{MOD}'


# The Landmines / Cryo Grenade throw (curator 2026-12-26: "I don't see any throw animation", "it needs to be done even with a weapon
# in hand"): an arm overlay, one clip per throwing hand and per pose the body can be in, picked as the throw starts by
# ZP_Aim.ThrowVariant (ZenProphecyRage.dll 1.46.0). Read by the DLL and by tools/14, which builds one clip per entry.
#  hips:  how far the hips are turned from the crosshair (degrees, + = to the left); a sword stance turns them 60-85 to the
#         right, running sideways under True Directional Movement up to all the way round
#  views: the first-person Spine2 (the arms hang off it) in the camera's frame: right, forward, up, turn. Measured over the 188
#         first-person idles of the list: SIGMA's stances, vanilla's, the muskets, crossbow, greatsword, bow
#  code:  iGPMAAnimationType = code + 100 * (left hand) + 10 * hips index + views index (Helmet Toggle 2 uses 1-12)
THROW = {'code': 7000, 'hips': [-120, -85, -55, -25, 5, 30, 60, 90, 120],
         'views': [[0.0, -5.9, -34.0, 0], [0.0, -5.9, -27.3, 0], [-9.0, 1.0, -39.0, 2], [-0.9, -5.7, -27.1, -23],
                   [0.0, -5.9, -34.0, 21], [-3.0, -5.8, -30.0, -68]]}


# Everyone on the player's side (curator 2026-12-26: "the utility droid and power armor started fighting each other. stop this from
# happening to any allied creatures"): a faction allied with itself, which PlayerFaction is not. ZenProphecyRage.dll 1.44.0 (AllyTick)
# puts every teammate, summon and effigy in it and takes them out when they leave the player's side
PLAYER_ALLIES_ID = 0xBF3
assert PLAYER_ALLIES_ID == GADGET_MINES_FIRST_ID + len(GADGET_MINES_RECORDS), 'ZP_PlayerAllies sits right after the mines block'


def write_player_allies(write):
    fk = f'{PLAYER_ALLIES_ID:06X}:{MOD}'
    write('Factions', f"FormKey: {fk}\nEditorID: ZP_PlayerAllies\nRelations:\n- Target: {fk}\n  Reaction: Ally\nFlags: []\n")


# The gadgets' resistance strips (2026-12-26), right after ZP_PlayerAllies: 0xBF4-0xBF6; and the mine's
# scaled damage (MINES DamagePerLevel) 0xBF7-0xBF8; next free 0xBF9. Append new keys LAST.
GADGET_SUNDER_RECORDS = ('minespell', 'mineme', 'cryome', 'minedmg', 'minedmgme')
GADGET_SUNDER_FIRST_ID = PLAYER_ALLIES_ID + 1
assert GADGET_SUNDER_FIRST_ID == 0xBF4


def gadget_sunder(key):
    return f'{GADGET_SUNDER_FIRST_ID + GADGET_SUNDER_RECORDS.index(key):06X}:{MOD}'


def write_gadget_sunder(write):
    """ZP_Prophecy_Landmine_Sunder(Spell): -SUNDER['MineMagicResist'] Magic Resistance for MineSeconds (Whisper's Soul Rupture
    shape: a Recover + Detrimental ValueModifier on ResistMagic, hostile to the player only), cast by ZP_LandmineScript on
    everyone in the blast; ZP_Prophecy_CryoGrenade_Sunder: the same on ResistShock, an effect of the grenade's freeze spell,
    whose script ZP_CryoSunderEffect also takes half the armor."""
    for key, edid, av, what in (('mineme', 'Landmine', 'ResistMagic', 'Magic'), ('cryome', 'CryoGrenade', 'ResistShock', 'Shock')):
        # the grenade's also halves the armor (ZP_CryoSunderEffect: a percentage, which no value modifier can take)
        vmad = '' if key != 'cryome' else ('VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_CryoSunderEffect\n    Properties:\n'
               f"    - MutagenObjectType: ScriptFloatProperty\n      Name: ArmorFraction\n      Data: {SUNDER['CryoArmor']}\n")
        write('MagicEffects', f"FormKey: {gadget_sunder(key)}\nEditorID: ZP_Prophecy_{edid}_Sunder\n{vmad}Name:\n  TargetLanguage: English\n"
                              f"  Value: {what} Resistance Stripped\nMenuDisplayObject: 0435A5:Skyrim.esm\nFlags:\n- Hostile\n- Recover\n- Detrimental\n- NoArea\n"
                              f"BaseCost: 1\nMagicSkill: Alteration\nArchetype:\n  MutagenObjectType: MagicEffectArchetype\n  ActorValue: {av}\n"
                              "CastType: FireAndForget\nTargetType: TargetActor\nSkillUsageMultiplier: 1\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n"
                              f"Description:\n  TargetLanguage: English\n  Value: {what} resistance reduced by <mag>% for <dur> seconds.\n"
                              "Conditions:\n- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: IsHostileToActorConditionData\n"
                              "    TargetNpc: 000014:Skyrim.esm\n  ComparisonValue: 1\n")
    write('Spells', f"FormKey: {gadget_sunder('minespell')}\nEditorID: ZP_Prophecy_Landmine_SunderSpell\nName:\n  TargetLanguage: English\n  Value: Landmine\n"
                    "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Flags:\n- NoAbsorbOrReflect\nCastType: FireAndForget\nTargetType: TargetActor\nEffects:\n"
                    f"- BaseEffect: {gadget_sunder('mineme')}\n  Data:\n    Magnitude: {SUNDER['MineMagicResist']}\n    Duration: {SUNDER['MineSeconds']}\n")
    # the mine's scaled damage, on top of the blast's own: A Willing Sacrifice's blast effect without its look (no resistance, as
    # the blast), its magnitude set by ZP_LandmineScript before each cast (DamagePerLevel x the player's level; level 1 here)
    write('MagicEffects', f"FormKey: {gadget_sunder('minedmgme')}\nEditorID: ZP_Prophecy_Landmine_DamageEffect\nName:\n  TargetLanguage: English\n"
                          "  Value: Landmine\nMenuDisplayObject: 0435A5:Skyrim.esm\nFlags:\n- Hostile\n- Detrimental\n- NoArea\n- NoDuration\n"
                          "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  ActorValue: Health\nCastType: FireAndForget\nTargetType: TargetActor\n"
                          "DualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: ''\n")
    write('Spells', f"FormKey: {gadget_sunder('minedmg')}\nEditorID: ZP_Prophecy_Landmine_DamageSpell\nName:\n  TargetLanguage: English\n  Value: Landmine\n"
                    "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Flags:\n- NoAbsorbOrReflect\nCastType: FireAndForget\nTargetType: TargetActor\nEffects:\n"
                    f"- BaseEffect: {gadget_sunder('minedmgme')}\n  Data:\n    Magnitude: {MINES['DamagePerLevel']:g}\n")


# ------------------------------------------------------------------------------------------------ Druid: Aspects + Full Moon
# (curator 2026-12-26: "Have the Triumvirate Ravens, Snakes, Snow leopard and a Bear passively come to the players aid when
# fighting in the radius of totems. Ravens target ranged enemies, Snakes attack humanoids and animals, Snow leopard melee
# enemies, Bear Attacks melee enemies. The player has to be in the radius of a Totem, have each of these be Talent nodes you
# pick 'Aspect of the Bear' etc. Keep the Wolf pack nodes, have a new capstone called Full Moon, which summons 3 Werewolves to
# fight for you. Make it have its own cooldown.")
# An Aspect is a constant ability on the player (ZP_AspectEffect): while the player is in combat within ASPECT['Radius'] of one
# of their standing totems (TOTEM_ACTORS, Triumvirate's three totem summons, a FormList) and none of the Aspect's creatures is
# commanded by them, it casts the Aspect's summon spell on the player (a scripted cast ignores the summon limit: The Hunt's
# lesson), and every poll points each creature at the enemy its rule prefers (StartCombat). The creatures are Force of Nature's
# familiar effects again (tame_summon_effect); the bear is our summonable copy of EGO's Brown Bear on Triumvirate's Call Gray
# Wolf effect. Full Moon is a shout talent like the other power shouts (Word + Shout + its own cooldown spell: FULL_MOON_SHOUT
# through convert_powers_to_shouts), whose effect (ZP_FullMoonEffect, Legion of the Damned's pattern) places FULL_MOON['Count']
# werewolves - the Fog Wood's record shape, Enderal's Snow Wolf on Skyrim's WerewolfBeastRace - as teammates for
# FULL_MOON['Seconds'], crumbled by ZP_LegionSkeletonEffect on their own ability. Fixed IDs right after the sunder block.
# They cross 0xC00, where Prophecy v2's sanctum records start (src/ProphecyV2, dormant since 2026-10-25): move v2's block
# before any v2 rebuild. Append new keys LAST.
ASPECT_NODES = {'dru11': 'raven', 'dru12': 'snake', 'dru13': 'leop', 'dru14': 'bear'}
ASPECT_RECORDS = DRUID_LATE_NODES_3 + ('totems',
                                       'ravenab', 'ravenabme', 'ravenspell', 'ravenme1', 'ravenme2',
                                       'snakeab', 'snakeabme', 'snakespell', 'snakeme1', 'snakeme2',
                                       'leopab', 'leopabme', 'leopspell', 'leopme',
                                       'bearab', 'bearabme', 'bearspell', 'bearme', 'bearnpc',
                                       'moonpower', 'moonme', 'moonww', 'moonab', 'moonabme', 'moonlist',
                                       'moonword', 'moonshout', 'mooncd', 'mooncdme')
ASPECT_FIRST_ID = GADGET_SUNDER_FIRST_ID + len(GADGET_SUNDER_RECORDS)
assert ASPECT_FIRST_ID == 0xBF9, hex(ASPECT_FIRST_ID)
FULL_MOON_SHOUT = [('dru15', 'ZP_Prophecy_FullMoon', FULL_MOON['Cooldown'], 0)]
TOTEM_ACTORS = ('3BE79D', '3C89CE', '35E36D')        # TVR_Totem_Actor_CreateWaterTotem / TreeTotem / EarthTotem
# kind (ZP_AspectEffect.Kind), the creature's race (a summon's base is generated, its race is not: The Hunt), its summon
# effects: (key, Triumvirate effect file stem or None for the bear, shown name)
ASPECTS = {'raven': (0, f'00084F:{TRIUMVIRATE}', [('ravenme1', 'TVR_Druid_Primal_Effect_CallRaven - 15460C', 'Raven'),
                                                   ('ravenme2', 'TVR_Druid_Primal_Effect_CallRaven - 15460C', 'Raven')], 'Aspect of the Raven'),
           'snake': (1, f'14520F:{TRIUMVIRATE}', [('snakeme1', 'TVR_Druid_Primal_Effect_CallSnakes - 02A226', 'Rattlesnake'),
                                                   ('snakeme2', 'TVR_Druid_Primal_Effect_CallSnakes - 02A226', 'Rattlesnake')], 'Aspect of the Serpent'),
           'leop': (2, f'000804:{TRIUMVIRATE}', [('leopme', 'TVR_Druid_Primal_Effect_CallSnowLeopard - 168A21', 'Snow Leopard')], 'Aspect of the Cat'),
           'bear': (3, '0131E7:Skyrim.esm', [('bearme', None, 'Brown Bear')], 'Aspect of the Bear')}
BEAR_SRC = os.path.join(REF, 'mods', 'EGO', 'Npcs', '_26E_Braunbaer - 11C3BC_Skyrim.esm.yaml')          # EGO's winning record
SNOW_WOLF_SRC = os.path.join(REF, 'base-2.1.4.4', 'Skyrim', 'Npcs', '_35E_Schneewolf - 15017E_Skyrim.esm.yaml')   # the Fog Wood's werewolf base
WW_RACE, WW_VOICE, WW_STYLE, WW_CLASS, WW_ABILITY = ('0CDD84:Skyrim.esm', '01F2E6:Skyrim.esm', '0A199D:Skyrim.esm',
                                                      '0A1993:Skyrim.esm', '0A1A3E:Skyrim.esm')   # WerewolfBeastRace, CrWerewolfVoice, csWerewolf, EncClassWerewolf, AbWerewolf


def aspect(key):
    return f'{ASPECT_FIRST_ID + ASPECT_RECORDS.index(key):06X}:{MOD}'


def _script_yaml(name, props):
    out = f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {name}\n    Properties:\n'
    for pn, kind, val in props:
        key = 'Object' if kind == 'Object' else 'Data'
        out += f'    - MutagenObjectType: Script{kind}Property\n      Name: {pn}\n      {key}: {val}\n'
    return out


def _mgef_yaml(fk, edid, name, desc, flags, archetype, cast='FireAndForget', vmad='', extra=''):
    return (f'FormKey: {fk}\nEditorID: {edid}\n' + vmad + f"Name:\n  TargetLanguage: English\n  Value: {name}\n" + extra +
            'Flags:\n' + ''.join(f'- {x}\n' for x in flags) + f'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n{archetype}' +
            f'CastType: {cast}\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n'
            f"Description:\n  TargetLanguage: English\n  Value: '{desc}'\n")


def _spell_yaml(fk, edid, name, typ, cast, effects, equip='013F44:Skyrim.esm', extra='', icon=WOLF_ICON):
    t = (f'FormKey: {fk}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
         f'MenuDisplayObject: {icon}\nEquipmentType: {equip}\n' + "Description:\n  TargetLanguage: English\n  Value: ''\n" + extra)
    if typ: t += f'Type: {typ}\n'
    return t + f'CastType: {cast}\nEffects:\n' + effects


def _sub1(t, pat, rep, what):
    t2, k = re.subn(pat, rep, t, count=1, flags=re.M)
    assert k == 1, f'{what}: {pat}'
    return t2


# 2026-12-27: one totem per Aspect (curator: "all spawn on every totem"). TOTEM_ACTORS = Water 3BE79D, Tree 3C89CE, Earth
# 35E36D (TVR_Totem_Actor_Create*Totem); one FLST each, fixed IDs after the Shadow Clone block (the aspects block is
# closed: SHADOW_CLONE_FIRST_ID sits right after it). The shared list 'totems' 0xC00 stays written, unused.
ASPECT_TOTEM_RECORDS = ('totemwater', 'totemtree', 'totemearth',
                        'totemhands',   # 2026-12-27: the totems' hand art, swirling leaves (tools/15 builds the mesh into Patch Collection)
                        'flyraven', 'flyab', 'flyabme')   # 2026-12-27: the ravens fly by script like Andrasta's Owl (ZP_AspectRavenFlightEffect)
TOTEM_HANDS_MESH = 'Zenderal\\Prophecy\\TotemLeafHands.nif'
TOTEM_HANDS_LIGHT = f'19124F:{TRIUMVIRATE}'     # TVR_Verdant_Light_Hand, green (the totems' own 35E37F is conjuration blue)
ASPECT_TOTEM_FIRST_ID = 0xC29
ASPECT_TOTEM = {'raven': 'totemtree', 'snake': 'totemwater', 'leop': 'totemearth', 'bear': 'totemearth'}


def aspect_totem(key):
    return f'{ASPECT_TOTEM_FIRST_ID + ASPECT_TOTEM_RECORDS.index(key):06X}:{MOD}'


# ------------------------------------------------------------------------------------------------ Druidic: Entangle
# (curator 2026-12-27: "lets add another Talent for Druid \"Entangle\" - Vines slow your enemies. Have vines wrap around
# enemies, slowing them by 25% for 5 seconds.") A passive: the perk's constant ability (ZP_EntangleEffect) hears the player's
# weapon hits and spells (PO3) and casts one of four vine spells on the enemy, which differ only in the size of their hit art
# (tools/16 builds the meshes into Patch Collection). The slow is Sting's venom's (Peak Value Modifier on SpeedMult, Recover);
# the shared keyword as its Association keeps two from adding up. Fixed IDs after the totem block. Append new keys LAST.
ENTANGLE_RECORDS = ('dru16', 'vineab', 'vineabme', 'vinekw') + tuple(k + s for s in 'SMWL' for k in ('vinespell', 'vineme', 'vineart'))
ENTANGLE_FIRST_ID = 0xC30
ENTANGLE_ICON = f'27F3AB:{TRIUMVIRATE}'                # Bramble Growth's
ENTANGLE_SIZES = {'S': ('Small', 'VinesSmall', (-27, -29, -6), (28, 29, 48)), 'M': ('Person', 'VinesPerson', (-43, -45, -10), (44, 46, 105)),
                  'W': ('Wide', 'VinesWide', (-68, -72, -9), (70, 72, 66)), 'L': ('Large', 'VinesLarge', (-80, -83, -19), (82, 84, 210))}


def entangle(key):
    return f'{ENTANGLE_FIRST_ID + ENTANGLE_RECORDS.index(key):06X}:{MOD}'


def write_entangle(write):
    write('Keywords', f"FormKey: {entangle('vinekw')}\nEditorID: ZP_Entangled\nColor: '#00000000'\n")
    write('Spells', _spell_yaml(entangle('vineab'), 'ZP_Prophecy_Entangle_Ability', 'Entangle', 'Ability', 'ConstantEffect',
                                f"- BaseEffect: {entangle('vineabme')}\n  Data: {{}}\n", icon=ENTANGLE_ICON))
    write('MagicEffects', _mgef_yaml(entangle('vineabme'), 'ZP_Prophecy_Entangle_AbilityEffect', 'Entangle', '',
                                     ['NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI', 'Painless'], '  Type: Script\n', cast='ConstantEffect',
                                     vmad=_script_yaml('ZP_EntangleEffect', [(ENTANGLE_SIZES[s][1], 'Object', entangle('vinespell' + s)) for s in 'SMWL'] +
                                                       [('Entangled', 'Object', entangle('vinekw'))])))
    write('MagicEffects', _mgef_yaml(tornado('vinepoisonme'), 'ZP_Prophecy_Entangle_Poison', 'Entangled', 'Poisoned for <mag> damage a second over <dur> seconds.',
                                     ['Hostile', 'Detrimental', 'NoArea', 'FXPersist', 'NoRecast'], '  ActorValue: Health\n',
                                     extra=f'MenuDisplayObject: {ENTANGLE_ICON}\nResistValue: PoisonResist\nHitShader: 10CC64:Skyrim.esm\n')   # ChaurusPoisonFXShader
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))
    for s, (stem, _, lo, hi) in ENTANGLE_SIZES.items():
        write('Spells', _spell_yaml(entangle('vinespell' + s), f'ZP_Prophecy_Entangle_{stem}_Spell', 'Entangle', None, 'FireAndForget',
                                    f"- BaseEffect: {entangle('vineme' + s)}\n  Data:\n    Magnitude: {ENTANGLE['Slow']}\n    Duration: {ENTANGLE['Seconds']}\n"
                                    f"- BaseEffect: {tornado('vinepoisonme')}\n  Data:\n    Magnitude: {ENTANGLE['Poison'][0]}\n    Duration: {ENTANGLE['Poison'][1]}\n",
                                    extra='Flags:\n- NoAbsorbOrReflect\n', icon=ENTANGLE_ICON)
              .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))
        write('MagicEffects', _mgef_yaml(entangle('vineme' + s), f'ZP_Prophecy_Entangle_{stem}_Effect', 'Entangled', 'Slowed by <mag>% for <dur> seconds.',
                                         ['Hostile', 'Recover', 'Detrimental', 'NoArea', 'FXPersist'], '  Type: Script\n',   # 19:20: PeakValueMod on SpeedMult never took (curator: "doesn't seem to actually apply"): the engine's own FrostSlowFix trick instead
                                         vmad=_script_yaml('ZP_EntangleSlowEffect', [('Slow', 'Float', float(ENTANGLE['Slow']))]),
                                         extra=f"MenuDisplayObject: {ENTANGLE_ICON}\nKeywords:\n- {entangle('vinekw')}\n")
              .replace('CastType: FireAndForget\n', f"CastType: FireAndForget\nTargetType: TargetActor\nHitEffectArt: {entangle('vineart' + s)}\n", 1))
        write('ArtObjects', f"FormKey: {entangle('vineart' + s)}\nEditorID: ZP_Prophecy_Entangle_{stem}_Vines\nObjectBounds:\n"
                            f"  First: {lo[0]}, {lo[1]}, {lo[2]}\n  Second: {hi[0]}, {hi[1]}, {hi[2]}\n"
                            f"Model:\n  File: Zenderal\\Prophecy\\Entangle{s}.nif\n  Data: 0x020000000000000000000000\nType:\n- MagicCasting\n")


def write_tornado(write):
    """Twister (a cone of gusts) and Tornado (one tracking twister, empowered by the player's fire / frost / shock casts):
    2026-12-27, the curator's split of the old Twister. Gusts and the tornado's blows are physical (DamageResist);
    the tornado's strike spells are cast by the player at each actor in its radius (TargetActor, no projectile: the
    Entangle pattern), so the kills are the player's."""
    icon = AERO_ICON
    marker = '0B79FF:Skyrim.esm'        # FXEmptyActivator
    boss = '090CA9:Skyrim.esm'          # ActorTypeBoss: never thrown
    kw = {'fire': '01CEAD:Skyrim.esm', 'frost': '01CEAE:Skyrim.esm', 'shock': '01CEAF:Skyrim.esm'}            # MagicDamage*
    shader = {'fire': '01B212:Skyrim.esm', 'frost': '01F03A:Skyrim.esm', 'shock': '057C67:Skyrim.esm'}        # Fire/Frost/ShockFXShader

    # the totems' hands, light and casting sounds (curator 17:50: "the hand art should be like the totem spells, there's no
    # casting sound either"): the leaf hands ARTO, Triumvirate's green hand light, the Water Totem effect's sound set
    hands = (f"CastingArt: {aspect_totem('totemhands')}\nCastingLight: {TOTEM_HANDS_LIGHT}\n")
    sounds = ('Sounds:\n- Sound: 03F269:Skyrim.esm\n' + f"- Type: Charge\n  Sound: {tornado('windchargesnd')}\n" + '- Type: Ready\n  Sound: 03C8FA:Skyrim.esm\n'
              f"- Type: Release\n  Sound: {tornado('windsnd')}\n")   # release = the wind (curator's clips)
    write('SoundDescriptors', f"FormKey: {tornado('windsnd')}\nEditorID: ZP_Prophecy_TwisterWindSound\nType: Standard\nCategory: 01A0BD:Skyrim.esm\nSoundFiles:\n"
                              + ''.join(f'- Data\\Sound\\FX\\ZenProphecy\\ZP_TwisterWind{i}.wav\n' for i in range(1, 6))
                              + 'OutputModel: 0B6463:Skyrim.esm\nLoopAndRumble: {}\nPriority: 128\n')
    write('Keywords', f"FormKey: {tornado('windkw')}\nEditorID: ZP_WindMagic\nColor: '#00000000'\n")   # 20:45: on every wind damage effect
    write('SoundDescriptors', f"FormKey: {tornado('windchargesnd')}\nEditorID: ZP_Prophecy_WindChargeLoop\nType: Standard\nCategory: 01A0BD:Skyrim.esm\nSoundFiles:\n"
                              '- Data\\Sound\\FX\\ZenProphecy\\ZP_WindCharge.wav\nOutputModel: 0B6463:Skyrim.esm\nLoopAndRumble:\n  Loop: EnvelopeFast\nPriority: 128\n')   # 20:25: flag flapping under every wind spell's charge, stopped by the release
    write('SoundDescriptors', f"FormKey: {tornado('windloop')}\nEditorID: ZP_Prophecy_TornadoWindLoop\nType: Standard\nCategory: 0172A1:Skyrim.esm\nSoundFiles:\n"
                              '- Data\\Sound\\FX\\ZenProphecy\\ZP_TornadoWindLoop.wav\nOutputModel: 0B6463:Skyrim.esm\nLoopAndRumble:\n  Loop: EnvelopeFast\nPriority: 128\n')   # Aero's StormLPMSD shape

    def self_spell(key, edid, name, cost, me, dur, charge, tier):
        return (_spell_yaml(tornado(key), edid, name, None, 'FireAndForget', f"- BaseEffect: {tornado(me)}\n  Data:\n    Duration: {dur}\n",
                            extra=f'BaseCost: {cost}\nHalfCostPerk: {HALF_COST[tier]}\nFlags:\n- ManualCostCalc\nChargeTime: {charge}\n', icon=icon)
                .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Self\n', 1))

    def on_actor(key, edid, effects):
        return (_spell_yaml(tornado(key), edid, 'Tornado', None, 'FireAndForget', effects, extra='Flags:\n- NoAbsorbOrReflect\n', icon=icon)
                .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))

    def dmg(key, edid, resist, desc, extra='', flags=None, av='Health'):
        extra = extra.replace('Keywords:\n', f"Keywords:\n- {tornado('windkw')}\n", 1) if extra.startswith('Keywords:\n') else f"Keywords:\n- {tornado('windkw')}\n" + extra   # wind: the scaling keyword
        return (_mgef_yaml(tornado(key), edid, 'Tornado', desc, flags or ['Hostile', 'Detrimental', 'NoArea'], f'  ActorValue: {av}\n',
                           extra=f'MenuDisplayObject: {icon}\nResistValue: {resist}\n' + extra)
                .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))

    # --- Twister: the cast effect fans the gusts (ZP_TwisterCastEffect); each gust is a Cone projectile that passes through
    # 19:50 (curator: "Twister doesn't fire where you aim"): Twister IS the aimed gust now, fired by the player's own aim; the
    # marker-fanning cast effect (twme / ZP_TwisterCastEffect, written below) is no longer on any spell
    write('Spells', _spell_yaml(tornado('twspell'), 'ZP_Prophecy_Twister', 'Twister', None, 'FireAndForget',
                                f"- BaseEffect: {tornado('gustme')}\n  Data:\n    Magnitude: {TWISTER_CONE['Damage']}\n    Duration: 1\n"
                                f"- BaseEffect: {tornado('gustkbme')}\n  Data:\n    Duration: 2\n",
                                extra=f"BaseCost: {TWISTER_CONE_COST}\nHalfCostPerk: {HALF_COST['apprentice']}\nFlags:\n- ManualCostCalc\nChargeTime: 0.5\n", icon=icon)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Aimed\n', 1))
    write('MagicEffects', _mgef_yaml(tornado('twme'), 'ZP_Prophecy_TwisterEffect', 'Twister',
                                     "A small twister tears out from you along your aim, throwing back the enemies in its path.",
                                     ['NoMagnitude', 'NoArea', 'Painless'], '  Type: Script\n',   # no HideInUI: a spell whose only effect is hidden never shows in the magic menu (curator 2026-12-27)
                                     vmad=_script_yaml('ZP_TwisterCastEffect', [('Gust', 'Object', tornado('gustspell')), ('Marker', 'Object', marker),
                                                                                 ('Gusts', 'Int', TWISTER_CONE['Gusts']), ('Spread', 'Float', TWISTER_CONE['Spread']),
                                                                                 ('Far', 'Float', float(TWISTER_CONE['Range']))]),
                                     extra=f'MenuDisplayObject: {icon}\nMagicSkill: Destruction\nMinimumSkillLevel: 25\n' + hands)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Self\n', 1).replace('Sounds: []\n', sounds, 1))
    write('Spells', _spell_yaml(tornado('gustspell'), 'ZP_Prophecy_TwisterGust', 'Twister', None, 'FireAndForget',
                                f"- BaseEffect: {tornado('gustme')}\n  Data:\n    Magnitude: {TWISTER_CONE['Damage']}\n    Duration: 1\n"
                                f"- BaseEffect: {tornado('gustkbme')}\n  Data:\n    Duration: 2\n",
                                extra='Flags:\n- NoAbsorbOrReflect\n', icon=icon)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Aimed\n', 1))
    aimed = f"CastType: FireAndForget\nTargetType: Aimed\nProjectile: {tornado('gustproj')}\n"
    write('MagicEffects', _mgef_yaml(tornado('gustme'), 'ZP_Prophecy_TwisterGust_Damage', 'Twister', '<mag> physical damage, thrown back.',
                                     ['Hostile', 'Detrimental', 'NoArea', 'NoRecast'], '  ActorValue: Health\n',
                                     extra=f"MenuDisplayObject: {icon}\nKeywords:\n- {tornado('windkw')}\nMagicSkill: Destruction\nMinimumSkillLevel: 25\nResistValue: DamageResist\n" + hands)   # the spell's shown effect: school, hands, sounds
          .replace('CastType: FireAndForget\n', aimed, 1).replace('Sounds: []\n', sounds, 1).replace('CastingSoundLevel: Silent\n', 'CastingSoundLevel: Normal\n', 1))
    write('MagicEffects', _mgef_yaml(tornado('gustkbme'), 'ZP_Prophecy_TwisterGust_Throw', 'Twister', '',
                                     ['NoMagnitude', 'NoArea', 'HideInUI', 'NoRecast'], '  Type: Script\n',
                                     vmad=_script_yaml('ZP_TwisterGustEffect', [('BossKeyword', 'Object', boss), ('Force', 'Float', TWISTER_CONE['Force'])]))
          .replace('CastType: FireAndForget\n', aimed, 1))
    write('Projectiles', f"FormKey: {tornado('gustproj')}\nEditorID: ZP_Prophecy_TwisterGustProj\nObjectBounds:\n  First: -60, -10, -60\n  Second: 60, 130, 60\n"
                         f"Model:\n  File: {GUST_MESH}\n  Data: 0x020000000000000000000000\nFlags:\n- Supersonic\n- PassThroughSmallTransparent\nType: Cone\n"
                         f"Speed: {TWISTER_CONE['Speed']}\nRange: {TWISTER_CONE['Range']}\nFadeDuration: 0.5\nImpactForce: 2\nConeSpread: 8\n"
                         f"CollisionRadius: 64\nRelaunchInterval: 0.125\nMuzzleFlashModel: ''\nSoundLevel: 1\n")

    # --- Tornado: the effect on the player runs the twister (ZP_TornadoEffect)
    write('Spells', self_spell('tnspell', 'ZP_Prophecy_Tornado', 'Tornado', TORNADO_COST, 'tnme', TORNADO['Seconds'], 1.0, 'expert'))
    props = [('TornadoBase', 'Object', tornado('tnacti')), ('Marker', 'Object', marker), ('Hit', 'Object', tornado('tnhit')),
             ('HitFire', 'Object', tornado('tnfire')), ('HitFrost', 'Object', tornado('tnfrost')), ('HitShock', 'Object', tornado('tnshock')),
             ('LightFire', 'Object', tornado('tnlightf')), ('LightFrost', 'Object', tornado('tnlighti')), ('LightShock', 'Object', tornado('tnlights')),
             ('FireKeyword', 'Object', kw['fire']), ('FrostKeyword', 'Object', kw['frost']), ('ShockKeyword', 'Object', kw['shock']),
             ('BossKeyword', 'Object', boss),
             ('Radius', 'Float', TORNADO['Radius']), ('Speed', 'Float', TORNADO['Speed']), ('SeekRange', 'Float', TORNADO['Seek']),
             ('KnockEvery', 'Float', TORNADO['KnockEvery']), ('Lift', 'Float', TORNADO['Lift']), ('Scale', 'Float', TORNADO['Scale'])]
    write('MagicEffects', _mgef_yaml(tornado('tnme'), 'ZP_Prophecy_TornadoEffect', 'Tornado', 'A great twister hunts your enemies for <dur> seconds.',
                                     ['NoMagnitude', 'NoArea', 'Painless'], '  Type: Script\n', vmad=_script_yaml('ZP_TornadoEffect', props),
                                     extra=f'MenuDisplayObject: {icon}\nMagicSkill: Destruction\nMinimumSkillLevel: 75\n' + hands)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Self\n', 1)
          .replace('Sounds: []\n', sounds.replace(f"Sound: {tornado('windsnd')}", f"Sound: {tornado('tnrelsnd')}"), 1))   # release = the deep whoosh over one wind clip (20:20)
    write('SoundDescriptors', f"FormKey: {tornado('tnrelsnd')}\nEditorID: ZP_Prophecy_TornadoReleaseSound\nType: Standard\nCategory: 01A0BD:Skyrim.esm\nSoundFiles:\n"
                              '- Data\\Sound\\FX\\ZenProphecy\\ZP_TornadoRelease.wav\nOutputModel: 0B6463:Skyrim.esm\nLoopAndRumble: {}\nPriority: 128\n')
    write('Activators', f"FormKey: {tornado('tnacti')}\nEditorID: ZP_Prophecy_Tornado\nObjectBounds:\n  First: -712, -667, -26\n  Second: 712, 667, 3201\n"
                        f"Model:\n  File: Aero\\TornadoHazard.nif\n  Data: 0x020000000000000000000000\nLoopingSound: {tornado('windloop')}\n")   # the curator's wind, looping (17:50: it had none; Aero's roar for one build)
    d, e = TORNADO['Damage'], TORNADO['Element']
    phys = f"- BaseEffect: {tornado('tnhitme')}\n  Data:\n    Magnitude: {d}\n"
    write('Spells', on_actor('tnhit', 'ZP_Prophecy_Tornado_Hit', phys))
    write('MagicEffects', dmg('tnhitme', 'ZP_Prophecy_Tornado_Damage', 'DamageResist', '<mag> physical damage.'))
    write('Spells', on_actor('tnfire', 'ZP_Prophecy_Tornado_HitFire', phys + f"- BaseEffect: {tornado('tnfireme')}\n  Data:\n    Magnitude: {e}\n"
                             f"- BaseEffect: {tornado('tnburnme')}\n  Data:\n    Magnitude: {TORNADO['Burn'][0]}\n    Duration: {TORNADO['Burn'][1]}\n"))
    write('MagicEffects', dmg('tnfireme', 'ZP_Prophecy_Tornado_Fire', 'ResistFire', '<mag> fire damage.', f"Keywords:\n- {kw['fire']}\nHitShader: {shader['fire']}\n"))
    write('MagicEffects', dmg('tnburnme', 'ZP_Prophecy_Tornado_Burn', 'ResistFire', 'Burns for <mag> a second for <dur> seconds.',
                              f"Keywords:\n- {kw['fire']}\nHitShader: {shader['fire']}\n", ['Hostile', 'Detrimental', 'NoArea', 'FXPersist', 'NoRecast']))
    write('Spells', on_actor('tnfrost', 'ZP_Prophecy_Tornado_HitFrost', phys + f"- BaseEffect: {tornado('tnfrostme')}\n  Data:\n    Magnitude: {e}\n"
                             f"- BaseEffect: 0B729F:Skyrim.esm\n  Data:\n    Magnitude: {TORNADO['Slow'][0]}\n    Duration: {TORNADO['Slow'][1]}\n"))   # FrostSlowFFAimed
    write('MagicEffects', dmg('tnfrostme', 'ZP_Prophecy_Tornado_Frost', 'ResistFrost', '<mag> frost damage.', f"Keywords:\n- {kw['frost']}\nHitShader: {shader['frost']}\n"))
    write('Spells', on_actor('tnshock', 'ZP_Prophecy_Tornado_HitShock', phys + f"- BaseEffect: {tornado('tnshockme')}\n  Data:\n    Magnitude: {e}\n"
                             f"- BaseEffect: {tornado('tnmagme')}\n  Data:\n    Magnitude: {e}\n"))
    write('MagicEffects', dmg('tnshockme', 'ZP_Prophecy_Tornado_Shock', 'ResistShock', '<mag> shock damage.', f"Keywords:\n- {kw['shock']}\nHitShader: {shader['shock']}\n"))
    write('MagicEffects', dmg('tnmagme', 'ZP_Prophecy_Tornado_ShockMagicka', 'ResistShock', 'Drains <mag> Mana.', f"Keywords:\n- {kw['shock']}\n", av='Magicka'))
    for key, edid, colour in (('tnlightf', 'ZP_Prophecy_Tornado_LightFire', '#00FF8C32'), ('tnlighti', 'ZP_Prophecy_Tornado_LightFrost', '#0078C8FF'),
                              ('tnlights', 'ZP_Prophecy_Tornado_LightShock', '#00DCC8FF')):
        write('Lights', f"FormKey: {tornado(key)}\nEditorID: {edid}\nObjectBounds:\n  First: -38, -40, -74\n  Second: 38, 40, 48\nTime: -1\nRadius: 700\n"
                        f"Color: '{colour}'\nFlags:\n- Dynamic\n- Flicker\nFalloffExponent: 1\nFOV: 90\nNearClip: 1\nFlickerPeriod: 1\nFadeValue: 2\n")

    # --- Storm Cloud (18:10): Storm Call's own cloud mesh follows the player (ZP_StormCloudEffect), and Storm Call's sky bolt
    # (a Beam from a marker 900 up, blamed on the player) strikes a random hostile within Radius every StrikeEvery seconds
    write('Spells', self_spell('stspell', 'ZP_Prophecy_StormCloud', 'Storm Cloud', STORM_COST, 'stme', STORM['Seconds'], 1.5, 'master'))
    write('MagicEffects', _mgef_yaml(tornado('stme'), 'ZP_Prophecy_StormCloudEffect', 'Storm Cloud', 'A storm cloud follows you for <dur> seconds; its lightning strikes the enemies beneath it.',
                                     ['NoMagnitude', 'NoArea', 'Painless', 'FXPersist'], '  Type: Script\n',   # FXPersist: the cloud art lives the whole 20 s
                                     vmad=_script_yaml('ZP_StormCloudEffect', [('CloudBase', 'Object', tornado('stacti')), ('Marker', 'Object', marker), ('Bolt', 'Object', tornado('stbolt')),
                                                                               ('StrikeLight', 'Object', tornado('tnlights')), ('Radius', 'Float', STORM['Radius']),
                                                                               ('Scale', 'Float', STORM['Scale']), ('StrikeEvery', 'Float', STORM['Every']), ('BoltHeight', 'Float', STORM['Height'])]),
                                     extra=f'MenuDisplayObject: {icon}\nMagicSkill: Destruction\nMinimumSkillLevel: 100\nHitEffectArt: {tornado("stcloudart")}\n' + hands)   # 19:50: the cloud rides the player as hit-effect art (the TranslateTo'd activator lagged and jittered)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Self\n', 1)
          .replace('Sounds: []\n', sounds.replace(f"Sound: {tornado('windsnd')}", f"Sound: {tornado('thundersnd')}"), 1))   # release = the thunderclap, not the wind
    write('SoundDescriptors', f"FormKey: {tornado('thundersnd')}\nEditorID: ZP_Prophecy_StormThunderSound\nType: Standard\nCategory: 01A0BD:Skyrim.esm\nSoundFiles:\n"
                              '- Data\\Sound\\FX\\ZenProphecy\\ZP_StormThunder.wav\nOutputModel: 0B6463:Skyrim.esm\nLoopAndRumble: {}\nPriority: 128\n')
    write('Activators', f"FormKey: {tornado('stacti')}\nEditorID: ZP_Prophecy_StormCloud\nObjectBounds:\n  First: -700, -700, 0\n  Second: 700, 700, 420\n"
                        f"Model:\n  File: Effects\\FXEmptyObject.nif\n  Data: 0x020000000000000000000000\nLoopingSound: 101014:Skyrim.esm\n")   # Storm Call's cloud with its sheets' alpha baked visible (tools/18: PlaceAtMe never plays the hazard's mBegin), Alduin's storm ambience
    write('ArtObjects', f"FormKey: {tornado('stcloudart')}\nEditorID: ZP_Prophecy_StormCloudArt\nObjectBounds:\n  First: -700, -700, 280\n  Second: 700, 700, 460\n"
                        f"Model:\n  File: Zenderal\\Prophecy\\StormCloud.nif\n  Data: 0x020000000000000000000000\nType:\n- MagicHitEffect\n")   # the activator (now FXEmptyObject) only carries the storm's looping sound
    write('Spells', _spell_yaml(tornado('stbolt'), 'ZP_Prophecy_StormBolt', 'Storm Cloud', None, 'FireAndForget',
                                f"- BaseEffect: {tornado('stboltme')}\n  Data:\n    Magnitude: {STORM['Bolt']}\n", extra='Flags:\n- NoAbsorbOrReflect\n', icon=icon)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Aimed\n', 1))
    write('MagicEffects', _mgef_yaml(tornado('stboltme'), 'ZP_Prophecy_StormBolt_Damage', 'Storm Cloud', 'Lightning: <mag> shock damage, and half as much Mana.',   # ShockDamageBoltStormAimed 0E4CB6's shape
                                     ['Hostile', 'Detrimental', 'NoArea', 'FXPersist', 'PowerAffectsMagnitude', 'NoDeathDispel'], '  ActorValue: Health\n  Type: DualValueModifier\n',
                                     extra=f"MenuDisplayObject: {icon}\nKeywords:\n- {kw['shock']}\n- 015C2E:Skyrim.esm\n- {tornado('windkw')}\nResistValue: ResistShock\nTaperWeight: 1\nHitShader: 03BF79:Skyrim.esm\n"
                                           f"TaperCurve: 1\nTaperDuration: 1\nSecondActorValueWeight: 0.5\nProjectile: 0E4CB5:Skyrim.esm\nExplosion: 0EAFE3:Skyrim.esm\nSecondActorValue: Magicka\nImpactData: 025DAB:Skyrim.esm\n")
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: Aimed\n', 1)
          .replace('Sounds: []\n', 'Sounds:\n- Sound: 03F208:Skyrim.esm\n- Type: Charge\n  Sound: 03F20C:Skyrim.esm\n- Type: Ready\n  Sound: 03F1F0:Skyrim.esm\n- Type: Release\n  Sound: 03F206:Skyrim.esm\n', 1))

    # --- Gust (18:45): the line's novice channel spell. A Flame-type stream (tools/19: the spriggan spray's leaves in autumn
    # colours, Unrelenting Force's dirt, rocks and dust spawning along it) deals physical damage a second; a NoRecast script
    # effect rides the target and rolls a stagger every GUST['Every'] s. Balanced on EGO's novice FlameBite (8 Mana/s, 4.6/s).
    write('Spells', _spell_yaml(tornado('gcspell'), 'ZP_Prophecy_Gust', 'Gust', None, 'Concentration',
                                f"- BaseEffect: {tornado('gcme')}\n  Data:\n    Magnitude: {GUST['Damage']}\n    Duration: 1\n- BaseEffect: {tornado('gcstagme')}\n  Data:\n    Duration: 1\n",
                                extra=f"BaseCost: {GUST_COST}\nHalfCostPerk: {HALF_COST['novice']}\nFlags:\n- ManualCostCalc\nChargeTime: 0.75\n", icon=icon)
          .replace('CastType: Concentration\n', 'CastType: Concentration\nTargetType: Aimed\n', 1))
    write('MagicEffects', _mgef_yaml(tornado('gcme'), 'ZP_Prophecy_Gust_Damage', 'Gust', 'A stream of wind and stones deals <mag> physical damage a second.',
                                     ['Hostile', 'Detrimental', 'NoArea', 'FXPersist', 'PowerAffectsMagnitude', 'NoDeathDispel'], '  ActorValue: Health\n', cast='Concentration',
                                     extra=f"MenuDisplayObject: {icon}\nKeywords:\n- 015C2E:Skyrim.esm\n- {tornado('windkw')}\nMagicSkill: Destruction\nResistValue: DamageResist\nTaperWeight: 0.3\nTaperCurve: 2\nTaperDuration: 0.1\n"
                                           f"Projectile: {tornado('gcproj')}\nSkillUsageMultiplier: 1.4\n" + hands)
          .replace('CastType: Concentration\n', 'CastType: Concentration\nTargetType: Aimed\n', 1)
          .replace('CastingSoundLevel: Silent\n', 'CastingSoundLevel: Normal\n', 1)
          .replace('Sounds: []\n', f"Sounds:\n- Sound: 03F269:Skyrim.esm\n- Type: Charge\n  Sound: {tornado('windchargesnd')}\n- Type: ConcentrationCastLoop\n  Sound: {tornado('gcloopsnd')}\n", 1))   # the totems' draw; the curator's wind-and-whoosh looping while held
    write('MagicEffects', _mgef_yaml(tornado('gcstagme'), 'ZP_Prophecy_Gust_Stagger', 'Gust', f"Every {GUST['Every']:.0f} seconds the wind has a {GUST['Chance']}% chance to stagger the enemy.",
                                     ['Hostile', 'Detrimental', 'NoMagnitude', 'NoArea', 'NoRecast', 'Painless', 'HideInUI'], '  Type: Script\n', cast='Concentration',
                                     vmad=_script_yaml('ZP_GustStaggerEffect', [('BossKeyword', 'Object', '090CA9:Skyrim.esm'), ('Every', 'Float', GUST['Every']),
                                                                                ('Chance', 'Float', float(GUST['Chance'])), ('Magnitude', 'Float', GUST['Magnitude'])]),
                                     extra=f'MenuDisplayObject: {icon}\n')
          .replace('CastType: Concentration\n', 'CastType: Concentration\nTargetType: Aimed\n', 1))
    write('Projectiles', f"FormKey: {tornado('gcproj')}\nEditorID: ZP_Prophecy_GustProj\nObjectBounds:\n  First: -8, 0, -8\n  Second: 8, 0, 8\n"   # SprigganConcProjectile 0A852A's shape, no green light
                         f"Model:\n  File: Zenderal\\Prophecy\\GustProjectile.nif\n  Data: 0x020000000000000000000000\nFlags:\n- PassThroughSmallTransparent\nType: Flame\n"
                         f"Speed: 1000\nRange: {GUST['Range']}\nFadeDuration: 2\nImpactForce: 5\nCollisionRadius: 10\nRelaunchInterval: 0.175\nMuzzleFlashModel: ''\nSoundLevel: 1\n")
    write('SoundDescriptors', f"FormKey: {tornado('gcloopsnd')}\nEditorID: ZP_Prophecy_GustWindLoop\nType: Standard\nCategory: 01A0BD:Skyrim.esm\nSoundFiles:\n"
                              '- Data\\Sound\\FX\\ZenProphecy\\ZP_GustWind.wav\nOutputModel: 0B6463:Skyrim.esm\nLoopAndRumble:\n  Loop: EnvelopeFast\nPriority: 128\n')


def write_aspects(write, druid):
    hidden = ['NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI', 'Painless']
    # the raven of the Aspect and of Force of Nature (curator 2026-12-27: "the ravens don't move still, try applying the same
    # logic and tech as you did with Andrastas owl"): Triumvirate's creature never moves on its own in Enderal, so our copy of
    # it carries the flight as an ability. Same race (CreatureRace finds it), look, voice and strike.
    t = open(RAVEN_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    assert 'ActorEffect:' not in t and f'Race: 00084F:{TVR}' in t, 'the raven record changed'
    t = _sub1(t, r'^FormKey: .*$', f"FormKey: {aspect_totem('flyraven')}", 'raven')
    t = _sub1(t, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Aspect_Raven', 'raven')
    t = _sub1(t, r'^(Race: .*)$', f"\\1\nActorEffect:\n- {aspect_totem('flyab')}", 'raven ability')
    t = re.sub(r'^(?:IsCompressed|MajorRecordFlagsRaw): .*\n', '', t, flags=re.M)
    t = re.sub(r'^SkyrimMajorRecordFlags:\n- Compressed\n', '', t, flags=re.M)
    assert f'\nRace: 00084F:{TVR}\nActorEffect:\n- ' in t, 'raven: race and ability lines'
    write('Npcs', t)
    write('Spells', _spell_yaml(aspect_totem('flyab'), 'ZP_Prophecy_Aspect_RavenFlight_Ability', 'Raven', 'Ability', 'ConstantEffect',
                                f"- BaseEffect: {aspect_totem('flyabme')}\n  Data: {{}}\n"))
    write('MagicEffects', _mgef_yaml(aspect_totem('flyabme'), 'ZP_Prophecy_Aspect_RavenFlight_Effect', 'Raven', '', hidden, '  Type: Script\n',
                                     cast='ConstantEffect',
                                     vmad=_script_yaml('ZP_AspectRavenFlightEffect', [('Strike', 'Object', f'163919:{TRIUMVIRATE}')])))   # Go for the Eyes!
    write('FormLists', f"FormKey: {aspect('totems')}\nEditorID: ZP_Prophecy_Aspect_Totems\nItems:\n" +
          ''.join(f'- {x}:{TRIUMVIRATE}\n' for x in TOTEM_ACTORS))
    for key, totem, edid in (('totemwater', TOTEM_ACTORS[0], 'Water'), ('totemtree', TOTEM_ACTORS[1], 'Tree'), ('totemearth', TOTEM_ACTORS[2], 'Earth')):
        write('FormLists', f"FormKey: {aspect_totem(key)}\nEditorID: ZP_Prophecy_Aspect_{edid}Totem\nItems:\n- {totem}:{TRIUMVIRATE}\n")
    # the totems' hand art (curator 2026-12-27: "swirling leaves around the hands"): tools/15's mesh, bounds of the vanilla hand glow
    write('ArtObjects', f"FormKey: {aspect_totem('totemhands')}\nEditorID: ZP_Prophecy_TotemLeafHands\nObjectBounds:\n  First: -26, -26, -11\n  Second: 26, 26, 14\n"
                        f"Model:\n  File: {TOTEM_HANDS_MESH}\n  Data: 0x020000000000000000000000\nType:\n- MagicCasting\n")
    for key, (kind, race, effects, name) in ASPECTS.items():
        stem = {'raven': 'Raven', 'snake': 'Serpent', 'leop': 'SnowLeopard', 'bear': 'Bear'}[key]
        # the constant ability: the perk grants it; its script does everything
        write('Spells', _spell_yaml(aspect(key + 'ab'), f'ZP_Prophecy_Aspect_{stem}_Ability', name, 'Ability', 'ConstantEffect',
                                    f"- BaseEffect: {aspect(key + 'abme')}\n  Data: {{}}\n"))
        write('MagicEffects', _mgef_yaml(aspect(key + 'abme'), f'ZP_Prophecy_Aspect_{stem}_Effect', name, '', hidden, '  Type: Script\n',
                                         cast='ConstantEffect',
                                         vmad=_script_yaml('ZP_AspectEffect', [
                                             ('AspectSpell', 'Object', aspect(key + 'spell')),
                                             ('CreatureRace', 'Object', race),
                                             ('TotemBases', 'Object', aspect_totem(ASPECT_TOTEM[key])),
                                             ('NPCKeyword', 'Object', '013794:Skyrim.esm'),      # ActorTypeNPC
                                             ('AnimalKeyword', 'Object', '013798:Skyrim.esm'),   # ActorTypeAnimal
                                             ('Kind', 'Int', kind),
                                             ('Radius', 'Float', ASPECT['Radius']),
                                             ('PollSeconds', 'Float', ASPECT['Poll']),
                                             ('AspectName', 'String', name)])))
        # the summon spell the script casts on the player: one summon effect per creature, ASPECT['Seconds'] each
        write('Spells', _spell_yaml(aspect(key + 'spell'), f'ZP_Prophecy_Aspect_{stem}_Spell', name, None, 'FireAndForget',
                                    ''.join(f"- BaseEffect: {aspect(k)}\n  Data:\n    Duration: {ASPECT['Seconds']}\n" for k, _, _ in effects),
                                    extra='Flags:\n- ManualCostCalc\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
        for k, base, cname in effects:
            if base is None:          # the bear: Call Gray Wolf's effect on our bear
                t = tame_summon_effect(WOLF_EFFECT, aspect(k), f'ZP_Prophecy_Aspect_{stem}_Summon', cname)
                t = _sub1(t, r'^  Association: 17CE35:Triumvirate - Mage Archetypes\.esp$', f"  Association: {aspect('bearnpc')}", 'bear summon')
                t = _sub1(t, r'^  Value: Concentrate to summon a Gray Wolf.*$', "  Value: ''", 'bear summon text') if 'Concentrate to summon' in t else t
                write('MagicEffects', t)
            else:
                write('MagicEffects', tame_summon_effect(base, aspect(k), f'ZP_Prophecy_Aspect_{stem}_Summon{k[-1] if k[-1].isdigit() else ""}', cname))
    # the bear: EGO's Brown Bear made summonable (a summon's factions, levelled with the player, no loot, no EP script)
    t = open(BEAR_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t = _sub1(t, r'^FormKey: .*$', f"FormKey: {aspect('bearnpc')}", 'bear')
    t = _sub1(t, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_Aspect_BrownBear', 'bear')
    t = _sub1(t, r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', 'bear scripts')
    t = _sub1(t, r'^  Flags:\n  - Respawn\n', '  Flags:\n  - Summonable\n', 'bear flags')
    t = _sub1(t, r'^  Level:\n    MutagenObjectType: NpcLevel\n    Level: 26\n',
              '  Level:\n    MutagenObjectType: PcLevelMult\n    LevelMult: 1\n  CalcMinLevel: 16\n  CalcMaxLevel: 45\n', 'bear level')
    t = _sub1(t, r'^Factions:\n(?:- .*\n|  .*\n)+', 'Factions:\n- Faction: 000013:Skyrim.esm\n  Fluff: 0x000000\n'
                                                       '- Faction: 046E6B:Skyrim.esm\n  Fluff: 0x000000\n', 'bear factions')   # CreatureFaction, Creature__SummonableFaction
    t = _sub1(t, r'^DeathItem: .*\n', '', 'bear loot')
    assert '_00E_EPOnDeath' not in t and 'Respawn' not in t and '  Value: Brown Bear\n' in t and t.count('- Faction:') == 2, 'bear record'
    write('Npcs', t)
    # Full Moon: the power (a Voice spell after convert_powers_to_shouts), its effect, the werewolves' timed ability, their list
    write('Spells', _spell_yaml(aspect('moonpower'), 'ZP_Prophecy_FullMoon_Power', 'Full Moon', 'LesserPower', 'FireAndForget',
                                f"- BaseEffect: {aspect('moonme')}\n  Data:\n    Duration: 6\n", equip='025BEE:Skyrim.esm',
                                extra='Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\n'))
    write('MagicEffects', _mgef_yaml(aspect('moonme'), 'ZP_Prophecy_FullMoon_Effect', 'Full Moon', '',
                                     ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless'], '  Type: Script\n',
                                     vmad=_script_yaml('ZP_FullMoonEffect', [
                                         ('Werewolf', 'Object', aspect('moonww')),
                                         ('Count', 'Int', FULL_MOON['Count']),
                                         ('PackList', 'Object', aspect('moonlist')),
                                         ('SummonArt', 'Object', '107D96:Skyrim.esm'),        # DA07SummonTargetFX (the Legion's portal art)
                                         ('Howl', 'Object', druid['howlmarker']),                # The Hunt's howl marker
                                         ('BaseHealth', 'Float', FULL_MOON['Health']),
                                         ('HealthPerLevel', 'Float', FULL_MOON['HealthPerLevel'])])))
    write('Spells', _spell_yaml(aspect('moonab'), 'ZP_Prophecy_FullMoon_Ability', 'Full Moon', 'Ability', 'ConstantEffect',
                                f"- BaseEffect: {aspect('moonabme')}\n  Data: {{}}\n"))
    write('MagicEffects', _mgef_yaml(aspect('moonabme'), 'ZP_Prophecy_FullMoon_WerewolfEffect', 'Full Moon', '', hidden, '  Type: Script\n',
                                     cast='ConstantEffect',
                                     vmad=_script_yaml('ZP_LegionSkeletonEffect', [('LegionList', 'Object', aspect('moonlist')),
                                                                                   ('LifeSeconds', 'Float', FULL_MOON['Seconds'])])))
    write('FormLists', f"FormKey: {aspect('moonlist')}\nEditorID: ZP_Prophecy_FullMoon_Current\n")
    # the werewolf: the Fog Wood's record shape (Enderal's Snow Wolf with every wolf field replaced by the werewolf race's),
    # levelled with the player, a teammate following the player, no loot
    s = open(SNOW_WOLF_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    s = _sub1(s, r'^FormKey: .*$', f"FormKey: {aspect('moonww')}", 'werewolf')
    s = _sub1(s, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_FullMoon_Werewolf', 'werewolf')
    s = _sub1(s, r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', 'werewolf scripts')
    s = _sub1(s, r'^ObjectBounds:\n  First: .*\n  Second: .*$', 'ObjectBounds:\n  First: -37, -37, 0\n  Second: 37, 37, 135', 'werewolf bounds')
    s = _sub1(s, r'^  Flags:\n  - Respawn\n', '  Flags: []\n', 'werewolf flags')
    s = _sub1(s, r'^  Level:\n    MutagenObjectType: NpcLevel\n    Level: 35\n',
              '  Level:\n    MutagenObjectType: PcLevelMult\n    LevelMult: 1\n  CalcMinLevel: 20\n  CalcMaxLevel: 60\n', 'werewolf level')
    s = _sub1(s, r'^  HealthOffset: 400\n', '', 'werewolf health')          # the script sets each one's Health
    s = _sub1(s, r'^Factions:\n(?:- .*\n|  .*\n)+', f'Factions:\n- Faction: {PLAYER_FACTION}\n  Fluff: 0x000000\n', 'werewolf factions')
    s = _sub1(s, r'^DeathItem: .*\n', '', 'werewolf loot')
    s = _sub1(s, r'^Voice: .*$', f'Voice: {WW_VOICE}', 'werewolf voice')
    s = _sub1(s, r'^Race: .*$', f'Race: {WW_RACE}\nActorEffect:\n- {WW_ABILITY}\n- {aspect("moonab")}', 'werewolf race')
    s = _sub1(s, r'^WornArmor: .*\n', '', 'werewolf skin')                   # the race's
    s = _sub1(s, r'^AttackRace: .*$', f'AttackRace: {WW_RACE}', 'werewolf attack race')
    s = _sub1(s, r'^Attacks:\n(?:- .*\n|  .*\n)+', '', 'werewolf attacks')  # the race carries the werewolf ones
    s = _sub1(s, r'^AIData:\n(?:  .*\n)*', 'AIData:\n  Aggression: Aggressive\n  Confidence: Foolhardy\n  EnergyLevel: 50\n'
                                             '  Responsibility: NoCrime\n  Assistance: HelpsFriendsAndAllies\n', 'werewolf AI')
    s = _sub1(s, r'^Packages:\n(?:- .*\n)+', f'Packages:\n- {FOLLOW_PLAYER}\n', 'werewolf packages')
    s = _sub1(s, r'^Class: .*$', f'Class: {WW_CLASS}', 'werewolf class')
    s = _sub1(s, r'^Name:\n  TargetLanguage: English\n  Values:\n(?:  - .*\n|    .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: Werewolf\n', 'werewolf name')
    s = _sub1(s, r'^CombatStyle: .*$', f'CombatStyle: {WW_STYLE}', 'werewolf style')
    s = _sub1(s, r'^Height: .*$', 'Height: 1.0', 'werewolf height')
    assert 'Schneewolf' not in s and '01320A' not in s and '\n  Values:' not in s and s.count('Packages:') == 1 and s.count('- Faction:') == 1, 'wolf data left in the werewolf'
    write('Npcs', s)


# ------------------------------------------------------------------------------------------------ Shadow: Shadow Clone
# (curator 2026-12-26: "add a 'Shadow Clone' mechanic to Shadow as a Capstone. When you attack from stealth with Nightblade 2
# Shadow Clones also spawn and do the same attack seconds later ... 2 shadowy black mist covered clones of the player also
# Nightblade to the target (if not killed) if the target is killed instantly they replenish half your darkness and disappear.")
# The trigger is an effect of ours on the Nightblade proc 335B4F (which Prophecy owns): TargetActor like the dashes, the same
# full-meter + power-attack gate, plus HasPerk Shadow Clone on the player, Duration CLONE_MARK_SECONDS so its script lives
# through the sequence. ZP_ShadowCloneEffect (on the enemy): a sneaking player only; CLONE['Count'] copies of the player
# (PlaceActorAtMe of the Player base, SureAI's own A Drop in an Ocean copy, dressed in the player's worn gear and weapons)
# behind the player, ghosts in Shadowmere's inky smoke, then one after the other the Rift art + release sound, a MoveTo
# behind the enemy, a power attack and a strike spell blamed on the player (their own swings do nothing: a hidden perk,
# Mod Attack Damage x0). A dead target at the first clone's turn: the clones fade and the mod event ZP_DarknessAdd
# (Darkness DLL 1.7.0) returns CLONE['Refund'] Darkness. Fixed IDs after the aspects block. Append new keys LAST.
SHADOW_CLONE_RECORDS = ('shd8', 'clonemark', 'clonestrike', 'clonestrikeme', 'clonerift', 'clonesnd', 'cloneperk', 'clonenpc',
                        'cloneab', 'cloneabme',   # round 3: the shadow's own ability (linger, death refund)
                        'clonelist',              # round 4 (curator: "only 2 clones can be present at once"): the living shadows
                        'cloneplab', 'cloneplabme')   # 01:00: the perk's ability on the player (ZP_ShadowClonePlayerEffect), the trigger since
SHADOW_CLONE_FIRST_ID = ASPECT_FIRST_ID + len(ASPECT_RECORDS)
assert SHADOW_CLONE_FIRST_ID == 0xC1C, hex(SHADOW_CLONE_FIRST_ID)
CLONE_MARK_SECONDS = 20
CLONE_MIST = f'08A1D9:{TRIUMVIRATE}'       # TVR_Walk_FXS_Shadowform: a black silhouette with a violet edge (Shadow Walk's Shadowform)
CLONE_DAGGER = '0028D2:Skyrim.esm'        # _01E_02_IronDagger
CLONE_SMOKE = '0EBB73:Skyrim.esm'         # FXDragonPriestSmallExplosion: a puff of black smoke, no damage (curator 01:40: they appear and die in one)
CLONE_NPC_SRC = os.path.join(REPO, 'reference', 'base', 'Skyrim', 'Npcs', 'MQ16_SC09_FleeingCivilian - 14859D_Skyrim.esm.yaml')


def shadow_clone(key):
    return f'{SHADOW_CLONE_FIRST_ID + SHADOW_CLONE_RECORDS.index(key):06X}:{MOD}'


def write_shadow_clone(write, sh, nodeperk):
    hidden = ['NoMagnitude', 'NoArea', 'HideInUI', 'Painless']
    # the perk's constant ability on the player (01:00): ZP_ShadowClonePlayerEffect hears the DLL's ZP_ShadowCloneHit
    write('Spells', _spell_yaml(shadow_clone('cloneplab'), 'ZP_Prophecy_ShadowClone_PlayerAbility', 'Shadow Clone', 'Ability', 'ConstantEffect',
                                f"- BaseEffect: {shadow_clone('cloneplabme')}\n  Data: {{}}\n"))
    write('MagicEffects', _mgef_yaml(shadow_clone('cloneplabme'), 'ZP_Prophecy_ShadowClone_PlayerEffect', 'Shadow Clone', '', hidden, '  Type: Script\n',
                                     cast='ConstantEffect',
                                     vmad=_script_yaml('ZP_ShadowClonePlayerEffect', [
                                         ('ShadowBase', 'Object', shadow_clone('clonenpc')),
                                         ('Dagger', 'Object', CLONE_DAGGER),
                                         ('Strike', 'Object', shadow_clone('clonestrike')),
                                         ('Mist', 'Object', CLONE_MIST),
                                         ('Smoke', 'Object', CLONE_SMOKE),
                                         ('Rift', 'Object', shadow_clone('clonerift')),
                                         ('DashSound', 'Object', shadow_clone('clonesnd')),
                                         ('ClonePerk', 'Object', shadow_clone('cloneperk')),
                                         ('CloneList', 'Object', shadow_clone('clonelist')),
                                         ('Count', 'Int', CLONE['Count']),
                                         ('Max', 'Int', CLONE['Max']),
                                         ('DamageMult', 'Float', CLONE['DamageMult']),
                                         ('UnarmedDamage', 'Float', CLONE['Unarmed']),
                                         ('Refund', 'Float', float(CLONE['Refund'])),
                                         ('Health', 'Float', CLONE['Health']),
                                         ('HealthPerLevel', 'Float', CLONE['HealthPerLevel'])])))
    # the proc 335B4F carries no effect of ours any more (the 7th effect of 2026-12-26 was replaced by the DLL's hit event)
    pp = glob.glob(os.path.join(ESP, 'Spells', f'* - {NIGHTBLADE_PROC}_*'))
    assert len(pp) == 1 and 'ZP_Prophecy_ShadowClone' not in open(pp[0], encoding='utf-8').read(), 'the Nightblade proc: no clone effect'
    # the strike: Health damage blamed on the player (Enderal's BlameSpellKeyword: a kill pays EP), magnitude set by the script
    write('Spells', _spell_yaml(shadow_clone('clonestrike'), 'ZP_Prophecy_ShadowClone_Strike', 'Shadow Clone', None, 'FireAndForget',
                                f"- BaseEffect: {shadow_clone('clonestrikeme')}\n  Data:\n    Magnitude: 1\n",
                                extra='Flags:\n- NoAbsorbOrReflect\n', icon='0435A5:Skyrim.esm')
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))
    write('MagicEffects', _mgef_yaml(shadow_clone('clonestrikeme'), 'ZP_Prophecy_ShadowClone_StrikeEffect', 'Shadow Clone', '',
                                     ['Hostile', 'Detrimental', 'NoArea', 'NoDuration'], '  ActorValue: Health\n',
                                     extra='MenuDisplayObject: 0435A5:Skyrim.esm\nKeywords:\n- 05BD16:Skyrim.esm\n- 1076F4:Skyrim.esm\n')
          .replace('Archetype:\n', f'HitShader: {CLONE_MIST}\nArchetype:\n', 1)
          .replace('CastType: FireAndForget\n', 'CastType: FireAndForget\nTargetType: TargetActor\n', 1))
    # the Rift art as a VisualEffect (Papyrus plays RFCTs, not ARTOs), the release sound as a marker (a SNDR cast to Sound is None)
    write('VisualEffects', f"FormKey: {shadow_clone('clonerift')}\nEditorID: ZP_Prophecy_ShadowClone_Rift\nVersion2: 1\n"
                           f"EffectArt: {NIGHTBLADE_DASH_FX['Art']}:{TRIUMVIRATE}\n")
    write('SoundMarkers', f"FormKey: {shadow_clone('clonesnd')}\nEditorID: ZP_Prophecy_ShadowClone_DashSound\n"
                          f"SoundDescriptor: {NIGHTBLADE_DASH_FX['Sound']}:{TRIUMVIRATE}\n")
    # the clones' own swings and spells do nothing: the strike spell is the attack
    write('Perks', f"FormKey: {shadow_clone('cloneperk')}\nEditorID: ZP_Prophecy_ShadowClone_Perk\nSkyrimMajorRecordFlags:\n- NotPlayable\n"
                   "Name:\n  TargetLanguage: English\n  Value: Shadow Clone\n"
                   "Description:\n  TargetLanguage: English\n  Value: A shadow clone's own blows are smoke.\nNumRanks: 1\nHidden: True\nEffects:\n" +
          ''.join(f'- MutagenObjectType: PerkEntryPointModifyValue\n  EntryPoint: {ep}\n  PerkConditionTabCount: {tabs}\n'
                  '  Modification: Multiply\n  Value: 0.0\n' for ep, tabs in (('ModAttackDamage', 3), ('ModSpellMagnitude', 3))))
    # the shadow: a NordRace ghost (SureAI's fleeing civilian's record shape: no template, no head parts = the race's
    # default head, unseen under the silhouette shader), an iron dagger, nothing else; its blows are the perk's x0
    n = open(CLONE_NPC_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    for pat, sub, what in ((r'^FormKey: .*$', f"FormKey: {shadow_clone('clonenpc')}", 'formkey'),
                           (r'^EditorID: .*$', 'EditorID: ZP_Prophecy_ShadowClone_Shadow', 'editorid'),
                           # 2026-12-27 (curator: "the clones are still naked"): SureAI's civilian is on the OLD NordRace 033899, which no
                           # Veilwalker addon renders for (they list 2.1's playable races); the shadow is a 2.1 Half Arazealean 013746
                           (r'^Race: 033899:Skyrim.esm$', 'Race: 013746:Skyrim.esm', 'race'),
                           (r'^  Flags:\n  - Female\n  - IsGhost\n', '', 'ghost flags'),   # round 3: a real actor (killable decoy)
                           (r'^Packages:\n(?:- .*\n)+', '', 'packages'),
                           (r'^Name:\n  TargetLanguage: English\n  Values:\n(?:  - .*\n|    .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: Shadow\n', 'name'),
                           (r'^HairColor: .*\n', '', 'hair colour'),
                           (r'^DefaultOutfit: .*\n', f'Items:\n- Item:\n    Item: {CLONE_DAGGER}\n    Count: 1\n', 'outfit'),
                           (r'^  Mood: Fear\n', '  Mood: Neutral\n  Aggression: Aggressive\n', 'mood'),
                           (r'^Class: ', f"Factions:\n- Faction: {PLAYER_FACTION}\n  Rank: 0\n- Faction: {PLAYER_ALLIES_ID:06X}:{MOD}\n  Rank: 0\n"
                                         f"ActorEffect:\n- {shadow_clone('cloneab')}\nClass: ", 'factions + ability'),
                           (r'^  Confidence: Average\n', '  Confidence: Foolhardy\n', 'confidence')):
        n, k = re.subn(pat, sub, n, count=1, flags=re.M)
        assert k == 1, f'Shadow Clone NPC: {what}'
    assert 'Race: 013746:Skyrim.esm' in n and 'IsGhost' not in n and 'Template' not in n, 'Shadow Clone NPC: shape'
    write('Npcs', n)
    # round 3: the shadow's own ability - Health set at its rise, fades at Linger, an enemy's kill refunds Darkness
    write('Spells', _spell_yaml(shadow_clone('cloneab'), 'ZP_Prophecy_ShadowClone_Ability', 'Shadow Clone', 'Ability', 'ConstantEffect',
                                f"- BaseEffect: {shadow_clone('cloneabme')}\n  Data: {{}}\n"))
    write('MagicEffects', _mgef_yaml(shadow_clone('cloneabme'), 'ZP_Prophecy_ShadowClone_ShadowEffect', 'Shadow Clone', '', hidden, '  Type: Script\n',
                                     cast='ConstantEffect',
                                     vmad=_script_yaml('ZP_ShadowCloneAbilityEffect', [('Mist', 'Object', CLONE_MIST),
                                                                                       ('Smoke', 'Object', CLONE_SMOKE),
                                                                                       ('CloneList', 'Object', shadow_clone('clonelist')),
                                                                                       ('LifeSeconds', 'Float', CLONE['Linger']),
                                                                                       ('DeathRefund', 'Float', float(CLONE['DeathRefund']))])))
    write('FormLists', f"FormKey: {shadow_clone('clonelist')}\nEditorID: ZP_Prophecy_ShadowClone_Current\n")


def check_battery_scripts():
    """The scripts hold some of these numbers and IDs themselves (AutoReadOnly, so a save cannot keep stale ones)."""
    src = os.path.join(PATCH, 'Scripts', 'source')
    bat = open(os.path.join(src, 'ZP_GadgetBattery.psc'), encoding='utf-8').read()
    num = lambda t, name: float(re.search(rf'^\w+ Property {name} = ([\d.x]+) AutoReadOnly', t, re.M).group(1))
    assert num(bat, 'RechargeSeconds') == BATTERY['RechargeSeconds'], 'ZP_GadgetBattery.RechargeSeconds vs BATTERY'
    assert num(bat, 'MaxWires') == BATTERY['MaxWires'] and f'new ObjectReference[{BATTERY["MaxWires"]}]' in bat, 'MaxWires'
    assert num(bat, 'DroidSeconds') == BATTERY['Droid'][1] and num(bat, 'ArmorSeconds') == BATTERY['Armor'][1], 'uptimes'
    for g, i in GADGET_IDS.items():
        k = {'Tripwire': 'kTripwire', 'Smokescreen': 'kSmokescreen', 'Turret': 'kTurret', 'Droid': 'kDroid', 'Armor': 'kArmor', 'Mines': 'kMines', 'Cryo': 'kCryo'}[g]
        assert num(bat, k) == i, (k, i)
    assert f'GetFormFromFile(0x{gadget_battery("quest").split(":")[0]}, "{MOD}")' in bat, 'ZP_GadgetBattery.Get() ID'
    eff = open(os.path.join(src, 'ZP_UtilityDroidEffect.psc'), encoding='utf-8').read()
    for prop, key in (('kJuggernautPerk', 'gad8'), ('kSilentPerk', 'gad9'), ('kJuggernautAbility', 'jugab'), ('kSilentAbility', 'silentab')):
        assert re.search(rf'Int Property {prop} = 0x{gadget_battery(key).split(":")[0]} AutoReadOnly', eff), (prop, key)
    for prop, fid in (('kJuggernautNova', JUG_NOVA_ID), ('kJuggernautChain', EFFIGY_CHAIN_ID)):
        assert re.search(rf'Int Property {prop} = 0x{fid:06X} AutoReadOnly', eff), (prop, hex(fid))
    for prop in ('JuggernautScale', 'JuggernautHealthMult', 'SilentHealMult', 'NovaRadius', 'ChainRange'):
        assert re.search(rf'Float Property {prop} = {DROID_VARIANT[prop]} Auto$', eff, re.M), (prop, DROID_VARIANT[prop])
    for prop in ('NovaEvery', 'ChainEvery', 'VariantHealInterval'):
        assert re.search(rf'Int Property {prop} = {DROID_VARIANT[prop]} Auto$', eff, re.M), (prop, DROID_VARIANT[prop])
    assert DROID_VARIANT['ShockDamage'] == FLOW_NOVA['Damage'], 'the nova and chain records deal FLOW_NOVA Damage'


def write_gadget_mines(write, blast, glory, arc, late):
    """Landmines and the Cryo Grenade (Artificer, curator 2026-12-11), both off Explosive Tripwire (gad10, gad11; MINES, CRYO).
    Each is a lesser power whose only effect is a battery gate (ZP_GadgetGateEffect: 25% of the battery each, usable from 25%)
    casting a Deploy spell = Enderal's Starling Dummy throw chain copied as the Utility Droid copies it (spell -> effect ->
    projectile on our mesh -> landing explosion -> placed activator): the mine activator (ZP_LandmineScript, on Landmine.nif)
    arms itself and watches for enemies; the grenade's explosion is Ice Shot's frost explosion placing an invisible burst
    activator (ZP_CryoBurstScript) that casts the freeze spell (Ice Shot's frost damage + ZP_CryoFreezeEffect) on every enemy
    in reach. Meshes: tools/13-build-gadget-meshes.py into Patch Collection. Blast = Explosive Tripwire's fireball blast,
    Bleed = Seismic Stomp's target-delivered bleed; the freeze script's properties are Ice Shot's. Both strip a resistance
    (SUNDER, write_gadget_sunder): the mine's blast Magic Resistance, the grenade's frost Shock Resistance."""
    m = {k: gadget_mines(k) for k in GADGET_MINES_RECORDS}
    assert MINES_DAMAGE_TEXT.startswith(f'{TRIPWIRE_DAMAGE} damage'), 'the mine text names the blast damage'
    obj = lambda name, fk: f'    - MutagenObjectType: ScriptObjectProperty\n      Name: {name}\n      Object: {fk}\n'
    num = lambda kind, name, v: f'    - MutagenObjectType: Script{kind}Property\n      Name: {name}\n      Data: {v}\n'
    def sub1(t, pat, rep, what):
        t2, k = re.subn(pat, rep, t, count=1, flags=re.M)
        assert k == 1, f'{what}: {pat}'
        return t2
    def read(path):
        return open(path, encoding='utf-8').read().replace('\r\n', '\n')
    def english(t, name):
        for block in ('Name', 'Description'):
            t = re.sub(rf'^{block}:\n(?:  .*\n)*', f"{block}:\n  TargetLanguage: English\n  Value: {name if block == 'Name' else chr(39) * 2}\n",
                       t, count=1, flags=re.M)
        return t
    def throw(prefix, label, spell_k, me_k, proj_k, exp_k, model, placed, exp_src=None, light=None):
        """The dummy throw chain under our IDs: the spell, its effect, the projectile on `model`, the explosion placing `placed`."""
        folder = {'throwspell': 'Spells', 'throwme': 'MagicEffects', 'throwproj': 'Projectiles', 'throwexp': 'Explosions'}
        ours = {'throwspell': spell_k, 'throwme': me_k, 'throwproj': proj_k, 'throwexp': exp_k}
        for key in ('throwspell', 'throwme', 'throwproj', 'throwexp'):
            if key == 'throwexp' and exp_src:
                t = read(exp_src)
                t = sub1(t, r'^Radius: ', f'PlacedObject: {placed}\nRadius: ', key)
            else:
                t = read(STARLING_DUMMY[key])
                t = english(t, label)
            t = sub1(t, r'^FormKey: .*$', f'FormKey: {m[ours[key]]}', key)
            t = sub1(t, r'^EditorID: .*$', f'EditorID: ZP_Prophecy_{prefix}_{key[5:].capitalize()}', key)
            if key == 'throwspell':
                t = sub1(t, r'^- BaseEffect: 0F64A6:Skyrim\.esm$', f"- BaseEffect: {m[me_k]}", key)
            elif key == 'throwme':
                t = sub1(t, r'^Projectile: 0697F1:Skyrim\.esm$', f"Projectile: {m[proj_k]}", key)
            elif key == 'throwproj':
                t = sub1(t, r'^Explosion: 069836:Skyrim\.esm$', f"Explosion: {m[exp_k]}", key)
                t = sub1(t, r'^  File: Enderal\\Magic\\StarlingDummyProjectile\.nif$', lambda mm: f'  File: {model}', key)   # a lambda: the path's backslashes are no regex escapes
                if light:
                    t = sub1(t, r'^(Speed: .*\n)', lambda mm: mm.group(1) + f'Light: {light}\n', key)
            elif key == 'throwexp' and not exp_src:
                t = sub1(t, r'^PlacedObject: 06983E:Skyrim\.esm$', f"PlacedObject: {placed}", key)
                t = sub1(t, r'^ImageSpaceModifier: .*\n', '', key)        # no screen flash (the list strips them)
            assert not re.search(r'0F64A6|0697F1|069836|06983E|_00E_A2_', t), f'{prefix} {key} still links SureAI chain'
            write(folder[key], t)
    def acti(fk, edid, model, vmad):
        t = read(STARLING_DUMMY['placer'])
        t = sub1(t, r'^FormKey: .*$', f'FormKey: {fk}', edid)
        t = sub1(t, r'^EditorID: .*$', f'EditorID: {edid}', edid)
        t = sub1(t, r'^VirtualMachineAdapter:\n(?:  .*\n)*', vmad, edid)
        if model:
            t = sub1(t, r'^  File: Effects\\FXEmptyObject\.nif$', lambda mm: f'  File: {model}', edid)
            t = sub1(t, r'^ObjectBounds:\n  First: .*\n  Second: .*\n', 'ObjectBounds:\n  First: -15, -15, 0\n  Second: 15, 15, 15\n', edid)   # the mine mesh's box, not the placer's
        t = sub1(t, r'^Destructible:\n(?:  .*\n)*', '', edid)    # SureAI's self-destroying placer; ours delete themselves
        assert '_00E_' not in t, edid
        write('Activators', t)
    def gate(power_k, gate_k, script_name, label, edid, desc, props):
        write('MagicEffects', f"FormKey: {m[gate_k]}\nEditorID: ZP_GadgetGate_{edid}\nVirtualMachineAdapter:\n  Scripts:\n"
                              f"  - Name: {script_name}\n    Properties:\n{props}Name:\n  TargetLanguage: English\n  Value: {label}\n"
                              "MenuDisplayObject: 0435A5:Skyrim.esm\nFlags:\n- NoMagnitude\n- NoArea\n- NoDuration\n- Painless\n"
                              "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\nCastType: FireAndForget\nDualCastScale: 1\n"
                              f"CastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: '{desc}'\n")
        write('Spells', f"FormKey: {m[power_k]}\nEditorID: ZP_Prophecy_{edid}_Power\nName:\n  TargetLanguage: English\n  Value: {label}\n"
                        "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 025BEE:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                        "Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\nType: LesserPower\nCastType: FireAndForget\nEffects:\n"
                        f"- BaseEffect: {m[gate_k]}\n  Data: {{}}\n")
    MINE_NIF, CRYO_NIF = r'Zenderal\Prophecy\Landmine.nif', r'Zenderal\Prophecy\CryoGrenade.nif'
    # --- Landmines
    # ZP_GadgetMineCharges: the first build's charge counter (3 mines a full battery, ZP_LandmineGateEffect), retired the same day
    # when every quarter gadget became usable from 25%; the record stays (never reuse the ID), nothing reads it
    write('Globals', f"MutagenObjectType: GlobalFloat\nFormKey: {m['minecharges']}\nEditorID: ZP_GadgetMineCharges\nData: 0\n")
    write('FormLists', f"FormKey: {m['minelist']}\nEditorID: ZP_Prophecy_Landmines\nItems: []\n")
    throw('Landmine', 'Landmine', 'minethrow', 'minethrowme', 'mineproj', 'mineexp', MINE_NIF, m['mine'])
    acti(m['mine'], 'ZP_Prophecy_Landmine', MINE_NIF,
         'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_LandmineScript\n    Properties:\n' +
         obj('Blast', blast['exp']) + obj('Bleed', glory['bleedspell']) + obj('Sunder', gadget_sunder('minespell')) + obj('MineList', m['minelist']) +
         obj('BlastDamage', gadget_sunder('minedmg')) + num('Float', 'DamagePerLevel', MINES['DamagePerLevel']) +
         num('Float', 'TriggerRadius', MINES['TriggerRadius']) + num('Float', 'BlastRadius', MINES['BlastRadius']) +
         num('Float', 'ArmSeconds', MINES['ArmSeconds']) + num('Float', 'KnockForce', MINES['KnockForce']) +
         num('Float', 'Poll', MINES['Poll']) + num('Int', 'MaxMines', MINES['MaxMines']))
    gate('minepower', 'minegate', 'ZP_GadgetGateEffect', 'Landmines', 'Landmines',
         f'For {BATTERY["Mines"][0]}% of the Gadget Battery, throws a landmine. An enemy within {FEET(MINES["TriggerRadius"])} feet sets it off: a blast of {MINES_DAMAGE_TEXT}. Everyone caught bleeds, enemies no higher than your level are thrown down. Everyone caught loses {SUNDER["MineMagicResist"]}% Magic Resistance for {SUNDER["MineSeconds"]} seconds.',
         obj('Deploy', m['minethrow']) + num('Int', 'Gadget', GADGET_IDS['Mines']) + num('Float', 'Cost', BATTERY['Mines'][0]) +
         num('String', 'Label', 'Landmines'))
    # --- Cryo Grenade
    iceexp = glob.glob(os.path.join(ESP, 'Explosions', f"* - {arc['iceexp'].split(':')[0]}_*"))
    assert len(iceexp) == 1 and os.path.basename(iceexp[0]).startswith('ZP_Prophecy_IceShot_Explosion - '), iceexp
    throw('CryoGrenade', 'Cryo Grenade', 'cryothrow', 'cryothrowme', 'cryoproj', 'cryoexp', CRYO_NIF, m['cryoburst'],
          exp_src=iceexp[0], light='020BF4:Skyrim.esm')
    acti(m['cryoburst'], 'ZP_Prophecy_CryoGrenade_Burst', None,
         'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_CryoBurstScript\n    Properties:\n' +
         obj('Freeze', m['cryofrz']) + num('Float', 'Radius', CRYO['Radius']))
    write('Spells', f"FormKey: {m['cryofrz']}\nEditorID: ZP_Prophecy_CryoGrenade_FreezeSpell\nName:\n  TargetLanguage: English\n  Value: Cryo Grenade\n"
                    "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                    "Flags:\n- NoAbsorbOrReflect\nCastType: FireAndForget\nTargetType: TargetActor\nEffects:\n"
                    f"- BaseEffect: {late['icefrost']}\n  Data:\n    Magnitude: {CRYO['FrostDamage']}\n"
                    f"- BaseEffect: {m['cryofrzme']}\n  Data:\n    Duration: {CRYO['FreezeSeconds']}\n"
                    f"- BaseEffect: {gadget_sunder('cryome')}\n  Data:\n    Magnitude: {SUNDER['CryoShockResist']}\n    Duration: {SUNDER['CryoSeconds']}\n")
    write('MagicEffects', f"FormKey: {m['cryofrzme']}\nEditorID: ZP_Prophecy_CryoGrenade_FreezeEffect\nVirtualMachineAdapter:\n  Scripts:\n"
                          "  - Name: ZP_CryoFreezeEffect\n    Properties:\n" +
                          obj('MagicNoFreeze', '0EEE66:Skyrim.esm') + obj('ActorTypeBoss', '090CA9:Skyrim.esm') + obj('IceShader', '0DC20E:Skyrim.esm') +
                          obj('FreezeSound', '10A6A0:Skyrim.esm') +
                          obj('ActorTypeNPC', '013794:Skyrim.esm') + obj('DraugrRace', '000D53:Skyrim.esm') +
                          obj('ShatterExplosion', late['iceshat1']) + obj('ShatterExplosion02', late['iceshat2']) +
                          obj('IceGoreExplosion', '033468:Skyrim.esm') + obj('ShatteredPile', '0671F3:Skyrim.esm') + obj('ImpactIce', '02398B:Skyrim.esm') +
                          num('Float', 'ArmDelay', CRYO['ArmDelay']) +
                          "Name:\n  TargetLanguage: English\n  Value: Frozen\nFlags:\n- Hostile\n- Detrimental\n- NoMagnitude\n- NoArea\n- HideInUI\n"
                          "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\nCastType: FireAndForget\nTargetType: TargetActor\n"
                          "DualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: ''\n")
    gate('cryopower', 'cryogate', 'ZP_GadgetGateEffect', 'Cryo Grenade', 'CryoGrenade',
         f'For {BATTERY["Cryo"][0]}% of the Gadget Battery, throws a grenade of frost. Everyone it touches loses {CRYO_SUNDER_TEXT} and takes {CRYO["FrostDamage"]} frost damage. Enemies no higher than your level freeze for {CRYO["FreezeSeconds"]} seconds and shatter at your next hit, but never bosses or unique enemies. Costs {BATTERY["Cryo"][0]}% of the battery.',
         obj('Deploy', m['cryothrow']) + num('Int', 'Gadget', GADGET_IDS['Cryo']) + num('Float', 'Cost', BATTERY['Cryo'][0]) +
         num('String', 'Label', 'Cryo Grenade'))


def write_gadget_battery(write, nodeperk, droid, cent):
    """The battery's quest and global, the three gadgets' gates and deploy spells, the droid talents' abilities."""
    b = {k: gadget_battery(k) for k in GADGET_BATTERY_RECORDS}
    check_battery_scripts()
    obj = lambda name, fk: f'    - MutagenObjectType: ScriptObjectProperty\n      Name: {name}\n      Object: {fk}\n'
    write('Globals', f"MutagenObjectType: GlobalFloat\nFormKey: {b['glob']}\nEditorID: ZP_GadgetBattery\nData: 100\n")
    # the Starling Power Armor's shockwave (CENTURION_MELEE): Hissing Dragon's shock cone as written above, at the
    # armor's damage, landing only on actors hostile to the player (the companion casts it too, the player in front)
    src = glob.glob(os.path.join(ESP, 'Spells', f'* - {HISSING_SHOCK[0]:06X}_{MOD}.yaml'))
    assert len(src) == 1 and os.path.basename(src[0]).startswith('ZP_ORD_Lia_HissingDragon_Spell_Proc_Shock - '), src
    t = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    assert t.endswith(f"Effects:\n- BaseEffect: {HISSING_SHOCK[1]:06X}:{MOD}\n  Data:\n    Magnitude: 25\n"), 'Hissing Dragon shock cone shape'
    t = re.sub(r'^FormKey: .*$', f"FormKey: {b['armwave']}", t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZP_Centurion_Shockwave', t, count=1, flags=re.M)
    t = t.replace('Name:\n  TargetLanguage: English\n  Value: Hissing Dragon\n', 'Name:\n  TargetLanguage: English\n  Value: Shockwave\n', 1)
    assert 'Value: Shockwave' in t
    t = t.replace('    Magnitude: 25\n', f"    Magnitude: {CENTURION_MELEE['Shockwave']}\n  Conditions:\n"
                  '  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsHostileToActorConditionData\n'
                  '      TargetNpc: 000014:Skyrim.esm\n    ComparisonValue: 1\n')
    write('Spells', t)
    write('Quests', f"""FormKey: {b['quest']}
EditorID: ZP_GadgetBatteryQuest
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_GadgetBattery
    Properties:
""" + obj('Charge', b['glob']) + obj('DroidList', droid['list']) + obj('CenturionList', cent['list']) +
          obj('RideEffect', cent['rideme']) + obj('RideSpell', cent['ride']) + obj('ComeApartExplosion', DUST_EXPLOSION) +
          '    - MutagenObjectType: ScriptObjectListProperty\n      Name: GadgetPerks\n      Objects:\n' +
          ''.join(f"      - Name: ''\n        Object: {nodeperk[n]}\n" for n in GADGET_PERKS_SHOWN) +
          obj('PlayerRef', '000014:Skyrim.esm') + f"""  FileName: ''
  Aliases:
  - Property:
      Name: ''
      Object: {b['quest']}
      Alias: 0
    Scripts:
    - Name: SKI_PlayerLoadGameAlias
Flags:
- StartGameEnabled
NextAliasID: 1
Aliases:
- Name: PlayerAlias
  Flags: []
  ForcedReference: 000014:Skyrim.esm
  VoiceTypes: Null
""")

    # --- the three Ordinator gadgets: power = gate (+ the turret's "no room" message); deploy = the power's old effects
    by = lambda ty, e: [x for x in glob.glob(os.path.join(ESP, ty, '*.yaml')) if os.path.basename(x).startswith(e + ' - ')]
    gadgets = [  # (gadget, power EditorID, gate key, deploy key, label, description, edit of the old effects)
        ('Tripwire', 'ZP_ORD_Sne_Tripwire_Spell', 'gatetrip', 'deploytrip', 'Explosive Tripwire',
         f'Spends {BATTERY["Tripwire"][0]}% of a full Gadget Battery to set a tripwire in front of you that stays until something trips it. It snaps when tripped, knocking down everyone around it.',
         lambda e: sub_once(e, r'^    Duration: 120$', f'    Duration: {TRIPWIRE_PLACE_SECONDS}', 'tripwire placing effect')),
        ('Smokescreen', 'ZP_ORD_Sne_SmokeCurtain_Spell', 'gatesmoke', 'deploysmoke', 'Smokescreen',
         f'On a full Gadget Battery, creates a 35-foot cloud of smoke for {BATTERY["Smokescreen"][1]} seconds that blinds those inside, and turns you invisible for {SMOKE_INVISIBLE_SECONDS} seconds. Costs half the battery.',
         lambda e: sub_once(e, r'^    Duration: 180$', f'    Duration: {BATTERY["Smokescreen"][1]}', 'smoke cloud duration')),
        ('Turret', 'ZP_ORD_Smh_DwarvenAutocannon_Spell', 'gateturret', 'deployturret', 'Clockwork Turret',
         f'On a full Gadget Battery, deploys a Clockwork Turret for {BATTERY["Turret"][1]} seconds that shoots the nearest enemy. Costs the whole battery.',
         None)]
    for g, edid, gk, dk, label, desc, edit in gadgets:
        p = by('Spells', edid)
        assert len(p) == 1, edid
        t = open(p[0], encoding='utf-8').read().replace('\r\n', '\n')
        m = re.search(r'^Effects:\n((?:[- ].*\n)+)\Z', t, re.M)
        assert m, f'{edid}: Effects is not the last block'
        effects = m.group(1)
        entries = re.findall(r'^- BaseEffect: .*\n(?:  .*\n)*', effects, re.M)
        assert ''.join(entries) == effects, edid
        keep_on_power = []
        if g == 'Turret':
            # [deploy, Overclock's second turret, blocked (no room in front), no cannon (no turret item)] - the last goes
            ids = [re.match(r'- BaseEffect: (\S+)', e).group(1) for e in entries]
            eds = [ed(open(by_fk('MagicEffects', fk), encoding='utf-8').read()) for fk in ids]
            assert eds == ['ZP_ORD_Smh_DwarvenAutocannon_Effect', 'ZP_ORD_Smh_DwarvenAutocannon_Effect_FiringLine',
                           'ZP_ORD_Smh_DwarvenAutocannon_Effect_Fail_Blocked', 'ZP_ORD_Smh_DwarvenAutocannon_Effect_Fail_NoCannon'], eds
            assert all(f'    Duration: {BATTERY["Turret"][1]}\n' in e for e in entries[:2]), 'turret durations'
            deploy, keep_on_power = entries[:2], [entries[2]]
        else:
            deploy = entries
        deploy = ''.join(deploy)
        if edit: deploy = edit(deploy)
        head = t[:m.start()]
        if g == 'Smokescreen':          # no longer once a day: the battery's half charge is the limit
            assert head.count('Type: Power\n') == 1, 'Smokescreen is no longer a once-a-day power'
            head = head.replace('Type: Power\n', 'Type: LesserPower\n', 1)
        flags = re.search(r'^Flags:\n(?:- .*\n)+', head, re.M)
        mdo = re.search(r'^MenuDisplayObject: .*\n', head, re.M)
        write('Spells', f"FormKey: {b[dk]}\nEditorID: ZP_GadgetDeploy_{g}\nName:\n  TargetLanguage: English\n  Value: {label}\n" +
                        (mdo.group(0) if mdo else '') + "EquipmentType: 013F44:Skyrim.esm\nDescription:\n  TargetLanguage: English\n"
                        "  Value: ''\n" + (flags.group(0) if flags else '') + 'CastType: FireAndForget\nEffects:\n' + deploy)
        cost = BATTERY[g][0]       # spent at once; the uptime (BATTERY[g][1]) is the deploy spell's own effects'
        props = (obj('Deploy', b[dk]) + f'    - MutagenObjectType: ScriptIntProperty\n      Name: Gadget\n      Data: {GADGET_IDS[g]}\n'
                 f'    - MutagenObjectType: ScriptFloatProperty\n      Name: Cost\n      Data: {cost}\n'
                 f'    - MutagenObjectType: ScriptStringProperty\n      Name: Label\n      Data: {label}\n')
        cond = ''
        if g == 'Turret':     # no room in front: the blocked message (kept on the power), and no battery spent
            cond = ('Conditions:\n- MutagenObjectType: ConditionFloat\n  CompareOperator: GreaterThanOrEqualTo\n  Data:\n'
                    '    MutagenObjectType: GetVATSFrontAreaFreeConditionData\n  ComparisonValue: 48\n')
        write('MagicEffects', f"FormKey: {b[gk]}\nEditorID: ZP_GadgetGate_{g}\nVirtualMachineAdapter:\n  Scripts:\n"
                              f"  - Name: ZP_GadgetGateEffect\n    Properties:\n{props}Name:\n  TargetLanguage: English\n  Value: {label}\n" +
                              (mdo.group(0) if mdo else '') +
                              "Flags:\n- NoMagnitude\n- NoArea\n- NoDuration\n- Painless\nArchetype:\n  MutagenObjectType: MagicEffectArchetype\n"
                              "  Type: Script\nCastType: FireAndForget\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n"
                              f"Description:\n  TargetLanguage: English\n  Value: '{desc}'\n" + cond)
        t = head + 'Effects:\n' + f"- BaseEffect: {b[gk]}\n  Data: {{}}\n" + ''.join(keep_on_power)
        open(p[0], 'w', encoding='utf-8', newline='\r\n').write(t)

    # --- Juggernaut Chassis: the Storm Atronach's shock cloak (in combat), harming only the player's enemies, with the
    # player's Lightning Cloak look; armor and shock resistance. Size and Health: ZP_UtilityDroidEffect.
    write('Spells', f"""FormKey: {b['jugcloakdmg']}
EditorID: ZP_Prophecy_UtilityDroid_JuggernautCloakDamage
Name:
  TargetLanguage: English
  Value: Juggernaut Chassis
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
CastType: Concentration
TargetType: Aimed
Effects:
- BaseEffect: {CLOAK_DAMAGE_MGEF}
  Data:
    Magnitude: {DROID_VARIANT['JuggernautCloakDamage']}
    Duration: 1
  Conditions:
  - MutagenObjectType: ConditionFloat
    Data:
      MutagenObjectType: IsHostileToActorConditionData
      TargetNpc: 000014:Skyrim.esm
    ComparisonValue: 1
""")
    t = open(CLOAK_SRC, encoding='utf-8').read().replace('\r\n', '\n')
    t = sub_once(t, r'^FormKey: .*$', f"FormKey: {b['jugcloak']}", 'cloak FormKey')
    t = sub_once(t, r'^EditorID: .*$', 'EditorID: ZP_Prophecy_UtilityDroid_JuggernautCloak', 'cloak EditorID')
    t = re.sub(r'^Version2: .*\n', '', t, flags=re.M)
    t = sub_once(t, r'^  Association: 06445D:Skyrim\.esm$', f"  Association: {b['jugcloakdmg']}", 'cloak association')
    t = sub_once(t, r'^(TaperWeight: .*\n)', r'\1HitShader: 10F9A6:Skyrim.esm\n', 'cloak hit shader')   # Lightning Cloak's look
    t = sub_once(t, r'^(DualCastScale: .*\n)', r'HitEffectArt: 05B1BC:Skyrim.esm\n\1', 'cloak hit art')
    t = sub_once(t, r'^Description:\n(?:  .*\n)*', "Description:\n  TargetLanguage: English\n  Value: ''\n", 'cloak description')
    t = sub_once(t, r'^Name:\n(?:  .*\n)*', 'Name:\n  TargetLanguage: English\n  Value: Juggernaut Chassis\n', 'cloak name')
    write('MagicEffects', t)
    in_combat = ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    Data:\n      MutagenObjectType: IsInCombatConditionData\n'
                 '    ComparisonValue: 1\n')
    ability = lambda key, edid, name, effects: write('Spells', f"""FormKey: {b[key]}
EditorID: {edid}
Name:
  TargetLanguage: English
  Value: {name}
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Type: Ability
CastType: ConstantEffect
Effects:
""" + effects)
    ability('jugab', 'ZP_Prophecy_UtilityDroid_JuggernautAbility', 'Juggernaut Chassis',
            f"- BaseEffect: {b['jugcloak']}\n  Data:\n    Magnitude: {DROID_VARIANT['JuggernautCloak']}\n" + in_combat +
            f"- BaseEffect: {AB_RESIST_DAMAGE}\n  Data:\n    Magnitude: {DROID_VARIANT['JuggernautArmor']}\n"
            f"- BaseEffect: {AB_RESIST_SHOCK}\n  Data:\n    Magnitude: {DROID_VARIANT['JuggernautResistShock']}\n")
    # --- Silent Mender: enemies never detect it (the Invisibility actor value, held by a constant effect: no attack or
    # activation breaks it as they break the Invisibility archetype). It does not fight: ZP_UtilityDroidEffect.
    write('MagicEffects', f"""FormKey: {b['silentinvis']}
EditorID: ZP_Prophecy_UtilityDroid_SilentInvisibility
Name:
  TargetLanguage: English
  Value: Silent Mender
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- Recover
- NoDuration
- HideInUI
Archetype:
  MutagenObjectType: MagicEffectArchetype
  ActorValue: Invisibility
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    ability('silentab', 'ZP_Prophecy_UtilityDroid_SilentAbility', 'Silent Mender',
            f"- BaseEffect: {b['silentinvis']}\n  Data:\n    Magnitude: 1\n")
    return b


def sub_once(t, pat, rep, what):
    t2, n = re.subn(pat, rep, t, count=1, flags=re.M)
    assert n == 1, f'{what}: {pat}'
    return t2


def by_fk(ty, fk):
    hit = glob.glob(os.path.join(ESP, ty, f'* - {fk.split(":")[0]}_*'))
    assert len(hit) == 1, (ty, fk)
    return hit[0]


DAS_REF = os.path.join(REF, 'mods', 'DAStaffAnimation')   # the moveset's own plugin, serialized for reading (never loaded)
XYN_RAW = os.path.join(REF, 'mods', '_raw', 'XynCloaks', 'Data')   # Xyn's Reworked Elemental Cloak Spells (Nexus 59946), extracted
XYN_CLOAKS = {'cloakfire': 'fxfirecloak01.nif', 'cloakfrost': 'fxicecloak01.nif', 'cloakshock': 'FxShockCloak01.nif'}
SORC_FROZEN_ORDER = ('sor1', 'cst1', 'cst2', 'sor2', 'cst3', 'sor3', 'cst4', 'sor10', 'sor4', 'sor5', 'cst5', 'sor6',
                     'sor7', 'sor8', 'cst6', 'sor9')                                       # TREES order of 2026-10-27, never change
SORC_RETIRED = ('sor1', 'sor2', 'sor10', 'sor7', 'sor9')   # 2026-12-11: out of the tree, IDs kept (never reuse), see Sorcery in TREES
SORC_RETIRED_SPELLS = {'sor1': ('Blink Step', f'000E52:{SHVL}'), 'sor10': ('Water Globe (Drowning Orb)', f'000829:{K01}'),
                       'sor7': ('Celestial Vortex (Gravity Well)', f'000827:{K01}')}   # what the retired talents granted (SORC_SPELLS)


def bladestaff_dodge(key):
    return f'{BLADESTAFF_DODGE_FIRST_ID + BLADESTAFF_DODGE.index(key):06X}:{MOD}'


def bladestaff(key):
    return f'{BLADESTAFF_FIRST_ID + BLADESTAFF.index(key):06X}:{MOD}'


def write_occult(write, nodeperk):
    """Soulglass (2026-12-31): the orb's keyword and the worn orb ORB_WORN (an armor that puts a hidden Self spell in the left
    hand, the stone its casting art; the meshes are tools/20's), the five shout talents' Voice spells + effects
    (ZP_CastFromFileEffect: the Forbidden Witchcraft spell by FormID, cooldown + fever by convert_powers_to_shouts), Soul
    Offering's lesser power, and ZenProphecyRage.orb.json (the DLL's third cast table: ORB_CASTS gated on the nodes)."""
    write('Keywords', f"FormKey: {orb('kw')}\nEditorID: ZP_OccultOrb\nColor: '#00000000'\n")
    # A WORN item that puts a hidden spell in the left hand (curator 2026-12-31: "I still want the Orb to be an equippable item, but
    # the animations are the same as spell casting"; the staff build "is not a spell": the engine plays the spell idle, charge and
    # release only for a spell in the hand). ARMO 0xCA2 on biped slot 48 (0x40000: in the list only three robe mods' extras) with no
    # armature, the stone as its inventory model; ZenProphecyRage.dll 1.56.0 equips SPEL 0xCA3 (Self, fire-and-forget, 0 Mana,
    # charge 0.5 s) into the left hand while it is worn (and takes the orb off when the spell is put away). The spell's effect does
    # nothing but carry the casting art 0xCA5 = the stone over the palm (the hand effect every spell shows while readied), so the orb
    # floats above the open hand in the magic idle, 1P and 3P, and the hand thrusts it forward on release. The DLL hears the cast
    # (TESSpellCastEvent) and casts the ORB_CASTS payload: tap = Spear, a charge held holdSeconds = the movement direction's spell
    # (none = Soul Reap), sprinting = Spectral Step. The weapon builds (STAT 0xC74, WEAP 0xC75, ENCH 0xCA0-0xCA1) are retired.
    write('Armors', f"""FormKey: {orb_worn('armor')}
EditorID: ZP_Prophecy_Soulglass
ObjectBounds:
  First: {ORB_BOUNDS[0]}
  Second: {ORB_BOUNDS[1]}
Name:
  TargetLanguage: English
  Value: Soulglass
WorldModel:
  Male:
    Model:
      File: {ORB_MESH}
      Data: 0x020000000000000000000000
BodyTemplate:
  FirstPersonFlags:
  - 0x40000
  ArmorType: Clothing
Race: 013749:Skyrim.esm
Keywords:
- {orb('kw')}
Description:
  TargetLanguage: English
  Value: A sigil stone of black glass. Worn, it floats over your open left hand and answers every cast with the souls it keeps.
Value: 0
Weight: 1
""")
    write('Spells', f"""FormKey: {orb_worn('spell')}
EditorID: ZP_Prophecy_SoulglassCast
Name:
  TargetLanguage: English
  Value: Soulglass
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
BaseCost: 0
Flags:
- ManualCostCalc
- NoAbsorbOrReflect
ChargeTime: 0.85
CastType: FireAndForget
Effects:
- BaseEffect: {orb_worn('spellme')}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {orb_worn('spellme')}
EditorID: ZP_Prophecy_SoulglassCastEffect
Name:
  TargetLanguage: English
  Value: Soulglass
Flags:
- NoDuration
- NoMagnitude
- NoArea
- HideInUI
- Painless
MagicSkill: Conjuration
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
CastingArt: {orb_worn('art')}
DualCastScale: 1
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    # the charge whisper (curator 2026-12-31 evening: "add this sound when the Orb casting is charging and loop it while the spells are held
    # charged"): a looping descriptor on MAGConjureReadyLP's shape (Magic category, mono output model) over tools/07's loop cut of his
    # Whispery Voice Incantation 03 (ZP_SoulglassWhisperLP.wav, 7 s crossfaded loop, in Patch Collection, not committed). Started and stopped
    # by ZenProphecyRage.dll 1.64.0 (orb.json `whisper`), not by the effect's SNDD slots: the hidden spell's own charge would also whisper on
    # every Spear tap.
    write('SoundDescriptors', f"""FormKey: {orb_worn('whisper')}
EditorID: ZP_Prophecy_SoulglassWhisperLP
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- data\\sound\\fx\\zenprophecy\\zp_soulglasswhisperlp.wav
OutputModel: 06CB4F:Skyrim.esm
LoopAndRumble:
  Loop: Loop
  RumbleValues: 32
Priority: 128
StaticAttenuation: 4.0
""")   # 4.0 dB (MAGConjureReadyLP's 10.13 was too quiet: curator 17:40 "raising in volume by at least 50%"; with the wav at -1 dBFS this is ~2.5x)
    # Ravenous Swarm's tell (curator 2026-12-31 evening: "when Ravenous swarm is charged and ready to fire play this sound as a tell"): his
    # ghost-child laugh (tools/07 SOUNDS -> ZP_SwarmTell.wav, one shot, MAGConjureFireSD's shape), played once by ZenProphecyRage.dll
    # 1.65.0 when a charged hold's direction first reads left (orb.json casts.$RavenousSwarm.tell).
    for key, edid, wav in (('swarmtell', 'ZP_Prophecy_SwarmTellSD', 'zp_swarmtell'), ('bondtell', 'ZP_Prophecy_BondTellSD', 'zp_bondtell'),
                           ('handstell', 'ZP_Prophecy_HandsTellSD', 'zp_handstell'), ('wavetell', 'ZP_Prophecy_WaveTellSD', 'zp_wavetell')):   # Cursed Bond = his Haunting Breath Gasp 10, Hands of the Grave = Scary Ghost Moans and Screams 5, Wave = Scary Horror Hits 10 as the hold begins (DLL 1.65.1)
        write('SoundDescriptors', f"""FormKey: {orb_worn(key)}
EditorID: {edid}
Type: Standard
Category: 01A0BD:Skyrim.esm
SoundFiles:
- data\\sound\\fx\\zenprophecy\\{wav}.wav
OutputModel: 06CB4F:Skyrim.esm
LoopAndRumble:
  Unknown: 1
  RumbleValues: 1
Priority: 128
StaticAttenuation: 4.0
""")
    write('ArtObjects', f"""FormKey: {orb_worn('art')}
EditorID: ZP_Prophecy_SoulglassHand
ObjectBounds:
  First: {ORB_HAND_BOUNDS[0]}
  Second: {ORB_HAND_BOUNDS[1]}
Model:
  File: {ORB_HAND_MESH}
  Data: 0x020000000000000000000000
Type: []
""")
    names = {n[0]: n[1] for _, _, ns in TREES for n in ns}
    def power(fk, edid, name, me):
        return (f"FormKey: {fk}\nEditorID: {edid}_Power\nName:\n  TargetLanguage: English\n  Value: {name}\n"
                "MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 025BEE:Skyrim.esm\nDescription:\n  TargetLanguage: English\n  Value: ''\n"
                "Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\nType: LesserPower\nCastType: FireAndForget\nEffects:\n"
                f"- BaseEffect: {me}\n  Data:\n    Duration: 6\n")
    def effect(fk, edid, name, spell_id, fever, ready=None, cooldown=0):
        ready_props = ('' if not ready else
                       f"    - MutagenObjectType: ScriptObjectProperty\n      Name: ReadyAt\n      Object: {ready}\n"
                       f"    - MutagenObjectType: ScriptFloatProperty\n      Name: CooldownSeconds\n      Data: {float(cooldown)}\n"
                       "    - MutagenObjectType: ScriptObjectProperty\n      Name: TimeScale\n      Object: 00003A:Skyrim.esm\n")
        return (f"FormKey: {fk}\nEditorID: {edid}_Effect\nVirtualMachineAdapter:\n  Scripts:\n  - Name: ZP_CastFromFileEffect\n    Properties:\n"
                + ready_props +
                f"    - MutagenObjectType: ScriptStringProperty\n      Name: File\n      Data: {FW_PLUGIN}\n"
                f"    - MutagenObjectType: ScriptIntProperty\n      Name: FormID\n      Data: {spell_id}\n"
                "    - MutagenObjectType: ScriptObjectProperty\n      Name: FeverMessage\n      Object: 036F95:Skyrim.esm\n"
                "    - MutagenObjectType: ScriptObjectProperty\n      Name: FeverImod\n      Object: 103755:Skyrim.esm\n"
                "    - MutagenObjectType: ScriptObjectProperty\n      Name: MentalExpert\n      Object: 069D07:Skyrim.esm\n"
                f"    - MutagenObjectType: ScriptFloatProperty\n      Name: FeverCost\n      Data: {float(fever)}\n"
                f"Name:\n  TargetLanguage: English\n  Value: {name}\nFlags:\n- NoMagnitude\n- NoArea\n- HideInUI\n- Painless\n"
                "Archetype:\n  MutagenObjectType: MagicEffectArchetype\n  Type: Script\nCastType: FireAndForget\nDualCastScale: 1\n"
                "CastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: ''\n")
    for nid, edid, spell_id, cooldown, fever in OCCULT_SHOUTS:
        write('Spells', power(occult_shout(nid, 'power'), edid, names[nid], occult_shout(nid, 'powerme')))
        write('MagicEffects', effect(occult_shout(nid, 'powerme'), edid, names[nid], spell_id, fever, occult_ready(nid), cooldown))
        write('Globals', f"MutagenObjectType: GlobalFloat\nFormKey: {occult_ready(nid)}\nEditorID: {edid}_ReadyAt\nData: 0.0\n")
    write('Spells', power(occult_offering('power'), 'ZP_Prophecy_SoulOffering', 'Soul Offering', occult_offering('powerme')))
    write('MagicEffects', effect(occult_offering('powerme'), 'ZP_Prophecy_SoulOffering', 'Soul Offering', OCCULT_OFFERING_SPELL, 0))
    # the DLL's cast table
    # fromHand (DLL 1.58.0; curator "the projectile spells need to fire from the orb"): Forbidden Witchcraft launches a spell from the hand
    # only when ITS spell is equipped there, so for these the DLL equips FW's spell in the orb's hand for the cast and puts the hidden
    # spell back; FW's effect is given the orb ('art') as its casting art at load, so the orb never blinks out.
    casts = {tag: {'plugin': FW_PLUGIN, 'id': f'{sid:06X}', 'mana': mana, 'health': health, 'self': False, 'fromHand': tag in ORB_FROM_HAND,
                   'perk': {'plugin': MOD, 'id': nodeperk[nid].split(':')[0], 'name': names[nid]}}
             for tag, (sid, mana, health, nid) in ORB_CASTS.items()}
    casts['$CursedBond']['tell'] = {'plugin': MOD, 'id': orb_worn('bondtell').split(':')[0]}        # 1.65.0: the gasp when the hold is charged
    right = {tag: {'plugin': FW_PLUGIN, 'id': f'{sid:06X}', 'mana': mana, 'health': health,
                   'perk': {'plugin': MOD, 'id': nodeperk[nid].split(':')[0], 'name': names[nid]}}
             for tag, (sid, mana, health, nid) in ORB_RIGHT_HAND.items()}
    right['$RavenousSwarm']['tell'] = {'plugin': MOD, 'id': orb_worn('swarmtell').split(':')[0]}   # 1.65.0: the laugh at the full bar
    right['$HandsOfTheGrave']['tell'] = {'plugin': MOD, 'id': orb_worn('handstell').split(':')[0]}  # the moans at the full bar
    right['$Wave']['tell'] = {'plugin': MOD, 'id': orb_worn('wavetell').split(':')[0]}              # the horror hit as the channel begins
    dll = {'$comment': 'Zenderal - Prophecy: ZenProphecyRage.dll 1.66.0. casts: cast from the hand holding the orb\'s hidden spell (put in the '
                       'left hand while the armor is worn) when the game casts that spell: a tap = $Spear, a cast held holdSeconds = $CursedBond, a tap while sprinting = $SpectralStep. '
                       'rightHand: Forbidden Witchcraft\'s own spells, granted while their talent is owned, Mana overridden at load, cast from the '
                       'right hand only while the orb is in the left. Generated by src/Prophecy/tools/01-build-trees.py.',
           'keyword': {'plugin': MOD, 'id': orb('kw').split(':')[0]}, 'armor': {'plugin': MOD, 'id': orb_worn('armor').split(':')[0]},
           'spell': {'plugin': MOD, 'id': orb_worn('spell').split(':')[0]}, 'art': {'plugin': MOD, 'id': orb_worn('art').split(':')[0]},
           'holdSeconds': 1.0,
           'spearCooldownSeconds': 2.0,     # 1.63.0 (curator 2026-12-31: "give it 2 seconds before you can fire it again")
           # 1.64.0: the charge whisper, looped by the DLL from holdSeconds into a hold until the release (SNDR 0xCA6, tools/07's loop cut)
           'whisper': {'plugin': MOD, 'id': orb_worn('whisper').split(':')[0], 'fadeMs': 250},
           # 1.59.0: tiny Hands-of-the-Grave arms (6 holders in the hand nif, tools/20) rise out of the stone at random; 16:45: every 0.6-2 s,
           # up to 4 out, inset 4 ("make them do it quite frequently")
           'hands': {'count': 6, 'everyMin': 1.5, 'everyMax': 4.0, 'maxOut': 2,   # 19:10 'less frequent': was 0.6-2.0 s, up to 4 out
                      'rise': 0.9, 'hold': 1.6, 'sink': 0.7, 'curlDegrees': 35, 'swayDegrees': 12,
                     'smokeRise': 1.5, 'smokeScale': 2.0, 'inset': 4},
           # 1.60.0: FW's smoke quads orbit the stone (ZP_OrbCloud0..15 in the hand nif, tools/20): 8 black clouds + 8 mist veils since 16:45
           'clouds': {'count': 16, 'orbitSeconds': 5.0, 'bob': 1.5, 'pulse': 0.25},
           'casts': casts, 'rightHand': right, 'bondLeech': ORB_BOND_LEECH, 'blastBonus': ORB_BLAST_BONUS,
           # 1.68.0 (curator 20:20: "make Waves of subjugation not be able to lift / stun lock Bosses / unique enemies"): the Wave is refused at a
           # unique actor or an ActorTypeBoss (Enemy Threat's 91 bosses carry it on their own records)
           'waveImmune': {'unique': True, 'aboveLevel': True, 'keywords': ['ActorTypeBoss'],   # aboveLevel 1.71.0 (curator 21:40): lesser enemies only, the Cryo Grenade's rule
                          # 1.70.0 (curator 21:30: "legendary enemies, unique named enemies and bosses"): Legendary Enemies Enhanced's script adds
                          # LegendaryEnemies_MutationMonitor 0x803 to every actor its roll makes legendary (LegendaryEnemies_Script.pex, disassembled)
                          'spells': [{'plugin': 'EnderalLegendaryEnemiesEnhanced.esp', 'id': '000803', 'name': 'LegendaryEnemies_MutationMonitor'}]},
           # 1.69.0 (curator 18:40: "I only have 5 entropy stat and the damage of things is too high for only 5", "it needs to hit 25 before
           # dealing ok damage"): FW's damage settings follow Entropy on an Elementalism-like curve, 15% at Entropy 1, ~27% at 25, ~50% at 50,
           # 100% at 100 (power 1.5); the DLL divides FW's own SkillScaling gain out of the damage. RVAs = FW 1.0.6's ini globals (disassembled
           # loader); `base` = the value in src/Prophecy/data/.../MarvelliteForbiddenWitchcraft.ini, checked live before the first write
           'damageCurve': {'min': 0.15, 'max': 1.0, 'from': 1, 'to': 100, 'power': 1.5, 'fwSkillScaling': 1.0,
                           'knobs': [{'key': k, 'rva': r, 'base': b} for k, r, b in FW_DAMAGE_KNOBS]}}
    out = os.path.join(PATCH, 'data', 'SKSE', 'Plugins', 'ZenProphecyRage.orb.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dll, f, indent=1)
    print(f'  Occult: the orb, {len(OCCULT_SHOUTS)} shout talents, Soul Offering, {len(casts)} orb casts + {len(right)} right-hand spells -> {os.path.relpath(out, REPO)}')


def write_bladestaff(write, nodeperk):
    b = {k: bladestaff(k) for k in BLADESTAFF}
    write('Keywords', f"FormKey: {b['kw']}\nEditorID: ZP_Bladestaff\nColor: '#00000000'\n")
    write('Statics', f"""FormKey: {b['stat']}
EditorID: ZP_Prophecy_ArcaneBladestaff1st
ObjectBounds:
  First: {BLADESTAFF_BOUNDS[0]}
  Second: {BLADESTAFF_BOUNDS[1]}
Model:
  File: {BLADESTAFF_MESH_1ST}
  Data: 0x020000000000000000000000
MaxAngle: 50
Unused: 0x000000
""")
    # Enderal's Steel Warhammer 019E7D (the warhammer the moveset wants: AnimationType TwoHandAxe) with the staff's
    # mesh, bounds, name and keywords; Ebony material (the mesh's textures), WeapTypeWarhammer, VendorItemWeapon,
    # WeapTypeMelee, ZP_Bladestaff
    write('Weapons', f"""FormKey: {b['weap']}
EditorID: ZP_Prophecy_ArcaneBladestaff
ObjectBounds:
  First: {BLADESTAFF_BOUNDS[0]}
  Second: {BLADESTAFF_BOUNDS[1]}
Name:
  TargetLanguage: English
  Value: Arcane Bladestaff (Elven)
Model:
  File: {BLADESTAFF_MESH}
  Data: 0x020000000000000000000000
EquipmentType: 013F45:Skyrim.esm
BlockBashImpact: 0193C7:Skyrim.esm
AlternateBlockMaterial: 0E64A9:Skyrim.esm
Keywords:
- 01E71E:Skyrim.esm
- 06D930:Skyrim.esm
- 08F958:Skyrim.esm
- 06727B:Skyrim.esm
- {b['kw']}
Description:
  TargetLanguage: English
  Value: A sorcerer's staff edged in ebony. Its blows carry the element it is attuned to.
ImpactDataSet: 0E4CB0:Skyrim.esm
FirstPersonModel: {b['stat']}
AttackFailSound: 0E4CAC:Skyrim.esm
EquipSound: 0E4F10:Skyrim.esm
UnequipSound: 0E4F11:Skyrim.esm
BasicStats:
  Value: 0
  Weight: 10
  Damage: {BLADESTAFF_DAMAGE}
Data:
  AnimationType: TwoHandAxe
  Unused: 0x000000
  Speed: 0.8
  Reach: 1.3
  NumProjectiles: 1
  AnimationAttackMult: 1
  Unknown2: 1069547520
  RumbleLeftMotorStrength: 0.5
  RumbleRightMotorStrength: 1
  RumbleDuration: 0.33
  Unknown3: 0x000000000000000000000000
  Skill: TwoHanded
  Stagger: 1
Critical:
  Damage: 3
  PercentMult: 1
  Flags:
  - OnDeath
  Unused2: 0x000000
DetectionSoundLevel: Loud
""")
    write('Globals', f"MutagenObjectType: GlobalShort\nFormKey: {b['glob']}\nEditorID: ZP_Prophecy_Bladestaff_Attunement\nData: 0\n")
    btn = lambda s: f'- Text:\n    TargetLanguage: English\n    Value: {s}\n'
    write('Messages', f"FormKey: {b['msg']}\nEditorID: ZP_Prophecy_Bladestaff_Menu\nDescription:\n  TargetLanguage: English\n"
                      '  Value: Attune the bladestaff to which element?\nINAM: 0x00000000\nFlags:\n- MessageBox\nMenuButtons:\n' +
                      ''.join(btn(e) for e in BLADESTAFF_ELEMENTS) + btn('None'))
    write('Spells', f"""FormKey: {b['power']}
EditorID: ZP_Prophecy_Bladestaff_AttunePower
Name:
  TargetLanguage: English
  Value: Attune Bladestaff
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 025BEE:Skyrim.esm
Description:
  TargetLanguage: English
  Value: Choose the element your Arcane Bladestaff carries.
Flags:
- IgnoreResistance
- NoAbsorbOrReflect
Type: LesserPower
CastType: FireAndForget
Effects:
- BaseEffect: {b['powerme']}
  Data: {{}}
""")
    write('MagicEffects', f"""FormKey: {b['powerme']}
EditorID: ZP_Prophecy_Bladestaff_AttuneEffect
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_AttuneBladestaffEffect
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: Menu
      Object: {b['msg']}
    - MutagenObjectType: ScriptObjectProperty
      Name: Attunement
      Object: {b['glob']}
    - MutagenObjectType: ScriptObjectProperty
      Name: NoStaminaPerk
      Object: {b['perk']}
    - MutagenObjectType: ScriptObjectProperty
      Name: FlamePerk
      Object: {nodeperk['sor12']}
    - MutagenObjectType: ScriptObjectProperty
      Name: FrostPerk
      Object: {nodeperk['sor13']}
    - MutagenObjectType: ScriptObjectProperty
      Name: StormPerk
      Object: {nodeperk['sor14']}
Name:
  TargetLanguage: English
  Value: Attune Bladestaff
Flags:
- NoMagnitude
- NoArea
- NoDuration
- HideInUI
- Painless
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    write('Perks', f"""FormKey: {b['perk']}
EditorID: ZP_Prophecy_Bladestaff_NoStamina
Name:
  TargetLanguage: English
  Value: Arcane Bladestaff
NumRanks: 1
Hidden: True
Effects:
- MutagenObjectType: PerkEntryPointModifyValue
  Priority: 100
  Conditions:
  - RunOnTabIndex: 1
    Conditions:
    - MutagenObjectType: ConditionFloat
      Data:
        MutagenObjectType: HasKeywordConditionData
        Keyword: {b['kw']}
      ComparisonValue: 1
  EntryPoint: ModPowerAttackStamina
  PerkConditionTabCount: 2
  Modification: Multiply
  Value: 0
""")
    print(f'Arcane Bladestaff: {len(BLADESTAFF)} records 0x{BLADESTAFF_FIRST_ID:03X}-0x{BLADESTAFF_FIRST_ID + len(BLADESTAFF) - 1:03X}')
    write_bladestaff_dodge(write)


XYN_DETACH = {'pstripshiteffects01'}   # the swirling ribbons (curator 2026-12-11: "remove the swirling strips from them")


def xyn_without_strips(data, key):
    """Xyn's cloak mesh with its strip particle system detached from its parent node (the block stays in the file, nothing
    points at it: the tools/10 pattern); flash, sparks, fireball glow kept."""
    sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
    import nifse
    n = nifse.Nif(data)
    assert n.tobytes() == data, (key, 'round trip')
    node_types = ('NiNode', 'BSFadeNode', 'NiBillboardNode', 'BSValueNode', 'BSOrderedNode', 'NiSwitchNode')
    gone = 0
    for k in range(len(n.blocks)):
        if n.btype(k) != 'BSStripParticleSystem':
            continue
        name = (n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]) or '').lower()
        if name not in XYN_DETACH:
            continue
        for p in range(len(n.blocks)):
            if n.btype(p) in node_types:
                o, kids = nifse.node_children(n.blocks[p])
                if k in kids:
                    n.blocks[p] = nifse.set_children(n.blocks[p], [-1 if c == k else c for c in kids])
                    gone += 1
    assert gone == len(XYN_DETACH), (key, gone)
    return n.tobytes()


def write_elemental_sunder(write):
    """Elemental Rounds' armor strip (2027-01-01 20:30): a script effect on ZP_CryoSunderEffect (ArmorFraction =
    ELEMENTAL_SUNDER['Armor']) and the TargetActor spell the Rage DLL casts on the musket hit (JSON muskets.sunderSpell)."""
    me, sp = f'{ELEMENTAL_SUNDER_FIRST_ID:06X}:{MOD}', f'{ELEMENTAL_SUNDER_FIRST_ID + 1:06X}:{MOD}'
    write('MagicEffects', f"""FormKey: {me}
EditorID: ZP_Prophecy_ElementalRounds_Sunder
VirtualMachineAdapter:
  Scripts:
  - Name: ZP_CryoSunderEffect
    Properties:
    - MutagenObjectType: ScriptFloatProperty
      Name: ArmorFraction
      Data: {ELEMENTAL_SUNDER['Armor']}
Name:
  TargetLanguage: English
  Value: Armor Stripped
MenuDisplayObject: 0435A5:Skyrim.esm
Flags:
- Hostile
- Detrimental
- NoMagnitude
- NoArea
- Painless
- HideInUI
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: TargetActor
DualCastScale: 1
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: Armor halved for <dur> seconds.
Conditions:
- MutagenObjectType: ConditionFloat
  Data:
    MutagenObjectType: IsHostileToActorConditionData
    TargetNpc: 000014:Skyrim.esm
  ComparisonValue: 1
""")
    write('Spells', f"""FormKey: {sp}
EditorID: ZP_Prophecy_ElementalRounds_SunderSpell
Name:
  TargetLanguage: English
  Value: Elemental Rounds
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- NoAbsorbOrReflect
CastType: FireAndForget
TargetType: TargetActor
Effects:
- BaseEffect: {me}
  Data:
    Duration: {ELEMENTAL_SUNDER['Seconds']}
""")
    print(f"Elemental Rounds sunder: effect 0x{ELEMENTAL_SUNDER_FIRST_ID:03X} + spell 0x{ELEMENTAL_SUNDER_FIRST_ID + 1:03X}, armor x{1 - ELEMENTAL_SUNDER['Armor']:g} for {ELEMENTAL_SUNDER['Seconds']} s; next free 0x{ELEMENTAL_SUNDER_FIRST_ID + 2:03X}")
    return sp


def write_bladestaff_models(write):
    """The reforge set: every other material's staff + the forge recipes between all eleven (2027-01-01)."""
    b = {k: bladestaff(k) for k in BLADESTAFF}
    staffs = [('Elven', b['weap'])]
    for i, (mat, nif, matkw) in enumerate(BLADESTAFF_MODELS):
        stat, weap = bladestaff_model(i, 'stat'), bladestaff_model(i, 'weap')
        mesh = 'Weapons' + chr(92) + 'Bladestaff' + chr(92) + nif
        write('Statics', f"""FormKey: {stat}
EditorID: ZP_Prophecy_ArcaneBladestaff{mat}1st
ObjectBounds:
  First: {BLADESTAFF_BOUNDS[0]}
  Second: {BLADESTAFF_BOUNDS[1]}
Model:
  File: {mesh}
  Data: 0x020000000000000000000000
MaxAngle: 50
Unused: 0x000000
""")
        kws = ([f'- {matkw}:Skyrim.esm'] if matkw else []) + ['- 06D930:Skyrim.esm', '- 08F958:Skyrim.esm', '- 06727B:Skyrim.esm', f"- {b['kw']}"]
        write('Weapons', f"""FormKey: {weap}
EditorID: ZP_Prophecy_ArcaneBladestaff{mat}
ObjectBounds:
  First: {BLADESTAFF_BOUNDS[0]}
  Second: {BLADESTAFF_BOUNDS[1]}
Name:
  TargetLanguage: English
  Value: Arcane Bladestaff ({mat})
Model:
  File: {mesh}
  Data: 0x020000000000000000000000
EquipmentType: 013F45:Skyrim.esm
BlockBashImpact: 0193C7:Skyrim.esm
AlternateBlockMaterial: 0E64A9:Skyrim.esm
Keywords:
{chr(10).join(kws)}
Description:
  TargetLanguage: English
  Value: A sorcerer's staff, reforged in {mat.lower()}. Its blows carry the element it is attuned to.
ImpactDataSet: 0E4CB0:Skyrim.esm
FirstPersonModel: {stat}
AttackFailSound: 0E4CAC:Skyrim.esm
EquipSound: 0E4F10:Skyrim.esm
UnequipSound: 0E4F11:Skyrim.esm
BasicStats:
  Value: 0
  Weight: 10
  Damage: {BLADESTAFF_DAMAGE}
Data:
  AnimationType: TwoHandAxe
  Unused: 0x000000
  Speed: 0.8
  Reach: 1.3
  NumProjectiles: 1
  AnimationAttackMult: 1
  Unknown2: 1069547520
  RumbleLeftMotorStrength: 0.5
  RumbleRightMotorStrength: 1
  RumbleDuration: 0.33
  Unknown3: 0x000000000000000000000000
  Skill: TwoHanded
  Stagger: 1
Critical:
  Damage: 3
  PercentMult: 1
  Flags:
  - OnDeath
  Unused2: 0x000000
DetectionSoundLevel: Loud
""")
        staffs.append((mat, weap))
    n = 0
    for smat, src in staffs:
        for dmat, dst in staffs:
            if src == dst:
                continue
            write('ConstructibleObjects', f"""FormKey: {bladestaff_reforge(n)}
EditorID: ZP_Prophecy_ReforgeBladestaff_{smat}_To_{dmat}
Version2: 1
Items:
- Item:
    Item: {src}
    Count: 1
Conditions:
- MutagenObjectType: ConditionFloat
  CompareOperator: GreaterThanOrEqualTo
  Data:
    MutagenObjectType: GetItemCountConditionData
    ItemOrList: {src}
  ComparisonValue: 1
CreatedObject: {dst}
WorkbenchKeyword: 088105:Skyrim.esm
CreatedObjectCount: 1
""")
            n += 1
    assert n == len(staffs) * (len(staffs) - 1) == 110, n
    print(f'Arcane Bladestaff reforging: {len(BLADESTAFF_MODELS)} extra models 0x{BLADESTAFF_MODELS_FIRST_ID:03X}+, {n} forge recipes 0x{BLADESTAFF_REFORGE_FIRST_ID:03X}-0x{BLADESTAFF_REFORGE_FIRST_ID + n - 1:03X}')


def write_bladestaff_dodge(write):
    """Shatter and reform (curator 2026-12-10): the moveset's step dodges carry $DASd, which its own ini cast as a
    Dawnguard Mist Form copy (absent in Enderal). Ours: a self spell with Shatterveil's blue shatter shader (the glass
    burst of Blink Step), its clear glass-body shader and Enderal's own Invisibility effect (_00E_A1_InvisibilityME 067239; Shatterveil's Dash Etherealize 000F39 is its DLL's dash) for 1 s, so the dodge reads
    as the body bursting and re-forming where the step lands. Copies of the two Script-archetype effects (Shatterveil's
    DLL keys on its own IDs; ours only carry the shaders); mapped by src/SorceryBladestaff/tools/01 at 0 Mana."""
    d = {k: bladestaff_dodge(k) for k in BLADESTAFF_DODGE}
    for key, edid, name, flags, shader in (('shatter', 'ZP_Prophecy_BladestaffDodgeShatter', 'Shatter', '- NoMagnitude\n- NoArea\n- HideInUI\n', '000E04:Shatterveil.esp'),
                                           ('glass', 'ZP_Prophecy_BladestaffDodgeGlass', 'Glass', '- NoMagnitude\n- NoArea\n- FXPersist\n- HideInUI\n', '000E91:Shatterveil.esp')):
        write('MagicEffects', f"""FormKey: {d[key]}
EditorID: {edid}
Name:
  TargetLanguage: English
  Value: {name}
Flags:
{flags}HitShader: {shader}
Archetype:
  MutagenObjectType: MagicEffectArchetype
  Type: Script
CastType: FireAndForget
TargetType: Self
CastingSoundLevel: Silent
Sounds: []
Description:
  TargetLanguage: English
  Value: ''
""")
    write('Spells', f"""FormKey: {d['dodge']}
EditorID: ZP_Prophecy_BladestaffDodge
Name:
  TargetLanguage: English
  Value: Shatter Step
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
Type: Spell
CastType: FireAndForget
TargetType: Self
CastDuration: 0
Effects:
- BaseEffect: {d['shatter']}
  Data:
    Duration: 1
- BaseEffect: {d['glass']}
  Data:
    Duration: 1
""")
    # the vanishing: Enderal's own Invisibility (_00E_A1_InvisibilityME 067239) as our own copy WITHOUT its hit shader
    # (InvisFXShaderRed 147203: a red cloud on every dodge, curator 2026-12-10), as its own spell the DLL casts after the
    # shatter and again as the body re-forms
    src = glob.glob(os.path.join(REF, 'base', 'Skyrim', 'MagicEffects', '* - 067239_Skyrim.esm.yaml'))
    assert len(src) == 1, src
    y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    assert 'HitShader: 147203:Skyrim.esm\n' in y and 'EditorID: _00E_A1_InvisibilityME\n' in y
    y = y.replace('FormKey: 067239:Skyrim.esm', f"FormKey: {d['veilfx']}", 1).replace('EditorID: _00E_A1_InvisibilityME', 'EditorID: ZP_Prophecy_BladestaffVeilFx', 1)
    y = y.replace('HitShader: 147203:Skyrim.esm\n', '')
    write('MagicEffects', y)
    write('Spells', f"""FormKey: {d['veil']}
EditorID: ZP_Prophecy_BladestaffVeil
Name:
  TargetLanguage: English
  Value: Shatter Step Veil
MenuDisplayObject: 0435A5:Skyrim.esm
EquipmentType: 013F44:Skyrim.esm
Description:
  TargetLanguage: English
  Value: ''
Flags:
- ManualCostCalc
Type: Spell
CastType: FireAndForget
TargetType: Self
CastDuration: 0
Effects:
- BaseEffect: {d['veilfx']}
  Data:
    Duration: 1
""")
    # the trail (curator 2026-12-10: "a line of fire, like wall of fire / shock / frost"): the three wall hazards of the
    # wall spells, copied without their damage spell, 3 s; the DLL lays them end to end along the roll
    for key, fid, edid in (('trailfire', '08F3EE', 'FireBarrierHazard'), ('trailfrost', '08F3F4', 'FrostBarrierHazard01'),
                           ('trailshock', '0591A5', 'ShockBarrierHazard')):
        src = glob.glob(os.path.join(REF, 'base', 'Skyrim', 'Hazards', f'{edid} - {fid}_Skyrim.esm.yaml'))
        assert len(src) == 1, src
        y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
        assert re.search(r'^Spell: [0-9A-F]{6}:Skyrim\.esm\n', y, re.M) and 'Lifetime: 30\n' in y, src
        y = y.replace(f'FormKey: {fid}:Skyrim.esm', f"FormKey: {d[key]}", 1).replace(f'EditorID: {edid}', f'EditorID: ZP_Prophecy_BladestaffTrail_{edid}', 1)
        y = re.sub(r'^Spell: [0-9A-F]{6}:Skyrim\.esm\n', '', y, flags=re.M).replace('Lifetime: 30\n', 'Lifetime: 3\n')
        write('Hazards', y)
    # Starlight's own trail (curator 2026-12-10): Kittytail's Supernova ground fire (the nuke's burning star-fire hazard,
    # _SS_FireHazardMegaExp, Supernova.esl is a master) without its damage spell, 3 s
    src = glob.glob(os.path.join(REF, 'mods', 'ConstellationMagic', 'Hazards', '_SS_FireHazardMegaExp - 00082E_Supernova.esl.yaml'))
    assert len(src) == 1, src
    y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
    assert 'Spell: 08F3F1:Skyrim.esm\n' in y and 'Lifetime: 30\n' in y
    y = y.replace('FormKey: 00082E:Supernova.esl', f"FormKey: {d['trailstar']}", 1).replace('EditorID: _SS_FireHazardMegaExp', 'EditorID: ZP_Prophecy_BladestaffTrail_Starfire', 1)
    y = y.replace('Spell: 08F3F1:Skyrim.esm\n', '').replace('Lifetime: 30\n', 'Lifetime: 3\n')
    write('Hazards', y)
    # the cloak at the press (curator 2026-12-10 15:20, 'make the effects this'): Xyn's reworked cloak meshes as our own art
    # objects on our own paths (the list's Flame/Frost/Lightning VFX Edit own the vanilla cloak paths), its textures on
    # Xyn's own names; PERMISSIONS UNREAD (Nexus refused the fetch): check before shipping
    for key, nif in XYN_CLOAKS.items():
        src = os.path.join(XYN_RAW, 'meshes', 'magic', nif)
        assert os.path.isfile(src), src
        rel = os.path.join('meshes', 'zenderal', 'prophecy', 'bladestaff', key + '.nif')
        dst = os.path.join(PATCH, 'assets', rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'wb') as fh:
            fh.write(xyn_without_strips(open(src, 'rb').read(), key))
        write('ArtObjects', f"FormKey: {d[key]}\nEditorID: ZP_Prophecy_Bladestaff_{key.capitalize()}Art\nFormVersion: 44\nObjectBounds:\n"
                            f"  First: -8, -8, -8\n  Second: 8, 8, 8\nModel:\n  File: {rel.replace(os.sep, chr(92))}\nType:\n- MagicHitEffect\n")
    for root, _, files in os.walk(os.path.join(XYN_RAW, 'textures')):
        for f in files:
            src = os.path.join(root, f)
            dst = os.path.join(PATCH, 'assets', os.path.relpath(src, XYN_RAW).lower())
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    # the staff's own cloak spells (curator 15:30: 'it didn't change the staff effect cloaks'): the combos' power attack 5
    # cast Enderal's cloak spells (EGO's winning records), whose effects wear the vanilla cloak art + the cloak hit SHADER (the
    # screen-filling mist); copies of EGO's spell + the cloak effect with Xyn's art and no shader, cast by the overlay instead
    for el, sid, mid in (('fire', '03AE9F', '1447E5'), ('frost', '03AEA2', '046235'), ('shock', '03AEA3', '03AEA1')):
        for sub, fid, key in (('Spells', sid, 'spell' + el), ('MagicEffects', mid, 'mgef' + el)):
            src = glob.glob(os.path.join(REF, 'mods', 'EGO', sub, f'* - {fid}_Skyrim.esm.yaml')) or \
                  glob.glob(os.path.join(REF, 'base', 'Skyrim', sub, f'* - {fid}_Skyrim.esm.yaml'))
            assert len(src) == 1, (fid, src)
            y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
            y = re.sub(r'^FormKey: .*$', f'FormKey: {d[key]}', y, count=1, flags=re.M)
            y = re.sub(r'^EditorID: (.*)$', lambda m: f'EditorID: ZP_Prophecy_Bladestaff_{m.group(1)}', y, count=1, flags=re.M)
            if sub == 'Spells':
                assert y.count(f'BaseEffect: {mid}:Skyrim.esm') == 1, fid
                y = y.replace(f'BaseEffect: {mid}:Skyrim.esm', f"BaseEffect: {d['mgef' + el]}")
            else:
                assert re.search(r'^HitShader: .*\n', y, re.M) and re.search(r'^HitEffectArt: .*$', y, re.M), fid
                y = re.sub(r'^HitShader: .*\n', '', y, flags=re.M)
                y = re.sub(r'^HitEffectArt: .*$', f"HitEffectArt: {d['cloak' + el]}", y, flags=re.M)
                # the cloak's aura spell (Association) is our own copy (2026-12-11: scaled by Elementalism in the DLL)
                m = re.search(r'^  Association: ([0-9A-F]{6}):Skyrim\.esm$', y, re.M); assert m, (fid, 'no aura spell')
                aura = bladestaff_spell('aura' + el)
                y = y.replace(m.group(0), f'  Association: {aura}')
                asrc = glob.glob(os.path.join(REF, 'mods', 'EGO', 'Spells', f'* - {m.group(1)}_Skyrim.esm.yaml')) or \
                       glob.glob(os.path.join(REF, 'base', 'Skyrim', 'Spells', f'* - {m.group(1)}_Skyrim.esm.yaml'))
                assert len(asrc) == 1, (m.group(1), asrc)
                ay = open(asrc[0], encoding='utf-8').read().replace('\r\n', '\n')
                ay = re.sub(r'^FormKey: .*$', f'FormKey: {aura}', ay, count=1, flags=re.M)
                ay = re.sub(r'^EditorID: (.*)$', lambda mm: f'EditorID: ZP_Prophecy_Bladestaff_{mm.group(1)}', ay, count=1, flags=re.M)
                write('Spells', ay)
            write(sub, y)
    # the moveset's own dodge look (curator 2026-12-11: "get the bladestaff's original dodge effects"): its plugin's Dodge
    # lesser power = Invisibility under a copy of Dawnguard's vampire Mist Form shader (inky smoke; every texture it names
    # is in Enderal's archives) + a Light effect with the steam shader and the dwarven-sphere art; copied verbatim as our
    # records, the DLL casts the spell at each TK roll (the 'veil'). Its effects carry no duration: 1 s here
    das = {'mistshader': ('EffectShaders', 'DLC1VampireMistformDUPLICATE001 - 00081F'), 'mistinvis': ('MagicEffects', 'Dodge - 000821'),
           'mistlight': ('MagicEffects', 'DodgeEffect - 000820'), 'mistspell': ('Spells', 'Dodge - 000822')}
    for key, (sub, stem) in das.items():
        src = os.path.join(DAS_REF, sub, f'{stem}_DAstaffAnimation.esp.yaml')
        assert os.path.isfile(src), src
        y = open(src, encoding='utf-8').read().replace('\r\n', '\n')
        y = re.sub(r'^FormKey: .*$', f'FormKey: {d[key]}', y, count=1, flags=re.M)
        y = re.sub(r'^EditorID: (.*)$', lambda m: f'EditorID: ZP_Prophecy_BladestaffMist_{m.group(1)}', y, count=1, flags=re.M)
        y = y.replace('00081F:DAstaffAnimation.esp', d['mistshader']).replace('000821:DAstaffAnimation.esp', d['mistinvis'])
        y = y.replace('000820:DAstaffAnimation.esp', d['mistlight'])
        assert 'DAstaffAnimation.esp' not in y, (key, 'a reference into the moveset plugin survived')
        if sub == 'Spells':
            assert y.count('  Data: {}') == 2, key
            # Duration is an integer (Mutagen refuses 0.5): 1 s here, the DLL dispels it after `veilSeconds` 0.5 (with the 0.15 s
            # veil delay and the engine's fade back in, a full second left the body unseen ~0.5 s past the roll; curator 2026-12-11)
            y = y.replace('  Data: {}', '  Data:\n    Duration: 1').replace('Type: LesserPower\n', '')
            y = re.sub(r'^EquipmentType: .*\n', '', y, flags=re.M)
        write(sub, y)
    # Winter Skin's blizzard (curator 2026-12-11: "remove the camera shake from the Blizzard spell"): _60E_FS_Mystical_Blizzard's
    # hazard effect fires BlizzardForceExplosion (Force 100, an image-space modifier within 1760 units = the shake) every tick
    # and puts MAGFrostExpImod's radial blur on the caster; its freeze effect coats the caster in the frost-cloak white mist
    # shader. Copies: the explosion without modifier / force / IS radius, the effects without the modifier and the shader
    b = {k: bladestaff_spell(k) for k in BLADESTAFF_SPELLS}
    for key, sub, fid in (('blizzard', 'Spells', '07E8E4'), ('blizzardhaz', 'MagicEffects', '0B79FE'),
                          ('blizzardfreeze', 'MagicEffects', '0F3936'), ('blizzardexp', 'Explosions', '0B7A05'),
                          ('blizzardhazd', 'Hazards', '0B7A04'), ('blizzardhazspell', 'Spells', '0B7A02')):
        src = glob.glob(os.path.join(REF, 'mods', 'EGO', sub, f'* - {fid}_Skyrim.esm.yaml')) or \
              glob.glob(os.path.join(REF, 'base', 'Skyrim', sub, f'* - {fid}_Skyrim.esm.yaml'))
        assert len(src) == 1, (fid, src)
        y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
        y = re.sub(r'^FormKey: .*$', f'FormKey: {b[key]}', y, count=1, flags=re.M)
        y = re.sub(r'^EditorID: (.*)$', lambda m: f'EditorID: ZP_Prophecy_Bladestaff_{m.group(1)}', y, count=1, flags=re.M)
        if key == 'blizzard':
            assert y.count('BaseEffect: 0B79FE:Skyrim.esm') == 1 and y.count('BaseEffect: 0F3936:Skyrim.esm') == 1, fid
            y = y.replace('BaseEffect: 0B79FE:Skyrim.esm', f"BaseEffect: {b['blizzardhaz']}").replace('BaseEffect: 0F3936:Skyrim.esm', f"BaseEffect: {b['blizzardfreeze']}")
        elif key == 'blizzardhaz':
            y, n = re.subn(r'^ImageSpaceModifier: .*\n', '', y, flags=re.M); assert n == 1, fid
            # 2026-12-11 14:20 (curator, full Mana: "the animation plays as though it casts it, but it doesn't"): the effect is
            # NoRecast with a 30 s duration, so a second blizzard inside the first's 30 s is dropped by the engine (4 of the
            # 8 casts in the 14:05 log) and the first storm stays where it was cast. Recastable: every finisher raises a storm
            y, n = re.subn(r'^- NoRecast\n', '', y, flags=re.M); assert n == 1, fid
            y, n = re.subn(r'^Explosion: .*$', f"Explosion: {b['blizzardexp']}", y, flags=re.M); assert n == 1, fid
            # 2026-12-11 14:05 (recording 13:58: radial blur + shake every ~0.65 s, the first two fixes changed nothing): the
            # effect's `magicPlaceActivatorScript` places ITS `ExplosionRef` property - the ORIGINAL BlizzardForceExplosion -
            # every 0.65 s, never the record's Explosion field. The property goes to our copy too
            y, n = re.subn(r'^(      Object: )0B7A05:Skyrim\.esm$', lambda m: m.group(1) + b['blizzardexp'], y, flags=re.M); assert n == 1, fid
            assert '0B7A05:Skyrim.esm' not in y, fid
            y, n = re.subn(r'^  Association: 0B7A04:Skyrim\.esm$', f"  Association: {b['blizzardhazd']}", y, flags=re.M); assert n == 1, fid
        elif key == 'blizzardhazd':
            y, n = re.subn(r'^Spell: 0B7A02:Skyrim\.esm$', f"Spell: {b['blizzardhazspell']}", y, flags=re.M); assert n == 1, fid
        elif key == 'blizzardhazspell':
            pass   # verbatim: the DLL scales its damage
        elif key == 'blizzardfreeze':
            y, n = re.subn(r'^HitShader: .*\n', '', y, flags=re.M); assert n == 1, fid
        else:
            y, n = re.subn(r'^ImageSpaceModifier: .*\n', '', y, flags=re.M); assert n == 1, fid
            y, n = re.subn(r'^Force: .*$', 'Force: 0', y, flags=re.M); assert n == 1, fid
            y, n = re.subn(r'^ISRadius: .*$', 'ISRadius: 0', y, flags=re.M); assert n == 1, fid
            # 2026-12-11 13:50 (curator: blur + camera shake still there after the modifier/force went): the engine shakes the
            # camera for ANY explosion that has a sound: SkyrimSE 1.7.104 function 43869 (the start step Explosion::Update
            # 43836 runs once) plays Sound1/Sound2 and, if either handle is valid, calls ShakeCamera(17.18 x radius) - here
            # 1000 - every hazard tick (disassembled). No sound on the copy = no shake; the hazard's own storm loop 01995C stays
            y, n = re.subn(r'^Sound[12]: .*\n', '', y, flags=re.M); assert n == 1, fid
        write(sub, y)
    # the storm bolts on the chain's beam (BLADESTAFF_SPARKS)
    sp = {k: bladestaff_spark(k) for k in BLADESTAFF_SPARKS}
    # spark1 (every storm light swing) is Enderal's RANK-0 Blazing Spark NPC 02DD29 (21 + half to Magicka), the ID the moveset's own
    # ini names for $DASs1, in step with the fire swing's Firebolt 20 and the frost swing's Ice Spike 15; the rank-1 spell (37) that
    # stood here until 2026-12-11 14:30 made the storm swings hit twice as hard (curator). spark2 47 = the fire/frost fifth swings
    for key, sub, fid, plugin in (('sparkme', 'MagicEffects', '01CEA8', 'Skyrim.esm'), ('spark1', 'Spells', '02DD29', 'Skyrim.esm'),
                                  ('spark2', 'Spells', '00DB66', FS_ESM), ('spark5', 'Spells', '00DB6A', FS_ESM)):
        src = glob.glob(os.path.join(REF, 'mods', 'EGO', sub, f'* - {fid}_{plugin}.yaml')) or \
              glob.glob(os.path.join(REF, 'base', 'EnderalFS' if plugin == FS_ESM else 'Skyrim', sub, f'* - {fid}_{plugin}.yaml'))
        assert len(src) == 1, (fid, src)
        y = open(src[0], encoding='utf-8').read().replace('\r\n', '\n')
        y = re.sub(r'^FormKey: .*$', f'FormKey: {sp[key]}', y, count=1, flags=re.M)
        y = re.sub(r'^EditorID: (.*)$', lambda m: f'EditorID: ZP_Prophecy_Bladestaff_{m.group(1)}', y, count=1, flags=re.M)
        if key == 'sparkme':
            y, n = re.subn(r'^Projectile: 058E9C:Skyrim\.esm$', 'Projectile: 0A9D92:Skyrim.esm', y, flags=re.M); assert n == 1, fid
        else:
            y, n = re.subn(r'^- BaseEffect: 01CEA8:Skyrim\.esm$', f"- BaseEffect: {sp['sparkme']}", y, flags=re.M); assert n == 1, fid
        write(sub, y)
    # Starlight's Supernova explosions are the pack's own (curator 2026-12-11 07:25: "just restore Starlight to its intended
    # effects"): the smoke-free mesh copies (tools/10) and an override of its four explosions without their 3 s screen blur
    # (built 07:22) were both withdrawn the same morning. Nothing of ours touches the pack's impact chain now
    print(f"Bladestaff dodge: 22 records 0x{BLADESTAFF_DODGE_FIRST_ID:03X}+ (Shatter Step, Veil, 4 trails, 3 Xyn cloak arts, 3 cloak spells, the moveset's mist dodge)")



def smite_empowered(key):
    return f'{SMITE_EMPOWERED_FIRST_ID + SMITE_EMPOWERED.index(key):06X}:{MOD}'


def write_smite_empowered(write, faith):
    """Relentless's Smite: hit spell -> effect -> explosion -> sky-bolt activator -> pillar hazard + beam spell, each a
    copy of Smite's own record with the next link repointed, the two damage spells scaled. Run after every other
    record is on disk."""
    e = {k: smite_empowered(k) for k in SMITE_EMPOWERED}

    def read(fk):
        h, plugin = fk.split(':', 1)
        assert plugin == MOD, fk
        ps = glob.glob(os.path.join(ESP, '*', f'* - {h}_{MOD}.yaml'))
        assert len(ps) == 1, (fk, ps)
        return os.path.basename(os.path.dirname(ps[0])), open(ps[0], encoding='utf-8').read().replace('\r\n', '\n')

    def field(t, pat, what):
        m = re.search(pat, t, re.M)
        assert m, f'Smite chain: no {what}'
        return m.group(1)

    def bump(m):
        v = round(float(m.group(2)) * SMITE_EMPOWERED_MULT, 4)
        return f'{m.group(1)}{int(v) if v == int(v) else v}\n'

    def copy(src, key, edid, subs=(), scale=False):
        ty, t = read(src)
        for pat, repl in ((r'^FormKey: .*$', f'FormKey: {e[key]}'), (r'^EditorID: .*$', f'EditorID: {edid}')):
            t, n = re.subn(pat, repl, t, count=1, flags=re.M)
            assert n == 1, (edid, pat)
        for old, new in subs:
            n = t.count(old)
            assert n >= 1, (edid, old)
            t = t.replace(old, new)
        if scale:
            # the damage effects are this plugin's; the beams' stagger push (Skyrim.esm 0153D3) keeps its 0.25
            t, n = re.subn(rf'(- BaseEffect: [0-9A-F]{{6}}:{re.escape(MOD)}\n  Data:\n(?:    .*\n)*?    Magnitude: )(\S+)\n',
                           bump, t)
            assert n == 2, (edid, 'damage effects scaled', n)
        write(ty, t)
        return t

    hit, eff = faith['smitespell'], faith['smiteme']
    _, efft = read(eff)
    expl = field(efft, r'Name: ExplosionRef\n      Object: (.+?)\s*$', 'ExplosionRef on the Smite effect')
    _, explt = read(expl)
    acti = field(explt, r'^PlacedObject: (.+?)\s*$', "PlacedObject on Smite's explosion")
    _, actit = read(acti)
    hazd = field(actit, r'Name: DamageEffect\n      Object: (.+?)\s*$', "DamageEffect on the sky-bolt")
    beams = field(actit, r'Name: LightshaftSpell\n      Object: (.+?)\s*$', "LightshaftSpell on the sky-bolt")
    _, hazdt = read(hazd)
    pillar = field(hazdt, r'^Spell: (.+?)\s*$', "Spell on the pillar hazard")
    write('Keywords', f"FormKey: {e['kw']}\nEditorID: ZP_SmiteEmpowered\nColor: '#00000000'\n")
    copy(pillar, 'pillar', 'ZP_Holy_LightshaftHazardDamage_Empowered', scale=True)
    copy(beams, 'beams', 'ZP_Holy_LightshaftScatterProjSpell_Empowered', scale=True)
    copy(hazd, 'hazard', 'ZP_Holy_LightshaftDamageHazard_Empowered', [(f'Spell: {pillar}\n', f"Spell: {e['pillar']}\n")])
    copy(acti, 'activator', 'ZP_Holy_LightshaftActivator_Empowered',
         [(f'Name: DamageEffect\n      Object: {hazd}\n', f"Name: DamageEffect\n      Object: {e['hazard']}\n"),
          (f'Name: LightshaftSpell\n      Object: {beams}\n', f"Name: LightshaftSpell\n      Object: {e['beams']}\n")])
    copy(expl, 'explosion', 'ZP_Holy_LightShaftExpSpawnActivator_Empowered',
         [(f'PlacedObject: {acti}\n', f"PlacedObject: {e['activator']}\n")])
    copy(eff, 'effect', 'ZP_Prophecy_SmiteEmpowered_Effect',
         [(f'Name: ExplosionRef\n      Object: {expl}\n', f"Name: ExplosionRef\n      Object: {e['explosion']}\n")])
    t = copy(hit, 'hitspell', 'ZP_Prophecy_SmiteEmpowered_HitSpell', [(f'- BaseEffect: {eff}\n', f"- BaseEffect: {e['effect']}\n")])
    assert t.count(f"- BaseEffect: {e['effect']}\n") == 2 and eff not in t, "Relentless's Smite: both rolls repointed"
    print(f"Relentless's Smite: {len(SMITE_EMPOWERED)} records 0x{SMITE_EMPOWERED_FIRST_ID:03X}+, x{SMITE_EMPOWERED_MULT}")


def write_set_counters(write):
    for i, tree in enumerate(SET_COUNTER_TREES):
        fid = SET_COUNTER_FIRST + i
        for p in glob.glob(os.path.join(ESP, 'Globals', f'* - {fid:06X}_*')): os.remove(p)
        write('Globals', f'MutagenObjectType: GlobalShort\nFormKey: {fid:06X}:{MOD}\nEditorID: ZP_SetCount_{tree}\nData: 0\n')


# The sets' last tier: 4 pieces worn, 3 for the Dust Pit Brawler (no helm). Its "talent" half lives on Prophecy's own
# records, gated on the counter (Smite, Consecrate Dead, Iron Fist, Arcane Arsenal, Andrasta's Owl, Blink Step, the
# Utility Droid; the Clockwork Turret reads it in ZP_ClockworkTurretEffect), or in the DLLs (Rage, Ricochet, Invoker,
# Darkness). The descriptions are the sets plugin's (src/ProphecySets/tools/01-build-sets.py, SETS).
SET_FULL_PIECES = {'MartialArts': 3}
# the DLL halves: Bloodsworn Rage +20% (curator 2026-11-19: "Rage builds 20% faster"), Powder Duelist Ricochet +20,
# Dust Pit Brawler Invoker every 5th unarmed hit (DRAGONS_BREATH['Every'] without it), Veilwalker Darkness x1.5
SET_DLL = {'RageBonus': 0.2, 'RicochetBonus': 20, 'InvokerEvery': 5, 'DarknessGather': 1.5}


def set_count(tree):
    return f'{SET_COUNTER_FIRST + SET_COUNTER_TREES.index(tree):06X}:{MOD}'


def set_cond(tree, worn=True, pad='  '):
    """A condition list item: the tree's armor set at its last tier (worn) or not (worn=False)."""
    return (f'{pad}- MutagenObjectType: ConditionFloat\n'
            f'{pad}  CompareOperator: {"GreaterThanOrEqualTo" if worn else "LessThan"}\n'
            f'{pad}  Data:\n{pad}    MutagenObjectType: GetGlobalValueConditionData\n{pad}    Global: {set_count(tree)}\n'
            f'{pad}  ComparisonValue: {SET_FULL_PIECES.get(tree, 4)}\n')


def set_gate(effect, tree, worn=True):
    """A spell effect ("- BaseEffect: ..." block) with the set condition added to its conditions."""
    if '\n  Conditions:\n' not in effect:
        effect += '  Conditions:\n'
    return effect + set_cond(tree, worn)


def set_bonus_effects(t, tree, scale, what):
    """Appends to a spell a copy of each of its effects at `scale` of its magnitude, held only while the tree's set is
    worn in full: Consecrate Dead's heal +50% = its two restore effects again at half magnitude."""
    m = re.search(r'^Effects:\n((?:[- ].*\n)*)', t, re.M)
    assert m, f'{what}: no Effects'
    add = ''
    for e in re.findall(r'^- BaseEffect: .*\n(?:  .*\n)*', m.group(1), re.M):
        mag = re.search(r'^    Magnitude: (\S+)$', e, re.M)
        assert mag, f'{what}: an effect without a magnitude'
        v = float(mag.group(1)) * scale
        e = e.replace(mag.group(0), f'    Magnitude: {int(v) if v == int(v) else v}')
        add += set_gate(e, tree)
    assert add, f'{what}: no effects'
    return t[:m.end()] + add + t[m.end():]
STAGGER_LOCKOUT_KW = 0xB4C   # ZP_StaggerLockout, carried by Zenderal - Enemy Threat's boss lockout effect: never move it
STAGGER_MGEFS = 10           # Prophecy's Stagger-archetype effects today; the guard asserts the count


def guard_staggers(write):
    """Bosses can't be stun-locked (curator 2026-11-13, Zenderal - Enemy Threat): for a few seconds after a stagger a
    boss carries an effect with keyword ZP_StaggerLockout, and none of Prophecy's stagger effects (Seismic Stomp's
    chain, the Utility Droid, Point Blank, Stunning Blows, Pinning Shot, Lockjaw, the Holy Templar staggers) land on
    an actor with it. The keyword lives here, not in Enemy Threat, because Enemy Threat masters Prophecy.
    The condition goes FIRST and without OR: Skyrim groups ORs before ANDs, so a leading AND applies to the rest."""
    kw = f'{STAGGER_LOCKOUT_KW:06X}:{MOD}'
    write('Keywords', f"FormKey: {kw}\nEditorID: ZP_StaggerLockout\nColor: '#00000000'\n")
    guard = ('- MutagenObjectType: ConditionFloat\n  Data:\n    MutagenObjectType: HasMagicEffectKeywordConditionData\n'
             f'    Keyword: {kw}\n')
    n = 0
    for p in sorted(glob.glob(os.path.join(ESP, 'MagicEffects', '*.yaml'))):
        t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
        if not re.search(r'^  Type: Stagger$', t, re.M):
            continue
        assert kw not in t, p
        if re.search(r'^Conditions:$', t, re.M):
            t = re.sub(r'^Conditions:\n', 'Conditions:\n' + guard, t, count=1, flags=re.M)
        else:
            t = t.rstrip('\n') + '\nConditions:\n' + guard
        open(p, 'w', encoding='utf-8', newline='\r\n').write(t)
        n += 1
    assert n == STAGGER_MGEFS, f'{n} stagger effects guarded, expected {STAGGER_MGEFS}: check each new one, then update'


def write_menu(nodes, nodeperk, write, grants):
    """The perk menu is Enderal's UIExtensions list menu, run by ZP_ProphecyMenu on quest ZP_ProphecyInit 0x807.
    Custom Skills Framework was dropped 2026-10-21: the Skyrim perk screen it draws on does not work in Enderal 2.1
    (four in-game tests, see arch-docs/patches/Prophecy.md). Writes one description box per perk, the quest's
    script properties, and points the power's effect at the quest.
    2026-10-21: the menu is B612's traits card menu (the one Biggie Traits uses) - one card per perk with a
    thumbnail at Interface/ProphecyPics/<perk EditorID>.dds (art: see arch-docs/patches/Prophecy.md)."""
    order = [n[0] for _, _, ns in TREES for n in ns]
    descs, images = [], []
    for nid in order:
        p = glob.glob(os.path.join(ESP, 'Perks', f'* - {nodeperk[nid].split(":")[0]}_*'))[0]
        t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
        val = lambda key: re.search(rf'^{key}:\n  TargetLanguage: English\n  Value: (.*)$', t, re.M).group(1)
        def unq(v):
            if v.startswith("'"): return v[1:-1].replace("''", "'")
            if v.startswith('"'): return json.loads(v)     # Spriggit's double-quoted scalars: Arcane Echo's showed \" (2026-10-24)
            return v
        # the talent's name heads its description (curator 2026-10-24). B612's card menu shows the description as plain
        # text (b612_traitsmenut.swf updateDetails sets ItemText_tf.text, not htmlText), so a line of its own, no markup.
        # The talent's name heads its description (curator 2026-10-24), added by ZP_ProphecyMenu at runtime with a
        # Papyrus "\n": Mutagen stores every line break here as CRLF (even a lone CR), and B612's plain-text field
        # breaks on CR and LF alike, so a stored "\n\n" showed a huge gap. The array holds the bare description.
        descs.append(unq(val('Description')))
        images.append(f'ProphecyPics/{ed(t)}.dds')
    strs = lambda xs: ''.join("      - '" + x.replace("'", "''") + "'\n" for x in xs)
    # double-quoted YAML, so the header's line break survives (a single-quoted scalar folds a newline into a space)
    dqstrs = lambda xs: ''.join('      - "' + x.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"\n' for x in xs)
    pos = {nid: k for k, nid in enumerate(order)}
    # capstones need level 30 (curator 2026-10-25): the talent after each tree's W2 stat talent
    caps = {n for n in order if nodes[n][5] and nodes[n][5][0] in {w2[0] for _, _, w2 in STAT_NODES.values()} | HAND_W2}
    caps |= EXTRA_CAPSTONES
    assert len(caps) == len(TREES) - len(NO_WOVEN_CAPSTONE) + len(EXTRA_CAPSTONES), ('capstones', sorted(caps))
    levelreq = [CAPSTONE_LEVEL if n in caps else 0 for n in order]
    assert all(RIVALS.get(b) == a for a, b in RIVALS.items()), 'RIVALS must pair both ways'
    rival = [pos[RIVALS[n]] if n in RIVALS else -1 for n in order]
    pa = [pos[nodes[n][5][0]] if nodes[n][5] else -1 for n in order]
    pb = [pos[nodes[n][5][1]] if len(nodes[n][5]) > 1 else -1 for n in order]
    objs = lambda fks: ''.join(f"      - Name: ''\n        Object: {fk}\n" for fk in fks)
    ints = lambda xs: ''.join(f'      - {x}\n' for x in xs)
    prop = lambda name, fk: (f'    - MutagenObjectType: ScriptObjectProperty\n      Name: {name}\n      Object: {fk}\n')
    # points already handed out (AwardPoints pays level/5 minus this). Written here: it was once lost from the YAML,
    # the property resolved to None and every open paid the full level/5 again.
    for p in glob.glob(os.path.join(ESP, 'Globals', '* - 000809_*')): os.remove(p)
    write('Globals', f'MutagenObjectType: GlobalShort\nFormKey: 000809:{MOD}\nEditorID: ZP_ProphecyPointsEarned\nData: 0\n')
    pw_i, pw_s = perk_powers(ESP, [nodeperk[n] for n in order])
    for nid, form in grants.items():             # extra forms granted like the powers (a Shout needs this; none today)
        if nid not in pos:                           # a retired talent's grant (SORC_RETIRED): nothing to teach
            continue
        pw_i.append(pos[nid]); pw_s.append(form)
    print('powers granted by the menu:', pw_s)
    gift_i, gift_s, gift_f, gift_id = gift_props(ESP, pos)
    # tree choice box + where each tree starts in the tree-major arrays (last entry = total)
    starts, k = [], 0
    for _, _, ns in TREES:
        starts.append(k); k += len(ns)
    starts.append(k)
    btn = lambda s: f'- Text:\n    TargetLanguage: English\n    Value: {s}\n'
    for p in glob.glob(os.path.join(ESP, 'Messages', '* - 00080D_*')): os.remove(p)
    # buttons: the trees, then Respec (index = number of trees), then Cancel (ZP_ProphecyMenu.OnUpdate reads them so)
    write('Messages', f'FormKey: 00080D:{MOD}\nEditorID: ZP_ProphecyMenu\nDescription:\n  TargetLanguage: English\n'
                      '  Value: Which prophecy will you read?\nINAM: 0x00000000\nFlags:\n- MessageBox\nMenuButtons:\n' +
                      ''.join(btn(TREE_DISPLAY.get(t, t)) for t, _, _ in TREES) + btn('Respec') + btn('Cancel'))
    # the respec confirm box (curator 2026-11-09): button 0 = yes
    for p in glob.glob(os.path.join(ESP, 'Messages', f'* - {RESPEC_MSG:06X}_*')): os.remove(p)
    write('Messages', f'FormKey: {RESPEC_MSG:06X}:{MOD}\nEditorID: ZP_ProphecyRespecConfirm\nDescription:\n  TargetLanguage: English\n'
                      '  Value: Forget every Prophecy talent and take back all your points?\nINAM: 0x00000000\nFlags:\n- MessageBox\nMenuButtons:\n' +
                      btn('Forget them all') + btn('Keep them'))
    # The menu arrays go on the quest (what a new save starts with) AND on the power's effect, whose instance is
    # created from the plugin on every cast and passed to ZP_ProphecyMenu.Refresh: a running quest keeps its old
    # property values in the save, so without this new perks never reached existing saves (2026-10-22).
    arrays = ('    - MutagenObjectType: ScriptObjectListProperty\n      Name: Perks\n      Objects:\n' + objs(nodeperk[n] for n in order) +
              '    - MutagenObjectType: ScriptStringListProperty\n      Name: Descriptions\n      Data:\n' + dqstrs(descs) +
              '    - MutagenObjectType: ScriptStringListProperty\n      Name: Images\n      Data:\n' + strs(images) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: ParentA\n      Data:\n' + ints(pa) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: ParentB\n      Data:\n' + ints(pb) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: PowerPerk\n      Data:\n' + ints(pw_i) +
              '    - MutagenObjectType: ScriptObjectListProperty\n      Name: PowerSpell\n      Objects:\n' + objs(pw_s) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: TreeStart\n      Data:\n' + ints(starts) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: GiftPerk\n      Data:\n' + ints(gift_i) +
              '    - MutagenObjectType: ScriptObjectListProperty\n      Name: GiftItem\n      Objects:\n' + objs(gift_s) +
              '    - MutagenObjectType: ScriptStringListProperty\n      Name: GiftFile\n      Data:\n' + strs(gift_f) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: GiftFormID\n      Data:\n' + ints(gift_id) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: LevelReq\n      Data:\n' + ints(levelreq) +
              '    - MutagenObjectType: ScriptIntListProperty\n      Name: Rival\n      Data:\n' + ints(rival))
    write('Quests',
          f'FormKey: 000807:{MOD}\nEditorID: ZP_ProphecyInit\nVirtualMachineAdapter:\n  Scripts:\n'
          '  - Name: ZP_ProphecyInit\n    Properties:\n' + prop('ZP_ProphecyPower', f'000805:{MOD}') +
          '  - Name: ZP_ProphecyMenu\n    Properties:\n' +
          prop('ZP_ProphecyMenuMsg', f'00080D:{MOD}') + prop('ZP_ProphecyPoints', f'000802:{MOD}') +
          prop('ZP_ProphecyPointsEarned', f'000809:{MOD}') + arrays +
          "  FileName: ''\nFlags:\n- StartGameEnabled\n- RunOnce\nNextAliasID: 0\n")
    p = glob.glob(os.path.join(ESP, 'MagicEffects', '* - 000806_*'))[0]
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    t2 = re.sub(r'(  - Name: ZP_ProphecyPowerEffect\n    Properties:\n)(?:    - .*\n(?:      .*\n)*)+',
                lambda m: m.group(1) + prop('MenuQuest', f'000807:{MOD}') + arrays, t, count=1)
    assert t2 != t or 'Name: MenuQuest' in t, 'power effect VMAD not rewritten'
    open(p, 'w', encoding='utf-8', newline='\r\n').write(t2)
    csf = os.path.join(PATCH, 'csf')
    if os.path.isdir(csf): shutil.rmtree(csf)


if __name__ == '__main__':
    main()
