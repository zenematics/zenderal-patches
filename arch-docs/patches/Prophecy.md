# Prophecy

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Prophecy.esp` + scripts + Ordinator/Subclasses assets
- **Block:** `0x800–0xBDE` (**Gadget Battery `0xBCF–0xBDE` since 2026-12-11 (`0xBDE` = the Starling Power Armor's shockwave, cast by Rage DLL 1.41.0 on each armor blow; its melee x2 via the race's attack multipliers; lightning charges the battery: +1% a hit (Rage DLL 1.43.0, 2026-12-26), +5% a kill), Landmines + Cryo Grenade `0xBDF–0xBF2`; **faction `ZP_PlayerAllies 0xBF3`: the player's teammates, summons and effigies never fight or hurt each other** (Rage DLL 1.44.0 `AllyTick`, 1.45.0 no damage, 2026-12-26; they were strangers to each other in PlayerFaction; unverified); **Landmines strip 50 Magic Resistance and the Cryo Grenade 25 Shock Resistance for 120 s** (`0xBF4–0xBF6`, `write_gadget_sunder`) **and both are thrown overhand in both views, over any drawn weapon** (the first build, on the shout clips, showed nothing: the wind-up is cut when the key is let go, the arms half-blended with the run; since 2026-12-26 evening Rage DLL 1.46.0 takes their `shoutStart`, `ZP_GadgetThrow` plays `tools/14`'s clips on the Offset Movement Animation overlay `OffsetGPMA` already in both 0_master graphs, the free hand throws, one clip per hip turn / first-person spine place; verified in game 2026-12-26); **a landmine and the tripwire deal 40 + 6 per player level** (`0xBF7`-`0xBF8`, `MINES['DamagePerLevel']`, set by the scripts); **the Cryo Grenade is a primer: flat 25 frost, half armor (`ZP_CryoSunderEffect`) and -25 Shock Resistance for 120 s, freezes only non-boss enemies up to the player's level** (`ActorTypeBoss` checked: 67 of 91 bosses are not Unique; Ice Shot's and Snowveil's freezes check it too; unverified), **Druidic rework 2026-12-26: Aspect of the Raven / Serpent / Cat / Bear (`0xBF9–0xC11`; the Cat was the Snow Leopard until 2026-12-27): while the player fights within 512 units of the Aspect's totem (Tree = ravens, Water = serpents, Earth = snow leopard + bear, FLSTs `0xC29–0xC2B` since 2026-12-27) the Aspect's creatures (Triumvirate's, the bear our summonable copy of EGO's) are called for 45 s and pointed at ranged / people and animals / melee enemies (`ZP_AspectEffect`; re-aimed at most every 6 s since 2026-12-27: a `StartCombat` every poll had frozen them); capstone Full Moon (`0xC12–0xC1B`, shout, 300 s own cooldown): 3 werewolves (Fog Wood's record shape) as teammates for 60 s (`ZP_FullMoonEffect`); Force of Nature hangs off Bramble Growth now; crosses v2's `0xC00` block (v2 dormant); unverified); **Shadow Clone `0xC1C–0xC28` (2026-12-26/27, second Shadow capstone off Nightfall): the Darkness DLL (1.8.0) sees the real, spent, crouched Nightblade dash and the player's weapon hit on that enemy within 3 s, and sends mod event `ZP_ShadowCloneHit` to the perk's constant ability `0xC27`-`0xC28` (`ZP_ShadowClonePlayerEffect`; the proc carries nothing of ours: its re-cast on every attack start wiped the first night's mark effect, `0xC1D` retired); ONE faceless shadow (own NPC `0xC23`, 2.1 race `013746`, Set of the Veilwalker by `GetFormFromFile`, iron dagger, 30 Health, Triumvirate's Shadowform silhouette shader) rises behind it, swings and strikes for the weapon's base damage blamed on the player (its own blows x0), then lingers 20 s as a teammate decoy; at most 3 living (FLST `0xC26`); a blade kill = 5 Darkness back, a shadow an enemy kills = 2 (mod event `ZP_DarknessAdd`, Darkness DLL 1.7.0; own ability `0xC24`-`0xC25`); six rounds in one night, unverified**; **the ravens (Aspect + Force of Nature) fly by script like Andrasta's Owl since 2026-12-27** (own raven copy `0xC2D` + ability `0xC2E`-`0xC2F`, `ZP_AspectRavenFlightEffect`: Triumvirate's raven creature never moves on its own in Enderal; unverified); **the totems' hand art is 26 small real leaves swirling round the hand with 6 faint wind streaks** (ARTO `0xC2C` on the 3 owned totem MGEFs + Triumvirate's green Verdant hand light; `tools/15` build 3 on Dragonborn's Whirlwind Cloak hands: a casting art's nodes only move through tracks in all its controller sequences, never a lone `NiTransformController`; unverified), **Entangle `0xC30–0xC3F` (2026-12-27, passive off Bramble Growth): the player's hits and harmful spells wrap the enemy in vines, -25% speed for 5 s (`ZP_EntangleEffect`, four sizes of our vine mesh from `tools/16`, in Patch Collection; a hit art hangs at the feet unless tagged `NamedNode&MagicEffectsNode`); unverified**, next free `0xC40`)**; **Sorcerer's Wand `0xC6D–0xC72` (2026-12-29): a second Sorcery root beside the Arcane Bladestaff (both learnable; a RIVALS pair for an hour), gifting Hogwarts in Skyrim's Blue Wand `000894` (the Magic Wand `0008A0` until 2026-12-30), five talents gating the wand's casts in the Rage DLL's wand table - [`SorceryWand.md`](SorceryWand.md); next free `0xC73`; the wand gift is a `GetFormFromFile` lookup (`GiftFile` / `GiftFormID`, `SetExternalGifts`), so Prophecy does NOT master `Dovapotter.esp`; unverified**; **masters `Aero.esl`, `KittySpellPack01/02.esl`, `Supernova.esl`** since 2026-10-27 - Kittytails' packs, see KittytailsPacksClean - **and `Shatterveil.esp`** since 2026-10-28 (its DLL runs the effigies/wyrm; installed without its SkyPatcher tome list, wyrm songs off in its ini); Druid's Twister `0xA9E` (**since 2026-12-27 two spells of our own, `0xC40–0xC56`: Twister = 5 small twisters in a cone (gust Cone projectiles on `tools/17`'s scaled Aero funnel, 25 physical + knockback), Tornado = a new node off it, one large twister that hunts the nearest enemy 12 s, 24/s physical, throws non-bosses up every 3 s, and takes fire/frost/shock from a spell the player casts at it (`ZP_TornadoEffect` hears the cast animation events); Aero's Twister retired off saves; next free `0xC57`; unverified**); Sorcerer tree `0xA9F–0xAB8`: their spells renamed for Enderal and repriced by override; Shatterveil's Blink Step is the root, a lesser power costing 35 Mana (`0xAE1`), Twin Effigies (sor6) climbs its tiers with Psionics (`ZP_SpellTierWatch` ability `0xADC–0xADD`; Bursting Effigy's `0xADA–0xADB` retired; **its effigies cast their own chain lightning `0xB86` since 2026-11-20, landing only on actors hostile to the player: a chain explosion leaps to anyone near the struck actor, and the bolts leave the effigy, so the player took 40 a leap (evLRise); unverified; **since 2026-12-10 the effigies fight with spells only: Prophecy overrides Shatterveil's decoy base `000F01` with a magic-only combat style `0xB94` (melee/unarmed/ranged/staff 0, magic 10) and `0xB86` as its AI spell, so no fists (curator); next free `0xBA5`; unverified**), Orbit Ward raised while casting (`ZP_CastWardEffect` `0xADE–0xADF`; since 2026-11-14 only a hand without a staff-type weapon counts: pistol shots and reloads raised and held it, player report; **same day nerfed**: casts Prophecy's own shield `0xB76–0xB77` instead of Shatterveil's whole-hit wards, and Rage DLL 1.8.0's detour on hit processing ID 38586 halves the next 2 weapon/arrow/claw hits, then dispels it - `ORBIT_SHIELD`), Gravity Well absorbs 20 Health per enemy (`0xAE2` on Celestial Vortex's hazard spell `000826`), the shout's slow time moved onto Enderal's `13FB41` (Shatterveil's vanilla `048ACD` is missing) and the curator's glass-impact `.wav` as its words' Release sound `0xAE0` (Shatterveil's own wyrm sounds are silent on 1.7.104), Blink Step 20 Mana, Veil Wyrm shout capstone (menu teaches all words) carrying Mana Burn's buff (marker `0xAB6`, restore `0xAD3`, aura `0xAD7`, half-cost perk entry; no fever); Mana Burn's spell/power `0xAB5`, `0xAB7–0xAB8` retired, never reuse; Drowning Orb drain `0xAD4`; Drowning Orb's player regen is a script ability `0xAD5–0xAD6` (the orb hazard never hits its caster); Ice Shot is a shout talent `0xAD8`–`0xAD9` with Flame Shot's 110 s cooldown (menu grants it, takes back the old power); Drowning Orb is Elementalism + frost keyword, 39 Mana; Rage tree `0xAB9–0xAD2`: stacks counted by `ZenProphecyRage.dll` (`src/Prophecy/rage`, TESHitEvent - never ApplyCombatHitSpell, EGO/Enderal already use it), A Dark Warrior's Tale actions by power-attack direction (1.6.3: a hit within 2.5 s of a power-attack start counts as one even without the hit event's flag, which first-person hits lost, 2026-11-09; 1.6.4: hits on corpses build nothing, 2026-11-12; 1.7.1: side/back read from DMK's `DirecionalCycleMoveset`, the variable FHR's own side/back power attacks key on, 2026-11-14), Vehemence capstone, meter = Oxygen Meter 2's SWF in our own menu; 140 talents, past 128 - `ZP_ProphecyMenu.Refresh` warns in game if the arrays were cut; Shadow tree `0xA6E–0xA81`: Triumvirate's Shadow spells granted by the menu, Shade Veil `0xAE6–0xAE9` (mist + 50% harder to detect while sneaking), Darkness `0xAEA–0xAEC` (`ZenProphecyDarkness.dll`, `src/Prophecy/darkness`: fills in darkness, pays for the Shadow spells instead of Mana, Nightfall = full meter, no fever), Darkness talent `0xAED–0xAF2` (copied Triumvirate Darkness spell with a dark-mist hazard), Nightblade on Darkness `0xAF3–0xAF4` (**owns** Triumvirate's proc `335B4F` and buff `335B49`'s description: no Mana drain; since 2026-11-15 the cast costs the full meter and **the dash does no damage at all** (proc's `335B51` at magnitude 0, no DLL damage; a tester dashed for 70-100 every few seconds) **and a dash needs a FULL meter and spends it** (the proc's 6 effects gated on `GetGlobalValue ZP_Darkness >= 10`; DLL 1.4.2 `fullOnly`, 2026-11-16); **no spell since 2026-11-16: the perk carries a constant ability `0xB79`–`0xB7A` (the buff's `TVR_BlinkStrikes_Script`), the DLL (1.5.0 `retiredSpells`) takes `330A43` off saves at load; 1.5.1 plays the buff's Rift art + release sound on the player at each dash; **2026-11-16 evening (Kenir: light attacks dash, no sneak attack): `TVR_BlinkStrikes_Script` casts the proc on `PowerAttack_Start_End`, which SIGMA's/JellyFish's FIRST-PERSON light-attack clips carry, so every proc effect also needs `IsPowerAttacking` on the player and DLL 1.5.2 spends only inside a power attack; the proc's six effects `335B4B–4E`/`335B51`/`381AFB` were all Hostile (alerting the enemy at the cast, before the blade), now **owned** minus Hostile**; a player kill of the enemy dashed to within 8 s refunds 3 Darkness (Darkness DLL 1.4.0 `DeathSink`; 1.3.1 opens the free-follow-up window for Nightfall only)); no Shadow spell touches Mana (2026-10-30: **owns** Draining Shroud's cloak `31C5BE` (no Magicka absorb; its absorb ticks build Darkness, DLL 1.3.0; **since 2026-12-09 both proc effects need `IsInCombat` on the caster**: its Hostile absorb landed on unaware enemies and spoiled sneak attacks, Nightfall's too since Nightfall casts the shroud; unverified) + `31C5C0`, Shadow Dance's 12 dash MGEFs `30818C–8F`/`30D293–9A` + `308189`), Martial Arts' Invoker (was Dragon's Breath) `0xAF5–0xB01` (every 7th unarmed hit since the 2026-11-12 balance pass - Hissing Dragon's cone then moved from Ordinator's every-swing script onto the DLL's landed-punch path at half damage (1.7.0), Iron Fist 15% → 10% of Stamina, Flow State's nova 8 → 12 s; `ZenProphecyRage.dll` 1.1.1 casts a random fireball explosion, Ice Shot freeze or chain lightning on the enemy; 1.6.2 also wants both hands weapon-free: a staff's spheres arrive blamed on the empty hand's fist, player report 2026-11-06; Flow State's nova adds chain lightning `0xB02`), Nightfall a 50%-fever power through `ZP_WrathGate`; Druid tree `0xA82–0xA9D`: Triumvirate Druid/Shaman spells, Force of Nature = Horned Lord form + 4 familiars (the player's own SkinNaked is swapped for the form's skin: `ZP_ForceOfNatureEffect.FormSkin`; **owns** the race `000837:Triumvirate` (XPMSE male skeleton) and the 3 totem MGEFs `3BE79E`/`3C89CF`/`35E36C` (Elementalism), and the 16 `TVR_Tomes_Litem_*` LVLIs holding granted spells' tomes (incl. Druidcraft + Force of Nature since 2026-10-29, the Triumvirate Darkness + Nightfall the Shadow talents copy/cast since 2026-10-30) (taken out: no Prophecy spell is sold)), stat talents hand-placed via `HAND_STATS`; point-gained sound `0x9B0`–`0x9B1`; v3 selection notes `0x9B2`–`0x9C3`; 42 stat talents `0x9C4`–`0xA19`: 6 per tree, a point every 3 levels, 30 max; Kittytails' Holy Templar Magic copied + rebalanced `0xA1A`–`0xA62`, with permission; Consecrate Dead's corpse effect no longer refuses `MagicNoReanimate` races (skeletons; 2026-11-08); **2026-11-20 tester list (AmiableGlobe): Dark Effigy's +250 armor is an ability added/removed by its script (the 2 s spell re-cast each second stacked); Consecrate Dead's `0xA33` gets `SecondActorValueWeight: 1` (Kittytail's record had none: no Stamina); Twister and Bramble Growth are 'aim at the ground' spells (their column / bed is an impact-data hazard, which the engine spawns only on statics; descriptions say so); Elemental Rounds / Bleeding Shot texts name the pistols-with-Hair-Trigger rule; Force of Nature's free spells / no attacks with spells equipped is OPEN (Triumvirate's closed `tvr_wildshape_script`). Rage DLL 1.14.1 gives every effigy the player's hair/brows/scars/beard (GreaseLord: bald Veil Wyrm copies). All unverified.** Druidcraft's heal effect `0xA96` is Hostile + Detrimental so a corpse accepts it (player report 2026-11-12, no heal / no Goodberry); **a Detrimental effect's Papyrus `GetMagnitude()` is negative, so the heal restored -20 = nothing (same reporter 2026-11-19: berry and plant, no heal); `Math.Abs` since, pex redeployed, unverified**; **since 2026-12-27 evening the corpse effect is our own `0xC6B` (`ZP_DruidcraftEffect`, a fork of Triumvirate's script): the same crumble, but no "Remains" fern pile and no plant - one bare ingredient from FLST `0xC6C` (the 24 ingredients Triumvirate's plants yield) drops where the ground hazard lands, and the corpse's belongings go to the caster (there is no pile to search); unverified**; **Respec** button (v3 window + v1 box, confirm message `0xB4B`, `ZP_ProphecyMenu.Respec`: RemovePerk + the menu's granted forms, points refunded; 2026-11-09); **Starling Power Armor** (was Centurion Armor until 2026-11-15; Gadgets' second capstone `0xB4D`, records `0xB4E–0xB75` + right-arm global `0xB78`, 2026-11-13): Ashihito Power Armor's boardable Steam Centurion (Nexus 50659, assets with credit; its plugin never loads - Tamriel/NAVI/DLC) as a power: a teammate companion on our armor race, activate to pilot it 180 s with the mod's key controls (SetRace + control ability), cooldown 300 s; **destroyed = 30 Spare Parts to rebuild** (GLOB `ZP_Centurion_Destroyed 0xB91` set by its OnDeath, 2026-12-07, unverified); first test 2026-11-13: view inside the mech (IC first person; fixed by ZenICSheatheFix 1.9.0, no `ForceThirdPerson` in the script) and no exit (Climb out only picked the breath spell; now the menu entry and the **Sneak key** end the ride); **piloted power blows (2026-11-15): left = Flow State's Shock Nova `0x93D` placed at the armor, right = chain lightning `0xAFC` on the hit it lands (global `0xB78` set by the script, cast by Rage DLL 1.9.0 `ArmorChain`); the companion alone keeps EGO's attacks + steam; worn polished gold (`tools/09`: own StarlingArmor/Pack/Crest texture sets tone-matched + Rise's gold cubemap, mesh paths swapped; 01 no longer copies the mesh; **the mesh is in PGPatcher's blocklist: PG Patcher Output outranks Patch Collection and had kept a stale patched copy, so build 2 never showed**)**; `write_centurion`, 5 `ZP_Centurion*` scripts, assets from `reference/mods/_raw/AshihitoPowerArmor`; no card art yet; Faith rework records `0xA63`–`0xA6C`; Chaff `0xA6D`, LATE_NODES; **Relentless's Smite `0xB87–0xB8E`** (2026-12-05: a silver weapon with keyword `ZP_SmiteEmpowered 0xB87` takes faith3's second, exclusive entry, whose sky-bolt chain is a copy of Smite's with pillar and beams ×1.3, `write_smite_empowered`; the keyword is read by the Relentless plugin: never move it; a player perk can't scale Smite, its pillar hazard has no owner))

Utility Droid is thrown (Starling Dummy talent chain copied, `0x9AA–0x9AE`; no navmesh snap: PO3's `MoveToNearestNavmeshLocation` jumps to the nearest navmesh **vertex**) and heals through a spell `0x9AF` for Enderal's heal shimmer. Now and then finds the player a Spare Part (15% roll a minute out of combat, at most one per 3 game hours; 2026-11-05). One droid at a time: the power recalls, the placer refunds, and since 2026-11-05 each droid's own ability deletes itself when `DroidList 0x946` names another living droid (cleans existing saves; unverified). Necromancy (seventh tree, 2026-10-23, `0x992–0x9A9`): Corpse Fever (summon limit +1 per 25% fever, all summon kinds), Dark Effigy (a spell, granted by the menu), A Willing Sacrifice (summons explode for half their base Health, SureAI's Corpse Explosion rule; 15 s cooldown), The Dead Don't Forget, Legion of the Damned (six placed skeletons, 50% fever via `ModAV LastFlattered`). Ice Shot freezes on the arrow's **hit** (watcher ability + hit trigger + target-delivered freeze spell, `0x987–0x98E`): its explosion missed big creatures and its effect ended early. **Masters Triumvirate** (since 2026-10-23: Andrasta's Owl's bird `0x97F` is Triumvirate's raven creature wearing `BarnOwl.nif`, Mihail's owl re-rigged onto its skeleton by `tools/05`; Mihail's Barn Owls itself is only scenery). Arcane Archery (sixth tree, 2026-10-23: Arcane Arsenal, No Distractions casts the list's Spell Ward (Rank II), Ice Shot with Arctic Wind's freeze, Andrasta's Owl (Mihail's Barn Owl mesh re-rigged onto Triumvirate's raven creature by `tools/05`, silent, script-flown, drains Magicka to the player; **10 s out, then a 20 s cooldown `0xB8F`-`0xB90` since 2026-12-07**: it stayed until killed and enemies fought the ghosted owl in their face instead of the player), Arcane Echo (Ordinator's Lion's Arrow, renamed)) allocated after everything else, `0x94E–0x97B`; **bows only** (item type 7). Firearms (was Sharpshooter; Druid → Druidic, Sorcerer → Sorcery, 2026-10-27) is **muskets only** (item type 12; Quick Reload's own ability `0x97C`), except its pistol branch (2026-11-01, `0xB12–0xB22`: Hair Trigger (+25% ricochet chance, 50% in all, since 2026-11-02; its faster reload is gone), Point Blank, Blade and Barrel, Coup de Grace, Fan the Hammer, a second capstone via `EXTRA_CAPSTONES`), run by `ZenProphecyRage.dll` 1.4.0+ and the Flintlock reload script, which hardcodes `0xB21` (never move it); Rage DLL 1.6.1 puts Arcane Arsenal's element on the arrowhead, nocked and in flight (art objects `0xB23–0xB25` on vanilla spell-menu orbs; an effect shader covers the whole actor, never use one; **`ApplyArtObject` returns a bool on 1.7.104, never a pointer** - 1.6.0 crashed every first draw on it, player log 2026-11-04; 1.6.1 verified in game 2026-11-05). Explosive Tripwire's wire runs `ZP_TripwireTrigger` (vanilla `Tripwire` + the player refused as a trigger: the wire lands inside its own volume's reach, 2026-11-05). **The 50%-fever powers (Wrath of the Lightborn, Force of Nature, Legion of the Damned, Fan the Hammer) and Seismic Stomp are shouts since 2026-11-05** (Word + Shout `0xB26–0xB2F`, no fever; the old power spells retyped Voice; `convert_powers_to_shouts`; **each talent runs its own cooldown spell** `0xB30–0xB3B` - Force of Nature/Fan 200 s, Stomp 150, Ice Shot 110, **Wrath + Legion 10 min and 25% fever**, **Veil Wyrm 10 min through three gate spells `0xB3C–0xB43` that script-cast Shatterveil's words** - because a shout's RecoveryTime is one shared clock, so every word has 3 s (`SHOUT_RECOVERY`, `add_talent_cooldown`); Fan/Wrath cast sounds `0xB44–0xB49` (`tools/07` into Patch Collection); unverified). Five older trees (Faith, Sharpshooter, Gadgets, Martial Arts: 5 perks; Glory: 5 — 4 at `0x916–0x924`, Seismic Stomp `0x92F–0x939`, Surrounded `0x93A` (was Death or Glory; ability `0x93B`–`0x93C`; late IDs append last, `GLORY_LATE_NODES`; **since 2026-11-20 its Stamina is paid by Rage DLL 1.15.1's 250 ms tick (`SurroundedTick`, `surrounded` in the JSON; the Papyrus ability only logs now: curator wanted it immediate); **Rage DLL 1.16.1 + Darkness DLL 1.6.1 (2026-12-08): both meters and Casting Bar 4.0's three slot menus hide with Ultimate Immersion Toggle (HUD Menu `_root._alpha` mirrored; the toggle's script only knows menus by name)**; **Rage DLL 1.16.0 (2026-12-08): a power attack fires its Rage actions `whiffDelay` 0.45 s after its start WITHOUT a hit (crosshair actor, else combat target, else along the swing), a hit first or a light attack since cancels it; curator: "trigger regardless of if I hit a target"; unverified**; **Smite sunder (2026-12-08): the pillar's and the beams' spells carry `ZP_SmiteSunderEffect` `0xB92`-`0xB93` (armor x0.5, magic resistance -25 for 10 s, one cut per target; `write_smite_sunder`, the empowered copies inherit it); next free `0xB94`; unverified**, and **Second Wind `0x917`** keeps every poison off the player's Stamina: Rage DLL 1.15.0 hooks the three value-modifier effects' `ModifyActorValue` (`poisonStaminaImmunity`; was Surrounded's for one build); both Glory Stamina scripts log `[ZP Surrounded]` / `[ZP Second Wind]`, curator doubts they work; unverified**); Flow State's Shock Nova explosion + enchantment `0x93D`–`0x93E`; Utility Droid (Gadgets 3, was Bear Traps; perk `0x81C` kept) `0x93F`–`0x947`; Deadeye shares the gun hit spell `0x910` (one `ApplyCombatHitSpell` per hit - so Enderal's Ghostblade affinity teleport `02A044` rides in it too since 2026-11-14 (Arcane Arsenal / Deadeye took its slot, player report; **Prophecy masters FS since**); its musket bleed is cast by a 1 s relay `0xB4A` since 2026-11-08, because an active effect's conditions are re-checked and the `MUSKET_IN_HAND` gate killed the bleed on a weapon switch), with its trigger sound `0x948`–`0x94A` and Bleeding Shot's `0x94B`–`0x94D`; `0x91A–0x91D` retired, never reuse); power sounds `0x927–0x92E`, all `.wav`s not committed: `tools/03-install-sounds.py` from Ordinator + Subclasses of Skyrim 2, bought through Enderal's UIExtensions list menu from the Prophecy lesser power; points at levels 5/10/15/20/30 then every 5 (max 20), each with a flavour-text prompt on level-up (`ZP_ProphecyMenu` listens for `MessageBoxMenu` closing; hand-written quest `ZP_ProphecyLevelWatch 0x80E` hooks it on existing saves at load; a once-per-save ledger repair fixes saves hit by the unbound-counter bug). Quick Reload + Rapid Shot stack via the generated OAR mod `Zenderal - Quick Reload Stack` (`tools/04`, both-perks condition, clips 1.3x shorter). **Quick Reload's `bPerkQuickdraw` and Run and Gun's `bPerkQuickShot` are set by Rage DLL 1.13.0 every tick = perk AND crossbow-type weapon in hand** (2026-11-16, curator: Firearms perks worked on bows): the engine evaluates a SetBooleanGraphVariable entry's conditions once, at graph init (disassembled), so a musket at load left both flags on for every bow; Enderal's Rapid Shot/Ranger leave the engine's value. **2026-11-17: every Firearms / Arcane Archery `ApplyCombatHitSpell` perk entry carries `GetEquippedItemType Right == 12` / `== 7` on its owner tab** (`owner_item_type`), and the gun hit spell's effect gates run on Target (the caster) instead of PlayerRef: Elemental Rounds' fire landed on bow hits past the PlayerRef effect condition (save-verified: no Arcane Archery talent, element global 0; cause open). **Not CSF** — Skyrim's perk screen doesn't work in Enderal 2.1. Non-ESL. Generated (`tools/01`). Unverified in game

- **Source:** `src/Prophecy/` — **generated** by `tools/01-build-trees.py`; never hand-edit `ProphecyESP/` beyond `0x800–0x809`
- **Ships:** `Zenderal - Prophecy.esp` + 35 scripts + Ordinator/Subclasses meshes and textures
- **FormID block:** `0x800–0x9AF`, next free `0x9B0` (still **non-ESL**, deliberately — see below)
- **Needs:** Enderal (UIExtensions list menu ships with Enderal) and, since 2026-10-23, **Triumvirate - Mage
  Archetypes as a master** (Send a Raven's silent raven copy). Prophecy loads well after it (433 vs 291 in Ultra).
  Custom Skills Framework is NOT used

## Respec (curator, 2026-11-09)

A **Respec** button refunds every Prophecy point. In Prophecy v3's window it sits next to the point count and asks
first (a modal with the learned count); the DLL (`ZenProphecyUI` 1.1.0) sends the mod event `ZP_ProphecyRespec`,
which `ZP_ProphecyMenu` registers for at every open next to `ZP_ProphecyLearn`. In v1's tree-choice box it is the
button after the trees, before Cancel (index = number of trees in `OnUpdate`), confirmed by the message
`ZP_ProphecyRespecConfirm 0xB4B` (`RESPEC_MSG` in the generator, looked up by ID from the script: never move it).
`Respec()` undoes exactly what `TryLearn` did: `RemovePerk` on every owned talent (the engine also takes back the
abilities a perk's `PerkAbilityEffect`s added: stat talents, the Rage ability, the gun hit spell...) and
`RemoveSpell`/`RemoveShout` on every form in `PowerPerk`/`PowerSpell` (the powers, the granted Triumvirate /
Kittytails / Shatterveil spells, the shouts), then adds the count to `ZP_ProphecyPoints`. The ledger
(`ZP_ProphecyPointsEarned`) is untouched, so points + learned stays what the save was given. Gifts (the turret) stay,
and `giftDone` keeps them from being handed out again; taught words of power stay taught. Unverified in game.

## Stagger lockout for bosses (2026-11-13)

For [`EnemyThreat`](EnemyThreat.md) (bosses can't be stun-locked): keyword **`ZP_StaggerLockout 0xB4C`**
(`STAGGER_LOCKOUT_KW`, appended last; next free ID **`0xB4D`**), and `guard_staggers()` puts
`HasMagicEffectKeyword ZP_StaggerLockout == 0` first in the conditions of every Stagger-archetype effect this plugin
writes: the Utility Droid stagger `0x942` (also Seismic Stomp's 1 s chain and Point Blank), Stunning Blows `0x860`,
Lockjaw `0x83E`, the 4 Pinning Shot effects `0x8C2–0x8C5`, Holy Templar's `0xA27`/`0xA29`/`0xA62`. Enemy Threat's
bosses carry the keyword for 5 s after a stagger, so these don't land on them. `STAGGER_MGEFS = 10` is asserted: a new
Stagger effect fails the build until it is checked and the count raised. Enemy Threat masters this plugin (the keyword
lives here for that reason). Regenerated with no other change (live Patch Collection copy serialized and diffed: only
the keyword and the 10 conditions differ). Unverified in game.

## Postmortem: points re-awarded on every opening (2026-10-24)

Report: Prophecy points kept going up each time the menu opened, without the levels for them. Papyrus log
(2026-10-23 22:45): `Cannot call GetValueInt() on a None object` / `Cannot call SetValue() on a None object` in
`ZP_ProphecyMenu.AwardPoints`. **A running quest keeps the property values it started with in a save** (the
same reason `Refresh` passes the arrays), so a save whose `ZP_ProphecyInit` started before
`ZP_ProphecyPointsEarned 0x809` existed has that property as None forever: "earned" read 0, the write failed,
and every opening re-awarded `level / 5` points. The plugin's fill was always correct.

Fix (`ZP_ProphecyMenu.psc`): `BindGlobals()` resolves `0x802`/`0x809` with `GetFormFromFile` when a property is
None, and a once-per-save `RepairLedger()` lowers the balance to `due − learned perks` (never raises it) and sets
earned to due. Side effect: points granted by Testing Cheats are clamped by that one repair. `AwardPoints`
now `Debug.Trace`s level/due/earned/points.

**Follow-up the same day: testers at level 6 had 0 points (fresh saves).** That first `RepairLedger` (V2) only ever
lowered the balance but still marked `due` as earned, so a save that first opened the menu at level 5+ never got
those points. And before it, points were only handed out when Prophecy was cast, with no sign at level-up. Now
(V3): repair sets earned = balance + learned perks (what the save was really given), capped at due, and lowers
only an inflated balance. `AwardPoints` then pays each missing point with its own prompt. `ledgerRepairedV3`
re-runs it on saves that ran V2.

**Point levels and prompts: one point every 3 levels, 30 at level 90 (curator, 2026-10-25;** before that: levels 5,
10, 15, 20, 30, then every 5, capped at 20) (`PointsDueAt`/`PointLevel`). The cap of 30 is a literal in
`PointsDueAt`: saves keep the `MaxPoints` they started with (20), so that property is now unused. Each point arrives with a `Debug.MessageBox` of flavour text
(`PointText`: five unique lines, then three in rotation) the moment it is earned. The quest script listens for
`MessageBoxMenu` closing (`RegisterForMenu`: in `OnInit` for new saves, on the first menu opening for older
ones). Enderal's `_00E_EPUpdateFunctions.levelUp` shows the level-up box and only then calls
`Game.SetPlayerLevel`, so `OnMenuClose` waits 0.5 s and re-checks.

**Existing saves:** `OnInit` of `ZP_ProphecyInit` already ran in them, so the listener would only start on the first
menu opening. Hand-written quest **`ZP_ProphecyLevelWatch 0x80E`** (StartGameEnabled, Player alias forced to
`PlayerRef`, script `ZP_ProphecyLevelWatch`) fixes that. A quest new to the plugin starts when an existing save
loads; its alias `OnInit` and every `OnPlayerLoadGame` call `ZP_ProphecyMenu.WatchLevelUps()` after a 2 s wait.
That (re)registers `MessageBoxMenu` and pays any point the save is already owed, with its prompt. `0x80E` is in
`tools/01`'s `keep` set next to `0x809`/`0x80D`; `0x804` (the prototype's old test perk) and `0x80F` stay free. `_00E_EPUpdateFunctions` itself stays
untouched ([`FeverDeathLatchFix`](FeverDeathLatchFix.md) owns it). **Rule for this quest: never rely on a property added after
release — look the form up.** `ProphecyV2`'s `ZP_ProphecySanctum` has the same award code and is not fixed
(not deployed). Unverified in game.

## Holy Templar Magic (2026-10-25)

Kittytails' *Holy Templar Magic* (`Lightpower.esl`, a Skyrim SE mod). The curator has her permission to convert the
spells, and they are to feed a reworked Faith tree. `tools/01` copies its six player spells and their 73-record
closure from `reference/mods/HolyTemplarMagic` into this plugin at `0xA1A–0xA62`, after everything else (spec:
`HOLY_*`, `write_holy`, `copy_holy_assets`). Loose meshes, the sky-bolt wav and Kittytails' four `_lip_` scripts come
from `reference/mods/_raw/HolyTemplarMagic`, a gitignored copy of the mod folder.

**Triage (skyrim-to-enderal-porter, 2026-10-25).**
- HEDR 1.7, ESL, no SKSE DLL. The scripts are vanilla Papyrus plus `Weapon.IsBow` and use no `GetFormFromFile`, so
  copying the records and remapping their properties is enough.
- Left out, because they are dead in Enderal: the 6 tomes and both injector quests (their 6 vanilla leveled lists do
  not exist), the author's test cell (a Dawnguard 001DBA override), and the NPC/SPID variants (their factions
  `0B3292:Skyrim.esm`, `014217:Dawnguard.esm` do not exist).
- **Two vanilla scripts Enderal does not ship:**
  - `magicPlaceExplosionScript` is replaced by our `ZP_HolyPlaceExplosion` (same property name). Wrath of the
    Heavens' sky-bolts depend on it.
  - `MagicPlaceHazard` is dropped from Sanctuary. Its SpawnHazard archetype already places the hazard, the same way
    Enderal's Circle of Protection works.
- The Dawnguard/Dragonborn forms are stubs in Enderal (`HOLY_SUBST`):
  - hand art → `Heal01HandEffects 01C859`;
  - inventory art → `MAGINVTurnUndead 1097CA`;
  - shaders → `TurnUnFXShader 04C6D8` (Kata's Holy Cross look);
  - impact set → `01C2AF`;
  - charge sound → `056622`;
  - far boom → `02518F`;
  - the two screen-flash ISMs and the DLC races on the shield ARMA are dropped.
- `0153D3:Skyrim.esm` (stagger push) is a vanilla form Ordinator also overrides, so the copy uses
  `remap(..., vanilla_ok=True)`.

**Balance.** The list's cost ladder (EGO medians: FF 30/53.5/76.5/97/124, Concentration 16–43/s) and Enderal's own
holy line at the same tier (Holy Ray, Holy Cross, Holy Sun Burst). The mod's "undead take double damage" is kept.

| Spell (tier) | Was | Now |
|---|---|---|
| Consecrate Dead (Novice) | 25 Magicka; restores 60 H/M/S; undead 8 | 30; restores 30; undead 15 |
| Sun Shards (Apprentice, conc.) | 41/s; 20/s | 18/s; 12/s |
| Sunlight Targe (Adept) | 180; Reflector Beam 8 | 76; beam 20 (25% magic resist, disease immunity, 120 s kept) |
| Hallowed Flare (Expert) | 275; bolt 80, 9 beams × 40 | 97; bolt 40, beams 10 |
| Sanctuary (Master) | 700; 8→24/s over 30 s | 124; 6→18/s |
| Wrath of the Heavens (Master) | 925; 120 s, bolts 80 | 160; 60 s, bolts 40 (they share Hallowed Flare's bolt spells) |

**Consecrate Dead burns skeletons too (curator, 2026-11-08: "doesn't work on skeletons").** Holy Templar's corpse
effect `_LIP_ConsecrateMGEF` (`0xA30`) carried a condition *target has no `MagicNoReanimate 06F6FB`*, and every
skeleton race carries that keyword (Enderal's `SkeletonRace 0B7998`, Mihail's `mihailancientskeletonrace`, which
Lost Ones Revised's skeletons use), so their corpses were refused. `write_holy` drops the condition
(`hits['consecrate skeletons']`); the undead damage and stagger parts key on `ActorTypeUndead 013796`, which those
races have, so they already worked on living skeletons. Unverified in game.

No Arcane Fever on Consecrate's heal (Faith stays fever-free, except Wrath's stated cost). The original mod can be
disabled: everything it does that works in Enderal is now in this plugin. Sun Shards, Sanctuary and the Hallowed Flare
spell itself are converted but granted by nothing.

### The Faith rework (curator's design, 2026-10-25)

The five major talents keep the old node ids, seeds and FormIDs `0x810–0x814`. The old perks are rewritten in place
(`FAITH_NEW`: the old entry points and script stripped, as for Utility Droid), so no copied closure or later ID moved,
and a save that owned an old talent owns its successor in the same position. `faith4` is the capstone now and `faith5`
the merge talent; `FAITH_CAPSTONE` tells `weave_stats`. The six stat talents stay; Serenity hangs off Templar.

| Slot | Talent | How |
|---|---|---|
| `faith1` 0x810 root | Consecrate Dead | the spell, granted by the menu (`write_menu` grants) |
| `faith2` 0x811 | Righteous Path (was Sunlight Targe) | ability `0xA63`. Script `ZP_RighteousPathEffect` sends the Reflector Beam at each attacker the player blocks (Kittytails' hit logic). 25% magic resistance, disease immunity and a `TurnUnFXShader` glow are gated on IsBlocking + left hand item type 0 or 9 (`RP_BLOCKING`), so a spell in the left hand counts (Dual Wield Parrying) and a shield or left weapon does not. Her summoned shield is NOT used: equipping it would push a spell out of the left hand |
| `faith3` 0x812 | Smite (was Hallowed Flare) | its own `ApplyCombatHitSpell` on weapons with `WeapMaterialSilver 10AA1A`, not bows (bows and muskets keep the shared gun hit spell; one combat hit spell per hit). Hit spell `0xA66`, 15% roll on its effect `0xA67`, which places Hallowed Flare's player explosion (the sky-bolt) on the target via `ZP_HolyPlaceExplosion`. **Relentless (2026-12-05):** a second, exclusive entry for weapons with `ZP_SmiteEmpowered 0xB87` (both forms of Relentless, Zen's sword, [RelentlessSwordPatreon](RelentlessSwordPatreon.md)) casts `0xB88`, whose chain `0xB89–0xB8E` is `write_smite_empowered`'s copy of Smite's with the pillar (40 → 52) and the nine beams (10 → 13) ×1.3. The copies are made from that run's own records, after everything else is written. A player perk could not do it: the pillar is a hazard the sky-bolt script places with `PlaceAtMe` (no owner); only the beams are `RemoteCast` blamed on the player. **Corpses no longer proc it (2026-12-07, curator):** both entries carry a tab-2 (target) `GetDead == 0` condition (`smite_entry`'s `alive`); a hit on a dead body selects no Smite spell. Unverified in game |
| `faith5` 0x814 merge | Templar | unchanged, fever-free |
| `faith4` 0x813 capstone | Wrath of the Lightborn (was Wrath of the Heavens) | the spell (`0xA43`), granted by the menu. No Mana (curator), 50% Arcane Fever, cloak reach 45 → 20 ft. **Fixed the same day:** the first version put `LastFlattered > -50` on every effect; the engine re-checks an active effect's conditions, so the cast's own +50% fever ended the cloak after one volley. Now `0xA43` holds only the gate effect `0xA6A` (`ZP_WrathGate`). It checks fever once at cast: at 50% or more it refuses with a message (100% kills); otherwise it casts the cloak `0xA6B` (the balanced Wrath, no conditions, full 60 s) and the fever spell `0xA6C` (`11A4B6` at 50). Code: `wrath_split` |

Rewritten records' display strings: `HOLY_RENAME`. Unverified in game.

**Righteous Path's look (2026-10-25, curator: "the shield doesn't appear while blocking").**
- **The ward shield.** `ZP_Prophecy_RighteousPath_Ward 0xA68` (ARMA `0xA69`) is Kittytails' shield copied into slot
  FX01. Her mesh's `Prn = SHIELD` puts it on the left forearm, and the left hand stays free. `ZP_RighteousPathEffect`
  wears it from `blockStart`/`blockStartOut` to `blockStop`/`blockStopOut`, re-checking every 0.25 s while it is up.
  The first version's `TurnUnFXShader` glow (`0xA65`) is off the ability.
- **Dual Wield Parrying (same day).** Its DLL forces the block by sending `blockStart`/`blockStop` *into* the graph
  and setting `IsBlocking` (its strings). That raises none of the block events above, so the ward never showed. The
  ward is now also worn by `0xA65` (`ZP_Prophecy_RighteousPath_WardEffect`, script `ZP_RighteousPathWard`, formerly
  the glow), gated on the ability with `RP_BLOCKING` like the resistances. The engine starts and ends it for any
  block, up to about a second late (the effect-condition update interval). Both paths are idempotent. A save that
  already owns the perk needs it removed and re-added for the new ability effect.
- **Instant ward (v3, same day: "appear quicker and disappear fast").** `ZenProphecyUI.dll` owns the ward when it is
  loaded. Every 33 ms it queues a game-thread check:
  - the conditions: perk `0x811`, graph `IsBlocking`, and a left hand that is empty or holds a spell or scroll;
  - on a change it equips or unequips `0xA68` with sounds off and `applyNow`, adding or removing the item.

  After a load it re-checks, which clears a ward a save may hold. Both Papyrus paths return early when
  `SKSE.GetPluginVersion("ZenProphecyUI") > 0`, so they only run under v1. See
  [`ProphecyV3.md`](ProphecyV3.md).
- **First-person ward model (same day: "a white mesh in the effect").**
  - **Cause:** `HolyShield:0` is a disc drawn with `textures\white.dds`, softened by the effect shader's view-angle
    falloff. In third person it reads as a glow; at first person's close, grazing angle it shows as a white sheet.
  - **Fix:** the ward ARMA `0xA69` has its own `FirstPersonModel`, `Lightpower\HolyShield_1st.nif`. It is the same
    mesh with that shape *detached*: its entry in the root's child list is set to -1 (four bytes, written by
    `copy_holy_assets`). The glow spot (`HolyShield:1`) and the particles stay. Third person is unchanged.
  - **The glow spot goes too (2026-10-26).** With the white disc gone, the curator saw "a smaller strip in the
    middle": the glow-spot disc `HolyShield:1`, also flat and edge-on. It is detached as well
    (`HOLY_WARD_1ST_DROP`), so first person shows only the particles; third person keeps both discs.
  - **The hidden bit did not hold.** The first version only set the shape's hidden flag; the curator still saw the
    white sheet in game the next day. The likely cause is that attaching armor 3D re-shows culled shapes; nothing
    animates that shape.
- **The beam costs 10 Mana (2026-10-26, curator).** `ZP_RighteousPathEffect.OnHit` checks Magicka ≥ 10 before
  firing and spends 10 (`DamageActorValue`). With less, the block stays an ordinary block. The ward, resistances and
  pose are unaffected. The 10 is a literal in the function, not a property: a property added later stays unset in
  saves already running the effect.
- **Why not art.** Using the mesh as hit-effect art was not pursued: no vanilla magic/effect art uses `Prn`, and the
  bone-attached body FX (`baneundeadcastbodyfx` and others) resolve their nodes some way not confirmed here.
- **The shield animations.** The graph plays shield-block clips only for a real shield in the left hand, so
  `tools/06-build-righteous-path-block.py` generates the MO2 mod **`Zenderal - Righteous Path Shield Block`** (clips
  not committed). It mirrors Dynamic Block Hit (Rebalanced)'s 15 non-javelin shield sets as OAR submods that serve
  `shd_blockidle`/`shd_blockanticipate`/`Maxsu_ShieldBlockHit` as `1hm_*`/`Maxsu_WeaponBlockHit`.
- **Conditions and priority.** Each set keeps its own conditions, except "shield in the left hand", which becomes
  `HasPerk 0x811` plus left hand of OAR type 0 or 12–17 (empty, a spell, a scroll). Priority is 2100000000 + (the
  set's own − 8970000): above everything that applies to the player.
- **First person (same day).** One more submod under `_1stperson` (priority 2100002000; the top first-person 1hm
  block set is SigmaJelly Katana's 800000003). It serves SIGMA - Shield animations - 1st person's
  `shd_blockidle/anticipate/hit/hit_vara/hit_varb` as `1hm_blockidle/anticipate/hit/hita/hitb` (vanilla's from the
  BSA if SIGMA is off), on the same conditions. Bashes and the shield equip clip are left alone. The ward needs no
  first-person model: vanilla shield ARMAs (e.g. `14587A`) have only a world model, which first person reuses.
- **Gaps.** An unarmed right hand (h2h block) and a spell in each hand are not covered. Rerun 06 after a Dynamic Block
  Hit update. Unverified in game.

## Tree names (curator, 2026-10-27)

Three trees were renamed in game: **Sharpshooter → Firearms, Druid → Druidic, Sorcerer → Sorcery** (the strings in
`TREES`, `STAT_NODES`, `HAND_STATS`, `DRUID_TREE`/`SORC_TREE` and the v3 layout's keys). Node ids (`gun*`, `dru*`, `sor*`),
FormIDs and EditorIDs did not change, so saves are untouched. Older sections, and code comments, still use the old
names. The v3 tab background is now `Firearms.dds`; `02-convert-backgrounds.py` reads it from the curator's
`Sharpshooter.png` (`ART_NAME`).

## Shadow, the eighth tree (curator, 2026-10-27)

It sits between Gadgets and Martial Arts in `TREES`, so it is in that place in the menu arrays, the v1 tree box and
the v3 map. Its records are allocated after everything older (`SHADOW_FIRST_ID` `0xA6E`): 11 perks `0xA6E–0xA78` in
tree order, 6 stat abilities `0xA79–0xA7E`, then Nightfall's power / gate / fever `0xA7F–0xA81`. Nothing was renumbered.

- **The four spell talents grant Triumvirate's own spells** through the menu (`SHADOW_GRANTS`, as Dark Effigy): Gather
  Shadows `3727BF`, Draining Shroud `31C5C1`, Nightblade `330A43`, Pull Through Shadows `30D2A4`. They are not copied.
  Magic Patches already prices them for Enderal, and only their Mana costs differ between plugins (magnitudes checked
  against Magic Patches and the Triumvirate Enderal patch). Their tomes are not sold (see *Granted spells are not
  sold*).
- **Nightfall is a lesser power, not the 1245-Mana master spell.** Its gate effect reuses `ZP_WrathGate` (new `Refusal`
  string property; its default keeps Wrath's text). It checks Arcane Fever once, refuses at 50% or more, then casts
  Triumvirate's Nightfall `31C5B8` and 50% fever. A scripted cast costs nothing and ignores the spell's skill level.
  Nightfall's `TVR_CastAllTheThings_Script` (string table read 2026-10-27) casts each Shadow buff in its list the
  caster `HasSpell`: Shadow Stride, Shadow Dance, Nightblade, Draining Shroud and Gather Shadows.
- **Shape:** Pull Through Shadows is the merge talent (either branch unlocks it); `weave_stats` needs a root with two
  children. **Stat talents** (Mana and stealth): Silent Step (Sneak +10, W1), Dark Reservoir (Mana +25), Soul Siphon
  (Mana regen +10%), Umbral Edge (One-handed +10; Elementalism until 2026-10-28), Whispering Mind (Psionics +10),
  Unseen (Sneak +10, W2). Their effects are vanilla `AbFortifySneak`/`Illusion`/`OneHanded`
  (`02E1C6`/`02E1C5`/`023166`), which no plugin in the list overrides.
- **Shade Veil** (2026-10-28, `shd6`, `SHADOW_LATE_NODES`): off Silent Step, a dead end (the menu holds two parents at
  most). Perk `0xAE6`, allocated after Shatterveil's records, then ability / effect / shader `0xAE7–0xAE9`
  (`SHADE_VEIL_RECORDS`). Harder to detect = Enderal's own entry point `ModDetectionSneakSkill` Add 50 (SureAI's
  Infiltrator: Devious calls Add 15 "15 percent"; detection only checks it while sneaking). The mist: a constant
  ability whose effect needs `IsSneaking`, its hit shader a copy of Enderal's `DA02ArmorShadow 081180` (the vanilla
  Ebony Armor smoke: grey membrane + `SmokeInky01` particles, textures in `Skyrim - Textures4/5`) minus its ambient
  sound. No card art yet.
- **Darkness** (curator, 2026-10-28): a meter that fills in darkness and pays for the Shadow spells **instead of Mana**.
  `ZenProphecyDarkness.dll` (`src/Prophecy/darkness`, config `ZenProphecyDarkness.json` from `write_shadow`, numbers in
  `DARKNESS`). Records `0xAEA–0xAEC`: global `ZP_Darkness` (saved with the game, so a load keeps it), and the
  Darkness ability/effect on Gather Shadows ("You have <mag> Darkness."). Mechanism:
  - **Light:** the `GetLightLevel` condition function (the sneak eye's value) through
    `SCRIPT_FUNCTION::LocateScriptCommand`, no address ID. Steps are Gather Shadows' own thresholds 60/40/20: a point
    every 3/2/1 s, twice as fast with Shade Veil's effect on; above 60 it drains a point every 4 s. Max 10.
  - **Costs:** the four spells 3/4/4/3, Nightfall the full meter. Mana cost 0 for the player through the
    `SpellItem::AdjustCost` vfunc (0x63); a cast short of Darkness is refused in `ActorMagicCaster::CheckCast` (0x0A,
    "Not enough Darkness."); `TESSpellCastEvent` spends. Without Gather Shadows the spells cost Mana as before.
  - **Nightfall** lost its Arcane Fever (gate `MaxFever` 1000, no `FeverSpell`; `fever` record unused). Its script casts
    the buffs through the instant caster: never refused, and casts for 3 s after a full-meter spend are free.
  - **Meter:** the Rage meter's Oxygen Meter 2 movie in its own menu, bar `4E5180` (was dark navy `2A1A5E`) / purple flash `6B48C8`
    (curator). `yOffset` −2.5 (88.2%) sat on the compass in Vel'dun's bottom HUD; +2.8 (93.5%) is just below the
    Stamina / Mana bars, worked out from the curator's screenshot. Meter, fill and costs verified in game 2026-10-28.
  - **DLL 1.1.1 (2026-10-29): meter state in the 5-second light log line** (menu open, view visible, `main._x/_y/_visible/_alpha/_width`, visible rect). Built after one session where the meter never showed although Darkness filled to 10 and `doShow` was called; the next session showed it with no change but the logging, so the cause is unknown. On 21:9 the meter sits at stage (-98, 1031), inside the visible rect (-300,0)-(2220,1080). If it vanishes again, read that line first.
  - **Cause found the next session: the meter's menu gets closed** (`open false`, every other value fine), at 13:00:24 with a message box opening and a save, right after the curator used The Hunt in Dal'valstaag's vault. What closes it is unknown (The Hunt's script opens no menu). **Darkness 1.1.2 / Rage 1.3.1 reopen their meter menu** whenever it is found closed (at most once a second, not during loading screens; logged `meter menu was closed - opening it again`) and show it again if the meter has a value. Unverified in game.
  - **DLL 1.2.0 (2026-10-30): the player's own spell light no longer counts.** Player report: a readied spell's
    hand glow (Psychosis) was bright enough that Darkness never filled where it otherwise would. The glow is
    `ActorMagicCaster::light`. The engine caches the light level on the process and reads it back:
    - `GetLightLevel`'s condition function (ID 21783) → ID 37775 → `middleHigh +0x3A8`.
    - ID 39946 refills that cache. It is called from ID 40447 +0x541 and ID 41381 +0x1C7. It sums each light's
      diffuse × `fade` (`+0x11C` / `+0x134` in the sum at RVA `0x150F930`). It then stamps `middleHigh +0x3B0`
      and clears the force flag at `middleLow +0x328`.

    For the player, the DLL wraps both calls:
    1. It runs the update once with the four casters' light `fade` set to 0 and keeps that cache value for
       Darkness.
    2. It puts the fades, the stamp and the flag back, and runs the real update.

    Sneak detection still sees the glow; only Darkness ignores it. Darkness reads its value by swapping it into the
    cache around `GetLightLevel`, so the scale is unchanged. Torches and light spells still count. Unverified in game.
- **Nightblade on Darkness** (2026-10-28, DLL 1.1.0, records `0xAF3–0xAF4`): Triumvirate's proc
  (`TVR_Shadow_Spell_Nightblade_Proc 335B4F`, cast by `TVR_BlinkStrikes_Script` on each `PowerAttack_Start_End`) deals a
  flat 45, and its `335B52` (`TVR_PercentageDamage_Script`, disassembled: `akCaster.DamageActorValue(magicka, 50%)`)
  only *takes* half the caster's Mana - the damage never read it. Prophecy now **owns `335B4F`** (the Triumvirate Enderal
  patch's record without `335B52`; until 2026-10-30 a condition kept it for tree-less tome users), so no one loses Mana. The DLL watches
  the proc's `TESHitEvent`s (one spend per target per 0.5 s), spends half the Darkness (rounded up) and casts
  `ZP_Prophecy_Nightblade_DarknessDamage` (a copy of the proc's damage effect `335B51` minus its dash-keyword condition)
  from the player with magnitude 15 per point (`NIGHTBLADE`). A full meter: 5 spent, 45 + 75. Unverified in game.
  - **Description (2026-10-30).** A player reported that "the damage still scales with half of your mana". The spell's
    magic-menu text is the buff effect's (`TVR_Shadow_Rift_Effect_Nightblade 335B49`), which still said the dash
    converts 50% of your Magicka into bonus damage (Triumvirate's text, wrong even for Triumvirate: its scripts only
    take the Mana). Prophecy now **owns `335B49`** too, with only the description changed (Darkness only).
- **No Mana in the Shadow spells** (2026-10-30, curator: "Shadow / Darkness spells should not have any ties to mana";
  `write_shadow_no_mana` + `write_nightblade` in `tools/01`). The spells' scripts never read Magicka (Shockwave,
  ShadowDance, Flash, Pull, BlinkStrikes, PercentageDamage disassembled); every tie was in the records, and each is
  gone **for everyone** (no other plugin overrides these records). Prophecy **owns** them:
  - Nightblade's proc `335B4F`: the drain `335B52` is removed, not just conditioned on Gather Shadows.
  - Draining Shroud's cloak proc `31C5BE`: its Absorb Magicka `31C5BD` is removed (Health absorb kept), and the
    description of `31C5C0` says Health only.
  - Shadow Dance (Nightfall casts it): its 12 dash effects (`30818C–30818F`, `30D293–30D29A`) needed 10 Magicka and
    took it as a Magicka value modifier. They are now script effects without the Magicka condition, so the dash is
    free; the `308189` description drops "for 10 Magicka".
  - Casting costs are unchanged: with Gather Shadows the DLL pays them in Darkness; without it they cost Mana as before.
  - **Draining Shroud builds Darkness** (DLL 1.3.0, 2026-10-30, curator: "let draining shroud slowly build up darkness
    like an absorb from enemies"). Its cloak proc `31C5BE` re-applies the Health absorb `31C5BC` to each nearby enemy
    about once a second, and that effect sends hit events. The DLL counts the proc's `TESHitEvent`s with the player as
    cause (one per target per 0.9 s), and every `SHROUD_DARKNESS['TicksPerPoint']` = 4 ticks adds a point. One enemy
    gives a point every ~4 s, three every ~1.3 s. Light does not drain the meter within 1.5 s of a tick. Shadow tree
    only (`Active()`). The talent text and `31C5C0` say so. Unverified in game: if the meter never moves, check
    `ZenProphecyDarkness.log` for `Darkness n -> n+1 (Draining Shroud on …)` lines; none would mean the cloak's
    applications send no hit events.
  - **Draining Shroud drains only in combat** (2026-12-09, tester: it "pulls aggro" and spoils sneak attacks, and
    Nightfall can't be used for sneak attacks while it is specced). The cloak `31C5C0` lands its proc `31C5BE` on every
    enemy within reach (`IsHostileToActor`, Triumvirate's distance global), and the proc's Absorb Health `31C5BC` is
    flagged **Hostile**: a hostile effect landing on an unaware enemy alerts it, so the hidden player was found before
    the blade arrived (the same cause as Nightblade's dash, 2026-11-16). Nightfall's `TVR_CastAllTheThings_Script`
    casts Draining Shroud `31C5C1` whenever the player knows it, so Nightfall carried the same problem; nothing else in
    Nightfall drains. Fix: both proc effects (`31C5BC` + its keyword holder `381AE5`) carry `IsInCombat == 1` **run on
    Target** (= the caster) as spell-entry conditions in `31C5BE`, which Prophecy already owns; the MGEFs are untouched
    and stay Hostile, since out of combat they no longer land at all. No hit event lands either, so no Darkness tick
    out of combat. Talent text and `31C5C0`'s description say "once you are in combat (never while still hidden)" /
    "while you are in combat". Unverified in game: whether the cloak itself (with nothing landing) still alerts anyone,
    and that a sneak attack's own hit puts the player in combat so the drain starts at once. Previous plugin in
    `E:/Zenderal-backups/2026-12-09-prophecy-pre-shroud-combat/`.

  A scan of every record under the six Shadow spells (effects, the spells their scripts cast, their effects) finds no
  Magicka left. Unverified in game.
- **Darkness talent** (`shd7`, 2026-10-28, `SHADOW_LATE_NODES_2`, after Shade Veil): perk `0xAED`, then a copy of
  Triumvirate's Darkness spell chain `0xAEE–0xAF2` (spell from Magic Patches' winning record, effect / impact set /
  impact / hazard from the Triumvirate Enderal patch), granted by the menu, 2 Darkness. Its hazard wears
  `ZenProphecy\DarknessMist.nif` instead of the blacklight nif: vanilla's `FXMistLowSwirls01Dark` (about 900 units
  across, the darkness light's 426-unit radius) with its swirl shader's base colour set from white to black by
  `tools/08-build-darkness-mist.py` (generated, not committed). The original drew light grey in game: it is
  alpha-blended, but white through a grey fog palette. Then "not noticeable enough": the shader's falloff faded the flat mist to 0 edge-on (stop opacity 0 at 80°, i.e. seen from standing height), so stop opacity is 1 and the base colour's alpha 2 (double). Triumvirate's own records are untouched (its tome still sells
  the original). The meter moved again on the curator's word: `yOffset` 4.8, width 60.
  Then "the original Darkness spell's effect additional to the black smoke": the hazard went back to Triumvirate's
  `Shadows_Hazard_Blacklight.nif` and the mist moved onto the **impact** `0xAF1` (`Model` + `Duration` 30). The
  blacklight nif is LE (BS version 83) and the mist SE, so one merged mesh was not an option. Vanilla impacts last
  0.1–2 s; whether a 30 s impact holds its model that long is unverified. If the mist vanishes at once, the fallback
  is a second hazard placed by `ZenProphecyDarkness.dll` beside each Darkness hazard.
- **Card art** for the five major talents (`ProphecyPics/ZP_Prophecy_<Name>.dds`): converted 2026-10-28 from the
  curator's PNGs (`tools/02`, see the card-art note below).
- **Card art, 2026-10-29:** the curator's ten new cards (from `Pictures/Zenderal New Icons`, prompts in
  `outputs/art-prompts-prophecy-2026-10-29.md`) were converted alone by `tools/02 <folder with only them>` and
  installed. They cover Shade Veil, Darkness, Dragon's Breath, The Hunt, Wolf Pack, Nature's Way, Blink Step, Orbit
  Ward, Twin Effigies and Veil Wyrm. Only Chaff (Gadgets) still has no card.
- Unverified in game.

## Druid, the ninth tree (curator, 2026-10-27)

It sits between Glory and Arcane Archery. Records are allocated after Shadow (`DRUID_FIRST_ID` `0xA82`): 13 perks
`0xA82–0xA8E`, 6 stat abilities `0xA8F–0xA94`, then `DRUID_RECORDS` `0xA95–0xA9D`. Nothing was renumbered.

- **The Hunt, Wolf Pack, Nature's Way (curator, 2026-10-29).**
  - **The Hunt** replaced Parasitic Growth on `dru2`, which keeps its perk `0xA85`. It is a lesser power `0xB08`:
    `ZP_TheHuntEffect` (`0xB09`) spends 5 Goodberries (`TVR_Healing_Potion_Goodberry 2844D3`, `HUNT['Berries']`)
    and casts the wolf spell `0xB0A`. The wolf is a copy of Triumvirate's Call Gray Wolf summon effect `16391F` (the
    Enderal patch's copy) as `0xB0B`: FireAndForget, without `TVR_SummonCost_Script`, lasting 100000 s ("until
    killed"), so the shape of Force of Nature's familiars. With fewer than 5 berries there is only a notification.
    Parasitic Growth is no longer granted, so its tome is back in the tome lists (`write_unsold_tomes` reads the
    grants). A save that bought `dru2` keeps the Parasitic Growth spell it was given.
  - **Wolf Pack** (`dru9`, perk `0xB06`, off The Hunt): the script also casts the second wolf spell `0xB0C` (effect
    `0xB0D`). The perk adds +1 to `ModCommandedActorLimit` while the first wolf's effect `0xB0B` is on.
  - **Nature's Way** (`dru10`, perk `0xB07`, off Tree Totem): +1 to `ModCommandedActorLimit` while the player has an
    effect with `TVR_Totem_Keyword_LevelScaling 3E706A`, which is on all three totem effects (the totems are summons).
    The limit is shared, so a wolf and a totem compete for it.
  - Allocated last (`DRUID_LATE_NODES_2`, `HUNT_RECORDS`). Unverified in game.
  - **Druidcraft gives Goodberries** (same day, for The Hunt): `ZP_DruidcraftHealEffect` adds `DRUID['CraftBerries']`
    (1) Goodberry with its heal on a corpse. Triumvirate's Druidcraft turns the corpse to ash, so it is once per
    corpse. Unverified in game.
  - **No vendor sells a talent's spell (curator, 2026-10-29).** A read-only scan of every serialized plugin plus the
    enabled mods' SPID/KID/SkyPatcher inis covered all 43 forms the menu grants: spells, powers, shouts, Twin
    Effigies' tiers and Orbit Ward. It found 23 tomes, and only Triumvirate's were in any list.
    - **Was missing:** Druidcraft (`28E6E9`) and Force of Nature (`28E6EB`). The talents grant our own versions,
      so `write_unsold_tomes` never counted them. They are now in its set, and Prophecy overrides 14
      `TVR_Tomes_Litem_*` lists (was 12).
    - **Kittytails' and Shatterveil's tomes:** no list or ini distributes them; their `*_DISTR.ini` and SkyPatcher
      lists are not installed.
    - **Aero's Twister tome:** only in Aero's override of `DLC2SpellBookWhirlwindCloak 01D8D5:Dragonborn.esm`, which
      nothing in Enderal references. Patching it would mean mastering a DLC stub, so it is left alone.
    - **Parasitic Growth:** no longer granted, so its tome is sold again, on purpose.

- **Shape.** This is the first tree not built by `weave_stats`. Its stat talents are written in `TREES` and filled in
  from `HAND_STATS`, and its W2 (Heart of the Grove) is listed in `HAND_W2` for the capstone's level gate.
  - Druidcraft → W1 → three branches:
    - Parasitic Growth → Bramble Growth.
    - The totem chain: Water → Tree → Earth (the curator's "three-node cluster on one branch").
    - **Twister**, the Abyssal Wind branch (added the same day, `dru8`, perk `0xA9E`, `DRUID_LATE_NODES`).
  - W2 needs Bramble Growth or Earth Totem. The menu arrays hold at most two parents (`ParentA`/`ParentB`), so
    Twister cannot also lead to it; it is a dead end.
- **Twister comes from Kittytails' Abyssal Wind Magic (`Aero.esl`, Nexus 96352), installed, not copied** (curator's
  choice). **Prophecy now masters `Aero.esl`.** Its plugin is a cleaned copy: see
  [`KittytailsPacksClean`](KittytailsPacksClean.md). The menu grants `00086F:Aero.esl` (`_AV_PLAYER_WindBallSpawnTornado_75`).
  Prophecy overrides that spell's price, 409 → 97 (EGO's tier-75 FireAndForget median), and drops its Dragonborn menu
  art. Prophecy is the only plugin that touches it. The generator reads the cleaned plugin's YAML from
  `reference/mods/AbyssalWindMagic` (gitignored; serialize the cleaned `Aero.esl` there).
- **`write()` now names a file by its FormKey's own plugin.** This is for overrides such as the Twister spell.
- **Spells granted by the menu (`DRUID_GRANTS`):** Triumvirate's Parasitic Growth `27F3B2`, Bramble Growth `27F3B4`,
  and Create Water/Tree/Earth Totem (`3BE79F`/`3C38C5`/`35E36E`), priced by Magic Patches.
- **Druidcraft** is our copy of Magic Patches' winning `28E6E9` plus `ZP_Prophecy_Druidcraft_Heal`. That is a
  `NoDeathDispel` script effect, `ZP_DruidcraftHealEffect`, which heals the caster 20 when the target is dead.
  Regenerate this copy if Magic Patches reprices Druidcraft.
  **2026-11-12 (AmiableGlobe: "on any dead body does not heal 20 health or make a goodberry, instead it makes a
  random plant"):** the heal effect is now also `Hostile` + `Detrimental`, like Triumvirate's own corpse effect and
  vanilla's Reanimate. A corpse only accepts hostile effects; a friendly one is dropped before its script's
  `OnEffectStart`, and `NoDeathDispel` only keeps a running effect through a death [community]. The script still
  does nothing on a living target. The other reading of the report: a save that bought Triumvirate's own Druidcraft
  tome before 2026-10-29 has a second "Druidcraft" without the heal; if the fix changes nothing, ask the player
  whether two Druidcrafts are in the spell menu. Unverified in game.
  **2026-12-27 evening (curator: the mushroom pile's "ground mesh never sits right on the floor"):** the spell's first
  effect is no longer Triumvirate's `2ACD21` but our `ZP_Prophecy_Druidcraft_Effect` `0xC6B`, Triumvirate's record
  verbatim with our script `ZP_DruidcraftEffect` (a fork of `TVR_Druidcraft_Script`, read with `tools/pexdis.py`).
  Triumvirate's script `AttachAshPile`s its "Remains" activator `2ACD23` - `Verdant_Hazard_Ferns_mini.nif`, a fern
  ground patch, placed at the ragdoll's root - and `PlaceAtMe`s a random TREE/FLOR from its plant list `2ACD22`. Ours
  keeps the crumble (immunity list, shader `01E198`, image-space `124ED9`, explosion `2ACD27` whose `DropToGround`
  hazard `2ACD24` finds the floor) and drops ONE ingredient instead: a random entry of FLST `ZP_Druidcraft_Ingredients`
  `0xC6C`, the 24 ingredients the Enderal Patch's plant list yields (built from `reference/base/Skyrim`'s `Ingredient`
  fields), `MoveTo` 16 units above the hazard. With no pile to search, the corpse's inventory goes to the caster
  first (`RemoveAllItems`, quest items included). `Count` property = 1. Unverified in game.
- **Force of Nature** is a lesser power. `ZP_ForceOfNatureEffect` works in this order:
  1. It takes 50% fever the way Legion does (Zen Traits, refused when the fever would reach 100).
  2. It casts Triumvirate's Force of Nature `28E6EB`: `TVR_Wildshape_Script` `SetRace`s the player to the Horned
     Lord `000837` for 60 s.
  3. Once `191250` is on the player, it casts the familiars: our FireAndForget copies of Triumvirate's Enderal-patched
     summon effects (Raven `15460C`, Snow Leopard `168A21`, Rattlesnakes `02A226` ×2). The copies drop
     `TVR_SummonCost_Script` (the Mana drain that ties them to concentration) and their Twin Souls conditions, and
     last 65 s.
  4. The perk adds `ModCommandedActorLimit` +4 while `191250` is on the player. The script polls each second and
     dispels the familiars when the form ends early.
- **Stat talents** (Mana, armor and regeneration):
  - Green Wellspring: Mana regen +10% (W1).
  - Barkskin: armor +40.
  - Sap of Life: Health regen +25%.
  - Deep Roots: Mana +25.
  - Thornhide: armor +40.
  - Heart of the Grove: Mana +25 (W2).
- **Granted spells are not sold (curator, 2026-10-28; `write_unsold_tomes`).** Only Triumvirate's tomes reach shops:
  Triumvirate - Enderal Patch puts its `TVR_Tomes_Litem_*` bundles in three merchant lists (Marius `0302D2`, Undercity
  fence `030307`, Undercity wild mage `0302F0`) and distributes nothing at runtime (its `TVR_PopulateSpellBooks_Script`
  says so). Prophecy overrides the 12 bundles holding the 9 granted spells' tomes (the Enderal patch's records, minus
  those entries; `TVR_Tomes_Litem_All` 74 → 65; single-tome bundles left empty). Merchant lists untouched. **Since
  2026-11-20 the 6 Adept+ bundles among them no longer carry `ChanceNone: 1`** (= 100% nothing in Spriggit's fraction
  form), forwarded from the conversion's 1.0.2 fix; see [`TriumvirateTomeFix`](TriumvirateTomeFix.md). Kittytails'
  tomes never sold: their injector quests target vanilla tome lists Enderal lacks (`0FDE79`, `0A272F`, `0A2982`,
  `0A2737`, `0A2984`), Aero's a Dragonborn stub list; Obscure Magic's SPID ini is not installed. Prophecy's own
  spells have no tomes. The debug cheat chest `41EC95` still holds the bundles. Unverified in game.
  - **Triumvirate equivalents too (curator, 2026-10-30: "no spells from ANY of the prophecy talent mod should be able
    to be purchased as tomes").** Darkness `3727C3` (the Darkness talent is our copy of it) and Nightfall `31C5B8` (the
    Nightfall power casts it) were still sold. Both are now in the set: 12 tomes out of 16 bundles (new:
    `TVR_Tomes_Litem_Shadow_025_Illusion 4381E6`, `..._Shadow_100_Illusion 4381EF`). A check of every Triumvirate tome
    against the spells Prophecy references, copies or names finds none left for sale. Shadow Dance and Shadow Stride stay
    sold: no talent grants them, Nightfall only buffs them if known.
  - **Triumvirate - Enderal Conversion 2.0 (2026-11-25; adopted 2026-12-04).** Its tome bundles now reach Sister Envy,
    Aurora Leklerk, Tarhutie and Torius through their `*_CustomMerchandise` hook lists instead of Marius, the fence and
    the Undercity wild mage (curator: keep 2.0's distribution). The 16 bundles are the same, so the list overrides are
    unchanged. New: 2.0 also puts the whole Shaman tome set in the NQ29 boss chest `_00E_NQ29_BossChest 14BECE:Skyrim.esm`,
    the Water, Tree and Earth Totem tomes included. `write_unsold_tomes` now also walks the Enderal patch's
    `Containers/` and writes that chest = 2.0's record minus those three entries (13 → 10 items; only Skyrim.esm and
    Triumvirate define it). Unverified in game. The other sources' matching tomes (Aero's Twister,
    Shatterveil's Blink Step/Orbit Ward/Twin Effigies) reach no list: no LVLI or SkyPatcher ini holds them, and Holy
    Templar Magic is not installed.
- **Totems are Elementalism (curator, 2026-10-28).** Triumvirate's Water/Tree/Earth Totems were Conjuration (Entropy).
  The school sits on each spell's effect (`3BE79E`, `3C89CF`, `35E36C`); Magic Patches owns the three spells (prices),
  so Prophecy overrides only the effects: the winning record verbatim with `MagicSkill: Destruction`
  (`TOTEM_EFFECTS`). Their `MagicSummonFamiliar` keyword stays. Unverified in game.
- **Invisible in the form: the player's own skin (found 2026-10-28 by `ZenPlayer3DTrace`).** The player's actor base
  carries its own skin, `SkinNaked 000D64`, and an actor's own skin wins over its race's. After the swap the player
  still wore SkinNaked, whose addons have no Horned Lord version: the trace showed the skeleton loaded and **no body
  slot filled**. NPCs have no own skin, so they wore the race's (`000839`) and showed the form. Argonian worked for the
  player because SkinNaked has Argonian addons. Fix: `ZP_ForceOfNatureEffect.FormSkin` - once the form is on, the
  player's actor base wears `000839` (`ActorBase.SetSkin` + `QueueNiNodeUpdate`); the saved skin goes back when the
  form ends (`PollSeconds` 0.25). SKSE's `SetSkin` is not saved in the save game. **Verified in game 2026-10-28.**
- **Earlier wrong fix, kept as harmless:** the male skeleton.
  **Invisible in the form: the male skeleton (curator, 2026-10-28).** Prophecy overrides the Horned Lord race
  `000837` (the winning record, Triumvirate - Enderal Patch's copy of the .esp, verbatim) with one change: the **male**
  skeleton `mihail monsters and animals\dwarven centurion\old god\skeletonoldgod.nif` (LE, with LE Havok ragdoll
  data) becomes XPMSE's SE `Actors\Character\Character Assets\skeletonBeast.nif` (all 21 bones the body mesh uses).
  How it was found, by console tests in game: a **female** NPC `setrace`d to the race showed the form (the female
  skeleton is XPMSE's `skeletonBeast_female.nif`); the **male** player went invisible with no shadow even from a plain
  `player.setrace` and after a reload; `player.setrace ArgonianRace` (the race's head data is Argonian) showed him.
  Ruled out on the way: the LE body mesh (the raven familiar's LE skinned mesh draws), worn armour, missing bones,
  the Enderal patch dropping the records, the player's face. Unverified in game.
- **Earlier attempt, kept (`StripArmor`):** the race swap
  worked (RaceMenu's `OnRaceSwitchComplete` fires), and the familiars showed, but the player drew nothing.
  - Not the mesh format: 205 of Triumvirate's 214 meshes are LE (stream 83), the Horned Lord body included, but the
    raven familiar's LE skinned `basecrow.nif` draws fine.
  - The cause: `TVR_Wildshape_Script` (strings: `GetEquippedWeapon`, `UnequipItem`, no armour calls) only takes
    weapons and spells off, and race `000837` has no `ArmorRace`. Worn armour stays on, its addons do not list the
    race, so it draws nothing and hides the race's skin under every slot it covers.
  - The script now takes worn armour (all 32 slots, `GetWornForm`) off before the form and equips it back when
    the form ends (its watch loop, or `OnEffectFinish`). Unverified in game.
- **Risks:** the race swap and the four summons around it have not been tried in this list; the A-pose history
  applies. Card art for the eight main talents (2026-10-28). Unverified in game.

## Sorcerer, the tenth tree (curator, 2026-10-27)

It sits between Necromancy and Faith, last in `TREES`. Records are allocated after Druid (`SORC_FIRST_ID` `0xA9F`):
16 perks `0xA9F–0xAAE`, 6 stat abilities `0xAAF–0xAB4`, then `0xAB5–0xAB8` (Storm Wisps', then Mana Burn's; retired
2026-10-28, never reuse). Added later, after Rage (`SORC_LATE_RECORDS`, `0xAD3–0xAD7`): Mana Burn's restore `0xAD3` and
shader `0xAD7` (retired), Drowning Orb's Mana drain `0xAD4` and watch ability `0xAD5–0xAD6`. After Ice Shot's shout
(`SHVL_LATE_RECORDS`): Bursting Effigy's tier ability `0xADA–0xADB` (retired the same day, never reuse), Twin Effigies' `0xADC–0xADD` (dropped, then back on sor6), Orbit Ward's cast ability `0xADE–0xADF`, the shout's sound `0xAE0`, Blink Step's Mana cost `0xAE1`, Gravity Well's Health absorb `0xAE2`.

- **Shape (hand-placed, `HAND_STATS`):**
  - Blink Step → W1 Arcane Study → two branches:
    - **Elements:** Orbit Ward → Frost Spires (→ Drowning Orb, added at the curator's request) and Wildfire.
    - **Stars:** Starlance → Twin Effigies and Gravity Well.
  - Falling Star merges Frost Spires and Twin Effigies → W2 Arcane Tide → **Veil Wyrm** (capstone shout, level 30).
  - 16 talents is the v1 card menu's per-tree maximum (`new Bool[16]`).
  - With 119 talents the menu arrays are near Papyrus's 128-element limit, which is still unverified.
  - The v1 tree message box now has 11 buttons. Skyrim's message boxes take 10, so v1 cannot pick Sorcerer; v3
    uses its own window.
- **Spells.** Six come from Kittytails' Obscure Magic (`KittySpellPack01.esl`), Elemental Mastery Magic
  (`KittySpellPack02.esl`) and Constellation Magic (`Supernova.esl`). Prophecy masters all three; they are installed
  and cleaned by [`KittytailsPacksClean`](KittytailsPacksClean.md).
  - The menu grants them (`SORC_SPELLS`).
  - Prophecy overrides each player spell, as their only patcher:
    - an Enderal name (no Aetherius or Psijics, Mana for Magicka);
    - a price on EGO's FireAndForget ladder: tier 50 → 77, tier 75 → 97 (the packs used 210–625);
    - its visible effects renamed, with their text lore-fixed (`SORC_LORE`).
  - Damage stays the packs'.
  - Fields that name a Dawnguard/Dragonborn form are dropped (`no_dlc`), so Prophecy needs no DLC master. In game they
    resolve to nothing either way, e.g. Constellation's ImpactData `01A3FB:Dawnguard.esm`.
  - Flare Storm's script property `MG01 → 01F251:Skyrim.esm` stays: it is a missing Skyrim quest, `None` as in the
    pack.
- **Names:**

  | Pack spell | Enderal name |
  |---|---|
  | Diamond Splash | Frost Spires |
  | Water Globe | Drowning Orb |
  | Flare Storm | Wildfire |
  | Celestial Rays | Starlance |
  | Celestial Vortex | Gravity Well |
  | Stardust | Falling Star |
- **Shatterveil** (curator, 2026-10-28; Wollecss, Nexus 193420, 1.3.1). It replaced Arcane Brand, Rimefire, Star Prison
  and Mana Burn (Rimefire's node was Twin Effigies for a few hours, then Orbit Ward). Its `Shatterveil.dll` (CommonLibSSE-NG, Address Library) runs the effigies, the dash and the wyrm,
  so **none of it works without the DLL loading on 1.7.104** (unverified). Installed into the Ultra profile as MO2 mod
  *Shatterveil*, above Obscure Magic; `Shatterveil.esp` (ESL, HEDR 1.71, masters only `Skyrim.esm`) loads after
  `Supernova.esl`, and Prophecy masters it. Two changes to the install, both in `meta.ini`'s notes:
  - its SkyPatcher tome list (`SKSE/Plugins/SkyPatcher/leveledList/Shatterveil/`) is **not installed**: it targets
    vanilla Skyrim spell lists (`A297A`, `A272D`, ...) that Enderal does not have, and granted spells are not sold;
  - `Shatterveil.ini`: `bGlassWyrmMusic = 0` and `bShadowWyrmWhispers = 0` (the curator: no battle music). The DLL
    reads and its SKSE menu writes this one file.
  - **Blink Step** (`000E52`, sor6) goes through `SORC_SPELLS` like the packs' spells, and since 2026-10-28 (curator) is
    a **lesser power costing 35 Mana** (`blink_power`; was a 53-, then 20-Mana spell): `Type: LesserPower`, voice
    equip slot. A power spends no Mana, so the spell gets a second effect, `ZP_Prophecy_BlinkStep_ManaCost 0xAE1`
    (Damage Magicka 35); both effects require Magicka >= 35, the blink listed first so it is checked before the
    Mana comes off. With less than 35 nothing happens (no message). A power plays no hand-casting sounds, so a third
    effect plays the spell's own cast sound, its effect's Release sound `MAGIllusionReleaseSelfSD 07BBAE`, through
    `sound_records(descriptor=...)` (marker `0xAE4` -> `07BBAE`, `ZP_PlaySoundEffect` effect `0xAE5`; Explosive
    Tripwire's pattern), under the same Mana condition. Tried first (in game, 2026-10-28): a custom Release sound on
    `E51`, which never played from the power; then a mix of Shatterveil's glass shatter + re-form,
    which added a bell the original never had. `0xAE3` (that mix's sound record) is retired. Unverified in game.
    2026-10-29, "add this sound to the Sorcery blink step": a fourth effect plays the curator's
    `MA_Originals_FastSwooshTransitions_5.wav` with the cast sound (`BLINK_SWOOSH_RECORDS`: sound `0xB03`, marker
    `0xB04`, `ZP_PlaySoundEffect` effect `0xB05`, under the same Mana condition). The file is converted from 24- to
    16-bit by `tools/07-build-sounds.py` into `Sound/FX/ZenProphecy/ZP_BlinkStepSwoosh.wav` (not committed).
    Unverified in game.
  - **Orbit Ward** (sor2): not a spell the player casts. The talent's ability runs `ZP_CastWardEffect` (No
    Distractions' shape): on the graph's `BeginCastRight`/`BeginCastLeft` it casts Shatterveil's Orbit Ward `000E55`
    on the player (`Spell.Cast`, no Mana), and dispels it on `CastStop`, Sheathe, or two 0.25 s polls with none of
    `IsCastingRight`/`IsCastingLeft`/`IsCastingDual` set (all three are vanilla `0_master` variables). The DLL
    starts its five orbiting wards from that effect's apply event (`StartWard`, a `TESMagicEffectApplyEvent` sink);
    **whether a dispel also takes the wards away is the DLL's and unverified** - its log line `ward took a blow: {}
    charges left` suggests it counts charges itself. A fire-and-forget spell holds the ward only while charging.
  - **Root swap (curator, 2026-10-28):** Blink Step moved to the root, sor1 (was sor6), and sor6 became **Twin Effigies**
    (it replaced Bursting Effigy). The node ids, so the layout and perk FormIDs, stay; only what each grants moved:
    a save that bought sor1 now holds Blink Step, sor6 Twin Effigies.
  - **Gravity Well** (sor7) drains 20 Health from each enemy it catches into the caster (`GW_ABSORB`, curator
    2026-10-28): Absorb Health `0xAE2` added first to the vortex hazard's spell `_K01_CelestialVortexHazardEffect
    000826` (re-cast on everyone inside every 0.3 s for 3.1 s), gated on the target not yet having that spell's own 9 s
    marker `000810`, so once per enemy per well, and on `IsHostileToActor` player. Unverified in game.
  - **Twin Effigies** (sor6; Bursting Effigy on sor1 until the root swap) climbs Shatterveil's four tiers (`SHVL_TIERS`). The menu
    grants nothing for it; the talent's ability runs `ZP_SpellTierWatch`, which keeps the player on the best tier
    their base Psionics (`Illusion`) reaches and removes the others: apprentice from the start, then 50/75/100 (the
    mod's own `MinimumSkillLevel`s). It checks when the ability starts and every 10 s (Enderal raises skills with no
    event). Tier prices 53/76/97/124 (EGO's ladder; the mod's ran 150–1300). Tier strength is the DLL's, from the ini's
    `fHealth*`/`fDamage*` (Bursting: 20/35/55/85 burst damage).
    **Casting the player's spells** (curator 2026-10-29: "they just punch"): Shatterveil gives its effigies the
    player's armor and weapons only, with a weapons-only combat style, so a caster's effigies punch (`fDamageTwinEffigies
    = 0`: harmless). `ZenProphecyRage.dll` 1.2.0 handles it (`EFFIGY_CAST`, JSON `effigies`). On the player's cast of a Twin Effigies
    spell (`F10`–`F13`) it remembers the spells in both hands, minus Twin Effigies itself and summons (an effigy's
    summons would bypass the limit). Effigies (in `shvl_DecoyFaction 000800` or of base `000F01`) that appear within
    3 s take that list. Each casts the next spell every 3 s at its combat target, or else the player's nearest foe within
    2048 units (`CastSpellImmediate` from the effigy, blamed on the player, free); a self spell lands on the effigy. The
    log names the remembered spells. Unverified in game.
  - **Veil Wyrm** (sor9, the capstone): the menu grants the shout `000E6A`, and `ZP_ProphecyMenu.Give` now teaches and
    unlocks **every** word of a granted shout (it taught only the first). Its own recovery: 20/35/50 s by words (doubled, below). No
    fever cost.
    **Mana Burn rides on it** (curator, 2026-10-28): each word's Voice spell (`E6B`–`E6D`) also casts Mana Burn's
    marker effect `0xAB6` (20 s, was 60 until the same day; blue-flame aura `0xAD7` + shock-cloak art) and its 10 Mana/s
    restore `0xAD3`, and the Veil Wyrm perk carries the `ModSpellCost` x0.5 while the marker is on. No fever: instead
    Prophecy overrides the shout `E6A` with its recovery doubled (`WYRM_COOLDOWN_MULT`, 20/35/50 -> 40/70/100 s).
    Mana Burn's spell and power `0xAB5`, `0xAB7`–`0xAB8` stay retired.
    Prophecy also overrides two of its records: the slow-time spell `F26` onto Enderal's `_00E_Game_SlowTimeME 13FB41`
    (its vanilla `048ACD` does not exist in Enderal), and the three word effects `E6E`–`E70` get a Release sound,
    `ZP_Prophecy_VeilWyrmGlassImpactSD 0xAE0`: two of the curator's Motion Array clips mixed, the glass impact
    `MA_GarnaVutka_Trailer_Glass_Impacts_09.wav` and the whale `MA_SBProductions_WhaleCollection_Whale7.wav` starting
    2.0 s in, under the impact's tail (12 s; straight after the impact it came too late, curator),
    24-bit converted to 16-bit PCM (48 kHz stereo), loose at `Sound/FX/ZenProphecy/ZP_VeilWyrmGlassImpact.wav` in the
    v3 mod, **not committed**: rebuild with `tools/07-build-sounds.py` (reads the curator's Music folder). Shatterveil's own wyrm sounds stay silent
    on 1.7.104 (see `ShatterveilAE.md`). 2026-10-29: the curator's `Glass-002.wav` was added to the mix at 0.0 s, "as an
    addition". It is 96 kHz, so `07` low-pass filters and decimates it to 48 kHz. The three clips overlap past full
    scale, so the whole mix is scaled by 0.707 (−3 dB).
- **Drowning Orb** (curator, 2026-10-27): costs 39 Mana (half the tier-50 price). It is an Elementalism spell now:
  its effects (`000812`, Wade's `000811`/`000813`, the drain) move from Alteration (Mentalism) to Destruction
  (Elementalism) and carry `MagicDamageFrost 01CEAE`, the keyword Enderal's Elementalist talents boost
  (`ModSpellMagnitude` on fire/frost/shock spells, e.g. Arcane Might `069D0B`). The orb is the pack's hazard `000853`, which re-casts its "Wade" spell
  `000828` on everyone inside every 0.2 s. Prophecy overrides `000828` and adds Absorb Mana 10/s for 1 s (refreshed
  while inside), enemies only (`IsHostileToActor` player).
  - **The hazard never applies its spell to its own caster.** The first build also added the Mana restore there,
    player-only (`GetIsReference` PlayerRef, survives the round trip). It gave no Mana in game (curator, 2026-10-27).
    Probably the whole spell counts as hostile (its slow is), and a hostile spell is never applied to its caster.
  - So the player's 10/s comes from `ZP_DrowningOrbWatch`, an ability the Drowning Orb talent gives (`0xAD5–0xAD6`).
    On `OnSpellCast` of the orb spell it polls every 0.5 s for 12 s: `Game.FindClosestReferenceOfTypeFromRef(hazard
    000853, player, 320)`, and restores 5 Mana per hit. 320 = the mesh's `BlastRadiusNode`; the bubble is ~200.
    If a watch finds no orb at all, it writes `ZP_DrowningOrbWatch: no Drowning Orb hazard ...` to the Papyrus log
    (whether that call finds placed hazards is unverified). Saves that already had the talent get the ability on load.
- **Stat talents:** Elementalism +10 (W1), Mana +75 (Mana Font; +25 until 2026-10-28, curator), 15% resistance to
  fire (new `resfire`, `AbResistFire 024314`), frost and lightning, and Mana regen +10% (W2). Mana Font's change was
  deployed into *Prophecy v3 (Constellation)*'s copy, the winning one, after checking that copy was byte-identical to
  the repo build before the change (5 bytes differ after). Previous plugin in
  `E:/Zenderal-backups/2026-10-28-prophecy-pre-mana-font/`.
- **Map:** a narrow star, elements to the left and stars to the right. At ten trees the whole-map view cannot keep
  every name clear (52 overlapping); each tree reads cleanly zoomed in. Card art for the main talents (2026-10-28).
  **Mana Burn** replaced Storm Wisps after its art was made (`StormWisps.png` is not used); its own card (the curator's
  blue-flame caster, `OneDrive\Pictures\Zenderal New Icons\ZP_Prophecy_ManaBurn.png`, copied to
  `outputs/trait-icons/`) was converted alone the same day (`tools/02 <folder with only that PNG>`, so no other card
  was re-converted) and installed in *Prophecy v3 (Constellation)*'s `interface/ProphecyPics`, the path its
  `ZenProphecyUI.json` loads. Unverified in game.

## Martial Arts: Dragon's Breath, now Invoker (curator, 2026-10-28)

**Renamed Invoker (curator, 2026-10-29).** The talent, its perk (EditorID now `ZP_Prophecy_Invoker`, FormID `0xAF5`
unchanged), its card (`ZP_Prophecy_Invoker.dds`, the Dragon's Breath art) and the spell and effect names and
descriptions. The spells' and effects' EditorIDs and the DLL's log lines keep "DragonsBreath".

"Every 5 hits with unarmed attacks, trigger a random close range elemental blast, fire, frost, lightning" that hits
3–5 m in front. Node `ma6`, beside Hissing Dragon (parent: Conditioning `mst1`, the root's stat talent - the
root may have only two children in `weave_stats`), allocated last (`MARTIAL_LATE_NODES`): perk `0xAF5`, then per
element a spell / effect / projectile `0xAF6–0xAFE` (`write_dragons_breath`). Each is Hissing Dragon's copied
proc with its cone range 128 → 350 (~5 m), spread 10 → 30, speed 768 → 1024, 60 damage, and Hissing Dragon's proc
keyword `000868` removed (so nothing keyed to Hissing Dragon takes them for its own). Frost and shock keep their
Stamina / Magicka half (dual value).

**A staff fired it (cptflame, 2026-11-06: "the staff of electrosphere is triggering Invoker and i get a free
fire/frost/lightning cast").** The DLL only tested the hit's source: a hand-to-hand WEAP. A hit the engine blames
on the player that has no weapon of its own - the Staff of Electrospheres' spheres (Apocalypse `07A7A1`, a Staff-type
WEAP firing projectile `001873`), any placed hazard - carries the empty hand's fist as its source, so it read as a
punch. **1.6.2** also requires both hands free of weapons at the hit (a WEAP that is not hand-to-hand in either hand
refuses it and logs `blamed on the fist while ... is in the ... hand`); spells in hand are fine. Unverified in game.

The count lives in `ZenProphecyRage.dll` 1.1.0 (`DragonsBreath`, same TESHitEvent sink, run before Rage's own
root-perk gate, so it works without the Rage tree): player hits whose source is a hand-to-hand WEAP, hits closer
than 0.15 s counted as one swing; every 5th casts a random spell with `CastSpellImmediate` from the player at the
target. `ZenProphecyRage.json` `dragonsBreath` block. The log names each blast and the first three
non-unarmed hits it skipped (in case unarmed hits report another source). Unverified in game.

Then "blast out fire / frost or lightning depending on which is in rotation": each element got a blast `0xAFF–0xB01`
(appended after the cones, `DRAGON_EXPL_SRC`): vanilla's `FireBallExp01`, `ExplosionRuneFrost01` and
`ExplosionRuneShock01` copied with no damage, force, enchantment or image-space modifier (no screen flash; the cone
does the damage). The DLL (1.1.1, JSON `explosions`, parallel to `spells`) sets the matching one off at the target
with `PlaceObjectAtMe` as it casts the cone. Unverified in game.

Then "a short burst of elemental emitting from the punches" and "like a breeze of fire / frost / lightning,
shockwaves from the punches" (2026-10-29):
- The blasts (same IDs) are now vanilla's **small** bursts: `FireballStormImpactExplosionNoDamage` (fire),
  `MAGIceSpikeVolleyExplosion` (frost), `ExplosionShockMassNoEffectsSmall` (shock), still with no damage, force or
  screen effect. DLL 1.1.2 creates the burst at whichever hand node (`NPC R Hand [RHnd]` / `NPC L Hand [LHnd]`)
  is nearer the target's chest (`TESDataHandler::CreateReferenceAtLocation`), falling back to the target.
- The cone projectiles (same IDs) are copies of the breath shouts' waves (`DRAGON_WAVE_SRC`): Fire Breath
  `VoiceFireWaveProjectile01 0647BF`, Frost Breath `VoiceFrostWaveProjectile01 068BD0` and Enderal's
  `_00E_MAGEldritchStormWaveProjectile 06A17B` for lightning. Each keeps its own speed and light, with range 350
  and spread 30. All the meshes are in `Skyrim - Meshes1.bsa` / `E - Meshes.bsa`. Unverified in game.

Then "Fire = Explosion, Frost = Freeze, Lightning = Chain lightning spell triggers on enemy" (2026-10-29) replaced
all of the above (`DRAGON_SPELL_SRC`). The DLL still casts the picked spell from the player at the punched enemy;
the JSON has no `explosions`, so no fist bursts:
- **Fire** `0xAF6`: vanilla Fireball. Effect `0xAF7` = copy of `FireDamageFFAimedArea 01CEA1` (vanilla fireball
  missile `10FBED`), 60 damage, 12 ft; explosion `0xAFF` = `FireBallExp01 0439C0` without its image-space flash.
- **Frost** `0xAF9`: Ice Shot's freeze (`TargetActor`). Its frost damage `00098B` at 60, plus `ZP_IceShotFreezeEffect`
  `000966` for 4 s (AI off, paralysed, iced over). A bow hit while frozen shatters, as with Ice Shot.
- **Lightning** `0xAFC`: vanilla Chain Lightning. Effect `0xAFD` = copy of `ShockDamageFFAimedArea 05DBAE` (bolt
  `0A9D92`), 60 damage, 13 ft; explosion `0xB01` = `ChainLightningExplosion 05DBAD` (Chain flag) without its flash.
- `0xAF8`, `0xAFE`, `0xB00` are allocated but unwritten; never reuse them.
- **Frost fix (same day):** the log showed the frost spell cast 6 times, but nothing froze in game. Fire and lightning
  are Aimed and worked; frost was Ice Shot's `TargetActor` spell. Frost is now Aimed too: damage `0xAFA` = copy of
  vanilla Ice Spike `FrostDamageFFAimed 01CEA2` (spike `02F774`), 60 damage, plus `0xAFB` = Ice Shot's freeze effect
  copied with `TargetType: Aimed`, 4 s.
- **Hit count (DLL 1.1.3):** the curator felt more than 5 punches were needed. Every player hit is now logged
  while the perk is owned: "punch … n/5", "same swing, not counted" (within 0.15 s of the last counted one) or "not
  unarmed" (with the source's form type). Hissing Dragon's shockwave hits have a spell as their source, so they
  do not count.

Unverified in game.

## Centurion Armor: Gadgets' second capstone (curator, 2026-11-13)

**The ask:** Ashihito Power Armor's (Skyrim SE Nexus 50659, by ashihito; v2.0 + its Centurion Armor Skeleton Fix,
both in MO2 downloads) boardable Steam Centurion mech as a Gadgets power: "summon the armor to you and can use it as a
summon companion OR get in and pilot it". Only that one machine, nothing else from the mod.

**Permissions (read on the Nexus page 2026-11-13):** assets may be used without asking as long as ashihito is credited;
modifications allowed with credit; no uploads elsewhere, no paid or donation-point use. The "other users' assets" the
page names are the humanoid suit's body/hair, not the Centurion. **Credit ashihito in the list's credits.** The mod
reads "Alert sound by On-Jin": the beep we ship is that file.

**Why not the mod's plugin:** triage (porter subagent, read-only) - HEDR 1.7, no DLL, but it masters all three DLC
stubs, overrides Tamriel `00003C` (= `MQP01Home` in Enderal) and four Markarth exterior cells, ships Skyrim's NAVI
`012FB4` (the Forgotten Temple floor-tile trap) and its own two cells with the scripts' persistent refs. Its Centurion
closure touches one DLC form (`aaaAbNOfalldamage 006F57` -> Dragonborn `01E801`, null here). So the 40 Centurion
records are copied into Prophecy under our IDs (`write_centurion`, `APA_MAP`: the mod's record -> ours), every string
re-authored in English, the no-fall-damage effect dropped, and the mod's three cell-bound scripts rewritten. The mod's
plugin never loads; `reference/mods/AshihitoPowerArmor/` (serialized) and `reference/mods/_raw/AshihitoPowerArmor/`
(the extracted archive, skeleton fix applied) are reference-only.

**How it works.** Node `gad7` off Overclock, a capstone via `EXTRA_CAPSTONES` (Overclock stays the woven one:
`FAITH_CAPSTONE['Gadgets']`), allocated last (`GADGETS_LATE_NODES_2`): perk `0xB4D`, records `0xB4E-0xB75`.
- **Power** `ZP_Centurion_Power` (lesser power, granted by the menu; `ZP_CenturionPowerEffect`): while piloting ->
  climb out (dispels the ride); a living Centurion in `ZP_Centurion_List` -> recalled to the player's side; otherwise a
  new companion is placed 200 units ahead, a teammate (`SetPlayerTeammate`), one at a time.
  **Rebuilding a destroyed armor costs 30 Spare Parts (curator 2026-12-07):** GLOB `ZP_Centurion_Destroyed` `0xB91`
  (`CENTURION_DESTROYED`, fixed ID after the owl cooldown; next free `0xB92`) is set to 1 by `ZP_CenturionActor.OnDeath`
  (logs `[ZP Centurion] destroyed by`) and, as a backstop, by the power's `Current()` when the list still holds a
  corpse. With it set, the summon branch wants `RebuildCost` (`CENTURION['RebuildCost']`, 30) of `SpareParts`
  (`0773ED` `_00E_CraftingPieces`, the Utility Droid's currency): takes them, clears the global, "You rebuild your
  Starling Power Armor for 30 Spare Parts."; too few = a notification and no armor. A sneak-dismissed armor (disabled
  and deleted, no death) comes back free, and recall is free. The GLOB is the persistent flag (a save keeps `Auto`
  property values, so no script variable). The talent text ends with the cost. Unverified in game.
- **Companion** `ZP_Centurion_Companion`: Enderal's Starling Centurion record (EGO's `100CD1`: level 35, +390
  Health, combat style `09035B`, steam breath ability, Centurion sounds) on **our armor race** `ZP_Centurion_Race`
  (the mod's: `CenturionSkeleton.nif` on the vanilla `SteamProject.hkx` graph, `ArmorRace` = DwarvenCenturionRace,
  its HeadData removed - Nord head parts that are placed refs/absent in Enderal; the player enters by SetRace, never
  the race menu), skin `ZP_Centurion_Skin` (the mod's steam suit, AR 600). Player faction, SureAI's
  `_DefaultFollowPlayer`, Protected. Its script `ZP_CenturionActor`: **activate** = board (the mod's furniture flow:
  sheathe, pull-chain idle, equip sound, fade; worn gear remembered in `ZP_Centurion_Gear`; the companion disables
  itself; the ride cast on the player); **sneak-activate** = dismiss; refused while the cooldown effect runs.
- **Ride** `ZP_Centurion_RideOn` (`ZP_CenturionRideOn`, duration = global `ZP_Centurion_Duration` 180 s): SetRace
  to the armor race, suit equipped, the control ability added; beep + message at 90%; on finish (time, the power,
  or the Favorites menu's *Climb out* `ZP_Centurion_Dismount`): race and gear back, the companion re-enabled beside
  the player, cooldown `ZP_Centurion_CooldownSeconds` 300 s cast.
- **Controls** `ZP_CenturionControl` = the mod's key script, kept: a creature race has no attack input, so attack
  keys send the Centurion graph's attack events by movement direction; Activate held = power-attack mode (the
  Centurion smoke FX, perk `ZP_Centurion_PowerAttackPerk` (+100 unarmed), `ZP_Centurion_PowerAttackSpell` 50 in a
  20-ft burst per blow, 140 Stamina a swing); Shout held = the chosen breath (steam breath `090355`, Centurion
  Flames/Sparks/Frost, picked with Favorites -> `ZP_Centurion_SpellMenu`); Tween Menu held = flight (an invisible
  `ZP_Centurion_MovingFloor` translated up and forward, 5 Magicka per half second, the jet VFX). Menus, activation
  and dialogue are off for the ride. Only the player is controlled (the race ActorEffect carries only the stat
  ability `ZP_Centurion_Ability`: +600 Health, +200 Stamina, 25% magic / 100% frost + poison resist, waterbreathing).
- **Assets** (`copy_centurion_assets`, from `_raw`): `CenturionArmor.nif`, `CenturionSkeleton.nif` (the fix's),
  `CenturionFire.nif`, `MovingFloor.nif`, `glowball.dds`, `beep.wav`; everything else the meshes name is vanilla and in
  Enderal's archives. Deployed into Patch Collection with the plugin and the five scripts.
- **Card art:** `Interface/ProphecyPics/ZP_Prophecy_CenturionArmor.dds` is not made yet (the curator's art).

**First test (curator, 2026-11-13 17:33; recording):** summon and boarding worked; the view was Improved Camera's
first person inside the mech (camera on the Centurion's head node, then the torso), and no way out was found. Camera:
fixed in [`ImprovedCameraSheatheFix`](ImprovedCameraSheatheFix.md) 1.9.0 (a player race without `ActorTypeNPC` rides
in a vanilla third person, SmoothCam held - it anchors on `NPC Spine1`, which the Centurion skeleton lacks, while the
vanilla camera uses the skeleton's `Camera3rd`); `ZP_CenturionActor` no longer calls `Game.ForceThirdPerson()` (IC
made it its head camera). Exits: the Favorites menu's *Climb out* only picked the dismount spell as the breath to cast
with Shout, and the power cannot be cast with fighting off - now the menu entry dispels the ride at once and the
**Sneak key climbs out** (`ClimbOut()`, `RideSpell` on the control effect); two notifications list the controls at
the start of a ride. The jet's `TranslateTo() on a None object` in the log is the one update already queued when
Jetfinish deleted the floor (guarded now). Unverified in game.

**Risks, all unverified in game:** `SetRace` on the player under this list's DLLs (TDM, Precision, Improved Camera,
High Poly Player Head acts only in the race menu); Enderal's playable-race abilities leave and return with the race
swap; a death while piloting (the ride's finish never runs: reload); the companion's `IdlePullChain` is the player's
idle (works in the mod). The v3 layout places the star above Overclock (`gad7: (0, 5.2)`).

## Martial Arts balance pass (curator, 2026-11-12: "I think Martial Arts might be overpowered ... do all of it")

The tree stacked five damage sources, and one was far ahead: **Hissing Dragon's cone was cast on every swing, hit
or miss, with no cooldown** - Ordinator's `ORD_RisingTide_Script` on the Iron Fist ability listens for the
`weaponSwing`/`weaponLeftSwing` animation events and casts the FormList's chosen spell (50 damage, Sun 80, in a cone)
each time. With fists swinging twice a second that was ~100 elemental damage a second before a punch connected; the
list's best 1H sword does 45 a swing.
- **Hissing Dragon on landed hits only:** the script is dropped from `ZP_ORD_Lia_IronFist_Effect_Ab` (`COPY_EDITS`,
  the ability is now inert) and `ZenProphecyRage.dll` 1.7.0 casts the FormList `00087D`'s first spell at the victim
  from Invoker's hit path (unarmed source, both hands weapon-free, one cast per swing; never while sneaking;
  `hissingDragon` in the JSON). Invoker's count is separate and unchanged in shape.
- **Hissing Dragon damage halved:** fire/frost/shock 50 → 25, Sun 80/40 → 40/20 (`COPY_EDITS`); poison and
  disease untouched. Talent text now says "every unarmed hit you land".
- **Iron Fist 15% → 10% of current Stamina** (`VALUE_EDITS`; Ordinator's own is 5%).
- **Invoker every 5th → every 7th punch** (`DRAGONS_BREATH['Every']`); its 60 damage stays.
- **Flow State: the slow time stays at 8 s; the nova + chain lightning move to 12 s** (`FLOW_NOVA['Cooldown']`).
  The script reads a new property `NovaSpacing` (a running effect on an older save keeps its saved `NovaEvery`, and
  reads a new property as 0, so the script falls back to 12 when it is 0).
Stunning Blows and Breaking Waves untouched. Unverified in game.

## Sorcery balance pass + chain-lightning effigies (curator, 2026-10-29)

- **Twin Effigies** no longer cast the player's spells ("terrible for balance"): `ZenProphecyRage.dll` 1.3.2 reads
  `effigies.castSpell` (Flow State's Chain Lightning `0xB02`, 40 Shock) and each effigy casts only that, every
  `EFFIGY_EVERY` = 6 s (was 3).
- **"Match similar tiered spells in EGO":** every Sorcery spell already cost EGO's 97-Mana rung, but the packs' damage
  was 2-4x EGO's there (base magnitudes from `arch-docs/magic`: Blazing Spark VI 78.5 at 85, Fireball III 63 area 12 at
  90, Chain Lightning III 75 at 107, Flame Bite III 19.2/s). `SORC_MAG` / `SORC_TUNE` in `tools/01`:
  | Spell | Was | Now | Where |
  |---|---|---|---|
  | Frost Spires | 80 per spire (up to 4) | 30 | `000825:K02` effect `000817` |
  | Wildfire | 80 hit + homing fire 32 every 0.6 s for 10 s | 40 + 12 | `000829:K02` + its hazard spell `000827:K02` |
  | Starlance | 120 | 80 | `000814:SNV` (shown) + its beam `_SS_CelestialRaysDamageSpell 000816:SNV` |
  | Drowning Orb | 30 Stamina + Mana per hazard tick (60/s) | 15 (30/s) | hazard spell `000828:K01` effect `000813` |
  Falling Star (60, area 18) and Gravity Well (20 + 20 absorbed) left as they were. Constellation's spells deal their
  damage through a script property `SpellToCast` (strings of the extracted `.pex`), so the sub-spell is what counts.
  Unverified in game.

## The Hunt: howl, the summon limit, and a reverted entrance (curator, 2026-10-29)

- **Now:** the power `0xB08` carries the summon effects itself - `ZP_Prophecy_TheHunt_Wolf1 0xB0B` (and `Wolf2 0xB0D`
  with Wolf Pack's perk), each conditioned on carrying 5 Goodberries - beside the script effect `0xB09`, which only
  takes the berries and plays Motion Array's wolf howl (`ZP_Prophecy_TheHuntHowlSound 0xB0F` + marker `0xB10`,
  `tools/07`, not committed). The wolf effects are Triumvirate's Call Gray Wolf look, unchanged.
- **Why the summons moved onto the power:** summons cast from a script (`Spell.Cast`) ignore the summon limit - in
  game the old design piled up 6 wolves. The player's own cast keeps the engine's limit (1; Wolf Pack's
  `ModCommandedActorLimit` +1 while `Wolf1`'s effect is on - whether that is on in time for `Wolf2` of the same cast
  is unverified).
- **But the engine's limit is not 2:** it counts every summon kind and other talents raise it (Corpse Fever +1 per 25%
  fever, Nature's Way, Entropy perks), so 3+ wolves were still possible. `ZP_TheHuntEffect.Cap` (2 s after the cast,
  for the portal) keeps at most `MaxWolves` 2: the commanded actors of the wolf's race (`WolfBase` `17CE35`'s race)
  past 2 are disabled and deleted, oldest first (the commanded list's order is assumed oldest-first, unverified).
- **Tried and reverted the same day:** no conjuration look, and an entrance where the script hid each new wolf, moved
  it behind the player and leapt it in (`attackStart_ForwardPower` + two `TranslateTo`s, wolves found with Papyrus
  Extender's `GetCommandedActors`). Findings: without any `HitEffectArt` the summon is created but neither shown nor
  commanded until a reload; a levelled summon's `GetLeveledActorBase()` is a generated base (match by race instead);
  Papyrus took 5-7 s from cast to leap in this list. The curator: "too janky and heavy". The empty summon art
  `0xB11` and the two wolf spells `0xB0A`/`0xB0C` are retired - never reuse.
- Unverified in game.

## Ice Shot: weak enemies only (curator, 2026-10-29)

"People are 2-shotting bosses": the shatter is a `Kill`. `ZP_IceShotFreezeEffect` now freezes only a target whose
level is no higher than the player's and whose leveled base is not Unique (bosses, named enemies); others take the
25 frost damage and nothing else. Unverified in game.

**2026-12-26: bosses too.** 67 of Enderal's 91 `ActorTypeBoss` NPCs are not flagged Unique, so those at or below the player's
level could still be frozen and shattered (Princess Aisolon at 20). The script now also refuses `090CA9` (read by form: no plugin
change); Snowveil's `ZP_OwlBowFreezeEffect` and the Cryo Grenade have the same check. Unverified in game. Replaced files:
`E:/Zenderal-backups/2026-12-26-freeze-boss-check/`.

## Firearms: Ricochet Rounds (curator, 2026-10-29)

"A talent to Firearms that adds Ricochet Rounds to pistols, giving a 25% chance for a bullet shot to bounce to
another target."
- **The node:** `gun6`, perk `0xB0E`, off Steady Aim `gst1` (the root's stat talent, as Invoker hangs off
  Conditioning), allocated last (`FIREARMS_LATE_NODES`). It is the tree's first pistol talent; the rest stay
  muskets only. The perk has no effects.
- **The bounce:** done by `ZenProphecyRage.dll` 1.3.0 (`Ricochet`, in the same TESHitEvent sink; JSON `ricochet`,
  values in `RICOCHET`).
  - **What counts as a pistol hit:** the Flintlock Overhaul's pistols are staves, and every shot enchantment
    (`804–80B`, `817–81A`) carries `PMPistolShot`, tagged `ZP_FlintlockShot 00080C`. So a player hit counts when its
    source is a staff whose enchantment, or the enchantment itself, has an effect with that keyword.
  - **The roll:** 25%. On a success, the same enchantment is cast with `CastSpellImmediate` from the hit target at
    the nearest other living foe of the player within 960 units (~45 ft), blamed on the player. So the second hit
    has the shot's own damage, projectile and sound.
  - **No chains:** a hit on the bounce's target within 1 s is ignored.
  - **The log:** "Ricochet: … bounced off … into …", or "no other foe within".
- **Unverified in game:** whether a staff enchantment fires its projectile when cast this way from another actor.
  Card prompt in `outputs/art-prompts-prophecy-2026-10-29.md`.

- **1.3.3 (2026-10-29): a real bullet.** In game 1.3.0 logged its bounces but no projectile was seen: the shot was
  `CastSpellImmediate`d from the hit enemy's instant caster. Now `LaunchBounce` launches the shot's own projectile
  (its costliest effect's `projectileBase`) with `Projectile::Launch`, shooter the player, from 60 units past the first
  target's chest towards the second's (`desiredTarget` set, no auto-aim). Each pistol hit arrives as two hit events
  (two identical log lines in 1.3.0), so one bounce per victim per 0.15 s. Unverified in game.

## The 50%-fever powers are shouts (curator, 2026-11-05)

"All the 50% arcane fever powers change to Shouts with 200s cooldowns ... also do this for Seismic stomp with 150s
timer." Wrath of the Lightborn, Force of Nature, Legion of the Damned and Fan the Hammer (the four that cost 50% Arcane
Fever) and Seismic Stomp (30 s cooldown) are now talents the way Enderal's own are (`_00E_A1_Firearrow`) and Ice Shot
is: one Word of Power + one Shout whose `RecoveryTime` is the cooldown (200 s; Stomp 150 s), the shout's spell being
the old power record retyped `Type: Voice` on the voice equip slot. Records `0xB26–0xB2F` (`POWER_SHOUTS`,
`SHOUT_COOLDOWN`, `STOMP_COOLDOWN` in `tools/01`; `convert_powers_to_shouts()` rewrites the already-written files):
- the perk's `PerkAbilityEffect` is dropped (`perk_powers` would hand out the Voice spell); the menu grants the shout
  (`grants`, as Ice Shot) and `Give()` takes the old power back from a save that has it (`GetNthSpell(0)`);
- no Arcane Fever: Wrath's and Fan's `ZP_WrathGate` lose `FeverSpell` and get `MaxFever` 1000; Legion's and Force of
  Nature's `FeverCost` is 0 and their scripts skip the whole fever block at 0 (recompiled against Zen Traits' source);
- Nightfall is not one of them (it costs the Darkness meter, no fever).
Talent texts say "(N seconds cooldown)"; v3's `ZenProphecyUI.json` regenerated.

**Each talent its own timer (curator, same day: "individual shouts have their own cooldowns ... use 1 and a different
one with their own independent cooldowns").** A shout's `RecoveryTime` is one clock shared by every shout on the actor,
so it cannot do that. Every talent word (Ice Shot's too) now has `SHOUT_RECOVERY` 3 s, and the cooldown is the
talent's own: a self spell whose `Recover` effect lasts the cooldown (`<name> can be used again in <dur> seconds.`,
visible in Active Effects), records `0xB30–0xB3B` (`add_talent_cooldown`). The talent's effect script carries
`CooldownSpell` / `CooldownEffect` / `NotReady`: it refuses while the effect is on the caster and casts the cooldown
when it fires - `ZP_WrathGate` (Wrath, Fan the Hammer), `ZP_LegionEffect`, `ZP_ForceOfNatureEffect`, `ZP_IceShotEffect`
(all recompiled). Seismic Stomp already worked this way; its cooldown spell is `STOMP_COOLDOWN` 150 s now.

**Wrath of the Lightborn and Legion of the Damned: 10 minutes and 25% Arcane Fever** (curator, same day;
`LONG_COOLDOWN` 600, `LONG_FEVER` 25 in `POWER_SHOUTS`): Wrath's fever spell `0xA6C` carries magnitude 25 and its gate
refuses at 75% (`MaxFever` = 100 − cost); Legion's `FeverCost` is 25 (its script refuses where cost would reach 100%).
Force of Nature and Fan the Hammer stay at 200 s and no fever.

**Veil Wyrm: one 10-minute cooldown of its own** (curator, same day; `WYRM_COOLDOWN` 600, records `0xB3C–0xB43`).
Shatterveil's shout keeps its three words, each at `SHOUT_RECOVERY` 3 s; each word's spell is now a gate of ours
(`ZP_Prophecy_VeilWyrm_Word1-3_Gate`, `ZP_WrathGate` with `MaxFever` 1000) that refuses while the shared cooldown effect
is on and otherwise script-casts Shatterveil's word spell (`shvl_GlassWyrmWord1-3`) and the cooldown. Shatterveil's
word effects are Script-archetype with no Papyrus (its DLL reacts to them), so a script cast should apply them like
the shout did; `WYRM_COOLDOWN_MULT` is history. **Unverified: that the DLL's wyrm still fires from a script cast.**

**Cast sounds (curator's files, 2026-11-05, `NEW_POWER_SOUNDS` `0xB44–0xB49`):** Fan the Hammer plays
`ZP_FanTheHammerCast.wav` (Motion Array "RocketLauncherTargetAcquired_4", 1.4 s) and Wrath of the Lightborn
`ZP_WrathBells.wav` ("ChurchBellsRinging_4", 16 s), each a `sound_records` effect appended to the power spell;
`tools/07-build-sounds.py` converts them (24-bit → 16-bit) into the Patch Collection mod (pass its folder; the
default is the v3 mod). Not committed. Unverified in game.

## Bleeding Shot's bleed survives a weapon switch (GreaseLord, 2026-11-08)

"Bleeding shot is supposed to do 50 damage over 5 seconds however if you switch to another weapon the bleeding will
stop [this only happens to muskets] ... the bleeding that's applied from the pistol seems to transfer over." The gun hit
spell `0x910` is shared by the musket and bow talents, so each of its effects is gated on the player's right-hand
item type (`MUSKET_IN_HAND`, 12). The engine re-evaluates an active effect's conditions while it runs (the same trap
as Wrath's fever gate), so the Monk bleed (5 s) died the moment the musket left the hand, and the total fell short of
50. The pistol branch's hit spell has no item-type gate, hence the difference. Now the hit spell carries a 1 s relay
effect `ZP_Prophecy_BleedingShot_Relay 0xB4A` (gated on Bleeding Shot + `MUSKET_IN_HAND`; read once, at the hit) whose
script `ZP_CastOnTargetEffect` casts Seismic Stomp's bleed spell `ZP_Prophecy_SeismicStomp_Bleed` (10/s for 5 s,
MGEF `0x934`, the one the pistol branch applies) on the target; that bleed has no condition. The Monk bleed effect
left the hit spell; the proc sound's "not while a bleed runs" check reads `0x934` now. Unverified in game.

## Firearms: the pistol branch (curator, 2026-11-01)

"More Pistol related talents in Prophecy's Firearms tree." Five talents hang from Ricochet Rounds; the musket talents
stay muskets only.

| Node | Perk | Talent | Parents |
|---|---|---|---|
| `gun7` | `0xB12` | Hair Trigger: pistol shots another 25% likelier to ricochet (so 50% with Ricochet Rounds' 25%); Elemental Rounds and Bleeding Shot work with pistols. Until 2026-11-02 it was a 1.2 s reload instead of 2 (curator: gone, the ramrod reload sets the pace) | Ricochet Rounds |
| `gun8` | `0xB13` | Point Blank: a pistol hit within 12 ft (256 units) does +50% damage and staggers | Hair Trigger |
| `gun9` | `0xB14` | Blade and Barrel: a melee hit reloads your pistols at once (at most once every 15 s); a pistol hit makes the next melee hit within 3 s do +25% | Hair Trigger |
| `gun10` | `0xB15` | Coup de Grace: pistol hits do double damage to staggered, knocked-down, bleeding-out or sub-25%-Health enemies | Point Blank or Blade and Barrel |
| `gun11` | `0xB16` | Fan the Hammer (capstone, level 30): lesser power, 50% Arcane Fever; for 6 s time slows, pistols reload at once, every pistol hit ricochets | Coup de Grace |

All values are in `PISTOL` (`tools/01`). The records sit after everything else (`FIREARMS_LATE_NODES_2`,
`PISTOL_RECORDS`, `0xB17–0xB22`). Fan the Hammer is the first second capstone in a tree: `EXTRA_CAPSTONES` gives
it the level-30 requirement, and the v3 layout now aims each figure at its furthest capstone.

**Where each part runs.** Pistols are staves firing the Flintlock Overhaul's shot enchantments, so weapon entry points
never reach them.
- **The reload.** That is [`FlintlockOverhaul`](FlintlockOverhaul.md)'s `ZP_FlintlockAmmoPlayerScript`. It looks up
  Fan's marker effect `0xB21` with `GetFormFromFile` (so it does not master Prophecy) and answers mod event
  `ZP_FlintlockReload` by loading every fired hand. **That ID is hardcoded in the script: never move it** (Hair
  Trigger's `0xB12` was too until 2026-11-02, when its faster reload went; keep it where it is all the same).
- **Hair Trigger's ricochet bonus** is the Rage DLL's Ricochet roll (JSON `ricochet.hairTriggerBonus`,
  `RICOCHET['HairTriggerBonus']` 25): with the perk it is added to `chance` (curator: "another 25%", not a total).
- **The hits.** `ZenProphecyRage.dll` 1.4.0 (JSON `pistols`), on the same pistol test as Ricochet, once per shot:
  - **Hair Trigger** casts `ZP_Prophecy_HairTrigger_HitSpell 0xB17` at the target. It carries Seismic Stomp's
    target-delivered bleed (gated on Bleeding Shot) and a target-delivered copy of `EnchFireDamageFFContact`
    (`0xB18`, gated on Elemental Rounds, with no Destruction skill). The musket hit spell is Touch-delivered
    (`ApplyCombatHitSpell`) and also carries Deadeye, so it is not reused.
  - **Point Blank and Coup de Grace** add their fractions of the shot's damage and cast one damage spell
    (`0xB19`/`0xB1A`) with that magnitude. The damage is each `ZP_FlintlockShot` effect's magnitude through
    `HandleEntryPoint(kModSpellMagnitude, player, shot, target, &m)`, the engine's own call (ID 34053, entry `0x1D`,
    caster/spell/target/value read from the disassembly), so Marksman and the bow-talent scaling count. Coup checks
    the target before Point Blank's stagger (the Utility Droid's stagger spell) lands.
  - **Blade and Barrel.** The DLL adds ability `0xB1B` on a pistol hit. `gun9`'s `ModAttackDamage` ×1.25 entry
    reads its effect `0xB1C`. The ability comes off at the next melee hit's event (that hit's damage already had the
    bonus), after 3 s, or on load. A melee hit with a pistol in either hand sends `ZP_FlintlockReload`.
  - **Fan the Hammer.** `FanActive()` turns Ricochet to 100%, with or without Ricochet Rounds.
- **Fan's power** is Wrath of the Lightborn's pattern: gate `0xB1E` (`ZP_WrathGate`, refused at 50% fever), spell
  `0xB1F` (a copy of Seismic Stomp's slow time `0xB20` with its own 6 s dispel, plus marker `0xB21`), fever `0xB22`.
  The perk also carries glo1's `ModPlayerMagicSlowdown` entry on the stomp's slow keyword, so the player keeps full
  speed.
- **Unverified in game.** Open questions: whether `CastSpellImmediate` of the target-delivered hit spells lands as it
  does for Nightblade's damage, and the 6 s slow time's real length (the effect counts in game time). No card art yet
  (Ricochet Rounds has none either).

## Arcane Arsenal: elemental arrows (curator, 2026-11-01, reworked 2026-11-02)

"Flaming arrows, freezing arrows, lightning arrows": the chosen element burns on the arrowhead, both while the arrow
is nocked and while it flies.

**1.5.0 failed (curator's test, 2026-11-02).** It applied the element's weapon-enchantment shader
(`EnchFireFXShader 04E810` and the others) with `ApplyEffectShader` and the arrow as attach node. The log showed the
right node (`Arrow:0`), but the engine draws a shader's membrane over the whole actor whatever the attach node, so a
frost glow covered the player and the arrow looked plain. Never use an effect shader for a part of an actor.

**Why no data-only version.** The vanilla hand arts (`FireCloakHandEffects` and the others) are *casting* arts: the
engine pins them to the casting hand only while a spell is cast. An ability's conditions are re-checked only about
once a second, about as long as a whole draw, and nothing in data reaches a projectile in flight.

**How it works now.** `ZenProphecyRage.dll` 1.6.0 (JSON `arsenal`) runs every 20 ms. With Arcane Arsenal owned and its
global `0x956` at 1–3, it places that element's art object on the arrowhead:
- **nocked**: a bow in hand and attack state `kBowAttached` or `kBowDrawn`; the arrow mesh is found under the current
  3D's `WEAPON` node;
- **in flight**: every projectile in `Projectile::Manager` shot by the player from a bow with ammo, picked up within
  its first 0.5 s, until it records an impact or is gone.

The art hangs on a node of ours (`ZP_ArcaneArrowHead`) attached to the arrow mesh's parent, at the end of the mesh's
bound along its Y axis that points the way the player faces (nocked) or the arrow flies, 15% short of the point.
That node's scale (`ARSENAL_ART_SCALE` 0.3) shrinks the art. The arrow mesh is a lit (`BSLightingShaderProperty`)
shape, preferring one named "arrow"/"bolt", so a flight model's tracer shapes are never used. `ApplyArtObject` gets
that node as its attach node. The arts are new records `0xB23–0xB25` (`ARSENAL_ARTS`) using the vanilla spell-menu
orbs: `Magic\FireballInvArt.nif`, `Magic\MAGINVIceSpellArt.nif`, `Magic\MAGINVShockSpellArt.nif`. They loop on their
own without a behavior graph, and no meshes are shipped.

An endless art would be written into a save, so all of ours are stopped on `kSaveGame` and again after a load or a
new game (any model effect using one of the three arts).

**1.6.0 crashed on every first draw (iDeeSign, 2026-11-04, `crash-2026-11-04-14-24-14.log`: "Crash when using Arcane
Arsenal, no matter which elements ... when trying to shoot an arrow").** `EXCEPTION_ACCESS_VIOLATION` at
`ZenProphecyRage.dll+32540`, `lock inc [rcx+8]` with `rcx = 1`, with `ZP_ArcaneArrowHead`, `WEAPON` and `Arrow:0` on the
stack. Disassembled: at `+2CCAA` the DLL calls the engine's `ApplyArtObject` (ID 22769), which on 1.7.104 returns a
**bool** (`rax = 1`), not the `ModelReferenceEffect*` CommonLib's header declares; 1.6.0 stored that 1 in an
`NiPointer` and crashed bumping its refcount. **1.6.1** never keeps the return (used only as "applied"); to stop an
art it runs `ProcessLists::ForEachModelEffect` and finishes the effects carrying our art object on that reference
(`FinishArt`). The call site now reads the return as a bool (disassembled after the build). Never treat
`ApplyArtObject`'s return as a pointer on this runtime.

**Verified in game (curator, 2026-11-05, 1.6.1):** "Arcane arsenal fix works" - all three elements, nocked
(`Arrow:0`) and in flight (`SilverArrowFlight:0`), every application logged `applied`, no crash. If an arrow ever shows
nothing, the log says `NOT applied` or lists `WEAPON`'s children; if the orb is too big or too small, change
`ARSENAL_ART_SCALE`.

## Rage, the eleventh tree (curator, 2026-10-27)

It sits between Glory and Druid. Records are allocated after Sorcerer (`RAGE_FIRST_ID` `0xAB9`): 15 perks
`0xAB9–0xAC7`, 6 stat abilities, then the `ZP_Rage` global, Vehemence spell/effect and Rage ability/effect
(`0xACE–0xAD2`).

- **What it uses:** A Dark Warrior's Tale's class actions (Kittytails, `KittyClass_DarkWarrior.esp`, installed and
  cleaned by [`KittytailsPacksClean`](KittytailsPacksClean.md)). Prophecy's records do **not** reference that plugin, so
  there is no new master. The DLL resolves its spells at load, and skips the actions with a log line if the pack is
  missing.
- **The pack's own triggers** (its `_CDW_ClassPerk` `ApplyCombatHitSpell` entries, read 2026-10-27):

  | Power attack | Pack action |
  |---|---|
  | Standing | Soulrender |
  | Side | Bloodletter |
  | Forward | Shadow Carve |
  | Back | Dark Deluge |
  | Sprinting forward | Heavenfall (the burning ground line in the curator's screenshot) |
  | A *normal* hit while sprinting or casting | Shadowbringer (the pink pillar: `fxfirecolumnanimloop` + the dark-illusion gradient) |

  Its actions also cast a "rebound" Health drain on the player (`_CDW_ClassReboundDmg2/6`, 2–6/s for 15 s). The class
  pays in Health; Rage replaces that, so the rebound is never cast.
- **Prophecy's mapping** (the curator's choice):
  - **Heavenfall:** sprinting power attack.
  - **Shadowbringer:** standing power attack.
  - **Shadow Carve:** forward. **Dark Deluge:** back.
  - **Bloodletter and Soulrender:** side. With both, one hit does both and pays once.
  - **Untempered** (merge): Rage cap 10 → 15, half-speed fade. **Vehemence** (capstone): see below.
- **Hits are counted by `ZenProphecyRage.dll` (`src/Prophecy/rage`) from `TESHitEvent`, never by a perk's
  `ApplyCombatHitSpell`.** The engine applies one of those per hit, and EGO's `XionPowerStagger` (every power attack),
  Enderal's class talents (Carnage, Amputator, Bloodlust, Stunning Blow, Unwavering), Kata's affinities, Stunning Blows
  and Smite already compete for it.
- **Stacks:**
  - +1 per melee hit landed and per weapon hit taken, deduplicated per attacker/target over 0.25 s.
  - Fades one stack every 3 s (6 s with Untempered) after 6 s without a hit; reset 3 s after combat ends and on load.
  - Written to `ZP_Rage`: Bloodied Fury has 15 `ModAttackDamage ×1.02` entries on `ZP_Rage >= k`.
  - Also written into the Rage ability's effect magnitude ("You have <mag> stacks of Rage." in Active Effects).
- **Triggers:**
  - "sprint" = a power attack while sprinting, or within 1 s of having sprinted.
  - Otherwise the attack data's `PowerAttackType` keyword (`0914E5`–`0914E8`). A missing keyword counts as standing
    and is logged.
  - The action fires before the hit's own stack is added.
- **Rage costs raised (curator, 2026-10-28: "so you can't just spam them"):** Heavenfall and Shadowbringer 5 → 8,
  Shadow Carve, Dark Deluge and the side pair (Bloodletter + Soulrender, one cost) 3 → 6 (`RAGE['Cost']`, written into
  `ZenProphecyRage.json`; the DLL reads it at load). A full 10-stack bar buys one big action. Unverified in game.
- **Vehemence:** at max Rage the DLL casts the Vehemence spell (15 s). The capstone perk's
  `ModPowerAttackStamina ×0` applies while its effect is on; actions spend no Rage; when it ends, Rage goes to 0.
- **The meter** is Oxygen Meter 2's movie (`interface/oxygenMeter2.swf`, in the list) opened in a menu of our own
  (`ZenProphecyRageMeter`, always open, hidden while the game is paused). OM2 has no API: its functions are called on
  `main.` (`setLocation`, `setBarAndFlashColor`, `setMeterPercent`/`updateMeterPercent`, `doShow`/`doFadeOut`/
  `doFlash`). Names come from `oxygenMeter2.dll`'s strings, parameters from the SWF's function definitions.
  - **Position (1.0.1):** the plugin reads Casting Bar 4.0's live `Data/SKSE/Plugins/CastingBar.ini` (Aspect Layout writes it per screen shape): `[CenterSlot] fPositionX/fPositionY` and `[Spell] fScale`. So the Rage meter sits where the casting bar does, between the compass and the health bar, which are bottom-left in Vel'dun's HUD. Both movies use percent of the 16:9 stage, which a wider screen extends past: X −5.2 on 21:9 is about 8% across the screen. The JSON's x/y are the fallback (`followCastingBar`). The two meters overlap while you cast or draw a bow with Rage up.
  - Colour: bold orange-red `E8400C`, flash `FF2A00` (curator). Flashes when Vehemence starts.
  - No meter if the SWF is missing.
- **Config:** `src/Prophecy/data/SKSE/Plugins/ZenProphecyRage.json`, generated by `write_rage`. It ships in the v1 and
  v3 archives with the DLL.
- **First in-game test (1.0.0 → 1.0.1):** Rage built from hits (log: 0 → 5).
  - **The meter stayed at the movie's default spot, top left.** Its layout ran from a task queued with the
    menu's kShow, before the menu existed. Now laid out on first use and every tick until it takes, and logged.
  - **Rage reset 5 → 0 "out of combat" mid-fight.** The grace was counted from leaving combat, and a fight not yet
    flagged as combat had no such moment. Now counted from the later of that and the last hit.
- **Second test (1.0.1 → 1.0.2):** Rage, Shadowbringer and Heavenfall worked in game (log).
  - **No meter.** The movie's `setLocation` sets `_x`/`_y` straight from its arguments (disassembled; Casting Bar's
    is the same), so they are stage pixels. Oxygen Meter's and Casting Bar's plugins convert their ini percentages
    against the 1920x1080 stage; 1.0.1 passed −5.2/90.7 through as pixels, the stage's top-left corner, off a 21:9
    screen. 1.0.2 converts with the movie's own size.
  - **One standing power attack hitting two enemies fired Shadowbringer twice 16 ms apart** and spent Rage twice.
    Actions now fire once per `SwingWindow` (0.5 s).
- **Third test (1.0.2 → 1.0.3): the meter was in place but mostly hidden.** The movie's `doFadeOut` (disassembled)
  appends a 1 s fade-to-0 tween to its `FaderTimeline` and replays the whole timeline from 0, and `doShow` only sets
  `_visible`/`_alpha` without stopping it. Every Rage-to-0 added a fade that later hid a shown meter. 1.0.3 never
  calls `doFadeOut`: it uses `doHide` (`_visible` false) after 1 s at 0 Rage.
- **1.0.4: matched to the health bar** from the curator's screenshot (the bar was 215 of the health bar's 265 px,
  centred 18 px left). Config `width` 69 (xscale; the height keeps the casting bar's 56) and `xOffset` +0.9% of the
  stage, applied after following the casting bar. The movie's bar is centre-anchored (shape −181.7..182.6), so widening
  needs the centre moved. Retune both from a screenshot if Vel'dun's bars change.
- **1.0.5: power-attack direction from the graph event.** Under MCO/For Honor Reforged every non-sprint power attack's
  attack data carries `PowerAttackTypeStanding`, so only Shadowbringer (and the sprint check's Heavenfall) ever fired (log:
  24 standing). The plugin now hooks the player's `NotifyAnimationGraph` (`VTABLE_PlayerCharacter[3]`, slot 1) and reads
  the IDLE's start event: `attackPowerStart{InPlace,Forward,Backward,Left,Right}`, `_Sprint`/`_2HMSprint`/`_2HWSprint`,
  with `LeftHand`/`RightHand`/`H2H` suffixes, and mods' `attackStart…Power…` (`Running` = sprint; a leading Left/Right
  there is the hand). Tested against all 28 such events in the list's idles. The direction is used if the hit lands
  within 2.5 s; each start is logged. Falls back to the sprint check and the keyword.
- **1.0.6: direction from the movement input.** 1.0.5's log: every non-sprint power attack starts as
  `attackPowerStartInPlace` (22 of 24; the rest `_2HWSprint`). This list picks the directional swing itself from the
  movement input at the attack: OAR, For Honor Reforged in third person, SIGMA in first. FHR's Payload tags
  (``/``/`` → For Honor Balance Patch `0x882`/`0x883`/`0x887`) only exist in its
  third-person clips and have no forward. So an in-place start reads `PlayerControls::data.moveInputVec`: y > 0.3 and
  dominant → forward, y < −0.3 → back, |x| > 0.3 → side, else standing. Each start is logged with the input.
- **Verified in game (curator, 2026-10-27, 1.0.6):** the Rage actions trigger by direction, and the meter shows
  under the compass at the health bar's width (`width` 63: 69 was too wide). Not yet confirmed: Vehemence, and the
  talent-array length check past 128 (no message box reported).
- **1.6.3: a power attack's hit is recognised by its start, not only by the hit's flag (curator, 2026-11-09: "a lot
  of Rage talents aren't triggering in first person, especially one-handed").** The day's log (third person unknown)
  had six power attacks whose hits landed with Rage above the cost and fired nothing (12:08:35 back at Rage 7,
  12:09:58 side at 9, 12:10:00/03 back at 10-11, 12:10:05 forward at 12, 12:10:42 side at 12-13), and four starts
  during Vehemence with no hit event at all. The DLL only fired actions when `TESHitEvent` carried `kPowerAttack`,
  which the engine copies from the attacker's current attack data at the hit, so those hits arrived unflagged. Now the
  graph hook also records whether the LAST attack start of any kind (`attackStart*` light, `attackPowerStart*` power,
  never `bash*`) was a power attack, and a melee hit within 2.5 s of a power start with no light start since counts
  as a power-attack hit whatever the flag says. Every player hit is logged with its flags, view (1st/3rd person),
  the engine's attack data name and power flag, and the time since the last start - the next log says whether first
  person loses the flag or the hit event. Unverified in game.
- **1.6.4 (GreaseLord, 2026-11-12: "You can accumulate rage from dead bodies"):** a melee hit on a dead actor no
  longer builds a stack or fires an action (`victim->IsDead()` in the hit sink). Hits taken from a dead attacker were
  never possible. Unverified in game.
- **Talent count:** 134 now, past 128. `ZP_ProphecyMenu.Refresh` now checks the property arrays' lengths against
  `TreeStart` and shows a message box if the game cut them short. The first menu open in game is the test.
- **Untested risks:**
  - Whether MCO/FHR power attacks carry the vanilla `PowerAttackType` keywords (the log says).
  - Whether `CastSpellImmediate` aims the pack's projectile spells as the pack's own `Cast` did.
  - The meter's call parameters (inferred from the SWF, not documented).
- Unverified in game.

## Capstones need level 30 (curator, 2026-10-25)

A capstone is the talent after its tree's W2 stat talent. All 7 need player level 30 (`CAPSTONE_LEVEL`). That is the
earliest point at which 10 points have been earned; the shortest path to a capstone costs 6. The gate lives in the
script, because `AddPerk` ignores perk conditions:
- `write_menu` writes a per-perk `LevelReq` array (30 or 0) next to the other menu arrays, on the quest and on the
  power effect.
- `ZP_ProphecyPowerEffect` passes it into `Refresh` (a new 11th argument), so existing saves get it on their next
  cast.
- `ZP_ProphecyMenu.TryLearn` refuses below the level, and the v1 cards show "- Level 30". `LevelNeeded` returns 0
  while `LevelReq` is still None.
- v3 reads `minLevel` per node from `ZenProphecyUI.json`. Below that level the DLL shows the node as locked
  ("Requires level 30").

Same day: the v1 card menu's pick buffer was `new Bool[8]` (5-talent trees) and silently dropped picks 9–11 of the
11-talent trees. It is now 16.

## Stat talents (2026-10-25)

The curator asked for six more talents per tree, with stat bonuses, after Subclasses of Skyrim 2's stat nodes. Each
tree now has 11 talents (77 in all), and points went to one every 3 levels, 30 max. Spec: `STAT_NODES` / `STAT_FX`
in `tools/01`, woven into `TREES` by `weave_stats()`:

- **W1** sits between the root and both branches (the branches now need it).
- **W2** sits between the last talent and the capstone (the capstone now needs it; it needs what the capstone needed).
- **Four side talents** each hang off one talent and unlock nothing.

Each talent is one perk with a `PerkAbilityEffect` to a constant ability (Skyrim.esm's `Ab*` effects, all checked
present in Enderal's `Skyrim.esm`). Veteran uses Fortify One-handed + Two-handed, not `AbFortifyMeleeDamage`: only an
enchantment uses `MeleeDamage`, so it is unproven. **Regen magnitudes follow SureAI's convention:** points on the
100-scale `*RateMult` read as "percent". Thaumaturge's Mental Master adds `MagickaRateMult` +10 and says "10 percent
faster", although the player sits at 10 (Mana) and 1 (Health) through `_00E_Game_AbHealRateDamageFull 01DA25` on
Player. So Mana regen talents are +10 (not the +25 first discussed: three of them would be over 8x regen), and
Health regen talents are +25 `HealRateMult`. The two regen MGEFs are copies of `AbFortifyStaminaRate 105F21`.

IDs, allocated after everything else so nothing older moved (checked: all old files byte-identical except the 21
perks whose prerequisite changed and the menu arrays): perks `0x9C4–0x9ED` in tree order, abilities `0x9EE–0xA17`,
MGEFs `0xA18` (Health) / `0xA19` (Mana). Next free: `0xA1A`. Text only: no card art (their image paths are missing
files). Existing saves: owned branches and capstones stay owned. W1/W2 can be bought later, and the extra points are
paid on load with their prompts. Unverified in game.

## What it does (2026-10-21)

The **Prophecy** power (granted once per save by `ZP_ProphecyInit`) awards Prophecy points — **one every 3 levels, max 30 (since 2026-10-25)**, counted up on every cast like Subclasses of Skyrim's `dar_sostreescript` (Enderal's leveling calls
`Game.SetPlayerLevel`, so `GetLevel()` is the Enderal level) — then sets `ZP_ProphecyShowMenu` and CSF opens one menu
with **four trees of five perks**: root → two branches → merge (needs either branch) → capstone.

| Tree | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Faith (until 2026-10-25; now the Holy Templar rework below) | Descending Light (ORD) | Respite (ORD) | Edgewalker (ORD) | Healing Presence (SoS; +1 fever/tick until 2026-10-25) | Templar (SoS; +4 fever until 2026-10-25) |

**No Arcane Fever from Faith (curator, 2026-10-25).** `add_fever` (Enderal's fever tax `11A4B6` on the two free
heals) is no longer called. With Healing Presence, fever rose every 10 s in any fight. Necromancy's fever (Legion's
cost, Corpse Fever reading it) stays: it is those talents' point.
| Sharpshooter (was Gunslinger until 2026-10-23) | Quick Reload (ORD Quick Shot) | Elemental Rounds (new) | Bleeding Shot (SoS Monk's bleed) | Run and Gun (ORD Ranger) | Deadeye (ORD Snipe) |
| Gadgets | Tripwire (ORD) | Smokescreen (ORD) | Utility Droid (was Bear Traps, ORD + Lockjaw; replaced 2026-10-23) | Clockwork Turret (ORD Dwarven Autocannon) | Overclock (ORD Firing Line + Spin Up folded) |
| Martial Arts | Iron Fist (ORD, 15% of Stamina) | Hissing Dragon (ORD) | Stunning Blows (SoS Saboteur, unarmed only) | Breaking Waves (ORD) | Flow State (new) |

**Breaking Waves has no speed condition (2026-11-03, curator).** Ordinator's crit-damage entry (40% of Stamina,
`CalculateMyCriticalHitDamage`) also required `GetActorValue SpeedMult > 100`. Neither Ordinator's description nor ours
mentions it, so the crit damage only landed while the player was faster than normal. `tools/01` drops it (`nid == 'ma4'`,
asserts one match). The 15% crit chance with both hands empty is unchanged. The Wardancer always-crit entry stays gated on
`ZP_Prophecy_Never`. Fists have no One-Handed skill (`Unarmed 0001F4` has no `Skill`), so Martial Arts, the Kata Monk
affinity (+15 `UnarmedDamage`) and the all-attack bonuses are what raise unarmed damage. Deployed into Patch Collection
(previous plugin in `E:/Zenderal-backups/2026-11-03-prophecy-pre-breaking-waves/`). Unverified in game.

**How the generator copies a perk:** the picked perk plus every record it reaches (spells, effects, activators,
explosions, sounds, art, recipes that unlock on it), renumbered into our plugin; refs to unpicked source perks →
`ZP_Prophecy_Never 0x808` (never owned, so their `HasPerk` conditions read false); Skyrim forms Enderal lacks go
through the `SUBST` table (Jorrvaskr brawl quest/location → inert dummies `0x80A/0x80B`, `DGIntimidateQuest` →
Enderal's `11A493`, Become Ethereal → dummy spell `0x80C`, the bear-trap recipe's vanilla-only item → Leather Strips);
anything else unresolved fails the run. Folded perks alias to the node's perk, so Lockjaw/Firing Line/Spin Up
conditions follow it. Ordinator's compiled scripts ship unchanged (none looks up a plugin by name); its four vanilla
script dependencies are in Enderal's `E - Misc.bsa`. Display text is de-Skyrimed (Dwarven → Clockwork etc.).

**Hand-built:** one gun hit spell `ZP_Prophecy_GunHitSpell` for both Elemental Rounds and Bleeding Shot (the engine
applies only ONE `ApplyCombatHitSpell` per hit), each effect gated on its perk via PlayerRef; perks gate on the
weapon carrying `WeapTypeBow` (muskets have it). Flow State = `ZP_FlowStateEffect` listening for TK Dodge's
`TKDR_DodgeStart` animation event, casting Ordinator's Quick Reflexes slow-time spell, 10 s cooldown.
**Shock Nova (2026-10-23, curator).** The same combat dodge also places `ZP_Prophecy_FlowStateNova 0x93D` at the player's
feet, on its own 15 s cooldown (`NovaCooldown`; the two cooldowns are independent). It is Enderal's
`ExplosionShockMass01ShockDamage 03BC85` (model `Magic\ExplosionShockMass01.nif`, its sounds, Force 128) copied without
its full-screen ISM `0D13E9`, radius 149 → 300 (~14 ft). Its enchantment `ZP_Prophecy_FlowStateNovaEnch 0x93E` copies
the shared weapon enchantment `EnchWeaponShockDamage06 045F9E` (so that one is not edited) at 40 shock damage
(`EnchShockDamageFFContact 04605C`, which EGO only tags with keyword `001F93`; resisted by Shock Resistance), conditioned
`IsHostileToActor PlayerRef` so the player and followers in the blast are spared. Values in `FLOW_NOVA` in `tools/01`.
"Perfect dodge" here is any TK Dodge RE dodge in combat: the list's TK Dodge (`tkds`, TK Dodge RE's standalone patch)
sends `TKDR_DodgeStart`; there is no separate perfect-timing check. **Existing saves:** a running Flow State effect keeps
its old property values (no `Nova`) until it restarts; `player.removeperk` / `player.addperk` on Flow State `0x823`
restarts it. Previous plugin in `E:/Zenderal-backups/2026-10-23-prophecy-pre-flow-nova/`. Unverified in game.
2026-10-29, the curator: "Flow State doesn't trigger the shockwave". The script now looks the nova up itself
(`Game.GetFormFromFile(0x93D, "Zenderal - Prophecy.esp")`) when `Nova` is None, so a stale save needs no perk
re-add. The cause (a stale property) is inferred, not traced. The curator then reported "everything works".
Then "add a chain lightning to the Shock Nova" (2026-10-29): spell `0xB02` `ZP_Prophecy_FlowStateChainLightning`
(Aimed, Dragon's Breath's chain lightning effect `0xAFD`, 40 damage, 13 ft) is cast with each nova from the player
at `Foe()`: the player's combat target, or else a living hostile within 1400 units (`FindRandomActorFromRef`, 10
tries; the player's `GetCombatTarget` is often None). Property `ChainLightning`, with a `GetFormFromFile` fallback
for running effects. Unverified in game.
Both cooldowns are 8 s (curator 2026-10-29; were 10 s slow time, 15 s nova). They are new properties `SlowEvery` /
`NovaEvery`, defaulting to 8.0, because a running effect keeps its saved `Cooldown` / `NovaCooldown` values (now unused).

**Sharpshooter is muskets only (curator, 2026-10-23: "fire damage from a Sharpshooter talent on my bow").** The tree
used to key on `WeapTypeBow`, which bows and muskets share. Now every part requires a crossbow-type weapon:
`GetEquippedItemType` Right == 12 (`MUSKET_IN_HAND` / `MUSKET_TAB_COND` in `tools/01`). That is Ordo's muskets plus
the list's 4 Xion crossbows; only Enderal SE - Crossbows' keyword `00081B` tells those apart, and Prophecy does not
master that plugin.
- **Gun hit spell:** Elemental Rounds' fire, Bleeding Shot's bleed and its knife sound, Deadeye's sound and both
  Snipe markers (a bow hit no longer marks a target).
- **Quick Reload:** the `bPerkQuickdraw` flag, which also sped bow draws, is gated. Its `PerkAbQuickShot 106642`
  is shared with Enderal's Rapid Shot, so it was replaced by `ZP_Prophecy_QuickReload_Ability 0x97C`, a copy of
  Enderal SE - Crossbows' winning version keeping only its item-type-12 effect.
- **Run and Gun:** `bPerkQuickShot` gated, next to its `IsSneaking` check.
- **Deadeye:** its three crit/damage entries are gated on tab 0, and its two enchantment entries lose their
  "or a bow" (type 7) alternative.
- Unverified in game.

**Quick Reload is wired correctly for crossbows/muskets [verified from the live graph 2026-10-22].** It is
Enderal's own Rapid Shot (`_00E_Class_Trickster_P05_B_RapidShot 069CD5`) over again: the same
`PerkAbQuickShot 106642` (Enderal SE - Crossbows' winning copy: WeaponSpeedMult ×1.3 with a bow **or** crossbow)
and `SetBooleanGraphVariable bPerkQuickdraw`. A character who already has Rapid Shot gains nothing from it. In
Pandora's generated `1hm_behavior.hkx` (converted with `src/EnderalPairedAnims/tools/hkxconv`):
- `CrossBow_Reload_MSG` (and Sneak/Dwarven) bind `selectedGeneratorIndex <- bPerkQuickDraw`. Index 1 is the same
  `CrossBow_Reload.hkx` at **playbackSpeed 1.3** (`CrossBow_ReloadFast`). That covers standing, sneaking, moving
  (legs only swap) and first person. An OAR/DAR musket replacement of `CrossBow_Reload.hkx` is played 1.3× too.
- The outer `CrossBow_ReloadRootBehavior` state (`startStateId <- bPerkQuickShot`, set by Ranger / Run and Gun)
  wraps the **same** generator in both states. It only changes the AI iState tag (3 → 16): Run and Gun does
  **not** speed the reload.
- `bPerkQuickDraw` also picks the faster bow draw (`Bow_DrawNock_MSG`) and crossbow release (`CrossBow_ReleaseMSG`,
  clips bound to `weaponSpeedMult`). So the flag must stay on Quick Reload.
- Reload clip ends are safe to shorten: `reloadStop` is relative to the clip's end (−0.195 s), and `Reload` / `ReloadFast`
  fire at its start (first- and third-person graphs alike).

**Quick Reload + Rapid Shot stack (2026-10-22, `tools/04-build-quick-reload-stack.py` → MO2 mod
`Zenderal - Quick Reload Stack`, clips not committed).** One flag can't count to two, so holding both perks
reloaded no faster than holding one. The mod's OAR submods (priority 432300, plus 432301 for first-person muskets
with `DAR Rifles.esp 0x800`) require **HasPerk `0x815` AND HasPerk `069CD5`**. They swap in copies of the would-win
reload clips (loose files by MO2 order, then `Skyrim - Animations.bsa`; first-person muskets from DAR 432101),
retimed `STACK_FACTOR` 1.3 shorter. Duration, frame duration and annotations are scaled, and poses are
unchanged (≤0.07° re-encode drift, asserted). The block header is Havok's (`blockDuration` = (maxFramesPerBlock − 1)
× frameDuration, asserted on the written file). Until 2026-11-01 it was zeroed, and PyNifly then wrote `blockDuration` =
clip length (2.05 s instead of 6.54 s). That is the latent frame-lookup issue [`LoopPistolAnims`](LoopPistolAnims.md)
v12 found. Every source clip (vanilla BSA, DAR 432101, Zodd's) has the Havok header, and each rebuilt clip's value is
the source's ÷ 1.3. The **loaded copy is Patch Collection's** (the standalone mod is disabled), so replace it after a
rerun (old one backed up in `E:/Zenderal-backups/quick-reload-stack-header-2026-11-01/`). The graph's 1.3 still
applies on top, for 1.69× total:

| Reload | Neither | One perk | Both |
|---|---|---|---|
| 3rd person (Zodd's loose clip, 2.03 s) | 2.03 s | 1.56 s | 1.20 s |
| 1st person (DAR 432101 musket / vanilla) | 2.67 s | 2.05 s | 1.58 s |

Rerun the tool after any change to the crossbow animation mods, then copy its two `OpenAnimationReplacer/Zenderal -
Quick Reload Stack` folders over Patch Collection's, and rerun `FlintlockOverhaul/tools/06` (it imports `retime`).
**Unverified in game** (header fix included).

**Known gaps:** pistols (staves) get neither gun hit effects nor faster reload — those need `FlintlockOverhaul`'s own
shot enchantments/script to check the perks; Flow State's event registration is unverified (re-registers every 30 s);
Iron Fist's ability still grants Light Armor "experience" (inert in Enderal); EGO's `XionPowerStagger` also uses
`ApplyCombatHitSpell`, so on an unarmed power attack only one of it and Stunning Blows' stagger applies.
**Non-ESL until** CSF is proven to resolve FormIDs in a light plugin. Built 2026-10-21, round-trips (269 records,
refs/conditions/effects/entry points/properties identical); **not run in game**. Credit Enai Siaion (Ordinator) and
Darenii (Subclasses of Skyrim 2) on any upload; keep it out of Donation Points unless Enai agrees.

**The power is a Lesser Power** (`Type: LesserPower`, reusable at will — it was a once-a-day Power).

**Menu = Enderal's UIExtensions list menu (2026-10-21).** Custom Skills Framework was dropped after four in-game
tests: it draws on Skyrim's own perk screen (StatsMenu), which Enderal never uses, and under Enderal 2.1 (runtime
1.7.104, CSF 3.2.0 loaded correctly) that screen never behaved — (1) one 4-skill group on CSF's default vampire dome:
only the first tree had a constellation, entering warped and closed the menu, WASD inside crashed; (2) the vanilla
18-tree `INTPerkSkydome.nif`: constellations off-centre, entering zoomed into black; (3) four 1-skill JSON files:
tree small and off-centre, black once entered, perks cyclable; (4) legacy INI configs at Destiny's node positions:
"the whole menu swooshes away" on WASD. Ruled out: the controlmap (Stats/Menu Mode contexts identical to vanilla),
Enderal's `statsmenu.swf` (only text-fit helpers vs vanilla's NX art), Enderal scripts, `EnderalSE.dll`'s
`MenuAspectRatioFix` (off in `EnderalSE.ini`), a camera mod (curator tested). Destiny itself cannot be tried: it needs
Scrambled Bugs, which has no 1.7 build.

The power's effect calls `ZP_ProphecyMenu.RequestOpen()` on quest `ZP_ProphecyInit 0x807` (the menus run there via
`OnUpdate`, because the power's instant effect ends at once). Flow: award points → tree box `ZP_ProphecyMenu 0x80D`
→ list menu of the tree's 5 perks (learned / locked) → the perk's description box `ZP_Prophecy_Info_* 0x913–0x926`
(Learn / Back) → `AddPerk`, −1 point. Prerequisites are the quest's `ParentA`/`ParentB` int arrays (either unlocks).
All generated by `tools/01`. `0x800/0x801/0x803` globals are now unused. Not yet tested in game.

**Tripwire explosion (2026-10-21, curator's request).** When an enemy snaps the wire, a fireball goes off at their
feet: `ZP_Prophecy_TripwireBlast 0x913` = Enderal's `FireBallExp01 0439C0` + `Damage: 40`, minus its full-screen ISM
`0439C1` (the list strips screen flashes). Placed by `ZP_TripwireBlastEffect` (MGEF `0x914`), an extra effect on
Ordinator's Tripwire Snap spell (the one its untouched wire script remote-casts on whoever trips it), conditioned
`IsHostileToActor PlayerRef`; one blast per 0.5 s (`ZP_Prophecy_TripwireBlastTime 0x915`) so a snap catching several
actors explodes once. Damage is flat; Tripwire's perk text still describes only the knockdown. Unverified in game.
**The player tripped their own wire (GreaseLord, 2026-11-04: "pc still ends up triggering the trap at the end of the
animation ... only way I've found to get trap wire to work now is in uneven terrain").** Ordinator's wire activator
carries two scripts: its own `ORD_Tripwire_Script` (`OnActivate` → remote-casts the Snap spell) and vanilla's
`Tripwire` (`TrapTriggerBase`), whose trigger volume fires `OnTriggerEnter` for any actor - `acceptableTrigger`
only excludes the owning faction / actor base, never the player. The spawner puts the wire 48 units in front of the
kneeling player, inside that volume's reach, so standing up after the placing scene trips it; on uneven ground the
wire sits above or below the player's feet and the volume misses. Fix: the activator's `Tripwire` script is swapped
for `ZP_TripwireTrigger` (extends `Tripwire`; `SCRIPT_SWAP` in `tools/01`, the properties `blockActivate`,
`FiniteUse`, `TriggerCount`, `TriggerSound` unchanged), which overrides `acceptableTrigger` to refuse the player and
defer everything else to the parent. Enemies trip it as before; an arrow or a swing still snaps it (`OnHit`). Each
cast places a fresh wire from the base record, so existing saves get it too. Unverified in game.

**Placing animation (fixed 2026-10-21).** Ordinator's kneel while the wire is laid is a quest scene,
`ORD_Tripwire_Quest_Scene_Placement 0379A9`. It runs package `0379A7` (idle `IdleSearchBody`, a kneel, on the
`HoldPosition` template) until the 5 s Tripwire Scene effect ends. The scene points at the quest, never the other
way round, so the forward-only copy dropped it and the power placed the wire with no animation. `tools/01` now
copies any scene of a copied quest, plus its closure, as `0x925–0x926`, together with its fragment script
`SF_ORD_Tripwire_Quest_Scene__010379A9`.

**Tripwire broke first person (2027-01-01, unverified in game).** Curator: "if i use a tripwire in first person I can see my own body
and neck as the camera breaks". Ordinator's scene fragment called `Game.ForceThirdPerson()` on begin and never
`ForceFirstPerson()` on end. Improved Camera answers a scripted third person with its head camera
(`TakeOverForcedThirdPerson=1`), so the view stayed in a forced third person after the scene, and scrolling in landed on the
head camera instead of first person (`ZenICSheatheFix.log` 18:11:20-18:11:53: five holds, each matching wheel input).
The fragment script is now ours (`Scripts/source/SF_ORD_Tripwire_Quest_Scene__010379A9.psc`, same name and property):
it forces no view at all, and the end restores first person if the scene began there and anything moved it. The kneel is
therefore not shown in first person. Trace 18:15-18:24 (old script): all 16 forced third persons followed the X key by
0.26-0.35 s; the ones pressed in third person bumped the FOV off 85 for a moment, hence no call there either.

**Thumbnails (2026-10-21).** The curator's art (`outputs/trait-icons/ZP_Prophecy_<Perk>.png`, 1254×1254, gitignored
scratch) is converted by `tools/02-convert-thumbnails.py`: centre-cropped to 932:760, then xEdit's `Texconvx64` →
932×760 BC1/DXT1, one mip — the same format as `Zenderal - Traits`' TraitPics. Output (committed):
`assets/interface/ProphecyPics/<EditorID>.dds`, shipped by v1 only. To change a picture: replace the PNG and rerun 02.
**2026-10-25:** all 35 cards were replaced with the curator's new set (`Zenderal New Icons`). Andrasta's Owl's art file
is still named after its old perk, `ZP_Prophecy_SendaRaven` (the curator's `Owl.png`). v3 also shows these cards in its
hover tooltips.
`tools/01` clears only `assets/meshes` and `assets/textures`, so it no longer deletes these.

**Card menu amendments (2026-10-21, curator's feedback).** B612's Random button is hidden
(`_root.Traits_mc.RandomBtn_mc`, set again 0.25 s after `Show`). Card titles carry only "- Learned"; the
"Requires X" text was unreadable. Picking a locked card now shows a message box ("X: learn Y first.") and reopens
the tree. Tripwire is renamed **Explosive Tripwire** via `RENAME` in `tools/01`; `EDITORID` keeps the EditorID
`ZP_Prophecy_Tripwire`, so the art path is unchanged. The plain "Tripwire" string showed up lowercase because Papyrus
pools strings case-insensitively and vanilla has a `tripwire` script.

**Descriptions get a header; grammar pass (2026-10-24, curator).** Each card's description now starts with the
talent's name, then the text on the next line. B612's description panel is plain text: `b612_traitsmenut.swf`'s
`updateDetails` sets `ItemText_tf.text`, not `htmlText`, so bold or HTML would show literally.
- **The header is added at runtime**, in `ZP_ProphecyMenu`: `Perks[idx].GetName() + "\n" + Descriptions[idx]`. A
  Papyrus `"\n"` is a lone LF; the compiled `.pex` was checked. The first build stored `name\n\ndescription` in the
  plugin's `Descriptions` array. Mutagen writes every line break there as CRLF (even a lone `\r`, tested), and the
  field showed it as a huge gap (curator: "the space ... is massive"), consistent with Flash breaking on CR and LF
  separately. The array now holds the bare descriptions. `write_menu` still writes it as double-quoted YAML
  (`dqstrs`), and the perk records' own `Description` fields carry no header.
- **Arcane Echo's `\"`:** Ordinator's description is a double-quoted YAML scalar (`"Grants the \"Lion's Arrow\"…"`),
  and `write_menu` only unwrapped single-quoted ones, so the outer quotes and escapes reached the menu. It now
  `json.loads` double-quoted scalars.
- **All 35 texts** were reworded for grammar and consistency (`Grants the "X" power: …`, `once every N seconds`,
  `% Arcane Fever`, "Requires both hands to be empty"), with the numbers unchanged. Deadeye, Hissing Dragon and Arcane
  Echo, which kept Ordinator's text, now have explicit descriptions in `TREES`. Two texts gained facts the old
  wording left out: Utility Droid (thrown, the power recalls it, the first droid is free) and Clockwork Turret (you
  get one when you learn it).

Previous plugin in `E:/Zenderal-backups/2026-10-24-prophecy-pre-descriptions/`. Unverified in game.

**Powers are granted with `AddSpell` (2026-10-21).** Adding a perk from a script with `AddPerk` did not hand out its
`PerkAbilityEffect` when that spell is a Power or LesserPower: Explosive Tripwire was learned, but no power appeared.
`tools/01`'s `perk_powers()` finds the affected perks and writes them into the quest's `PowerPerk` and `PowerSpell`
arrays. Today these are Explosive Tripwire, Smokescreen and Clockwork Turret. The menu `AddSpell`s each power when its
perk is learned. `RepairPowers()` runs every time Prophecy opens, so perks learned before this fix get their power
back. v2's `ZP_ProphecySanctum` does the same (it repairs on Enter). Unverified in game.

**Glory tree (2026-10-21, curator's design).** A fifth tree of 5 perks: Seismic Stomp (root), then Second Wind or
Dragon Scale, then War Banner or Death or Glory (each needs either). Its records sit at `0x916–0x924`, after every other block, so adding it
renumbered nothing in existing saves. All of it is built by `write_glory` in `tools/01`.
**Order since 2026-10-24 (curator):** Seismic Stomp → Second Wind / Dragon Scale → **Surrounded** (needs either) →
**War Banner** (the capstone, needs Surrounded). Only the `TREES` order and War Banner's parent changed: the node keys
stay (`glo4` = War Banner `0x919`, `glo5` = Surrounded `0x93A`), so no FormID or card moved. A save that took War Banner
without Surrounded keeps it.
- **Seismic Stomp** (2026-10-22, replaced Gap Closer; perk `0x916` kept) is a lesser power, `0x92F–0x936`. It
  follows Enderal's own stomp beat in `_00E_MQ15_Functions.TealorBreakWall`: `PlayIdle(_00E_IdleStomp 146675)`, wait
  0.5 s, place the shockwave, `ShakeCamera(0.5)`. The idle is Enderal's FNIS basic idle `Stomp` (`stomp.hkx` in
  `FNIS_Enderal_Behavior.hkx`). Pandora's `0_Master` links that behaviour, and Enderal plays the idle on the player
  itself (the Theriantrophist transform). The shockwave `0x931` copies Apocalypse's Thrumming Stone shockwave
  `07FE7C`: its model `ApocNew\AlterationEarth_Explosion_Massive.nif` comes from Apocalypse's BSA, Force 256 and
  Radius 400. It drops Apocalypse's ISM, uses the curator's stomp sound `0x932` and Enderal's
  `FXDragonTailstompImpactSet 03F819`, and doesn't master Apocalypse. `ZP_SeismicStompEffect` then pushes every
  hostile within 400 units away from the player (`PushActorAway` 4). It casts a target-delivered copy (`0x933`/`0x934`)
  of Bleeding Shot's Monk bleed `0x829` (10/s for 5 s) on each one. The cooldown, 30 s since 2026-10-22 (was 60), uses Templar's
  pattern (`0x935`/`0x936`).
  **Level gate (2026-10-31, curator, after a player found it too strong: "level gate the Stomp ... not knocked back
  just a 3 second stagger").** Ice Shot's freeze rule: only enemies no higher than the player's level and not unique
  (`GetLeveledActorBase().IsUnique()`) are pushed and launched. The others stay standing and take the Utility Droid's
  stagger spell (`0x943`, Enderal's `StaggerAttackFFContact` as a target-actor effect, magnitude 0.5), cast at the
  impact and again every `StaggerEvery` 1 s until `StaggerSeconds` 3 s (one stagger reaction is shorter than 3 s).
  Every enemy hit still bleeds, and slow time still starts when any enemy is hit. The power's effect lasts 8 s (was 6)
  so the script outlives the hold. Unverified in game.
  **Launch and slow time (2026-10-22, curator's request).** Once `PushActorAway` has ragdolled the targets, a
  0.1 s wait follows, then `ApplyHavokImpulse(0, 0, 1, LiftImpulse = 200)`. That's the technique Frozen
  Electrocuted Combustion uses to float ragdolls (50–100 per nudge, scaled by mass). 200 flew higher than the
  curator wanted, so on 2026-10-22 it was lowered to 150. Height grows with the square of the impulse, so that is
  about 56%, aimed at head height. Later the same day the curator asked for another 30% off: **105** (about 49% of
  150's height, 28% of 200's). It is a script default in `ZP_SeismicStompEffect.psc`, not a record value. If any enemy is hit, the player also casts `ZP_Prophecy_SeismicStomp_SlowTime` (`0x937`/`0x938`):
  Quick Reflexes' self SlowTime effect copied at world speed 0.3 (`STOMP_SLOW`), with its dispel-after-delay script
  set to the same duration: 5 s at first, 10 s since 2026-10-22 (curator's request). Since 2026-10-22 it also drops
  Quick Reflexes' `MagicImodBasicScript`, which applied `QuickReflexesImod 10C761` (radial blur, double vision, depth
  of field) for the whole effect, so the stomp's slow time has no screen blur. Flow State's effect keeps it. Verified in game by the curator
  (knock-up, slow time, attacking afterwards, player at full speed).
  **The player keeps full speed (2026-10-22, curator: the stomp slowed them too).** Slow time slows the player as
  well, unless a perk entry `ModPlayerMagicSlowdown` overrides it. Enderal's Keeper perks Fast Reflexes `069D6C` and
  Steadfast `069D6D` set it to 0.5, and Ordinator's Quick Reflexes sets it to 1. Both gate the entry on
  `PerkQuickReflexesKeyword 046BB3`. The modification is `Set`: Spriggit omits it as the default, and it never
  appears explicitly. The Seismic Stomp perk `0x916` now has Ordinator's entry (Set 1), gated on a keyword of its own,
  `ZP_Prophecy_SeismicStompSlowKeyword 0x939`. That keyword replaces `046BB3` on the stomp's slow-time copy `0x938`,
  so Enderal's 0.5 no longer catches it and Flow State's slow time (which keeps `046BB3`) is unchanged. Untested
  claim on the CK wiki talk page: one report said the entry works, another that it did nothing. Ordinator and Enderal
  both ship it, so it is used as-is. Unverified in game.
  **Can't attack after stomping (fixed 2026-10-22).** `_00E_IdleStomp` is an FNIS idle. Once played, the player's
  graph stays in that idle state, which blocks attacks, until something sends it home. Enderal ends its own idles with
  `Debug.SendAnimationEvent(ref, "IdleForceDefaultState")` (`_00E_MQ15_Functions`, `_00E_FS_NQ01_Functions`). The
  script now does the same `RecoverDelay` (0.8 s) after the impact.
  The power's effect lasts 6 s, so it outlives the script's waits even when slow time stretches them.
  **With a weapon drawn (2026-10-22, third attempt).** Even after the reset, the curator couldn't attack with a
  weapon drawn, and walked unarmed with the sword in hand. The stomp is an *unarmed* idle that Enderal only plays
  with weapons away. Sheathe → stomp → redraw was tried and reverted the same day as not fluid enough. The current
  approach uses **Hot Key Skill** (Nexus 86352, in the list). It adds an unconditioned wildcard transition on
  `CustomStartJ` to `1hm_behavior` (`#4872`: `condition null`, `FLAG_DISABLE_CONDITION`). That transition plays
  `HKS_CustomAnimJ.hkx` and returns to the drawn weapon by itself, and Pandora's output carries it. HKS ships its
  custom clips as placeholders meant for DAR/OAR replacement, and no list mod replaces slot J.
  `tools/04-install-stomp-anim.py` writes an OAR submod (priority 2100000000, no conditions) whose
  `HKS_CustomAnimJ.hkx` is Enderal's `animations\enderal\stomp.hkx`, into both Prophecy MO2 mods. The clip is SureAI's,
  so it is not committed. The script now chooses:
  - melee weapon or fists drawn (`GetEquippedItemType(1)` 0–6): `SendAnimationEvent("CustomStartJ")`, with no reset;
  - weapons away: the Enderal idle plus `IdleForceDefaultState`, as before;
  - bow, crossbow, staff or spell drawn: no animation.
  Unverified in game.
  **Gap Closer's records are retired:** shout `0x91A`, word `0x91B`, voice spell `0x91C` and effect `0x91D` are kept
  as unused names in `GLORY_RECORDS`, so later IDs don't move. Never reuse those IDs: older saves still point at
  them. Prophecy no longer overrides Enderal's dash idle `016980`.
- **Surrounded** (2026-10-22, curator; replaces Death or Glory on the same perk `0x93A`): "While 3 or more enemies are
  close to you, your Stamina regenerates 2 points per second." The perk grants ability `ZP_Prophecy_Surrounded_Ability
  0x93B`, whose Script effect `0x93C` runs `ZP_SurroundedEffect`. Once a second, in combat only, it counts living actors
  hostile to the player within `Radius` 400 (Seismic Stomp's radius, ~19 ft), using powerofthree's
  `FindAllReferencesOfFormType` as the stomp does. It stops counting at `MinEnemies` 3, then `RestoreActorValue
  ("Stamina", 2)`. Values are in `SURROUNDED` in `tools/01`. A save that had taken Death or Glory now has Surrounded,
  since it is the same perk. The EditorID stays `ZP_Prophecy_DeathorGlory` (`EDITORID`), so its art keeps that file name: the curator's Surrounded art (warrior ringed by four enemies,
  amber) replaced `ZP_Prophecy_DeathorGlory.png`/`.dds` on 2026-10-22. Needs Second Wind or Dragon
  Scale. Generated and deployed 2026-10-22 (previous plugin in `E:/Zenderal-backups/2026-10-22-prophecy-pre-surrounded/`).
  Unverified in game.
- **Death or Glory** (2026-10-22, curator's pick, **replaced by Surrounded the same day**) was perk `0x93A`:
  Ordinator's `ORD_Two60_DeathOrGlory_Perk_60 005474`, hand-built. It started at **75%** Health instead of 50%, and
  covered **every melee power attack**, because Ordinator's two-handed keyword tab was dropped. Six mutually
  exclusive 12.5% Health bands of `ModPowerAttackDamage`: <75% ×1.17, <62.5% ×1.33, <50% ×1.5, <37.5% ×1.67,
  <25% ×1.83, <12.5% ×2. The notes below on its ID allocation still apply to `0x93A`.
  **Its ID is allocated after the last Glory block** (`GLORY_LATE_NODES`), so no existing record moved: a rerun
  changed only the new perk and the menu quest's arrays (card #25, parents Second Wind / Dragon Scale).
  **Not in v2:** rerunning `src/ProphecyV2/tools/01-build-v2.py` numbers its per-perk info messages in tree
  order, so the new message took `0xC1A` and renumbered every sanctum ref after it. That run was reverted. v2
  needs the same append-last allocation before it can take a new perk. Thumbnail art still needed
  (`ProphecyPics/ZP_Prophecy_DeathorGlory.dds`). The menu now picks up new perks on existing saves (see *Menu arrays
  refresh on every cast* below). Unverified in game.
- **Menu arrays refresh on every cast (2026-10-22).** The menu's arrays (`Perks`, `Descriptions`, `Images`,
  `ParentA`/`B`, `PowerPerk`/`Spell`, `TreeStart`, `GiftPerk`/`Item`) were properties on `ZP_ProphecyInit 0x807`
  only. A running quest keeps the property values it started with in the save, so Death or Glory never showed on a
  save from before it was added; nothing refreshed them. `write_menu` now writes the same block on the power's
  effect `0x806` too. An ActiveMagicEffect instance is built from the plugin on every cast, so
  `ZP_ProphecyPowerEffect` passes those current arrays to `ZP_ProphecyMenu.Refresh(...)` before `RequestOpen`.
  `Refresh` assigns them over the quest's saved copies, unless the menu is already open. The quest keeps its own copy
  (what a new save starts with). Both copies come from one string in the generator, so they can't drift.
  `giftDone` is still indexed by gift position, so append new gifts last. v2 (paused) hasn't been rebuilt with this.
- **Second Wind** is an ability whose `ZP_SecondWindEffect.OnHit` restores 20 Stamina when the player is at or
  below 50% Health. Hits closer than 0.25 s count once, because frameworks fire several `OnHit` events per hit.
- **Dragon Scale** is an ability with Enderal's own `AbResistFire 024314`, `AbResistFrost 024315` and
  `AbResistShock 024318` effects at 25.
- **War Banner** is a lesser power whose effect lasts 15 s. It plants `CivilWarBanner02 060165` (the standard in
  Enderal's Nehrimese camps) 120 units ahead. Each second the player heals 20 if within 400 units, and every
  unbound hostile in range gets Triumvirate's Stave of Binding proc `423DA8` (`RemoteCast`; immobilize, stamina
  drain, 25% disarm, stagger). The proc is read with `GetFormFromFile`, so Triumvirate is not a master. The
  5-minute cooldown is Templar's pattern: the script-less effect `0x924`, checked with `HasMagicEffect`.
  **2026-10-22:** `CivilWarBanner02` turned out to be a bare frame: two uprights and a crossbar at z 387-399, with no
  cloth. Enderal places it bare too. The script now hangs Enderal's `_00E_BannerNehrimesian 0EAC23` (a skinned,
  wind-animated cloth, 90 wide, about 184 long, attached at its origin) at z 390 on the frame. It turns both 90° so
  the crossbar faces the player, where before it was edge-on. Casting sounds a war horn through
  `ZP_Prophecy_WarBanner_HornSound 0x927` and marker `0x928`, which play `Sound\FX\Zenderal\ZEN_WarBannerHorn_01.wav`.
  That file is the curator's own stock SFX, so it is not committed (as with BloodyCritSound). Install it with
  `python -I src/Prophecy/tools/03-install-sounds.py "<folder with the .wav files>"`, which copies every Prophecy sound
  into both Prophecy MO2 mods (see Power sounds below).
  **2026-10-22 (later):** in game the frame went missing while its cloth floated, and no goblin was bound. Checked:
  the frame mesh (PG Patcher's copy, identical to vanilla) does have both uprights from z 0 to 420; po3's
  `FindAllReferencesOfFormType` matches the ref **or** its base (62 finds ACHRs), 3D-loaded only; the proc's
  conditions (not flying, not `ActorTypeDragon`) pass for goblins. Unproven root cause. The fix makes the two
  suspects impossible: frame and cloth are now `PlaceAtMe`d from positioned XMarkers (`Game.GetForm(0x34)`), so
  nothing is moved or rotated while disabled, and a `finished` flag cleans up anything placed after the effect has
  ended (a late-placed cloth was the only way one could outlive its frame). `Debug.Trace` lines tagged
  `[ZP WarBanner]` log the placement Z and, per update, actors found / bound. Script only (no record change).
- The menu grants Gap Closer like the powers: `PowerSpell` is now `Form[]`, and a shout gets `TeachWord`,
  `UnlockWord` and `AddShout`. Tree sizes come from the quest's `TreeStart` array. The tree message `0x80D` is now
  generated from `TREES`.
- Both scripts need powerofthree's Papyrus Extender (`FindAllReferencesOfFormType`); compile with its `Source/scripts`
  on the import path. Thumbnails for the four Glory perks still need art. Unverified in game.

**Utility Droid (2026-10-23, curator; replaced Bear Traps).** Gadgets node 3 keeps its perk `0x81C`; its EditorID
follows the new name, `ZP_Prophecy_UtilityDroid`, so the card shows the curator's droid art
(`ProphecyPics/ZP_Prophecy_UtilityDroid.dds`, 2026-10-23). Ordinator's Bear Traps + Lockjaw stay as the node's seed and folded perk so the
copy closure, and every ID after it, is unchanged (still 254 records copied). The perk is rewritten in place
(`DROID_NODE` in `tools/01`): its entry points and perk-script fragment are dropped, and it grants the lesser power
`ZP_Prophecy_UtilityDroid_Power 0x944`, which the menu hands out like the other powers. The copied Bear Traps forge recipe
`0x90E` now needs `ZP_Prophecy_Never`, so traps can no longer be crafted.
- **The droid** `ZP_Prophecy_UtilityDroid 0x93F` is Enderal's own Starling Spider, re-purposed from the friendly
  Starship-cave spider `_00E_StarshipCaveHelpfulSpiderPatrol01 130AE8` (EGO's record, `DwarvenSpiderRace`, height 0.5).
  Changes: `PlayerFaction` instead of the Starship faction, SureAI's `_DefaultFollowPlayer 04B037` (Follow template,
  target PlayerRef) instead of its patrol package, Aggressive / Brave / helps friends and allies, no death item, and its
  ability `0x940`.
- **The power** (`0x944`/`0x945`, `ZP_UtilityDroidPowerEffect`): one droid at a time, remembered in FormList `0x946`.
  If it lives, the power calls it back to the player (free). Otherwise it deploys a new one: the first is free
  (global `0x947`, once per save), each later one costs 10 Spare Parts (`_00E_CraftingPieces 0773ED`), and with too few
  it says so. On deploy: Health = 100 + 10 × player level, `SetPlayerTeammate`.
- **The ability** (`0x940`/`0x941`, `ZP_UtilityDroidEffect`, on the droid): every 4 s it restores 15 Health to the player
  when they are within 640 units and hurt; every 6 s in combat it casts `ZP_Prophecy_UtilityDroid_Stagger 0x943` on
  each living actor hostile to the player within 300 units (PO3 `FindAllReferencesOfFormType`). That spell's effect
  `0x942` copies Enderal's `StaggerAttackFFContact 07809B` as a target-actor effect at magnitude 0.5 (Stunning Blows
  uses 0.25). No damage, no screen flash.
- Values are in `DROID` in `tools/01`. **Existing saves** that owned Bear Traps own Utility Droid now; if the power is
  missing, `player.addspell` the power `0x944` (load order index + `000944`). Previous plugin in
  `E:/Zenderal-backups/2026-10-23-prophecy-pre-utility-droid/`. Unverified in game.
- **Thrown (2026-10-23, curator: "throw the utility droid when deploying").** A new droid is thrown the way Enderal's
  Starling Dummy talent (Vagrant tree, `_00E_A2_StarlingdummyDetSC`) throws its spider. It is SureAI's chain copied
  record by record, each link re-pointed, allocated after Necromancy (`DROID_THROW_RECORDS`, `0x9AA–0x9AE`):
  1. The power `Cast`s `ZP_Prophecy_UtilityDroid_ThrowSpell` (from `_00E_A2_StarlingdummyProjSP 0F64A7`: Voice,
     Aimed) and plays SureAI's swing sound `WPNSwingUnarmedM 07BB93`.
  2. Its effect (`0F64A6`) fires the lobbed projectile (`0697F1`: `StarlingDummyProjectile.nif`, gravity 0.7,
     speed 1000).
  3. The projectile bursts in the landing explosion (`069836`, without its `MAGShockExpImod` flash).
  4. The burst places the invisible activator (`06983E`, without its self-destroying destructible data) whose
     `ZP_UtilityDroidPlacerScript` (`OnInit`) does what SureAI's `_00E_A2_StarlingdummySC` does: a dust burst
     `0EEFB1`, 0.3 s, `PlaceActorAtMe`. It then sets Health (100 + 10 × level), the teammate flag and
     `DroidList`, and deletes itself.

  **No navmesh snap (fixed the same day, curator: "the placement of where he spawns vs the throw is off").** The
  first build snapped the droid with PO3's `MoveToNearestNavmeshLocation`. PO3's PDB shows it works on the navmesh's
  `BSTArray<BSNavmeshVertex>`, i.e. it moves to the nearest navmesh **vertex**, meters off on open ground. SureAI's
  placer has no snap, and neither does ours now. Legion of the Damned still snaps, but there an offset doesn't
  matter: they spawn in an arc anyway.

  Spare Parts are paid before the throw. The call-back of a living droid is still a teleport. Previous plugin in
  `E:/Zenderal-backups/2026-10-23-prophecy-pre-droid-throw/`. Thrown in game (curator); landing spot fix unverified.
- **One droid, really (2026-11-03, GreaseLord: "you can deploy more than one ... entering and exiting cells").**
  The power only trusted `DroidList`. Two ways past it, both possible from the scripts (the actual trigger was not
  reproduced; no Papyrus log lines): a second cast while a droid is still in the air (nothing remembered yet, and the
  second placer's `Revert()` forgets the first droid), or a list that no longer resolves the living droid. Now the
  power, when the list has no living droid, looks for one around the player (PO3 `FindAllReferencesOfType` of
  `0x93F`, radius 50000) and recalls it for free. The placer, when a living droid already exists, moves that one to
  the landing spot and gives back `RefundCost` (10) Spare Parts instead of placing a second. Script-only (the placer's
  new `RefundCost` property is unfilled and uses its default). Unverified in game.
- **Existing saves too (2026-11-05, curator: "I need the droid fix to work on existing saves").** The two fixes above
  only act when the power is cast or a droid lands, so a save that already held two kept both. Now the droid's own
  ability script (`ZP_UtilityDroidEffect`, ticking once a second on every droid) checks `DroidList` `0x946` (looked up
  by ID: a property added to a running effect stays None): if the list names another living, enabled droid, this one
  is a duplicate and removes itself (`Disable` + `Delete`, a `Debug.Trace` line); if it names none or a dead one, this
  one claims the list. Two claimants converge (the later claim wins, the other sees it next tick). It runs wherever
  the droid is, so extras in any cell go the moment they tick after the load. Script-only. Unverified in game.
- **Spare Parts (2026-11-05, curator: "find spare parts for the player ... random but limited to only 1 per 3
  hours").** Every `ScavengeInterval` (60 s) the droid's ability, when the droid is out of combat, within `HealRadius`
  of the player and at least `ScavengeHours` (3) game hours after its last find, rolls `ScavengeChance` (15%) to add
  `ScavengeCount` (1) `_00E_CraftingPieces 0773ED` to the player's inventory with a notification (`Scavenge()`); the
  last find is a game-time day kept in the save. A droid out since before the properties looks the item up by ID.
  `DROID['Scavenge*']`; the talent text says "now and then ... at most one every 3 hours". Unverified in game.
- **Existing saves, all of it (2026-11-05, curator).** The one-droid check and the scavenging both live in the droid's
  own ability script, so recompiling reaches droids already out; but a running effect only ever got the record's
  property values at its first apply, so a property added later reads 0 / None there. `Defaults()` (every tick) fills
  each tunable that reads as unset with the shipped number and looks `SpareParts` `0773ED` and `StaggerSpell` `0x943` up
  by ID. New casts place a fresh droid with the record's values. Unverified in game.
- **The heal shows (2026-10-23, curator: "an effect for when the droid heals me").** The droid now casts
  `ZP_Prophecy_UtilityDroid_Heal 0x9AF` at the player (`RemoteCast`, droid as source) instead of `RestoreActorValue`.
  The spell carries Enderal's heal-other effect `RestoreHealthFFActor 01CEA7` (`HealOther 012FD2`'s) at 15: the
  healing shimmer (`HitShader 012FD9` + `HitEffectArt 03F1B4`), no Arcane Fever. A droid already out when this
  shipped has no `HealSpell` (property added to a running effect), so the script looks it up by ID `0x9AF` and falls
  back to the bare heal. Previous plugin in `E:/Zenderal-backups/2026-10-23-prophecy-pre-droid-heal/`. Unverified
  in game.

**Clockwork Turret gives one turret (2026-10-22).** Ordinator's power deploys only while a turret item
`ZP_ORD_Smh_DwarvenAutocannon_Misc 0x884` is carried. Otherwise its fail effect `0x883` says "This power requires a
Clockwork Turret in your inventory." The script takes the item when it deploys and returns it after the 30 s,
unless the turret is destroyed. The only source is a forge recipe (`0x90F`) using five rare "Ancient Nation" scraps
(`0AEBF1`, `0C8866`, `0C8868`, `0C8872`, `0DB8A2`, each placed only 7-11 times in Vyn), so in practice the power never
worked. Now both menus hand out the item once per save when the perk is owned: the `GIFTS` table in `tools/01`
feeds the quest's `GiftPerk`/`GiftItem` arrays, and the script's `GiveGifts` runs on learning and on every open,
with a `giftDone` flag kept in the save. Opening Prophecy therefore never replaces a destroyed turret; crafting does.
The same pass fixed v2: its quest never granted the Gap Closer shout, because only v1's `write_menu` added it.

**Clockwork Turret aims itself (2026-10-23, curator: "target things on their own instead of where I aim").**
Ordinator's `ORD_DwarvenAutocannon_Script` was read from its bytecode with `tools/pexdis.py` (Champollion isn't
installed). Every `ORD_UpdateRate` (0.75 s), while the player is within `ORD_RemoteControlDist` 260 (12 ft), it moved
the empty-activator aim marker `ShootAim` along the **player's** heading and pitch (`GetAngleZ`/`GetAngleX`). It then
`RemoteCast` the shell spell `0x88F` from `ShootStart` (55 up from the turret) at that marker, so shots ran parallel
to the crosshair. Both turret effects, the main one `0x89E` and Overclock's Firing Line one `0x888` (`ORD_AngleDelta`
±60), now run `ZP_ClockworkTurretEffect` instead. `tools/01` swaps the script name on the copied records and keeps
every property. It is the same deploy, teardown, Electrobolt counter and spin-up (now only on shots), with its own
aim:
- **Target:** the player's combat target if valid and within `TargetRange` 2048 of the turret, else the nearest valid
  actor (PO3 `FindAllReferencesOfFormType`). Valid = alive, loaded, hostile to the player **and already in combat**,
  so a turret never starts a fight or breaks stealth. With no target it holds fire.
- **Each shot:** the turret turns to face the target (`SetAngle` on the activator), the aim marker goes to
  `AimHeight` 0.6 of the target's height, and the shell is `RemoteCast` at it, blamed on the player as before.

**The 12-foot rule is gone (curator, same day):** the turret fires wherever the player is. Ordinator's
`ORD_RemoteControlDist` check (fire only within 260 units unless Remote Control) was removed from the script; the
property stays because the copied records still set it. Ordinator's script also deleted only `ShootStart`;
`ShootAim` is cleaned up too now.
Built and deployed 2026-10-23 (previous plugin in `E:/Zenderal-backups/2026-10-23-prophecy-pre-turret-aim/`).
Unverified in game.

**Power sounds (2026-10-22, curator's files).** Ordinator ships Explosive Tripwire and Smokescreen silent. Each now
has an extra effect on its power whose one-line script `ZP_PlaySoundEffect` plays a sound marker, so Ordinator's
own scripts stay untouched. `POWER_SOUNDS` in `tools/01` lists them; append new ones last, because the IDs follow
the table's order.
- Tripwire: a hand ratchet as the player kneels, `0x929–0x92B`, `ZEN_TripwireRatchet_01.wav` (3.6 s).
- Smokescreen: a smoke-grenade burst, `0x92C–0x92E`, `ZEN_SmokescreenBurst_01.wav` (9.6 s).
- Clockwork Turret and War Banner already had sounds; Seismic Stomp's (`ZEN_SeismicStomp_01.wav`, 2.0 s) is its
  shockwave's own sound, not a `POWER_SOUNDS` entry.

**Smokescreen blinds undead, and no longer alerts (2026-10-26, curator: "still detected immediately with maxed
stealth").** How it works:
- Ordinator's `ORD_SmokeCurtain_Script` (disassembled) places the cloud.
- Every 0.5 s it `RemoteCast`s `Smoke Curtain` (`0x8A3`) from the cloud, blamed on the player.
- The pulse was Blindness 100 for 2 s (`0x8A6`) plus `ORD_Alert_Script` (`0x8A4`, `SetAlert(True)` on every hostile
  in 35 ft).

The engine honours the Blindness AV: Enderal's Arps carry `AbBlind 052FF3` through `AbFalmer 052FF4`, and EGO has
`XionBlindness`. A blind actor detects by sound only. Two faults, fixed by `fix_smoke_blind()`:
- **Undead were never blinded.** Both effects skipped `ActorTypeUndead` and `IsUndead`, which is most of Enderal's
  enemies. Those two conditions are removed; `ActorTypeDwarven` stays.
- **The pulse kept enemies on alert.** The alert effect is removed from the pulse, since it put everyone in the cloud
  on alert twice a second.

Unverified in game.

**Chaff (2026-10-26, curator).** Gadgets' 12th talent (`gad6`, perk `0xA6D`), a side talent off Smokescreen with no
effect of its own. `fix_smoke_blind` turns the blindness's automaton condition into "not `ActorTypeDwarven` OR the
player has Chaff", so with it the cloud also blinds Enderal's automatons (`DwarvenCenturionRace`, `DwarvenSphereRace`,
`DwarvenSpiderRace`). It is allocated after the Faith records through `LATE_NODES`, which the first allocation loop
skips, so no older ID moved; `weave_stats` allows a tree its late extras. On v3's wrench it is a spur off Smokescreen.
No card art yet. Unverified in game.

**Smokescreen turns you invisible (2026-10-23, curator: "make smokescreen also turn you invisible on cast").** The
power `ZP_ORD_Sne_SmokeCurtain_Spell 0x89F` gets a third effect after the cloud and the burst sound:
`InvisibillityFFSelf 01EA6A` for 10 s (`SMOKE_INVISIBLE` / `add_smoke_invisibility` in `tools/01`). That is the engine
invisibility with no script (attacking or activating ends it), as in EGO's `NPCInvisibility`. Enderal's Spectral Veil
effect `_00E_A1_InvisibilityME 067239` was rejected: its script **sets** base Sneak and SneakMod +75 and writes the
saved values back at the end. Overlapping the player's own Spectral Veil talent, the two restores could cross and leave
Sneak permanently changed. 10 s is Spectral Veil's rank I (10/16/22 s); KataHiddenPowers' "Smoke curtain" uses
7–16 s. The perk text says so. Ordinator's cloud script is untouched. Previous plugin in
`E:/Zenderal-backups/2026-10-23-prophecy-pre-smoke-invisibility/`. Unverified in game.

**Deadeye and Bleeding Shot sounds; Deadeye joins the gun hit spell (2026-10-23).** Deadeye (Ordinator's, gun 5)
applied its own on-hit spell `ZP_ORD_Arc_ArcheryOnHit_Spell 0x8B4` through `ApplyCombatHitSpell`, the entry point
Elemental Rounds and Bleeding Shot use for `ZP_Prophecy_GunHitSpell 0x910`. The engine applies one such spell per
hit, and Deadeye requires both gun perks, so one side always lost: either the Snipe markers never landed (every
shot a triple crit) or fire and bleed never fired. Which side lost was never checked in game. Now Deadeye's entry
points at `0x910` too, which carries `0x8B4`'s Snipe Blocker (1 s) and Snipe (10 s) in Ordinator's order. `0x8B4`'s
other 11 effects are all gated on `ZP_Prophecy_Never`; the record stays, unused. `write_gunhit` in `tools/01`.
Two sounds open the spell's effect list (before Snipe/bleed land, so their conditions see the target as it was):
- Deadeye's trigger, `0x948–0x94A`, `ZEN_DeadeyeShot_01.wav` (a rocket-launcher blast, 5.1 s), played **on the
  shooter** (`ZP_PlaySoundEffect` got `PlayOnCaster`). Gate: owns Deadeye, target lacks Snipe — Ordinator's
  Blocker only lands on a target that already has Snipe, so "no Snipe" is exactly the triple-crit case.
- Bleeding Shot's proc, `0x94B–0x94D`, `ZEN_BleedingShot_01.wav` (a bloody knife, 1.4 s), on the victim. Gate:
  owns Bleeding Shot, target not dead (the bleed's own condition), no bleed running (the bleed is `NoRecast`).
Both are extra effects: the weapon's own fire sound still plays. Unverified in game.

**Arcane Archery, the sixth tree (2026-10-23, curator's design).** Arcane Arsenal → No Distractions / Ice Shot →
Andrasta's Owl (was Send a Raven) → Arcane Echo (Ordinator's Lion's Arrow). Values in `ARC` in `tools/01`; records by
`write_arcane` and `arcane_hits`.
**Bows only** (curator, the same day): crossbows and Ordo's muskets carry `WeapTypeBow` too, so the tree checks
the item type instead: `GetEquippedItemType` Right == 7 (`BOW_IN_HAND`) on the four hit-spell effects (run on
PlayerRef) and on Lion's Arrow's in-combat effect. The scripts check the same: No Distractions on draw, Ice Shot
on cast (no bow → refuses, no cooldown), and the shatter (`Weapon.GetWeaponType() == 7`). The ice musket ball was
dropped; its two IDs (`0x962`/`0x963`) stay reserved and unwritten.
**Every record of this tree is allocated after all older blocks** (perks `0x94E–0x952`, `ARC_RECORDS`
`0x953–0x968`, Lion's Arrow's copied closure `0x969–0x97B`). Its Ordinator closure is a second pass over
`ARC_SEEDS` + Lion's Arrow, run after the older trees close over exactly their old seeds, so the regenerate
changed no older record but the gun hit spell and the menu arrays (diffed 2026-10-23).
- **Arcane Arsenal** (`arc1`): lesser power → message box (Fire / Frost / Lightning / None) → global
  `ZP_Prophecy_ArcaneArsenal_Element 0x956`. The gun hit spell carries `EnchFire/Frost/ShockDamageFFContact`
  (`04605A/B/C`) at 10, each gated on the perk and its global value 1/2/3. The perk adds its own
  `ApplyCombatHitSpell` entry → `0x910` (one hit spell per hit, see Deadeye).
- **No Distractions** (`arc2`): ability + `ZP_NoDistractionsEffect`. When a bow starts drawing, the script **casts
  the list's own Spell Ward (Rank II)**, `_10E_SpellSpellWard 085654`. "Starts drawing" means the graph events
  `bowAttackStart` / `BowDraw` / `bowDrawStart`, whichever arrives first. **SKSE's actor action 5 (Bow Draw) only
  fires once the bow is fully drawn** (curator, in game 2026-10-23); it is kept as a fallback. The animation-event
  registrations are renewed on `OnPlayerLoadGame` and on every ward start. Levin's Enderal Spell
  Ward Rework (`WardsShellVariantEnderal.esp`) wins that record and makes it a fire-and-forget shell ward: sphere
  art `000815`, start/hit/break/end explosions via `ANDR_ShellDispellScript`, 58 ward + 58 armor, 11 s. It skips the
  cast if the player already has a `MagicWard` effect, and only ever dispels a ward it cast itself.
  - **Removal:** Bow Release (6) or Sheathe Begin (9) dispels it at once. In between, the script polls the behavior
    graph every 0.25 s and dispels after two polls with neither `IsAttacking` nor `bBowDrawn`. Both are graph
    variables of the human `0_master` (read from the Pandora build).
  - **History:** the first build (same day) used a constant value-modifier ward with Ordinator's Mage Ward art. The
    curator saw the wrong ward, and lowering the bow without firing sends no actor action, so it stayed up until a
    20 s safety drop. Its records (`0x959–0x95B`) stay reserved and unwritten; a save that has that ability loses it
    on load. The Mage Ward art (`0x969`) is still copied so Lion's Arrow's IDs don't move.
- **Ice Shot is a talent with Flame Shot's cooldown (curator, 2026-10-28).** A shout `ZP_Prophecy_IceShot 0xAD8` with one
  word `0xAD9` (shaped like Enderal's `_00E_A1_Firearrow 05C233` / `_00E_A1_FirearrowWord01 05C274`), `RecoveryTime` 110 =
  EGO's Fire Arrow at every rank (`ARC['IceCooldown']`); the power spell `0x95C` is now `Type: Voice` and no Magicka is
  taken (`IceMagicka` 0). The perk no longer grants the spell; the menu grants the shout (`grants['arc3']`: TeachWord,
  UnlockWord, AddShout) and `ZP_ProphecyMenu.Give` takes back the old lesser-power spell a save already had
  (`RepairPowers` on load). Talent-cooldown bonuses apply as to Flame Shot. Unverified in game. Older notes below:
- **Ice Shot** (`arc3`): bows only; 3 ice arrows; **no cooldown, costs 50 Magicka**, which the script takes since a
  lesser power has no cost of its own. **The arrows never expire.** Every ice-arrow hit deals 25 frost and freezes the
  target for 8 s; the next bow hit shatters it. Since 2026-10-23 it has three parts, none of which depends on a
  long-lived effect:
  - **The power** (`ZP_IceShotEffect`, effect 1 s): checks the bow and the Magicka, and remembers the equipped ammo
    in FormList `0x98E` (via `13E955`, unless it is already ice arrows). It takes any ice arrows still held, then adds
    and equips exactly 3 and sets global `0x991` (shots left) to 3.
  - **The watcher** (`ZP_Prophecy_IceShot_Watcher 0x987`, an ability from the perk, `ZP_IceShotWatcherEffect`):
    `OnPlayerBowShot` with an ice arrow records real time in global `0x98C`, counts pending shots in `0x98D` (reset
    after a 3 s window) and counts `0x991` down. At zero (or none held) it takes any ice arrows left and re-equips the
    remembered ammo 1 s later.
    - **The first counting build ended the cast after one shot:** the watcher was already running in the save, so
      its new `Remaining` property stayed `None` (read as 0). It now falls back to
      `GetFormFromFile(0x991, "Zenderal - Prophecy.esp")` (see [papyrus.md](../workspace/papyrus.md#gotchas)).
    - **Why it counts its own shots (in game, 2026-10-23):** 15–17 ice arrows had piled up from earlier builds that
      no longer took leftovers back. During one fight the count stayed at 15 shot after shot: fired arrows were put
      back by something. So "run out" never happened and the old ammo never came back.
  - **The hit** (`ZP_Prophecy_IceShot_HitTrigger 0x989` on the gun hit spell, gated on the perk + a bow; the perk
    has its own `ApplyCombatHitSpell` → `0x910`): if a pending ice shot is within 3 s and the target is not
    frozen, it casts `ZP_Prophecy_IceShot_FreezeSpell 0x98A` on the target. That spell is target-delivered: 25 frost
    (`0x98B`, a TargetActor copy of `EnchFrostDamageFFContact 04605B`) plus `ZP_IceShotFreezeEffect` for 8 s.
    **Every** bow hit also takes Ice Arrows off the target (dead ones too), at once and 0.5 s later: an arrow that
    hits an actor lands in its inventory, so they were lootable (curator, 2026-10-28). Not done by flagging the ammo
    `NonPlayable` - the power equips it on the player, and hidden ammo may not equip. Enderal's own Fire Arrow ammo
    `0670EC` has the same leftover. Unverified in game.
  - **The burst:** the ice arrows still explode in Enderal's ice-spike burst (`MAGIceSpikeVolleyExplosion 0D6C63`,
    no image space), now visuals only.
  - **The projectile must be an exploding *Arrow*** (Flame Shot ranks 2/3's `_00E_A1_FireArrow_ProjectileL02
    0670DA` shape: `Type: Arrow`, `Explosion`, `DisableCombatAimCorrection`). The first build copied rank 1's
    `Type: Missile`, whose hits never reach `ApplyCombatHitSpell`. Once the trigger replaced the explosion's
    enchantment, nothing froze (in game, 2026-10-23).
  - The watcher and the trigger `Debug.Trace` each ice shot and each hit (`ZP_IceShot watcher:` /
    `ZP_IceShot hit on`) in `Papyrus.0.log`.
  - **The freeze is SureAI's, done directly by `ZP_IceShotFreezeEffect`:** AI off and Paralysis 1 (as
    `_00E_FrozenMEScript`), the ice-form shader `FrostIceFormFXShader02 0DC20E` (the one Enderal's
    `_00E_Frozen_ME` shows), and Arctic Wind's freeze sound `10A6A0`; it thaws at the end. `MagicNoFreeze 0EEE66`
    targets and player teammates are skipped.
  - **The shatter:** after 0.5 s, the player's next bow hit (`OnHit` on the frozen target, weapon type 7) runs
    SureAI's `ShatterEnemy` (kill, shatter explosions, ice pile), copied. Essential actors never shatter.
    - Its two explosions are copies without screen blur: `0x98F` (Forgotten Stories' `_00E_FrostShatteringExplosion
      066897`) and `0x990` (`_00E_FrostShatteringExplosion02 066895`). Both originals carry image-space modifier
      `04408A` at `ISRadius` 1024 (curator 2026-10-23: "remove the blur").
    - Enderal's own Arctic Wind shatter keeps the originals. The ice burst on impact never had a modifier.
    - **Only the frost burst `0x990` is placed** (curator, same day: "giant logs fly out"). It is a particle-only
      `ExplosionFrost01.nif` with Force 0 (was 128), so nearby clutter stays put. SureAI's other two shatter
      explosions carry physics debris: Forgotten Stories' `IceShatterExplosionTest.nif` (6 rigid-body chunks
      textured with an invisible test texture and a Dwarven arrow's maps, the likely "logs") and the NPC/draugr
      ice gore `033468` (14 meat chunks, force 240 over 512 units). The copy `0x98F` is still written, unused.
  - **History (all 2026-10-23, in game):**
    - It first followed Flame Shot (`_00E_A1_FireArrowSC`): 14 s, a 110 s cooldown, a 35% freeze roll with Arctic
      Wind's level cap, delivered by the explosion's enchantment. Nothing froze.
    - The arrows then vanished after a short time even with a day-long effect. The effect ended early for an
      unknown reason, and its cleanup took the leftovers.
    - Bears were never frozen: a 100-unit explosion misses big creatures, measured from where the game takes the
      actor's position.
    - Records `0x95E`/`0x95F` (cooldown) and `0x965` (enchantment) stay reserved and unwritten.
    - **A save that took Ice Shot before this build** may need the perk re-added to receive the new watcher ability.
- **Send a Raven** (`arc4`): a script effect on the gun hit spell (30 s, living target, not already on it) places
  Triumvirate's Call Raven creature (`TVR_Primal_Actor_CallRaven 14F4E2`, `GetFormFromFile`, no master) at the
  player. The raven joins `PlayerFaction`, becomes a teammate and `StartCombat`s the target; its own attacks
  blind. One raven at a time (FormList `0x968`). It leaves when the effect ends (target dead or 30 s).
  - **In game the first build's raven never moved and died at once.** Triumvirate - Enderal Patch already repairs
    the race, which pointed at Dawnguard's movement type `0051FC` (Enderal's Dawnguard.esm is a stub); the
    winning race uses `ChaurusDefault_MT 064113`, and the Dawnguard flyer graph ships in SSE's
    `Skyrim - Animations.bsa`. A placed raven still never moved. Why is unknown; Triumvirate's own Call Raven
    summon was not tested. So a script flies it: every 0.5 s, if the raven is farther than 180 units from the
    target, it `TranslateTo`s a point at head height in front of the target (900 u/s); otherwise it
    `StopTranslation`s and `StartCombat`s.
  - **Second build (same day): the raven vanished after ~2 s, and the curator wants it to stay until killed.**
    The cause was the spawn effect's own condition "target lacks this effect". A hit-spell effect's conditions
    are re-checked while it runs, so once the effect landed, that check turned false and ended it. Its
    `OnEffectFinish` deleted the raven. **Do not put a "not already applied" condition on a lasting effect**
    (or tie anything to its lifetime).
  - **Now:** the spawn effect (`0x967`, 1 s, no self-check) only spawns the raven or **redirects** the live one
    (`StartCombat` on the new target, fetched first if it was left behind or unloaded). The raven gets
    `ZP_Prophecy_SendRaven_RavenAbility 0x97D`, effect `0x97E` (`NoDeathDispel`), script `ZP_RavenBrainEffect`.
    That script does the flying above: it picks its own combat target, else the player's, and with no fight it
    keeps behind the player's shoulder. It moves the raven to the player when more than 3000 units away or in
    another cell while the player is indoors. On `OnDying` it empties the FormList and removes the body after 3 s.
  - **Health and lifetime:** no ghost any more. Health is 50 + 5 × player level (`SetActorValue`, from a
    5-Health base). It stays until killed.
  - **Third build (same day): the raven cawed nonstop.** The raven's only NPC sound was
    `TVR_Primal_Descriptor_Crow_Conscious 000853`, a **looping** crow call that plays for as long as it is
    conscious. An actor's own sounds can't be switched off from a script. So Send a Raven now places its own
    raven: `ZP_Prophecy_SendRaven_Raven 0x97F`, Triumvirate's record as Triumvirate - Enderal Patch wins it
    (serialized into `reference/mods/TriumvirateEnderalPatch`), with no `Sound` block. The spawn script plays
    one caw: `ZP_Prophecy_SendRaven_CawSound 0x980`, a non-looping descriptor on the same `crowvoice.wav`, via
    marker `0x981`. This made **Triumvirate a master of Prophecy**; the spawn script no longer uses
    `GetFormFromFile`.
  - **The curator still heard constant cawing**: the save still had the previous build's raven (Triumvirate's
    record). Ravens stay until killed, and a hit only redirects the live one. So the spawn script now replaces a
    live raven whose base isn't `0x97F`. That **still cawed**: a base-record check is not trustworthy for a
    level-scaled creature, and old ravens that had dropped out of the FormList kept following the player through
    their brain. See the stamp below.
- **Andrasta's Owl** (`arc4`, was Send a Raven, then Send an Owl, curator 2026-10-23; EditorID kept as `ZP_Prophecy_SendaRaven`,
  scripts keep their raven names). The curator installed **Mihail's Barn Owls** (`mihailowl.esp`, Enderal Barn Owls'
  1.71 light copy wins). That mod adds **no creature**: only an animated Activator (`mihailowl_npc 000800`) placed
  as scenery, whose `owl1.nif` flies a baked path (`NiPathInterpolator`). Its other mesh, `owl1go.nif`, carries a
  `ChaurusFlyerSpine1` bone and its own wing animation, i.e. it is made to be worn on the chaurus-flyer skeleton.
  - **The bird:** NPC `0x97F` (now `ZP_Prophecy_SendOwl_Owl`, "Barn Owl") is still Triumvirate's raven creature
    (race `00084F`, chaurus-flyer skeleton and graph, no sound types). It wears `ZP_Prophecy_SendOwl_Skin 0x982`
    / addon `0x983`, Triumvirate's crow skin with the model swapped.
  - **`owl1go.nif` as the model drew nothing (in game, same day: spawn sound, no owl).** It is skinned to the owl's
    *own* bones (`BoneMain`, `BoneL/RWing01/02` under the vanilla bird-of-prey rig), which the raven skeleton lacks.
    So **`tools/05-build-owl-mesh.py` re-rigs it**:
    - It poses each owl vertex in the owl's own displayed bind. That is the rig's 0.5 scale times the skin's 0.667
      scale and ~77° pitch: a horizontal owl facing +Y, 95 units across.
    - It scales that ×1.5 to the crow's 143-unit wingspan and puts the shoulders on the midpoint of the crow's two
      top-wing bones.
    - It re-weights `BoneMain` → `ChaurusFlyerNeck` (what the crow's body follows) and the wings →
      `ChaurusFlyerTopWingLeft/Right`, keeping each vertex's body/wing blend.
    - It binds with the crow mesh's (`basecrow.nif`) own skin-to-bone transforms and its partition, writes SE
      (`BSTriShape` + `BSDismemberSkinInstance`), and keeps the owl's shaders, textures (Mihail's, loose) and alpha.
    - Output: `meshes\Zenderal\Prophecy\BarnOwl.nif` in the Prophecy MO2 mod. It is not committed (built from two
      mods' assets); rerun after either mod updates.
    - The look in flight (size, seating on the body, wing flaps) is **unverified in game**.
  - **Renamed "Andrasta's Owl"** (curator, same day); EditorIDs and script names unchanged.
  - **Immune to all friendly fire** (curator, same day). The owl's perk `0x984` adds `ModIncomingDamage` ×0 and
    `ModIncomingSpellMagnitude` ×0 when tab 1 (attacker/caster) is the player (`GetIsID 000007`), a
    `GetPlayerTeammate` or in `PlayerFaction`. Triumvirate's `181F3A` used the same entry-point shape on this
    creature. Script effects ignore magnitude, so the Ice Shot freeze and the owl's spawn/redirect effect both
    skip `IsPlayerTeammate()` targets (no freezing or shattering the owl or a follower, no sending the owl at them).
    The Papyrus name is `IsPlayerTeammate`, but the condition function is `GetPlayerTeammate`; the wrong name gave
    Spriggit a NullReferenceException.
  - **The player's arrows pass through it** (curator, same day). The friendly-fire perk zeroed the damage, but the
    owl still stopped the arrows: it hovers in front of the target's head, in the line of fire. `ZP_RavenBrainEffect`
    `SetGhost`s it while the player has `bBowDrawn` or `IsAttacking`, and for 3 polls (1.5 s) after, enough for an
    arrow in flight. It is solid again otherwise, so enemies can still kill it. Only script variables were added,
    so a running brain in a save picks this up.
  - **10 s active, 20 s cooldown (curator 2026-12-07: "all enemies seem to ignore the player").** Until then the owl
    stayed out until killed, and three things made it a permanent taunt: it hovers 70 units in front of the enemy's
    head and bites, so the combat AI takes it as its threat; it is a ghost whenever the bow is drawn (nearly always
    for an archer), so enemies swung at something they could never hit; and a killed owl cost nothing, the next arrow
    brought another. Now `ZP_RavenBrainEffect` counts its polls (`ActiveSeconds` 10, `ARC['OwlActive']`) and
    removes the owl (`Leave()`: Ravens cleared, `Cooldown` spell `0xB8F` cast on the player, body disabled and
    deleted; `OnDying` does the same), and `ZP_SendRavenEffect` sends no owl while the player carries its Recover
    effect `0xB90` (`CooldownEffect`; "Andrasta's Owl can be used again in <dur> seconds" in Active Effects;
    `cooldown_records`, the talents' shared cooldown shape, now double-quotes the description for the apostrophe).
    Hits during the 10 s still redirect it and do not extend it. Fixed IDs `OWL_COOLDOWN_FIRST_ID` after the Smite
    block; next free `0xB91`. A save's running brain keeps the old script's variables, so an owl already out when
    the build lands stays until killed once; the next one follows the new rule. Logs `[ZP Owl] ... leaves after` /
    `killed by`. Unverified in game.
  - **+2 Magicka per second while the owl lives** (curator, same day): `ZP_RavenBrainEffect` restores
    `PlayerMagickaPerSecond` (`ARC['OwlRegen']`) × its 0.5 s poll to the player on every update. The regen is a
    script tick, not an ability, so it stops the moment the owl dies or is removed.
  - **Its strikes drain Magicka to the player:** perk `0x984` (in place of Triumvirate's
    `TVR_Primal_Perk_ExtraDamageTaken 181F3A`, which made it take extra damage) has `ApplyCombatHitSpell` → spell
    `0x985` → effect `0x986`, `ZP_OwlAbsorbEffect`. That drains up to 10 Magicka (`ARC['OwlDrain']`) and restores
    it to the player; a plain Absorb would feed the owl. The hit shows `AbsorbMagickaConstant`'s shader `057C67`.
  - **Spawn sound:** the curator's `ZEN_OwlSpawn_01.wav` (`tools/03`) through descriptor `0x980` / marker
    `0x981`, the old caw IDs. The bird has no sound types, so it is silent after that.
  - **The stamp:** the spawn script sets actor value `Variable08` = 7 on every bird it places. A bird without it
    is an older build's raven: the spawn script replaces it, and `ZP_RavenBrainEffect` deletes the bird it runs
    on, which also clears strays no longer in the FormList.
- **Arcane Echo** (`arc5`): Ordinator's Lion's Arrow (`ORD_Arc90_LionsArrow_Perk_90_OrdASISExclude 010258`) copied
  with its own description, scripts and records, **renamed Arcane Echo** (curator 2026-10-23). The rename is via
  `LORE` in `tools/01`, on every display string (perk, power, effects, description); the perk's EditorID stays
  `ZP_Prophecy_LionsArrow` (`EDITORID`, the card's file name). Its learn power needs a true dual cast, and in
  Enderal that needs a class dual-cast talent (Elementalist, Thaumaturge, Practiced Ritualist). The exclusion list
  loses four vanilla spells Enderal lacks (`SUBST`).
- Built, round-tripped through Spriggit (only defaults dropped) and deployed 2026-10-23. The previous plugin is
  in `E:/Zenderal-backups/2026-10-23-prophecy-pre-arcane-archery/`. **Card art** (the curator's
  `outputs/trait-icons/ZP_Prophecy_{ArcaneArsenal,NoDistractions,IceShot,SendaRaven,LionsArrow}.png`) was converted
  by `tools/02` and installed the same day. The SendaRaven card now shows the curator's barn owl (the raven art is
  kept as `old-ZP_Prophecy_SendaRaven-raven.png`, outside the converter's `ZP_Prophecy_*` pattern).

**Necromancy, the seventh tree (2026-10-23, curator's design; the numbers are ours).** Corpse Fever → Dark Effigy /
A Willing Sacrifice → The Dead Don't Forget (needs A Willing Sacrifice only: it only improves that power) → Legion of
the Damned. All hand-built: values in `NEC`, records by `write_necro`, allocated after everything else (perks
`0x992–0x996`, `NEC_RECORDS` `0x997–0x9A9`; next free `0x9AA`). The regenerate changed no older record, only the
three menu records (diffed). Card EditorIDs follow the curator's file names (`EDITORID`: `ZP_Prophecy_WillingSacrifice`,
`_DeadDontForget`, `_LegionDamned`).
- **Corpse Fever** (`nec1`): four `ModCommandedActorLimit` Add +1 entries (Priority 100), at `LastFlattered` ≤ −25 / −50
  / −75 / −100 (Arcane Fever is stored negated). **The engine has one summon limit for every kind of summon**, so it
  counts all summons, not only undead ones (the curator asked for undead). A per-spell tab condition on the limit
  might restrict it, but which tab that entry point's second condition tab is was not verified, so it was not built.
- **Dark Effigy** (`nec2`): a **spell**, granted by the menu's `grants` (an `AddPerk` never teaches a spell).
  Summon Ancestor's spell (EGO's `11C383`) copied and turned on the caster: 100 Magicka (manual cost, its half-cost
  perk), 1.5 s charge, either hand, Entropy (Conjuration) with Summon Ancestor's casting art and sounds.
  `ZP_DarkEffigyEffect` plants `HagravenDeadGoatPole01 0ACAFD` (×1.4) in front of the player for 60 s, with the
  sacrifice's eldritch burst. Once a second, within 512 units: every ally (the player, teammates, actors the player
  commands, Legion skeletons) gets `ZP_Prophecy_DarkEffigy_Armor` (+250 `DamageResist` for 2 s, so it lapses soon
  after leaving). The player's own undead also heal 2 Health: keyword `ActorTypeUndead`, or a raised corpse (every
  reanimate effect carries `MagicSummonUndead 02482B`). Since 2026-10-26 (curator) the player heals the same 2 per
  second within range (no fever). Recasting replaces the totem.
- **A Willing Sacrifice** (`nec3`): lesser power, 15 s cooldown (War Banner's pattern). Every actor the player commands
  (PO3 `GetCommandedActors`) and every Legion skeleton explodes, one after another (0.35 s apart). **Damage = half the
  summon's base Health** to every living actor hostile to the player within 300 units (14 ft; Enderal's Fireball is
  12 ft). That is SureAI's own Corpse Explosion rule (`_00E_FS_Entropy_CorpseExplosionSC`: half the victim's base Health,
  set with `SetNthEffectMagnitude`). The damage is the spell `ZP_Prophecy_WillingSacrifice_Blast`, set per summon and
  `RemoteCast` blamed on the player: plain Health damage, resisted by magic resistance, carrying `BlameSpellKeyword`,
  so kills pay EP (`_00E_EPOnDeath`). The look is Corpse Explosion's: FS's shader `02F280` and its sound `02F2E3`,
  both read with `GetFormFromFile` so the plugin does not master FS. The burst is a copy of
  `_00E_FS_Entropy_CorpseExplosionEXP 02F27D` without its damage enchantment, its screen effect and its push.
  It has no remains pile: an ash pile takes the disintegrated actor's inventory, which would leave summon and Legion
  gear to loot. The first build attached FS's `02F3D4`.
  Summons die by their own hand (`Kill(self)`), so a raised enemy pays no second EP.
  Rough scale: a Summon Ancestor (~150 Health) blasts for ~75, about a Fireball (Rank II) at 45 and Rank III at 63; a
  Legion skeleton at level 30 (320 Health) for 160 each.
- **The Dead Don't Forget** (`nec4`): no effects of its own. A Willing Sacrifice's script checks the perk and
  restores 50 Magicka per enemy hit, each enemy counted once per sacrifice.
- **Legion of the Damned** (`nec5`): lesser power. **Since 2026-10-24 the fever goes through Zen Traits**, as every
  fever change in this list does ([`TraitsRework.md`](TraitsRework.md)). The script reads
  `ZenTraits_ArcaneFeverScript` (`Zen Traits.esp 0x802`, the quest `ArcaneFever.ModFever` uses). It prices the cost
  with `ApplyIncreaseFeverMods(-50)` (Mental Expert ×0.67, Night Fever by day, Purified Blood, Arcane Addict) and charges
  it with `ModFever(-50, True)`, which applies the same math and shows Enderal's message, sound and screen effect. It
  compiles against Zen Traits' source in `Zenderal - Patch Collection/Source/Scripts`. Without Zen Traits it falls back
  to the first build's way, which is Enderal's own: `ModAV("LastFlattered", -cost)` with Mental Expert only, then
  `_00E_Player_sArcaneFeverIncreased` and `_00E_ArkanistenfieberIMOD`. 2.1's `_00E_ArkanistenfieberBlitzheilungSCN`
  no longer changes the value itself, so the fever effect `11A4B6` was never trusted for a cost this large. The power
  refuses if the real cost would reach 100.
  It then kills the old Legion and places six copies of base Enderal's player skeleton `11C391` (Skyrim.esm's version:
  EGO's copy adds FS/EGO forms) in an arc 160 units in front of the player, each snapped to the navmesh (PO3) and shown
  with the summon portal `DA07SummonTargetFX 107D96` (the VFX of art `SummonTargetFX 03F811`) and sound `14C018`. The
  first build pointed the `VisualEffect` property at the ARTO itself, so it never bound and the portal never played. The copies, `0x9A4`–`0x9A6`:
  - **Warrior:** its skeleton weapon list.
  - **Archer:** Oak Bow + 99 Old Rune Arrows, on `csDraugrMissile` (LostOneArcherAmmo's fixes).
  - **Mage:** the weapon list + the Lost Mage's fire bolt `048006`, on `csDraugrMagic`, with 200 Magicka.

  All are level × 1.0 of the player, in the player's faction and teammates, on `_DefaultFollowPlayer`, with no bone
  meal and no Summonable flag. Health is 80 + 8 per level. They are placed actors, so they do not use summon slots.
  Their ability `ZP_LegionSkeletonEffect` stamps a game-time expiry into `Variable07` (300 real seconds at the current
  TimeScale, so reloads don't reset it) and kills them when it passes. On death they leave the list and fade out after
  3 s; deleting the corpse takes its gear with it. A weapon an actor drops as it dies can still be picked up.
  **Crash, fixed 2026-10-23:** the ability first called `UnequipAll` and `RemoveAllItems` in `OnDying`. Sacrificing a
  Legion Archer crashed the game in `UnequipAllVisitor`, because the archer was being disintegrated (Crash Logger
  `crash-2026-10-23-21-47-34.log`, `SkyrimSE.exe+0164668`). No inventory call is made on a dying actor now.
- Built, round-tripped through Spriggit (only defaults and ordering differ) and the four scripts compiled 2026-10-23.
  The `.pex` and the curator's five cards (converted by `tools/02`) are installed. The esp was deployed after the game
  closed (a running game holds it open: `cp` fails with "Device or resource busy"). The previous plugin is in
  `E:/Zenderal-backups/2026-10-23-prophecy-pre-necromancy/`.
  The menu now has 8 tree buttons + Cancel. **In game (curator, 2026-10-23): everything worked except A Willing
  Sacrifice, which crashed (above).** The fix is built and deployed, and is not yet retested in game. Dark Effigy also
  stopped calling `UnregisterForUpdate` in `OnEffectFinish`, where it only logged an error.

All the `.wav`s, the War Banner horn included, are stock SFX the curator supplied: loose under
`Sound\FX\Zenderal\` and not committed. `tools/03-install-sounds.py <folder>` copies them into both Prophecy
MO2 mods, converting any file that isn't 16-bit / 44.1 kHz PCM with BloodyCritSound's converter. The smoke
grenade was 24-bit / 48 kHz.

**Point-gained flourish (2026-10-25, curator's request).** Each Prophecy point now arrives with a sound and a
visual before its prompt. The sound is the curator's holy spell cast (`ZP_Prophecy_PointGainedSound 0x9B0`, marker
`0x9B1`, `ZEN_ProphecyPoint_01.wav`; not committed, `tools/03`). The visual is Enderal's own
`_00E_Class_MemoryAbsorbFXS 0ACDC5`: the memory wisps `_00E_Class_PerkScript` plays when a talent is learned in the
meditation space, shown for 2.5 s. Its dragon-absorb streams (they need a source ref) and its screen flash are left
out. `AwardPoints` looks both up with `GetFormFromFile`, because a running quest keeps the property values it
started with in a save. Both play before `Debug.MessageBox`, because the box pauses the game. Unverified in game.

## History
### 2026-10-08 prototype

**PROTOTYPE — not an ESL yet, on purpose.** A separate perk tree for Ordinator-derived perks (see [`arch-docs/ordinator/`](../ordinator/)), opened by the **Prophecy** power and drawn by **Custom Skills Framework** on the engine's vanilla StatsMenu. `800` `ZP_ProphecyLevel`, `801` `ZP_ProphecyRatio`, `802` `ZP_ProphecyPoints` (the tree's own currency; CSF spends it), `803` `ZP_ProphecyShowMenu`, `804` test perk *First Omen*, `805` power `ZP_ProphecyPower`, `806` its script MGEF, `807` StartGameEnabled+RunOnce quest that `AddSpell`s the power. The power just sets `ZP_ProphecyShowMenu` to 1 — CSF polls that global every frame and opens the tree, so no CSF Papyrus native is needed and it works with either CSF build. Config is the CSF v2 / meh321 INI format (`Data/NetScriptFramework/Plugins/CustomSkill.<id>.config.txt`). **Needs a 1.5.97 CSF**: current Exit-9B CSF (3.x) is AE-only (address IDs like `410201`); the candidates are meh321's original NetScriptFramework CSF (NSF is already in the list) or CSF v2.0.2's SE build from Nexus 41780 old files. CSF v2 renders through the beast-skill (vampire) path and defaults to `DLC01/Interface/INTVampirePerkSkydome.nif`, which Enderal ships in `Skyrim - Meshes0.bsa`. Kept non-ESL until CSF is proven to resolve FormIDs in a light plugin (one variable per test). Built 2026-10-08, round-trips identically; **not run in game**.

## 2026-11-14: Ghostblade's apparition vs Arcane Arsenal (evLRise); Bloodletter's direction (GreaseLord)

**Ghostblade (evLRise, Discord):** "After learning the Arcane Arsenal trait from Arcane Archer, the apparition no
longer teleports to enemies when you sneak attack." Enderal's Ghostblade affinity (`_00E_FS_Affinity_AbGhostblade
02A045`, Ambush effect `02A043`) hands the player the listener perk `02A042`, whose only entry is
`ApplyCombatHitSpell` -> `02A046` (player sneaking, target not detecting the player); its effect `02A044` runs
SureAI's `_00E_FS_Affinity_Ghostblade_OnAttack` (moves the apparition onto the target, fake attack, 80 damage).
The engine applies ONE combat-hit spell per hit, and Arcane Arsenal's perk (every bow hit) - Deadeye's too (every
musket hit) - takes that slot with Prophecy's shared hit spell `000910`. Fix: `write_gunhit` appends `02A044`
itself to that spell (`ghostblade_hit`), gated on the player having `02A043`, the player sneaking and `GetDetected
player == 0` on the target, so the teleport runs whichever perk wins. **Prophecy now masters `Enderal - Forgotten
Stories.esm`** (`RecordData.yaml`; it referenced only Skyrim.esm forms of Enderal's until now). Unverified in game.

**Bloodletter (GreaseLord, Discord):** "the node in the rage tree will sometimes not proc its health steal effect",
video promised. What the code says: Bloodletter and Soulrender fire on the `side` trigger, which the Rage DLL read
from the movement input at `attackPowerStartInPlace` (forward if y >= |x|, back if -y >= |x|, else side), while For
Honor Reforged picks its Left / Right / Backward power attacks by Directional Movement Keys' graph int
`DirecionalCycleMoveset` (`DirectionalMovement.dll`; 8-way: 1 forward, 3 right, 5 back, 7 left, even values the
diagonals, on which FHR plays its *normal* power attack). The curator's own log (00:49) shows diagonal starts
`(-1, 1)` and `(1, 1)` read as forward, and a right-stick just off the axis would read side while FHR swung forward:
the swing on screen and the action fired disagreed. **Rage DLL 1.7.1:** where DMK's variable is set, 3/7 = side and
5 = back; forward / standing from the input as before (FHR's normal attack is the same clip for both); without the
variable the old rule. The log line now carries `DMK cycle N`. Second suspect, kept for the video: the pack's
`_CDW_DarkWarriorSlash` effect (`000805`, the Absorb Health 40) has conditions `IsHostileToActor == 1` and no
`_CDW_DarkWarriorSlashAimingFixMGEF 0008AF` on the target, while the +40 Health (`_CDW_FakeAbsorbRestoreHealth
00158A`, Self) and the VFX have none - a target not yet hostile would show the flash and the heal with no drain.
Deployed into Patch Collection. Unverified in game.

## 2026-11-14: Orbit Ward raised by pistols (evLRise)

**Report (Discord, 16:48):** "Orbit Ward trait from Sorcery triggers when you use a pistol, as it considers it a
spell. It also triggers while reloading the pistol, completely negating the downside of reload times, as you're
literally immune to damage while reloading. [...] you will never take any damage if you just cycle between pistol
shots and off-hand spells."

**Cause.** Every Flintlock pistol is a staff-type WEAP, so to the graph its shot and its ramrod reload are casts:
`BeginCastRight/Left` fires and `IsCastingRight/Left` stays set for the whole reload. `ZP_CastWardEffect` raised the
ward on any `BeginCast*` and kept it while any `IsCasting*` was set, so a pistol hand both raised and held it.

**Fix (`ZP_CastWardEffect`, recompiled, in Patch Collection):** `SpellHand(left)` = that hand holds no weapon of type 8
(staves and pistols). The ward is raised only for a `BeginCast*` from a spell hand, and the poll counts
`IsCastingRight/Left` only for a spell hand (`IsCastingDual` only with spells in both). A real staff is excluded with
the pistols (the talent reads "while you cast a spell"). Unverified in game.

**Nerf (curator, same hour: "nerf the talent in general to only block X amount of damage instead of negate it
completely ... only block 1 or 2 hits and only mitigate some of the damage not block it all").** Shatterveil's
Orbit Ward cannot do that: its DLL (closed; see ShatterveilAE) zeroes one whole weapon/arrow/claw hit per glass ward
and `Shatterveil.ini` has no absorb setting. So the talent no longer casts Shatterveil's spell at all:

- `ZP_CastWardEffect` casts Prophecy's own **`ZP_Prophecy_OrbitWard_Shield` `0xB76`** (effect `0xB77`, Self, 60 s,
  Script archetype, the vanilla ward's hand art `018124` as its look; `ORBIT_SHIELD_RECORDS`, after Centurion
  Armor's). The script property is renamed `Ward` -> `Shield` so a save's stored Shatterveil value is not kept.
- **ZenProphecyRage.dll 1.8.0** detours the engine's hit processing (ID 38586, the function every melee, arrow and
  claw hit goes through before damage; Microsoft Detours, so a plugin already at its entry stays chained). While the
  player carries effect `0xB77` and has charges, each hit's `totalDamage`/`physicalDamage` is multiplied by
  `1 - Fraction` and a charge is spent; at 0 the effect is dispelled (next frame, main thread). Charges are reset to
  `Hits` by the effect's apply event (`TESMagicEffectApplyEvent`), so each cast is a fresh ward. Config:
  `ZenProphecyRage.json` `orbitWard` {effect, hits, fraction}; log lines `Orbit Ward: shield up` / `hit from ...`.
- `ORBIT_SHIELD = {'Hits': 2, 'Fraction': 0.5}`: the next two hits deal half damage, then the ward breaks. Spell
  damage is untouched (as before: Shatterveil's wards took physical hits only). Talent text updated.

The glass-orb look is gone with Shatterveil's spell. Deployed into Patch Collection (the DLL waits for the game to
close). Unverified in game.

## 2026-11-15: Starling Power Armor (the Centurion Armor renamed, piloted power blows, worn gold)

**The ask (curator):** rename to "Starling Power Armor"; "add Shock Nova to the left Power attack and Chain Lightning
on hit to the Right power attacks ... only when piloting it, when its just following you around it just does standard
attacks and steam"; "retexture it with the new gold cubemaps including the backpack / power pack? add some worn /
scratches".

**Rename.** Every shown name and message (`A` in `write_centurion`, the gad7 talent, the power, the breath menu, the
cooling / run-out messages, the scripts' notifications) reads Starling Power Armor; the breath spells are Starling
Flames / Sparks / Frost. EditorIDs stay `ZP_Centurion_*` (the perk's EditorID follows the talent name:
`ZP_Prophecy_StarlingPowerArmor`, same FormID `0xB4D`).

**Power blows, piloted only.** Both are in `ZP_CenturionControl` (the ride's control effect), which only the piloting
player runs: the companion by itself keeps EGO's Starling Centurion attacks and steam breath.

- Left arm, power mode: after the mod's power-blow spell, `he.PlaceAtMe(ShockNova)` - Flow State's nova explosion
  `0x93D` (300 radius, its enchantment hits hostiles only), as `ZP_FlowStateEffect` places it.
- Right arm, power mode: the script sets the new global **`ZP_Centurion_RightArm` `0xB78`** to 1 as the swing starts
  and back to 0 two seconds later (also in `CenturionFinish`). **ZenProphecyRage.dll 1.9.0** (`ArmorChain`, in the hit
  sink before the Rage logic; config `centurion` {armGlobal, chainSpell}) casts Dragon's Breath's chain lightning
  `0xAFC` from the player at the first living enemy a player hit lands on while the global is 1, then clears it: one
  chain per swing, on the hit itself. Log line `Starling Power Armor: right-arm power hit on ...`.

**Worn gold (`tools/09-build-starling-armor.py`, run after `01`).** The mod's `CenturionArmor.nif` keeps vanilla's Steam
Centurion textures on its 15 body shapes, SRP's `dwemetalsheet01` on the BackPack and SRP's `DweLoreCube01` on the
Aetherium crest, all env-map shaders on Bethesda's bronze cubemap. The tool builds one gold set per source under
`textures/Zenderal/Prophecy/` (`StarlingArmor`, `StarlingPack`, `StarlingCrest`: diffuse, normal, Complex Material mask;
Sting and Rise's recipe with a darker ramp - Rise's starts at 0.74 brightness and washed the whole machine out in the
first build - and the source luminance's 2..99 percentiles onto it with gamma 1.25, so engravings and recesses stay
dark) plus Rise's gold chrome cubemap `StarlingArmor_e`, and writes the mesh with those shapes' texture paths swapped
(nothing else; Glass, the glow Ball and g_Glow untouched) to `src/Prophecy/assets` and Patch Collection.
`01-build-trees.py` no longer copies the mesh (it clears `assets/`, then prints a reminder). Wear is texture-space and
seeded: tarnish clouds, grime spots in the flats, rubbed edges read from the normal map's slopes (bright, glossier),
hairline scratches (pale, duller, a groove in the normal map), a rubbed speckle - diffuse, gloss (CM G) and highlight
mask move together. The source's own env mask (`_m`; PG Patcher's for the sheet) is the polish map: reflection
0.55..1 of CM's 0.94. Assertions as gold_set's (alpha-0 mask, non-grey 1x1 mip). Textures not committed; the mesh is.

Deployed into Patch Collection (plugin, 3 scripts, JSON, DLL 1.9.0 - the game was closed, so Orbit Ward's 1.8.0 DLL
went with it - mesh and 10 textures). Unverified in game: the nova and chain on power blows, the gold look under
Dynamic Cubemaps, the rename everywhere.

**Build 3 (same day; curator: "the backpack didn't look changed its still a completely different color to the rest
of the armor and can we polish up some of the details?").** Nothing of build 2 had reached the game: **PG Patcher
Output sits above Patch Collection in MO2 and held its own patched copy of the 2026-11-13 mesh** (old textures; the
backpack re-pointed at SRP's Complex Material sheet with a black cubemap), so the player saw the bronze body and a dark
reflective pack. That copy is removed (backup `E:/Zenderal-backups/2026-11-15-starling-armor-pgpatcher/`, its
`ParallaxGen_Diff.json` entry too) and the mesh is in PGPatcher's blocklist (`Tools/PG Patcher/PGPatcher/cfg/
settings.json`, `*\actors\ashihitoparace\centurionarmor\centurionarmor.nif`), so a
rerun leaves it to us. On top: the three sets are tone-matched (each set's 2nd / 50th / 98th luminance percentiles land
on the same ramp positions 0 / 0.5 / 0.92, `TONE_PCT`/`TONE_AT`: the pack's dark sheet had landed a band darker than
the plates), details polished (rubbed edges and rivets brighter, glossier and as reflective as the polished plates;
less grime), and the pack shader's bronze specular tint set white like the body's. Unverified in game.

**First test (02:19, curator: "the chain lightning and shock nova didn't activate on standard power attacks").** The
Rage log shows five `attackStartForwardPowerRight/Left` starts (so Activate was held and the power branches ran) and
no `Starling Power Armor: right-arm power hit` line; the Papyrus log has no error from the script (so `RightArm` bound:
`SetValue` on None would have logged). Open: whether the mech's punches raise a `TESHitEvent` at all, and whether
`ShockNova` bound / the placed explosion shows. Trace build deployed: the script logs `[ZP Starling]` at ride start
(the three properties), each right power swing (global value) and each left swing (the placed nova ref or "ShockNova is
None"); the DLL logs a hit in the window that is not a living actor. Precision Creatures annotates only draugr and
vampire lord clips, so the Steam Centurion graph's hits are the engine's own. Retest pending.

## 2026-11-15: Nightblade costs the whole meter (tester report)

**Report (Kenir, Ironpath):** Nightblade "adds around 70-100 dmg to every attack, it triggers not only on power
attacks and can pretty much be spammed (with a dodge back), making the weapon you use almost irrelevant"; its damage
lands before the dagger, so the hit is seldom a sneak attack; Draining Shroud is well balanced; the Darkness talent
"alarms nearby enemies where it lands (even with silent casting)"; early sneaking is impossible until Nightblade at
level 9. **Curator:** "it should cost an entire darkness meter to use Nightblade at the very least."

**What the records say.** The numbers fit: a dash is Triumvirate's flat 45 plus 15 per Darkness point spent, and the
DLL spent half the meter (rounded up), so 2-4 points = 75-105. In darkness the meter refills a point a second
(`DARKNESS['Fill']`), so a dash every few seconds kept paying. The cast itself cost 4 Darkness.

**Change.** `DARKNESS['Cost']['shd3'] = 'full'` (the cast needs and spends the whole meter, like Nightfall) and
`NIGHTBLADE['Fraction'] = 1.0`: each dash spends ALL the Darkness, so a dash is worth what was gathered since the last
one and a spammed dash is the base 45. Texts (talent, the buff `335B49`'s description) say so. **ZenProphecyDarkness.dll
1.3.1:** the 3 s "follow-up casts are free" window after a full-cost spell (there for Nightfall, whose script casts the
other buffs) now opens only for spells flagged `freeFollowUps` in the JSON (Nightfall); before, it would have opened
after Nightblade too. Plugin, JSON and DLL deployed into Patch Collection. Unverified in game.

**Then, same morning: no damage at all, a kill refunds Darkness** (curator: "remove the damage from nightblade all
together" ... "instead you regain some darkness if you successfuly kill the enemy you dash to"). The proc's damage
effect `335B51` stays in `335B4F` at **magnitude 0** (its hit look), the JSON's `nightblade` block has no
`damageSpell`, so the DLL never spends or damages on a dash (`NIGHTBLADE['Damage'] = False`; records `0xAF3`/`0xAF4`
kept, unused). **Darkness DLL 1.4.0:** each proc hit remembers the enemy reached and when; a `TESDeathEvent` for that
enemy with the player as killer within `window` 8 s gives `refund` 3 Darkness back (capped at the meter; one refund
per dash, cleared on any death of that enemy; log `Nightblade: killed ...`). A kill by a follower, summon or DoT with
another source pays nothing (the event's killer is not the player). Texts: talent and `335B49`. The cast still costs
the full meter. Deployed into Patch Collection. Unverified in game.

**Shipped in Patch Collection 2.5 (2026-11-16T00:05Z) with a stale v3 menu JSON** (see ProphecyV3.md, 2026-11-16):
Kenir reported "no shadow cost right now" and a description "still mentioning the added damage and wrong cost". The
archive's esp, JSON and DLL 1.4.0 are this build (checked in the zip: cost "full", no damageSpell, refund 3, new
texts); only `ZenProphecyUI.json` was the 2026-11-13 copy. The dashes spending nothing is the design now; the cast
takes the full meter. Regenerated and redeployed. His log would settle whether the cast itself was charged.

**Left open.**
- *Triggers on light attacks:* the doc says `TVR_BlinkStrikes_Script` casts the proc on `PowerAttack_Start_End`; the
  script could not be re-read this session (the BSA/decompiler tool paths in `tools.json` point at `C:/Tools`, which is
  gone from this PC). With the full-meter spend a light-attack trigger no longer matters for the damage, only for the
  dash itself.
- *Sneak attack:* the Darkness damage is cast on the proc's hit event, before the weapon lands. Moving it onto the next
  weapon hit (the Rage DLL's hit sink could carry it) would let the dagger's sneak multiplier apply; not done.
- *Darkness alarms enemies:* nothing in its records alerts: the beam `30D2A0` is Silent (`SoundLevel 2`), the impact
  `0xAF1` Silent, the effect has no Hostile flag, the hazard `0xAF2` carries no spell, and the casting sound level is
  Normal (Enderal has no Quiet Casting; a Normal cast alerts within earshot - that may be the whole report, "where it
  lands" being where the caster stood when it rang). Needs an in-game check (cast it from hiding at a distance, then
  from next to an enemy).
- *Early sneaking:* [`StealthTuning`](StealthTuning.md) already addresses the pre-Nightblade levels (tick it, untick
  Stealth Overhaul).

## ZenProphecyRage.dll 1.10.0: a Papyrus native for Whisper (2026-11-15)

Not a Prophecy feature: the Rage DLL is the SKSE plugin already in Patch Collection, so Whisper's aim went into it
instead of a new DLL. `SKSE::GetPapyrusInterface()->Register` binds `ZP_Aim.CameraAim()` (script
`src/Prophecy/Scripts/source/ZP_Aim.psc`, compiled into Prophecy's `Scripts/compiled`, shipped in Patch Collection):
`{ x, y, z, forward x, y, z }` of the render camera (`RE::Main::WorldRootCamera()` translate, the
`PlayerCamera::cameraRoot` world rotation's +Y column), the frame SpellAimTrace measured shots against; empty with no
camera. It runs on the Papyrus VM's thread (not callable from tasklets). Whisper's Soul Cleave flies along it
(see [Whisper](Whisper.md)). Nothing else in the DLL changed. Built, installed, unverified in game.

**2026-11-16, curator: "to confirm: Nightblade 1 dash costs all Darkness."** Darkness DLL **1.4.1**: every dash of
the proc spends `fraction` (1.0, all) of the Darkness whether or not the dash damage is on (1.4.0 only spent when
`damageSpell` was set, so dashes were free); a dash on an empty meter spends nothing and still happens (Triumvirate's
script fires the dash; nothing of ours gates it). The cast still costs the full meter; the kill refund (3 within 8 s)
stays. Texts updated (talent, `335B49`, v3 JSON regenerated). Deployed into Patch Collection. Unverified in game.

**2026-11-16, later: a dash needs a full meter** (curator: "no I don't want this" to dashes on an empty meter; chose
"a dash only happens with 10 Darkness and empties it; no free dashes"). Prophecy already owns the proc `335B4F`: each
of its six effects (the four `TVR_Flash_Script` Blink dashes `335B4B`-`335B4E`, the 0-damage `335B51`, the marker
`381AFB`) now carries `GetGlobalValue ZP_Darkness 0xAEA >= 10` (`NIGHTBLADE['FullOnly']`); the DLL writes the meter
into that global on every change (`Publish`). Below a full meter a power attack under Nightblade is a plain power
attack. **Darkness DLL 1.4.2** (`fullOnly`): a proc hit with less than a full meter spends nothing (logged), a full one
spends it all; the kill refund stays. Texts (talent, `335B49`, v3 JSON) say "A dash needs a full Darkness meter and
spends it". Open: whether the engine still raises the proc's `TESHitEvent` when every effect's condition fails (the
DLL no longer cares), and whether `GetGlobalValue` on a spell's effect is evaluated for a script-cast `Cast(caster,
target)` (vanilla uses effect conditions on script casts, e.g. perk-gated cloak effects, so it should). Deployed into
Patch Collection. Unverified in game.

**2026-11-16, later still: no spell to cast** (curator: "have nightblade activate on a power attack with full
darkness, no cast of the spell"). The talent no longer grants Triumvirate's Nightblade spell `330A43`. Its perk
`0xA73` carries a constant ability **`0xB79`** whose effect **`0xB7A`** is our copy of the 60 s buff `335B49`: the same
`TVR_BlinkStrikes_Script` with its `TVR_Proc` = the owned, full-meter-gated proc `335B4F`, as a `ConstantEffect`
without the buff's keyword (Triumvirate dispels by it), arts, light, sounds, `FXPersist`/`PowerAffectsDuration`. So:
a power attack with 10 Darkness dashes and spends the meter; anything less is a plain power attack; no cast, no
duration. **Darkness DLL 1.5.0** `retiredSpells`: at every load / new game the DLL removes `330A43` from the player
(saves made before today hold it); its cost entry stays in the JSON only to guard a cast before that. Its tome stays
out of the lists (`write_unsold_tomes`). Nightfall still casts Triumvirate's buffs through its own script; if that
includes `330A43`'s buff, a second listener runs for 60 s next to the passive - the proc's conditions and the DLL's
full-meter rule make the second cast a no-op (unverified). Texts: talent, `335B49`, v3 JSON. Not read: the script's
own source (no decompiler on this PC) - it is assumed to register for the power-attack event in `OnEffectStart` and
never to rely on the effect's duration. Deployed into Patch Collection. Unverified in game.

**2026-11-16, the dash's look** (curator: "I still want the effects and sounds to play on dash"). The buff's Rift art
(`TVR_Rift_Art_Buff 2FDF74`, on the player for the buff's 60 s) and its release sound
(`TVR_Shadow_Descriptor_Release 000D66`) left with the spell. **Darkness DLL 1.5.1** plays both on each full-meter
dash: `DashFx` after the spend - `ApplyArtObject` on the player for `dashArtSeconds` 2.0, and the sound through
`BSAudioManager::GetSoundHandle` following the player's 3D (`NIGHTBLADE_DASH_FX`, JSON `dashArt*`/`dashSound*`). The
proc's own Blink arts and hit sounds (`335B4B`-`335B4E`: `TVR_Walk_Hands`, `TVR_Walk_Descriptor_Impact`) never left.
Unverified in game.

**2026-11-16 evening, Kenir's second report: "still unable to sneak attack with the nightblade ability, maybe its
that the tp is too close so you always bump into enemies or the effect put on the enemy. also it still triggers on
normal attacks. not just power."** Both read from the records this time; `TVR_BlinkStrikes_Script` and
`TVR_Flash_Script` were pulled out of Triumvirate's BSA with a 60-line Python BSA reader (`tools.json`'s BSA Browser
and Champollion still point at the missing `C:/Tools`) and their string tables read.

- *The trigger.* The script registers one animation event, `PowerAttack_Start_End`, and casts the proc on it. A grep
  of every `.hkx` in the list found that event in 2,129 clips, among them SIGMA's **first-person light-attack clips**
  (daggers `1hm_attackright/left`, battleaxes) and JellyFish's first-person punches: in first person a light attack
  announces a power attack's start, so a dagger player dashed on every click. Fix in two layers: every effect of the
  proc `335B4F` now also carries `IsPowerAttacking == 1` run on the player (`RunOnType Reference 000014`, next to the
  full-meter global), and **Darkness DLL 1.5.2** refuses the spend when `Actor::IsPowerAttacking()` is false at the
  proc's hit (`Nightblade: proc ... outside a power attack`). The attack data is the light attack's on those clips, so
  both say no.
- *The sneak attack.* All six effects the proc lands on the enemy were flagged **Hostile**: the four Blink dashes
  (`335B4B`-`335B4E`), the 0-damage debuff `335B51` and the short-range debuff `381AFB`. A hostile effect on an unaware
  enemy is a hit: it alerts the enemy at the moment of the cast, which is the power attack's start, and the blade
  arrives a dash later against an aware target, so no sneak multiplier. Prophecy now **owns those six effects**
  (`NIGHTBLADE_PROC_EFFECTS`; Triumvirate's records minus `Hostile`, nothing else changed: `TVR_Flash_Script` with
  `TVR_DistanceInFront -96` / `TVR_Speed 20000`, arts, sounds, conditions kept). The dash lands 96 units from the
  enemy, Kenir's other guess, which is melee range and not changed. Non-hostile spell hits still raise `TESHitEvent`,
  so the DLL's spend, refund and `DashFx` are untouched (`381AFB` is `NoHitEvent` as before).

Generated (`tools/01` → `09` → v3 `01`), DLL built, deployed into Patch Collection once the game closed. Unverified in
game; the Darkness-alarm and early-sneak items above stay open.

## Tester list of 2026-11-20 (AmiableGlobe) and the bald effigies (GreaseLord)

- **Effigies spawn bald** (Veil Wyrm's and Twin Effigies' copies): Shatterveil's `shvl_DecoyBase` has no head parts
  and its DLL gives each effigy the player's face but not the hair. **Rage DLL 1.14.1** (`EffigyHair`): every effigy
  seen once gets the player's hair, facial hair, scars and eyebrows (`ChangeHeadPart` on the shared base, which
  carries the hairline extras too), the player's hair colour, then `DoReset3D`. Log `effigy ...: N head part(s)
  copied`. Unverified.
- **Dark Effigy stacked its armor**: the +250 was a 2 s fire-and-forget spell re-cast on each ally every second, and
  the re-casts stacked. `ZP_Prophecy_DarkEffigy_Armor` is now an **ability** (one instance per actor, ever) that
  `ZP_DarkEffigyEffect` adds while the ally is within the totem's reach and removes when it leaves or the totem
  ends (`DropArmor` in `OnEffectFinish`). Unverified.
- **Consecrate Dead restored no Stamina**: its Magicka effect `0xA33` restores Stamina as a second value, and
  Kittytail's own record has no `SecondActorValueWeight` (engine default 0). `write_holy` sets it to 1. Unverified.
- **Run and Gun still slow while aiming**: the talent only sets the graph's `bPerkQuickShot`; MusketHandling's own
  35-point SpeedMult aim penalty applied on top. MusketHandling 1.6.0 `[Aim] NoPenaltyPerk = Zenderal -
  Prophecy.esp|000818` exempts a player with the perk (the ini ships in Patch Collection). Unverified.
- **Elemental Rounds / Bleeding Shot on pistols**: by design with Hair Trigger ("Elemental Rounds and Bleeding Shot
  work with your pistols too"); the two descriptions now say so.
- **Twister / Bramble Growth do nothing on a direct body hit**: both are Kittytail's "aim at the ground" spells. Their
  effects on the struck actor are a plain 20-damage hit (Twister) and an empty Script-archetype placeholder
  (Bramble); the column / bramble bed is a **hazard spawned by the projectile's impact data** (`_AV_WindImpactSet
  SpawnTornadoHazard 00088B`, `TVR_Toxic_ImpactSet_BrambleGrowth 0F218E`, both listing the skin materials too), and
  the engine spawns impact hazards only on statics and terrain, not on an actor hit. Bramble's Goodberry is on its
  hazard's own effect (`TVR_AddGoodberry_Script`), so it needs the bed. Descriptions now say "aim it at the ground".
  Not changed otherwise.
- **Andrasta's Owl "does not attack"**: by design (curator 2026-11-20): it drains Magicka, no damage.
- **Force of Nature: spells cast free, no light/power attacks with spells equipped**: open. The form is Triumvirate's
  `tvr_wildshape_script` (closed source; the list's Champollion path `C:/Tools` no longer exists), nothing of ours
  touches the hands. Needs the script decompiled or an in-game trace.

## Twin Effigies no longer shock the player (2026-11-20)

evLRise: **"The clones of twin effigies spell from the Sorc tree damage yourself with chain lightning."** The effigies
cast Flow State's chain lightning `0xB02` (Rage DLL `castSpell`, `EffigyTick`: `CastSpellImmediate` from the effigy's
instant caster at its target, blamed on the player). Its explosion `0xB01` carries the vanilla Chain flag, which leaps
the bolt to every actor near the one struck, and the engine only spares the projectile's shooter, the effigy: the
player, the other effigy and followers were fair targets. The effigies now cast their own copy
`ZP_Prophecy_EffigyChainLightning` `0xB86` (`EFFIGY_CHAIN_ID`, a fixed ID after the set counters), the same bolt with
one effect condition: `IsHostileToActor PlayerRef == 1` on the struck actor (CTDA fn 719 in the built esp). A leap onto
the player, an effigy or an ally applies nothing. Flow State's own nova chain `0xB02` is unchanged (the player is its
shooter). Esp, `ZenProphecyRage.json` and the UI JSON deployed into Patch Collection 2026-11-20 16:46 (the game was
running; it takes effect at the next launch). Unverified in game.

## Druidcraft heals again (2026-11-19)

AmiableGlobe, the 2026-11-12 reporter, again: **"Druidcraft now only gives a Goodberry, spawns a random plant but does
not heal you for 20 health."** The berry proves `ZP_DruidcraftHealEffect.OnEffectStart` ran and its corpse check
passed, so the heal line itself failed: since 2026-11-12 the heal effect `0xA96` is flagged Detrimental (a corpse
only accepts hostile effects), and Papyrus's `ActiveMagicEffect.GetMagnitude()` reports a Detrimental effect's
magnitude as a **negative** number [community], so `RestoreActorValue("Health", -20)` restored nothing. The script
now restores `Math.Abs(GetMagnitude())`. Recompiled (`Abs` asserted in the `.pex`) and deployed into Patch
Collection 2026-11-19 23:13. Unverified in game.

## Firearms talents gated on the talent itself (2026-11-17)

Curator, after the graph-flag fix: **"the fire damage perk from Prophecy firearms is still proccing on Bow hits"**,
then **"the talents on Firearms need an 'is musket' or 'is Pistol' condition, that's all."** Ground truth from the
newest Ultra save (`Save76`, parsed with the scratch `ess_prophecy.py`: SE offsets in the file-location table count
from the two length fields before the LZ4 body): the player owns Quick Reload, Elemental Rounds, Bleeding Shot, Run
and Gun, Deadeye, Ricochet Rounds, the whole pistol branch, the Gadgets and the Starling Power Armor, **no Arcane
Archery talent**, and the Arcane Arsenal element global is 0. So the fire on bow hits is Elemental Rounds'
`EnchFireDamageFFContact` effect on the shared gun hit spell `000910`, landing past its `GetEquippedItemType Right
== 12 (PlayerRef)` effect condition. The built esp carries that condition exactly (CTDA fn 597, param 1, run-on 2,
reference 0x14; dumped), and the engine's `GetEquippedItemType` (SCRIPT_FUNCTION entry `.data+0x208A520`, condition
function ID 21677, mapping 14220) returns the right-hand WEAP's animation type, 7 for bows and 12 for crossbow-type
weapons, with no special case. **Why the effect condition let a bow through is still open** (Ordinator gates its own
on-hit effects on the MGEF with run-on Target, and vanilla/SureAI use PlayerRef on aimed talents, so neither pattern
is known-bad); the fix does not depend on the answer:

- **Every Firearms `ApplyCombatHitSpell` entry now carries the gate on the talent itself** (`owner_item_type(12)`
  in `tools/01`, a tab-0 condition `GetEquippedItemType Right == 12`): Elemental Rounds, Bleeding Shot and Deadeye
  (Ordinator's entry, `Priority: 146`) refuse the hit before the spell is applied. Arcane Arsenal, Ice Shot and Send
  a Raven get the same with 7 (bows only), so a musket hit no longer applies the spell for a pure archer either.
- The hit spell's own effect gates (`gate()`, `MUSKET_IN_HAND`, `BOW_IN_HAND`) run on **Target** (= the caster, the
  perk owner), Ordinator's pattern, instead of an explicit PlayerRef. The Ghostblade effect keeps SureAI's PlayerRef
  conditions. CTDA dump of the rebuilt esp: run-on 1, reference 0.
- Pistols are already their own gate: the DLL casts the Hair Trigger hit spell only after `PistolShot()` finds the
  Flintlock shot keyword on the hit's enchantment, and no bow carries it (checked the whole `src/` tree).

Esp + `ZenProphecyUI.json` deployed into Patch Collection 2026-11-17 00:48. Unverified in game. If fire still lands
on a bow after this, the perk-entry condition is being evaluated against something other than the shooter's right
hand, and the next step is a Rage DLL trace of both hand slots at each ranged hit event.

## Glory's Stamina talents traced (2026-11-20)

Curator: **"I'm almost certain none of the Glory 'stamina regen' Surrounded talents work."** Static read: Surrounded
(perk `0x93A` -> ability `0x93B`, Script effect `0x93C`, `ZP_SurroundedEffect`) and Second Wind (`ZP_SecondWindEffect`)
are built like every other Prophecy perk ability (PerkAbilityEffect, the same shape EGO's class perks use through
Enderal's own AddPerk), the deployed `.pex` matched the repo, the search is the one Argent Verdict's Smite verified in
game (`FindAllReferencesOfFormType(..., 62, ...)`), and the Papyrus log carried no error from either. Nothing in the
records says why they would not run, and nothing proves they do: neither script logged anything, and the numbers
(2 Stamina a second; 20 Stamina a hit at half Health or less) are small against EGO's Stamina costs. Both scripts now
log to the Papyrus log as `[ZP Surrounded]` (ability start; every second it pays, with Stamina before/after; every 10th
tick in combat below the threshold) and `[ZP Second Wind]` (ability start; each paid hit). Surrounded's update also
re-acquires its target if the saved reference is empty. Recompiled and deployed into Patch Collection 2026-11-20 21:07.
Next: the curator's Papyrus log after a fight with 3+ enemies, plus the Active Effects list (both effects show there,
neither is HideInUI). If the start line never appears, the ability is not on the player and the fault is the perk's
grant; if it pays and the curator still feels nothing, it is a balance question.

**Second Wind keeps poison off Stamina (same evening, curator: "have Surrounded also stop poison effecting
stamina", then "add the poison stamina immunity to Second wind instead of Surrounded").** Papyrus cannot do it (PO3's `GetActiveEffects` returns base effects, nothing dispels a potion's active
effect, and an instant Damage Stamina has already landed by the time a script sees it), and no perk entry point filters
an incoming spell by the actor value it damages, so it lives in **ZenProphecyRage.dll 1.15.0**: `ModifyActorValue`
(vfunc 0x20) of `ValueModifierEffect`, `DualValueModifierEffect` and `PeakValueModifierEffect` (Ravage; each class has
its own vtable copy of the slot) is hooked, and while the player holds Second Wind's perk `0x917` (`poisonStaminaImmunity`
in `ZenProphecyRage.json`; it named Surrounded `0x93A` for the 1.15.0 build, moved by 1.15.1 the same evening) any effect whose base effect is resisted by `PoisonResist` is skipped whole for `Stamina`,
`StaminaRate` and `StaminaRateMult`: start, every update and the restore at the finish, so a duration poison neither
drains nor later refunds. Health and other values of the same poison are untouched. Logged once per active effect
(`Poison immunity: poison effect '...' kept off the player's Stamina`). Second Wind's card and effect description end in
"Poison never drains your Stamina." Esp, DLL and both JSONs deployed into Patch Collection 2026-11-20 21:25 (1.15.0) and
23:10 (1.15.1). Unverified in game.

**Surrounded pays from the DLL's tick (1.15.1, same evening, curator: "make surrounded regen the stamina immediately
instead of when the regen decay is ready").** The ability's Papyrus `OnUpdate` restored 2 Stamina once a second on
Papyrus's own clock, which in a crowded fight (the only time the talent applies) runs late and bunches. Now
`SurroundedTick` in `ZenProphecyRage.dll`, on the main thread every 250 ms, checks perk `0x93A` + `IsInCombat` + at least
`minEnemies` living actors hostile to the player within `radius` (from `ProcessLists::highActorHandles`, stops counting
at the threshold) and calls `ActorValueOwner::RestoreActorValue(kStamina, perSecond x dt)` straight into the damage pool,
so the bar moves at once and keeps moving between the engine's regen ticks; `surrounded` block in `ZenProphecyRage.json`
(perk, radius 400, minEnemies 3, perSecond 2). Logged on each change (`Surrounded: paying / stopped ...: Stamina N`).
`ZP_SurroundedEffect` now only traces the ability's start and end (its `OnUpdate` is empty for saves that still hold a
pending update; its properties stay). If the curator meant the engine's post-use regen delay itself, that is untouched:
the restore does not wait for it. Unverified in game.

## ZenProphecyRage.dll 1.13.0: Firearms' graph flags (2026-11-16)

Curator, late evening: **"Firearms perks are working on Bows, stop this."** Every Firearms record is gated on item type
12 (`MUSKET_IN_HAND` / `MUSKET_TAB_COND`: Deadeye's entries, the gun hit spell's effects, Quick Reload's own
ability), and the pistol branch keys on the Flintlock shot keyword, so the records were not the leak. The two perks
that work through the **animation graph** were: Quick Reload sets `bPerkQuickdraw` (the graph's fast bow draw and
fast crossbow reload) and Run and Gun sets `bPerkQuickShot` (full speed while aiming), both through
`SetBooleanGraphVariable` perk entries carrying the item-type 12 condition on their owner tab.

Disassembly of SkyrimSE 1.7.104 (capstone + the format-5 Address Library; scratch `find_ep54.py` / `dis_func.py`):
`BGSEntryPoint::HandleEntryPoint` (ID 23526) has 114 call sites, and **exactly one passes entry point 54**
(`kSetBooleanGraphVariable`): function **37982** at `+0x227`, the actor's animation-graph initialisation, which seeds
the graph's other variables first (via the shared variable-name table 11437 and SetGraphVariable
Bool/Float/Int 63607-63609) and is itself called only from the PlayerCharacter override 40756 (both vtable entries,
no other callers). So the entry point's conditions are evaluated **once, when the actor's 3D and graph are
created**: a musket in the right hand at load left both flags on, and every bow drawn afterwards drew and aimed with
the Firearms perks; a bow at load left Quick Reload off until the next load. Enderal's own Rapid Shot `069CD5` (no
condition) and Ranger `069CD4` (`IsSneaking == 0`, evaluated the same way) set the same flags.

**ZenProphecyRage.dll 1.13.0 owns the flags** (`graphFlags` in `ZenProphecyRage.json`, from `GRAPH_FLAGS` in
`tools/01`): every 250 ms tick, for each flag, unless the player has Enderal's perk for it (then the engine's value
stands, Rapid Shot and Ranger are meant for bows), flag = our perk AND a crossbow-type `TESObjectWEAP` in the right
hand (`IsCrossbow()`: Ordo's muskets). Read first (`GetGraphVariableBool`), written only on a change, each write
logged (`Firearms: bPerkQuickdraw 1 -> 0 (musket in hand: false)`), so the active graph is corrected within a tick
after a weapon swap, a learn, a respec or a first/third-person switch. The perk entries keep their condition (correct
at graph init, harmless). Records unchanged (tree hash identical after the rerun); DLL + JSON deployed into Patch
Collection. Unverified in game. Steady Aim (+10 Marksman) still helps bows: Marksman is the skill of muskets and
bows alike, and that stat talent is not a Firearms mechanic.

## ZenProphecyRage.dll 1.11.0: a ground ray for Caldera (2026-11-16)

Again not a Prophecy feature: Caldera's eruption (curator: "make sure the Volcano spawns on the ground, sometimes it
spawns waist height") needs the ground under an enemy whose position may be a ragdoll's. `ZP_Aim.GroundBelow(akRef,
afUp, afDown)` (declared in `ZP_Aim.psc`, recompiled) casts one `bhkPickData` ray straight down from `afUp` above the
reference's position to `afDown` below, in its cell's `bhkWorld` under the world's read lock (the VM thread calls it),
on collision layer 42 `kPathPick` (`L_PATHINGPICK`: per the COLL records it meets static, anim static, terrain,
ground, trees, water, collision boxes, invisible walls and the transparent layers, never biped, character
controller, props or clutter; `L_DROPPINGPICK` would hit actors), and returns `[z]` of the first hit, empty with no
hit or no world (None when the DLL is missing). Nothing else in the DLL changed. Built and deployed into Patch
Collection with `ZP_Aim.pex`; unverified in game (Caldera's `[ZP Caldera eruption]` log line shows the ground found).

**1.12.0 (the same evening)**, after the curator's "make the fissures spawn on the ground sometimes they float up"
(the log: a dead goblin's ray stopped 20 units above the body). `CastGround` stops only on layers `kUnidentified`,
`kStatic`, `kAnimStatic`, `kTerrain`, `kGround` (`hkpCollidable::GetCollisionLayer` of the hit) and restarts 0.5 below
any other hit (trees, water, invisible walls, collision boxes, debris, the transparent layers; at most 8 times);
`GroundBelow` returns `[z, layer]` and logs every call (the hit's reference and base FormIDs, the layers passed
through). New `ZP_Aim.LayOnGround(akRef, afRadius, afLift)`: queued as an SKSE task (main thread): `CastGround` at the
reference's 3D centre and on two rings of 8 (0.45 and 0.9 of `afRadius`, each from as high as a 40-degree slope
reaches), a least-squares plane (`z = p0 + p1 x + p2 y`, Gauss-Jordan), refitted without points more than 24 units
off it (needs 5), tilt capped at 35 degrees; the 3D root's `local.rotate` becomes Rodrigues(up to the normal) times
its own (the spin kept), `local.translate.z` moves the centre to `afLift` above the plane, `data.location.z` follows,
then `NiAVObject::Update`. No Euler angles: Papyrus `SetAngle`'s axis order and signs were not needed. Each fit is
logged. Built clean, deployed; unverified in game. The same evening Caldera dropped the cracked field for small
volcanoes, so nothing calls `LayOnGround` any more; it stays in the DLL (no rebuild) for the next flat effect that
must lie on a slope. `GroundBelow` now also finds the ground under each small volcano.

## 2026-11-19: the armor sets' counters and tier III (Rage DLL 1.14.0, Darkness DLL 1.6.0)

The curator's ten Prophecy armor sets ([`ProphecySets`](ProphecySets.md)) count their worn pieces into globals that
live **here**: `ZP_SetCount_<Tree>` `0xB7B–0xB85` (Faith, Firearms, Gadgets, Shadow, MartialArts, Glory, Rage,
Druidic, ArcaneArchery, Sorcery, Necromancy, in that order; `write_set_counters`). They are fixed IDs, read by ID in
both DLLs and `ZP_ClockworkTurretEffect`: **never move them**. The generator now asserts its sequential allocation
ends at or below `0xB7B` and reports **next free `0xB86`**.

Each set's last tier (4 pieces worn, 3 for the Dust Pit Brawler: `SET_FULL_PIECES`) strengthens its tree's talents,
gated on `GetGlobalValue ZP_SetCount_<Tree>` (`set_cond`, `set_gate`, `set_bonus_effects`):

- Smite `000A66`: 15% chance without the set, 30% with it (two exclusive effects).
- Consecrate Dead's heal `000A41`: +15 Health / Mana-Stamina (+50%).
- Iron Fist `00081F`: a second entry, +5% of Stamina (`IRON_FIST_SET`).
- Arcane Arsenal on the gun hit spell `000910`: each element +5 (+50%).
- Andrasta's Owl strike `000985`: the drain effect twice.
- ~~Blink Step `000E52:Shatterveil.esp`: free with the Eclipse set~~: removed 2026-12-11 (curator: "remove the blink
  step"; the set raises a Spell Ward on Bladestaff casts instead, ProphecySets' `ZPS_EclipseWardEffect`).
- Utility Droid heal `0009AF`: twice.
- `ZP_ClockworkTurretEffect` (recompiled): `NextWait()` = `ShootRate × 0.8` with the Starling Tinker set.
- `ZenProphecyRage.dll` **1.14.0** (`SET_DLL`, JSON `sets`): Rage gain + 0.2 a hit carried as a fraction
  (`RageGain`, curator: "Rage builds 20% faster"), Ricochet + 20, Invoker every 5th unarmed hit.
- `ZenProphecyDarkness.dll` **1.6.0** (JSON `set`): the fill timer and Draining Shroud ticks ×1.5 (`SetGather`).
- `ZP_WillingSacrificeEffect` (recompiled 2026-11-29, when Necromancy got its set, the Deathbinder): blast damage
  × 1.5 (`SetBonusMult`) while `ZP_SetCount_Necromancy` (`0xB85`, `GetFormFromFile`) ≥ 4. Deployed into Patch
  Collection (backup `E:/Zenderal-backups/2026-11-29-prophecy-sets-swap/`); unverified in game.

The talents' own descriptions are unchanged; the set pieces' tier text names the bonus. Built, round-tripped
(formatting differences only) and deployed into Patch Collection with both DLLs, both JSONs and the turret `.pex`
(backup `E:/Zenderal-backups/2026-11-19-prophecy-set-tieins/`). The v3 menu layout was rerun: no change.
Unverified in game.

## 2026-12-08: Rage without a hit, Smite's sunder

- **Rage DLL 1.16.0** (curator: "I want the Rage combos to also trigger without requiring a hit ... as long as I have the
  Rage"): the graph hook that reads a power attack's direction now also arms a whiff: `whiffDelay` (JSON, 0.45 s) after the
  start, `WhiffTick` (the 20 ms task thread) calls `FireActions` at the actor under the crosshair (`CrosshairPickData`),
  else the player's combat target, else with no target (the spell leaves along the swing). `g_swingFired` keeps a later hit
  from firing the same swing again (`swingWindow` alone did not cover a slow two-hander's hit), a light attack started
  since disarms it, a hit that lands first disarms it. Log lines carry `hit` / `whiff` and the target. Unverified.
- **Smite's sunder** (curator: "add to Smites, Reduce enemy armor by 50% and magic resistance by 25% when they hit
  enemies"): `write_smite_sunder` (tools/01, before `write_smite_empowered`, so Relentless's copies inherit it) appends a
  10 s script effect to the pillar hazard's spell (`0xB92`, Touch) and the beams' spell (`0xB93`, Aimed):
  `ZP_SmiteSunderEffect` halves the target's `DamageResist` and takes 25 `MagicResist` on start, gives both back on
  finish; each names the other (`Other`) so a target under pillar and beam is cut once. The faith3 card says so. Next
  free ID `0xB94`. Deployed into Patch Collection 15:35 (esp, pex, v3 JSON). Unverified.

### 2026-12-08: the meters and the casting bar hide with Ultimate Immersion Toggle

The curator: "also make the Casting bar, Rage and Shadow meter also hide with Ultimate Immersion Toggle". The toggle is
a Papyrus script (`Luca_HideUIConfigMenu`) that sets `_root._alpha` 0 / 100 on the menus it names (HUD Menu, TrueHUD,
the STB widgets...); our meters are their own menus (`ZenProphecyRageMeter`, `ZenProphecyDarknessMeter`) it never heard
of. Rage DLL **1.16.1** and Darkness DLL **1.6.1**: `HudHidden()` reads HUD Menu's `_root._alpha` each tick (as
CastingBarAE does) and the meter view is `SetVisible(!paused && !HudHidden())`. The casting bar in the list is upstream
**Casting Bar 4.0.0** (Nexus 80455, closed source; our 3.0 fork `src/CastingBarAE` with its own `HideWithHUD` is not
deployed - Patch Collection sits above the Casting Bar mod, whose DLL wins), which registers three slot menus
`CastingBar_Left/Center/Right` (strings in its DLL); the Rage DLL mirrors the HUD's alpha onto those (and `CastingBar`)
on each change and once a second while hidden, exactly the toggle's own mechanism. Unverified in game.

### Rage DLL 1.17.0 (2026-12-08): per-side action spells

A power attack start records the strafe side (`g_paSide`: DMK `DirecionalCycleMoveset` 7 = left, 3 = right, diagonals
6/8 left, 2/4 right; without DMK the stick's x past the dead zone; cleared per start). An action's JSON may carry
`spellsLeft` / `spellsRight` (strings = the pack's IDs, objects = `{ "plugin", "id" }`), cast after its `spells` for
that side; the right set stands in when the side is unknown. Used by Bloodletter's one-stroke blood VFX
(RageEffectsRecolor). 1.16.2's `explosion` action field stays, unused since Heavenfall's fissure was reverted.

### Rage DLL 1.18.0 (2026-12-08): brief target arts / shaders

An action's `targetArts` (`{plugin, id, duration, facePlayer}`) and `targetShaders` (`{plugin, id, duration}`) are
applied on the struck enemy (`TESObjectREFR::ApplyArtObject` / `ApplyEffectShader`, the player as the facing ref when
`facePlayer`) for `duration` seconds; a whiff has no target and applies nothing. Soulrender's dark-blood soul trap
(RageEffectsRecolor) is the first user.

### Rage DLL 1.19.0: critical hit chance cap (2026-12-08)

Curator: "is there a Cap to Crit chance? lets cap it to 75% in total". The engine has none: the crit roll in
`HitData::Populate` (ID 44016, 1.7.104, disassembled) is `rand() % 1000 < int(chance x 10)`, so anything at 100+ always
crits, and perk bonuses (`CalculateMyCriticalHitChance`: EGO, Prophecy, Perk Overhaul, sets...) simply add. The chance is
built as ID 26441 (the `CritChance` AV part) -> `HandleEntryPoint(1, attacker, weapon, target, &chance)` ->
`HandleEntryPoint(0x11 ModEnemyCriticalHitChance, target, weapon, attacker, &chance)` -> x10 -> the roll. The DLL replaces
the second call (ID 44016 +0x2CB, a 5-byte call to ID 23526, both checked at install, else the cap is skipped with an
error line) by a thunk that forwards the five arguments and then clamps `chance` to `critCap.max` (JSON, 75). A detour of
the variadic `HandleEntryPoint` itself would lose the stack arguments of other entry points. The player's hit is exempt
while any `critCap.exemptGlobals` global is >= 1: the Owl Bow's `CritReady 00081A` (its 5th shot adds +100 for a
guaranteed crit). NPCs are capped too. Log: `Crit cap: ... hooked` at load, `capped at 75%` at data load. Unverified in
game.

### Rage DLL 1.20.0: reflect (2026-12-08 evening)

JSON `reflect.perk` ({plugin, id}): an actor holding it takes no weapon hit and no hostile magic Health loss; each is
dealt to the attacker / caster instead (`DamageActorValue`). Weapon hits in the ID 38586 hit-processing detour (now
installed when either the Orbit Ward effect or the reflect perk is configured), magic in the ModifyActorValue vtable hook.
Built for the Fog Wood's Irlanda (`ZFW_LB_ReflectAll 004317:Zenderal - Fog Wood.esp`). Logs `Reflect: ... dealt to the
attacker` at most once a second. Unverified in game.

### Rage DLL 1.21.0: effigies keep their hair under a hidden helmet (2026-12-09)

Curator: "Twin effigies clones are bald if you are hiding helmet". Helmet Toggle 2 hides headgear through Dynamic
Armor Variants: the helmet stays equipped, DAV swaps its slots 30/31 for a blank ARMO (`Helmet Toggle 2.esp|844`, no
model) and forces the player's head parts shown (`overrideHead: showAll` in its `Helmet Toggle 2.json`). Shatterveil
dresses each effigy in what the player wears, so the effigy gets the blank armor: it covers the hair slot, draws
nothing, and no DAV variant tells the effigy's head to show - bald. `EffigyHeadgear`: every worn head/hair-slot armor
on an effigy whose addons have no model for its sex is unequipped (`ActorEquipManager::UnequipObject`, silent) when
the effigy is first seen (with 1.14.1's hair copy, one `DoReset3D`) and on every later tick, in case Shatterveil
dresses it again. A visible helmet stays, as on the player. Log `effigy ...: hidden headgear ... taken off`.
Unverified in game.

### Falling Star's smoke cloud (2026-12-09, `tools/10`)

Curator: "Falling star spell seems to have changed its effects and now drops a giant black cloud of smoke". Nothing of
ours changed the spell: Prophecy's overrides of Stardust `000815` / `00080A` only rename and reprice it (diffed against
`reference/mods/ConstellationMagic`), the Unresolved References Cleanup copies of the `_SS_*FX` effects only drop the
missing `MAGProjectileStormVar`, no plugin in `src/` touches the impact chain (`00080F` -> `000800` -> explosion
`000838`), and no loose file in the list shadows any file of `Supernova.bsa` (every mesh/texture/sound path compared).
The cloud is the mod's own: `Supernova\NukeSmallExpA.nif` has two `SmokeParticles` systems (fxsmokepuffanim04 on the
gradNukeC / gradreanimate palettes - a nuke's mushroom cloud) beside the fireball, glow and sparks; Bottled Shaders
2.0 (installed 2026-12-06) draws them far darker than the alpha's ENB did. `tools/10-falling-star-no-smoke.py`
writes our copy of the mesh with both smoke systems detached (the Rage-blood `detach` pattern: blocks kept,
nothing points at them) into Patch Collection at the mesh's own path; fireball, glow and sparks untouched. Delete
the file to get the mod's cloud back. Needs a game restart to show. Unverified in game.

### Twin Effigies fight with spells, never fists (2026-12-10)

Curator: "stop the effigies from using hand to hand combat and give them full spell priority". Shatterveil's decoy base
`shvl_DecoyBase 000F01` has no combat style and no spells, and its DLL dresses each effigy in the player's weapons only,
so a caster's or an unarmed player's effigies boxed between the Rage DLL's 6 s chain-lightning casts. Prophecy now
overrides the base (`write_effigy_ai`, `EFFIGY_AI_FIRST_ID`): `CombatStyle` = `ZP_Prophecy_EffigyMagicStyle 0xB94`
(Enderal's Phasmalist mage style with the melee, unarmed, ranged and staff equipment scores at 0 and magic at 10,
offensive 1.0, no Dueling) and `ActorEffect` = the effigy bolt `ZP_Prophecy_EffigyChainLightning 0xB86` (ManualCostCalc,
no base cost, lands only on actors hostile to the player), so the combat AI itself casts the bolt and never closes to
punch; the DLL's own cast loop (`EffigyTick`, every 6 s) is unchanged, so the bolts come more often than before. A weapon
the player holds is still copied onto the effigy, but the style never scores it. Next free ID `0xB95`. Regenerated,
esp + `ZenProphecyUI.json` deployed into Patch Collection. Unverified in game.

### The Arcane Bladestaff (2026-12-10)

Sorcery's main talents move onto the Dragon Age Staff Moveset: records `0xB95-0xB9C` (`BLADESTAFF` in `tools/01`: keyword, staff WEAP on Shepiao's mesh by path, first-person STAT, attunement global, attune lesser power + script `ZP_AttuneBladestaffEffect`, hidden no-Stamina perk). The overlay and ini live in `src/SorceryBladestaff/`; see [`SorceryBladestaff.md`](SorceryBladestaff.md). Same day the Sorcery tree was rewritten round it: root `sor11` Arcane Bladestaff `0xB9D`, attunements `sor12`-`sor15` `0xB9E`-`0xBA1` (`SORC_LATE_NODES`, allocated after the staff's records; the old nodes keep their IDs through `SORC_FROZEN_ORDER`), the v3 layout hand-placed as a staff. Later that day the staff became Pretty Enderal Armory's Staff of Ice Spikes (by path) and TK Dodge starts with the attuned staff got Shatter Step `0xBA2`-`0xBA4` (Rage DLL 1.22.0 `bladestaffDodge`); the world mesh is our Prn-WeaponBack copy. Next free ID `0xBA5`.


## 2026-12-11: the Gadget Battery

Curator's rework of the Gadgets tree: one **Battery Charge** pays for every gadget, with its own HUD gauge. Every gadget
needs a **full** battery and **spends its cost the moment it is used**; the battery starts recharging at once, from
empty in 3 minutes, so it is full again before a droid's or the armor's 5 minutes are up. Each gadget lasts its own
time: the droid and the armor come apart when it is up, timed by the battery script; the turret and Smokescreen end
with their own effects. (The first build, deployed 15:46, drained the cost over the uptime and recharged only after
it; curator: "the charge mechanic should start as soon as you use a skill", and chose "spend at once" over keeping the
drain with the recharge running beside it.) It replaced every old cost: the droid's Spare Parts (10, first one
free), the armor's rebuild (30 Spare Parts) and 5-minute cooldown, the Clockwork Turret item (recipe now `NEVER`, the
gift retired) and Smokescreen's once a day (now a lesser power).

| Gadget | Cost | Uptime |
|---|---|---|
| Explosive Tripwire | 25% at once | until tripped (at most 5 wires; a sixth replaces the oldest - **my addition**) |
| Smokescreen | 50% at once | 30 s (cloud), 10 s invisibility as before |
| Clockwork Turret | 100% at once | 30 s |
| Utility Droid | 100% at once | 5 min, then it comes apart |
| Starling Power Armor | 100% at once | 5 min, pilot or ally at will; then it comes apart |

An early end (droid or armor destroyed, armor dismissed) ends its uptime; the charge is not touched. The armor's power
refunds the cost if the armor could not be placed (`Refund`).

**Records** (`tools/01`, fixed block `GADGET_BATTERY_RECORDS` after the Bladestaff sparks, `0xBCF-0xBDD`; next free
`0xBDE`): quest `ZP_GadgetBatteryQuest 0xBCF` (StartGameEnabled, player alias with `SKI_PlayerLoadGameAlias`), global
`ZP_GadgetBattery 0xBD0` (0-100), three gates `0xBD1-0xBD3` and three deploy spells `0xBD4-0xBD6`, Juggernaut ability /
cloak / cloak damage `0xBD7-0xBD9`, Silent ability / invisibility `0xBDA-0xBDB`, perks `gad8` `0xBDC` and `gad9` `0xBDD`.
Numbers: `BATTERY`, `GADGET_IDS`, `DROID_VARIANT`, `TRIPWIRE_PLACE_SECONDS`; `check_battery_scripts` asserts the ones the
scripts hold themselves (recharge, wire cap, IDs).

**How the gate works.** Tripwire, Smokescreen and Turret keep Ordinator's effects, moved off the power onto a deploy
spell (`write_gadget_battery`, after the power sounds and the smoke's invisibility are appended). The power keeps one
instant effect, `ZP_GadgetGateEffect`, which calls `ZP_GadgetBattery.TryUse` and on a full battery `Cast`s the deploy
spell. A relay and not a condition, because the engine re-checks a running effect's conditions (the Bleeding Shot /
Wrath trap): a battery condition on the turret's effect would switch it off the moment its cost was spent. The turret's gate
keeps the "room in front" condition (`GetVATSFrontAreaFree >= 48`) so a blocked cast spends nothing; its blocked
message stays on the power; the "no turret item" fail effect is off the power and the item conditions are off the
effects (`TURRET_ITEM_COND`).

**Scripts.** `ZP_GadgetBattery` (extends `SKI_WidgetBase`; one script, because Papyrus sends `OnUpdate` to every script
on a quest): 0.5 s tick that always recharges, `TryUse` (spend at once, start the droid's or armor's uptime) /
`Refund` / `EndUptime` / `IsOut` / `SecondsLeft` / `RegisterWire`, the droid and armor teardown when their uptime runs
out (`TimeUp`: "winds down and comes apart"), an orphan check every 5 s (a droid or armor out with no uptime running -
one from before the battery, or from the drain build - gets a fresh 5 minutes; an uptime whose gadget is gone ends),
and the gauge (HUD copy plus a TrueHUD copy, the fever gauge's pattern). Wires:
`ZP_TripwireSpawner` / `ZP_TripwireWire` replace Ordinator's spawner and wire scripts (`SCRIPT_SWAP`): Ordinator deleted
the wire when the 120 s effect ended and, on a trip, dispelled the power from the player, which took **every** wire.
Droid: `ZP_UtilityDroidPowerEffect` asks the battery (recall stays free), placer refund gone. Armor:
`ZP_CenturionPowerEffect` asks the battery (refunds it if the placing fails); `ZP_CenturionActor` sets the ride to
what is left of the uptime (+2 s, so its end climbs the player out first) and ends the uptime on death / dismiss;
`ZP_CenturionRideOn` warns 15 s before the end and, when the ride ends because the uptime ran out, deletes the companion
instead of re-enabling it;
cooldown global `0xB6C` = 0. `ZP_ClockworkTurretEffect` no longer takes or returns the turret item.

**The droid's two talents (pick one).** `gad8` **Juggernaut Chassis** (names are mine): three times the size (curator,
later that afternoon; twice until then), 3x Health,
+150 armor (`AbResistDamage`), 50% shock resistance (`AbResistShock`), and in combat the Storm Atronach's shock cloak
(`AbAtronachCloakShock` copy) with the player's Lightning Cloak look, at the atronach's own numbers (cloak 12.5,
damage 12 on `crShockDamageConcAimed`); its damage spell carries `IsHostileToActor player`, so it never hurts the player or their allies.
**Shock Nova and chain lightning** (curator, same afternoon: "Juggernaut chassis can Shock nova and chain lightning"; the
intervals are mine, `DROID_VARIANT`): in combat it places Flow State's Shock Nova explosion `0x93D` on itself every 10 s
while an enemy is within 300, and every 6 s throws Twin Effigies' chain lightning `0xB86` at its combat target within
2000 (`JuggernautFight`). Both records only harm actors hostile to the player and deal `FLOW_NOVA['Damage']` 40 (asserted
as `ShockDamage`, the card's number). The bolt is a `RemoteCast` from an `FXEmptyActivator` marker kept 40 x scale above
the droid and deleted with the effect, blamed on the droid (an actor source fires along its facing, the Clockwork
Thunder lesson). The variant is now recognised by its ability (`HasSpell`), not its scale, so a droid built at 2x on the
first build grows to 3x on the next tick. `gad9`
**Silent Mender**: an ability holding the `Invisibility` actor value (a value modifier, so no attack or activation
breaks it as with the archetype), Aggression and Assistance 0, any combat stopped each tick, no stagger pulses, heals
twice as much (a second `RestoreActorValue`). `ZP_UtilityDroidEffect.ApplyVariant` applies and undoes them each tick
(Respec can switch them on a living droid); the talents are looked up by ID when the running effect predates the
properties. The menu refuses a talent whose rival is learned: `RIVALS` -> `Rival` Int[] on quest `0x807` and the power
effect `0x806` (passed by `ZP_ProphecyMenu.SetRivals` after `Refresh`, so existing saves get it), B612 card titles say
"Not chosen"; v3 layout JSON `excludes`, ZenProphecyUI **1.2.0** draws the node locked with "You chose X instead". No
thumbnails for the two yet (the B612 card and the v3 node show none). The turret's gift keeps its slot as perk index
`-1` (`giftDone` is saved by position); v2's Sanctum script would read `Perks[-1]` there if v2 were rebuilt (logs an
error, gives nothing).

**The gauge.** `src/Prophecy/widget/batterycharge.as` -> `assets/interface/exported/widgets/zenderal/batterycharge.swf`
(`tools/11-build-battery-widget.py`, FFDec; `tools/12-preview-battery-widget.py` for a Ruffle page): the fever gauge's
dark disc, frame ring and diamond tips; four 25% cells filling clockwise from the top, steel cyan while charging,
bright pulsing cyan when full (a flash as it fills); a spent cost eases the arc down and it charges again (the amber
"draining" state 2 is still in the movie but no longer sent); a lightning bolt inside an eight-tooth cog (curator,
17:14 the same day; a battery holding a bolt until then: `drawGlyph`, `W.COG`; checked in Ruffle beside the fever
gauge, brass while charging, cyan when full; SWF deployed alone, backup `E:/Zenderal-backups/2026-12-11-battery-cog-icon/`). It always
sits just right of the Arcane Fever gauge (curator, 16:00 the same day; until then it took the fever gauge's slot
whenever that one was hidden): the fever gauge's clip is read wherever it is placed, shown or hidden, and if it is not
found its slot is worked out from the bars with the fever gauge's own layout numbers; same radius, same line, tip to tip
the same gap the fever gauge keeps from the bars (`pairGapK` 0.10 x the bar block's height). It shows only once a
Gadgets power is learned. Looked at in Ruffle (charging, draining) and on a mock TrueHUD page with the real fever gauge
loaded beside it (fever shown, hidden, unloaded: the battery stayed at the same x); not in game.

Regenerated (`tools/01`, then v3 `tools/01-build-layout.py`), 13 scripts compiled, DLL and SWF built; the plugin
round-trips with formatting differences only and differs from the live one only in these records. Deployed into Patch
Collection 15:46 (esp, 13 `.pex`, ZenProphecyUI DLL + JSON, the gauge SWF; backup
`E:/Zenderal-backups/2026-12-11-gadget-battery/`, whose README lists the added files); the placement fix (SWF +
`ZP_GadgetBattery.pex`, docstring only) at 16:00. **Spend at once + the Juggernaut's 3x, nova and chain lightning**
deployed 16:36: esp (differs from the live one only in the battery's gates/texts, the droid ability's properties, the
runout message and the gadget cards), 7 `.pex` (`ZP_GadgetBattery`, `ZP_GadgetGateEffect`, the three `ZP_Centurion*`,
both `ZP_UtilityDroid*`), ZenProphecyUI JSON and the SWF (preview now cycles full -> 100/50/25% spent -> charging);
backup `E:/Zenderal-backups/2026-12-11-gadget-battery-spend-at-once/`. **Unverified in game.**

**The armor's melee, same afternoon** (curator: "increase the melee damage it does by 100% it feels too weak currently
for a capstone", "add melee shockwaves similar to the martial arts tree"; `CENTURION_MELEE`):
- **Damage x2.** Every attack's `DamageMult` on the armor race `0xB4E` is doubled in `write_centurion` (light 1 -> 2,
  power 1.5 -> 3, bash 0.75 -> 1.5; 11 attacks, asserted). The player piloting it and the companion both fight on that
  race, so both hit twice as hard. The race's `UnarmedDamage` 100 is untouched.
- **Shockwave.** Every melee blow an actor of the armor race lands, piloted or as an ally, casts
  `ZP_Centurion_Shockwave 0xBDE` from that actor at the enemy struck, at most once per 0.5 s per armor
  (`ZenProphecyRage.dll` **1.41.0**, `ArmorShockwave` on the hit sink; JSON `centurion.race` / `shockwave` /
  `swingSeconds`). The spell is Hissing Dragon's lightning cone (spell `0x873` as written that run, its effect `0x874`:
  shock damage to Health and Magicka in a cone in front, the Ordinator cone projectile), at 40 (mine, the armor's
  nova/chain number) and with `IsHostileToActor PlayerRef` on the effect, so the companion's cone never hits the player
  or their allies. Spell hits (nova, chain, the shockwave itself) are not blows (`IsMeleeWeapon`), so nothing loops.
  The companion's cone leaves along its facing (an actor source), which is where it swings. Not the player's chosen
  Hissing Dragon element: always lightning, the armor's theme.
- Card text says both. Next free ID `0xBDF`. Deployed 16:43 (esp, Rage DLL 1.41.0 + JSON, ZenProphecyUI JSON); backup
  `E:/Zenderal-backups/2026-12-11-starling-armor-melee/`. **Unverified in game**, including whether `CastSpellImmediate`
  from an NPC launches the cone (Hissing Dragon has only ever been cast from the player).

**Lightning charges the battery.** A kill within 3 s of the player's lightning hit adds 5% (curator, later 2026-12-11;
Rage DLL **1.42.0**, `LIGHTNING_KILL`). The curator's game log of that evening shows it working (20 kills, +5% each, less when the battery was nearly full).
Since 2026-12-26 every lightning **hit** adds 1% too (curator: "lets have Lightning damage hits also charge a small % of
battery"; Rage DLL **1.43.0**, `LIGHTNING_HIT`, JSON `batteryCharge.perHit` / `hitGap` / `streamGap`; the numbers are mine):
- Lightning = a spell, enchantment or enchanted weapon with an effect resisted by Shock, and every form of Clockwork
  Thunder's plugin (`IsLightning`, the kill rule's own test).
- Each enemy struck counts, so a chain over four enemies is 4%. One enemy counts once per 0.25 s (an enchanted weapon's
  blow and its enchantment arrive as two hit events), and once a second for a channelled spell (`IsStream`).
- Not counted: corpses, the player's companions and summons (no filling it by zapping your own droid), and lightning the
  droid, the companion armor or the effigies throw themselves. The piloted armor's lightning is the player's, so it counts.
- A killing hit gives both (6%). Hits show no message, only the gauge moves; the log has a `lightning hit on` line each.
- The hit and death events come in on several threads, so both books now sit behind `g_lightningLock`. The listed
  Clockwork Thunder rifle form never resolved in 1.42.0 (`LookupForm<TESForm>` matches no form type); it does now, though
  the plugin entry had covered it all along.

Deployed 2026-12-26 13:41: esp (differs from the live one only in Explosive Tripwire's text), Rage DLL + JSON, ZenProphecyUI
JSON, `ZP_GadgetBattery.pex` (docstring only); backup `E:/Zenderal-backups/2026-12-26-lightning-hit-charge/`. The hit charge
works: the curator's session the same afternoon logged 107 lightning hits charging it.

**Allies never fight each other** (curator 2026-12-26: "the utility droid and power armor started fighting each other. stop
this from happening to any allied creatures"; Rage DLL **1.44.0**, `AllyTick`; faction `ZP_PlayerAllies 0xBF3`, JSON
`allies.faction`; next free ID `0xBF4`).
- **Cause.** The log has it: the armor was fighting Tyr, and at 14:29:07 a blow landed on the Juggernaut droid beside it, then
  three more by 14:29:29. Droid, armor and Legion are only in `PlayerFaction`, which has no reaction to itself, so two of them
  are neutral strangers and one stray hit starts a fight (the Fog Wood hordes' lesson).
- **Fix, for everyone on the player's side**: teammates (Enderal's companions, droid, armor, Legion, spiderlings, wisp, owl),
  actors commanded by the player or by a teammate (summons, raised dead), and Twin Effigies. Every 250 ms each living one in
  high process joins `ZP_PlayerAllies` (Ally to itself) and gets the *ignore friendly hits* flag (record flag bit 20; the
  game's `GetIgnoreFriendlyHits` reads exactly that bit, disassembled), the pair `_00E_Func_SetNPCAsCompanion` and the Fog Wood
  use. Anyone whose combat target is another ally is taken out of combat (at most once a second), which also ends a fight in a
  save made during one. Someone who stops being an ally leaves the faction and loses the flag. Fights with the player are untouched.
- **No damage either** (curator, same day, asked whether stray blows should still hurt: "No damage"; Rage DLL **1.45.0**, JSON
  `allies.noDamage`): `AllyOnAlly` in the hit detour (ID 38586) zeroes a blow or arrow of one ally on another, and the
  value-modifier hook drops a spell's plain Health damage between them (Detrimental, not Recover: skipping one half of a
  drain or an ending fortify would leave the other half). Not covered: the player's own hits on allies, lightning and other
  spells blamed on the player (effigy casts), absorb effects, stagger. Log: `allies: 'A' hit 'B' with ...: N -> 0`, once a
  second at most. Deployed 14:46 (DLL + JSON; the esp is unchanged); backup `E:/Zenderal-backups/2026-12-26-allies-no-damage/`.
- **Existing mods looked at first:** No Follower Attack Collision NG (Nexus 77641) skips teammates' weapon hits but not magic,
  and also stops the player hitting guards; Horde (175589) protects only its own followers.
- Log lines: `allies: ... joined`, `... stopped fighting ...`, `... left the player's side`. `REL` IDs 37686 / 37688 and the
  `StopCombat` vfunc `0xE5` checked in the 1.7.104 exe. The DLL's version constant had stayed at 1.42.0 through 1.43.0 (its log
  said so); it is right again.

Deployed 2026-12-26 14:42: esp (differs from the live one only by the faction), Rage DLL + JSON; backup
`E:/Zenderal-backups/2026-12-26-allies-never-fight/`. **Unverified in game.**

**Landmines and Cryo Grenade strip a resistance, and are thrown** (curator 2026-12-26: "have Landmines strip Magic resistance
by 50% for 120seconds", "have cryo grenades strip lightning resistance by 25%", "can we add a first and third person throw
animation for them?"; `SUNDER` + `write_gadget_sunder` in tools/01, `tools/14-build-throw-anims.py`; records `0xBF4-0xBF6`,
next free ID was `0xBF7`).
- **Strips.** `ZP_Prophecy_Landmine_Sunder` `0xBF5` (ValueModifier on ResistMagic, Hostile + Recover + Detrimental, hostile to
  the player only: Whisper's Soul Rupture shape) on spell `0xBF4`, which `ZP_LandmineScript.Detonate` casts beside the bleed on
  everyone the blast catches: -50 for 120 s. `ZP_Prophecy_CryoGrenade_Sunder` `0xBF6` (ResistShock) is a third effect of the
  grenade's freeze spell `0xBF1`, so everyone the frost touches, frozen or not, loses 25 for 120 s (no duration was asked for;
  the mine's was taken). Talent, gate and card texts name both. The grenade's gate text had still said "On a full Gadget
  Battery" from the first build: fixed to 25%.
- **Throws, build 2** (2026-12-26 evening, curator after the first test: "I don't see any throw animation", "it needs to be done
  even with a weapon in hand"). **Verified in game the same evening** (curator: "throw looks good"; 11 throws in the log, both
  gadgets, both views, all left-handed: clips 7133 / 7135, overlay on True). The right hand is untested.
  - *Why build 1 showed nothing.* It replaced the 12 shout clips a lesser power plays (inhale = wind-up, exhale = release).
    Read in the live graphs: the inhale is cut off the moment the key is let go, so a tap skips the wind-up; the exhale starts
    already past it; and while moving, `MT_ShoutLocomotionBlend` gives the spine, clavicles and arms half their weight against
    the run (first person too). A crossbow-type weapon adds an additive offset on top. The power itself worked (5 grenades in
    the Papyrus log), OAR's condition was right.
  - *The overlay.* Offset Movement Animation (GPMA, Helmet Toggle 2's requirement, enabled in the list) is already baked into
    both 0_master graphs: event `OffsetGPMA` from any state -> state 1233, arm by `iGPMAOffsetType` (1 right, 2 left), the clip by
    OAR on `iGPMAAnimationType`. Third person: spine, neck, head and that arm at full weight; first person: the arm from the
    clavicle down. Legs, the other arm and its weapon keep playing. `OffsetGPMAStop` blends back over 0.5 s; the clips carry it
    as an annotation at 0.80 s, the script sends it again as a backstop. No Pandora run. Helmet Toggle uses values 1-12, ours are
    7000 + 100 x left hand + 10 x hip turn + view.
  - *The key press.* `ZenProphecyRage.dll` 1.46.0 keeps `shoutStart` from the graph when the equipped power is one of the two
    (JSON `throw.powers`) and casts the power itself: the gate effect runs, `ZP_GadgetBattery.TryUse` pays, `ZP_GadgetThrow.Run`
    plays the overlay and casts the Deploy spell 0.4 s in. In the air, climbing, mounted, seated or with Helmet Toggle's own
    animation running it is thrown without the animation (the log says why). **In that test this never ran**: no `pressed` line
    for any of the 11 throws, so the power reached its gate some other way and the overlay simply played on top. Cause open
    (`shoutStart` not sent, or not through this virtual); harmless, but if the release feels late, start here.
  - *The hand* (`ZP_GadgetThrow.LeftHand`): with a weapon, staff or gun in the right hand the left throws; a bow (held in the
    left), spells, fists or sheathed weapons = the right. With both hands full the left throws, weapon and all.
  - *The clips* (`tools/14`, 30 of them). The overlay blends bone-local, and the list's sword stances turn the hips 60-85 degrees
    to the right, so one clip would throw off to the side: nine third-person clips per hand, one per hip turn against the
    crosshair (`THROW` in tools/01), the spine twisted back at most 80 degrees. The 1P Spine2 the arms hang off sits in six
    places over the list's 188 first-person idles: six first-person clips per hand. `ZP_Aim.ThrowVariant` measures both as the
    throw starts (thigh joints against the camera; Spine2 against `Camera1st`) and logs its pick.
  - *Logs for the next test:* `ZenProphecyRage.log` `throw: ... pressed` and `throw: left hand, third person, hips -83 -> -85 ...
    clip 7112`; Papyrus `[ZP Throw] Cryo Grenade: clip 7112, overlay on True`.
  - Nothing is in the hand: the mine or grenade appears as the projectile at the release.
  - Replaced files: `E:/Zenderal-backups/2026-12-26-throw-overlay/`.
- **The landmine's damage scales with level** (2026-12-26 night, curator: "landmine still seems pretty weak", "its damage needs
  scaling up"). It dealt the tripwire's flat 40 at every level plus the bleed's 50 over 5 s. EGO's NPCs (own level, class weights,
  offsets; estimate) have a median Health of ~80 at levels 1-9, ~200 at 10-19, ~440 at 20-29, ~530 at 30-39, ~925 at 40-49, so at
  the tester's level 31 a mine took 8%. Now 40 + 6 per player level (`MINES['DamagePerLevel']`): 100 at 10, 226 at 31, 340 at 50;
  with the bleed about half an ordinary enemy of the player's level. The per-level part is spell `0xBF7` / effect `0xBF8`
  (untyped Health damage like the blast, A Willing Sacrifice's shape), cast by the player on each enemy caught, its magnitude set
  by the script (`SetNthEffectMagnitude`); the explosion `0x913` stays at 40 because the tripwire shares it. Log: `[ZP Landmine]
  <name> level N: Health a -> b, damage d`. The formula is Claude's, not the curator's. **Next free ID `0xBF9`.** Unverified in game. Replaced
  files: `E:/Zenderal-backups/2026-12-26-landmine-damage/`.
- **The Explosive Tripwire and the Cryo Grenade scale too** (same night, curator: "Scale both"). Tripwire: the mine's formula and
  its spell `0xBF7`, cast by `ZP_TripwireBlastEffect` on every enemy within 300 of whoever tripped the wire, on top of the shared
  explosion's 40. Cryo Grenade: 25 + 3 frost damage per level (`CRYO['FrostPerLevel']`: 55 at 10, 118 at 31, 175 at 50), half the
  mine's rate because it also freezes and shatters; `ZP_CryoBurstScript` sets the first effect of the freeze spell `0xBF1`, so
  frost resistance and the frost effect's double Stamina drain apply to the scaled number. No new records. Logs: `[ZP Tripwire]`
  and `[ZP Cryo Grenade] <name> level N: Health a -> b`. The rates are Claude's. Unverified in game. Replaced files:
  `E:/Zenderal-backups/2026-12-26-tripwire-cryo-damage/`.
- **The Cryo Grenade is a primer** (an hour later, curator: "should not do much damage, only freeze "lesser" enemies (never
  bosses) ... it also should prime enemies by reducing armor and lightning resistance"). The test log had shown why: 118 frost at
  level 31 killed the level 5 goblins (50-73 Health) before the freeze meant anything. Now:
  - The frost is a flat 25 again (`CRYO['FrostDamage']`; the per-level code is gone from `ZP_CryoBurstScript`).
  - `ZP_CryoFreezeEffect` also refuses `ActorTypeBoss 090CA9`. Ice Shot's rule (no higher than the player's level, not Unique) let
    bosses through: **67 of the 91 `ActorTypeBoss` NPCs are not flagged Unique**, 30 of them level 31 or lower (Princess Aisolon,
    Bodumir, Adila...). Ice Shot (`ZP_IceShotFreezeEffect`) and
    Snowveil (`ZP_OwlBowFreezeEffect`) got the same check later that night.
  - Everyone the frost touches, bosses included, also loses half its armor for the same 120 s as the 25 Shock Resistance:
    `ZP_CryoSunderEffect` on the existing effect `0xBF6` (Smite's half; waits 0.3 s so a second grenade measures the full armor
    again; gives back exactly what it took). No new IDs. Half and 120 s are Claude's numbers.
  - Logs `[ZP Cryo Grenade]`: `Health a -> b`, `armor a -> b, shock resistance n`, `is no lesser enemy (boss True): not frozen`.
    Unverified in game. Replaced files: `E:/Zenderal-backups/2026-12-26-cryo-primer/`.
- **The Cryo Grenade's core is ice** (2026-12-27, curator: "red core needs to change to an icey looking one"). The December core was
  the centurion dynamo's with a blue emissive, but the game multiplies a lighting shader's emissive by the diffuse, and that
  diffuse is red: a tint can never turn it blue. `tools/13` now generates it: a faceted chunk of ice with 11 crystals growing
  out of it (260 triangles, flat shaded, none within 0.35 units of the gyro's rings), a glow-map shader (type 2) and our own tileable
  `textures\Zenderal\Prophecy\CryoIce.dds` / `_n` / `_g` (procedural, no third-party art). Straight fracture lines on purpose: the
  first render's jagged glowing cracks read as lightning. Mesh and textures go into Patch Collection only (not committed);
  `--out <folder>` makes a test build. Unverified in game. Replaced files: `E:/Zenderal-backups/2026-12-27-cryo-ice-core/`.
- Deployed 2026-12-26 ~15:10: esp, `ZP_LandmineScript.pex`, ZenProphecyUI JSON, the OAR mod. Unverified in game.

**Druidic rework: the Aspects and Full Moon** (curator 2026-12-26: "Have the Triumvirate Ravens, Snakes, Snow leopard and a
Bear passively come to the players aid when fighting in the radius of totems. Ravens target ranged enemies, Snakes attack
humanoids and animals, Snow leopard melee enemies, Bear Attacks melee enemies. The player has to be in the radius of a Totem,
have each of these be Talent nodes you pick 'Aspect of the Bear' etc. Keep the Wolf pack nodes, have a new capstone called
Full Moon, which summons 3 Werewolves to fight for you. Make it have its own cooldown."; `write_aspects` in tools/01,
`ZP_AspectEffect`, `ZP_FullMoonEffect`; fixed block `0xBF9-0xC1B`, **next free ID `0xC1C`**).
- **Tree.** Four Aspects off the totems: Aspect of the Raven (`dru11`, off Water Totem), Aspect of the Serpent (`dru12`, off
  Tree Totem), Aspect of the Snow Leopard (`dru13`) and Aspect of the Bear (`dru14`, both off Earth Totem). Full Moon (`dru15`)
  is the capstone: parents Heart of the Grove (vst6, the W2 stat talent: level 30 comes from it) and Wolf Pack. Force of
  Nature stays as a talent but hangs off Bramble Growth now (parents `['dru3']`): the capstone rule is "the talent after W2",
  and that had to become Full Moon. The Hunt and Wolf Pack are untouched. The v3 constellation: Full Moon at the top of the
  oak, Force of Nature left of the crown, the Aspects round its right, Wolf Pack's line to the moon routed round the left.
- **An Aspect** is a constant ability the perk grants (`ZP_AspectEffect`, poll 1 s): while the player is in combat and one of
  their standing totems (`ZP_Prophecy_Aspect_Totems` = Triumvirate's three totem actors; totems are summons, so they are in
  PO3's commanded list) is within `ASPECT['Radius']` 512 units, and no living commanded actor of the Aspect's race exists, it
  casts the Aspect's summon spell on the player (a scripted cast ignores the summon limit, The Hunt's lesson; a 4 s guard
  against a second call while the portal plays). Every poll each creature is pointed (`StartCombat`) at the enemy its rule
  prefers among PO3 `GetCombatTargets(player)`: ravens an enemy with a bow, staff/pistol, spell or crossbow/musket in a hand;
  snakes an `ActorTypeNPC` or `ActorTypeAnimal`; leopard and bear anyone else (up close). Nearest wins ties; any enemy when
  none fits. The creatures last `ASPECT['Seconds']` 45 and are called again while the fight goes on by the totem. Two ravens,
  two rattlesnakes, one leopard, one bear. The raven/snake/leopard effects are Force of Nature's familiar copies again (the
  transform is `tame_summon_effect` now); the bear is `ZP_Prophecy_Aspect_BrownBear 0xC11`: EGO's Brown Bear `11C3BC` made
  Summonable (CreatureFaction + Creature__SummonableFaction only, levelled 16-45 with the player, no EP script, no loot) on
  Triumvirate's Call Gray Wolf effect with the Association swapped.
- **Full Moon** is a shout talent like the other power shouts (`FULL_MOON_SHOUT` through `convert_powers_to_shouts`, which
  takes an `entries` list now; Word `0xC18`, Shout `0xC19`, its own cooldown spell `0xC1A`/`0xC1B` of `FULL_MOON['Cooldown']`
  300 s; no fever). `ZP_FullMoonEffect` (Legion of the Damned's pattern): refuses on the cooldown effect, casts the cooldown,
  ends the old pack, plays The Hunt's howl, places `FULL_MOON['Count']` 3 werewolves 160 units out in a 40-degree fan with the
  Legion's portal art, teammates in PlayerFaction following the player, each at 200 + 10 x level Health; their own ability
  (`ZP_LegionSkeletonEffect` on `ZP_Prophecy_FullMoon_Current`, 60 s) ends them. The werewolf `0xC14` is the Fog Wood's record
  shape: Enderal's Snow Wolf (`reference/base-2.1.4.4`) with every wolf field replaced by Skyrim's `WerewolfBeastRace`,
  `csWerewolf`, `EncClassWerewolf`, `CrWerewolfVoice`, `AbWerewolf`; levelled 20-60.
- The block crosses `0xC00`, where Prophecy v2's sanctum records start (`src/ProphecyV2`, dormant since 2026-10-25, its own
  committed YAML): v2's block must move before any v2 rebuild.
- Deployed 2026-12-26 22:44 into Patch Collection (esp 421,820 bytes, `ZP_AspectEffect.pex`, `ZP_FullMoonEffect.pex`,
  ZenProphecyUI JSON); backup `E:/Zenderal-backups/2026-12-26-druid-aspects/`. Unverified in game. To check: a totem's
  summons show in the commanded list (else the Aspects never fire; the log has `[ZP Aspect] <name>: called`), the targeting
  reads right, three werewolves follow and fight (log `[ZP Full Moon]`), the Full Moon word is taught on an existing save.

- **2026-12-27 (curator, first test: "The animals don't aggro / attack / move", "all spawn on every totem ... instead of
  them only spawning depending on the totem", "seems its just the Ravens that are mainly the problem").** One totem per
  Aspect: the Tree Totem calls the ravens, the Water Totem the serpents, the Earth Totem the snow leopard and the bear
  (`ASPECT_TOTEM`; FLSTs `ZP_Prophecy_Aspect_{Water,Tree,Earth}Totem 0xC29–0xC2B`, each Aspect's `TotemBases` its own;
  the shared `0xC00` list stays written, unused; node texts name the totem; next free Prophecy ID `0xC2C`). The standing
  creatures: `Direct` called `StartCombat` on every creature whose combat target was not the pick, every second - a
  combat restart each poll, so they stood (for the ravens this was not the cause: see the next entry). A creature is now sent at the
  pick only when it is not in combat at all, or its target differs and `RedirectSeconds` 6 have passed since it was
  last sent (stamp in its `Variable08`, real time); each send is logged `[ZP Aspect] <name>: sent at <enemy>`.
  Unverified in game.
- **Totem hand art (2026-12-27 01:36; curator: "change the equipped spell effect visual for the totems so swirling
  leaves around the hands ... currently they look like standard conjuration")**: `tools/15-build-totem-leaf-hands.py`
  builds `meshes\Zenderal\Prophecy\TotemLeafHands.nif` from Triumvirate's Verdant hand art (its BSA's
  `Verdant_Art_Hands.nif`, LE: the vanilla restoration hand glow in Triumvirate's green with one tumbling particle cloud):
  the cloud's smoke sprite becomes a single aspen leaf (`textures\Zenderal\Prophecy\TotemLeaf.dds`, 128 x 128
  uncompressed with mips, the fullest cell of the list's winning 8 x 8 `FXAspenLeafAnim` flipbook - Rudy HQ's), drawn in
  its own colours (SLSF1 Greyscale-to-palette off, emissive white). ARTO `ZP_Prophecy_TotemLeafHands 0xC2C`; the three
  owned totem effects carry it as `CastingArt` with Triumvirate's green `TVR_Verdant_Light_Hand 19124F` as
  `CastingLight`. Both files go straight into Patch Collection (not committed; `*\zenderal\prophecy\*` is already in
  PGPatcher's blocklist). Next free Prophecy ID `0xC2D`. Unverified in game: the leaf count, size and the green glow
  cloud round it may want tuning (the mesh's emitter/scale blocks, or dropping the `lightRays` shapes).
- **The ravens fly by script (2026-12-27 02:15; curator: "the ravens don't move still, try applying the same logic and tech
  as you did with Andrastas owl").** The log showed them called, in combat and aimed at an enemy, and standing: Triumvirate's
  raven creature never moves on its own in Enderal. The owl, on the same race, only moves because `ZP_RavenBrainEffect` flies
  it. That script could not be reused as it is (it deletes birds without its own `Variable08` mark, which the Aspect uses as a
  time stamp, and it restores Mana, leaves after 10 s and turns the bird into a ghost). So:
  - `ZP_Prophecy_Aspect_Raven 0xC2D` = our copy of the raven (same race, look, voice, strike) carrying the ability `0xC2E` /
    effect `0xC2F` with **`ZP_AspectRavenFlightEffect`**: the owl's flight (`TranslateTo` at 900 units/s, poll 0.5 s, still
    within 180 units of the enemy), to 70 units beside the enemy and 110 above its feet. Two ravens take one flank each (lower
    FormID left), so they neither overlap nor hang in the player's line of fire. No fight = behind one shoulder; 3000 units
    behind = moved to the player.
  - Strikes: PO3 `OnWeaponHit` counts the raven's own hits. In reach with none landed for 3 s, it plays its swing and its race's
    own strike spell (`163919` Go for the Eyes!) is applied with `DoCombatSpellApply` (not asked for; a safety net, since
    whether this creature's own strikes land while flown was never checked).
  - Force of Nature's raven (`0xA9A`) summons the same copy: `tame_summon_effect` re-points every Call Raven effect.
  - `ZP_AspectEffect` checks that the enemy still lives right before `StartCombat` (it logged "Actor is dead").
  - Log: `[ZP Raven] ... flies / after <enemy> at <n> units / landed its own strike / strikes (own hits n, helped n)`.
- **Totem hand art, build 2 (same time; curator, with a screenshot: "doesn't look like swirling leafs around the hands, use
  actual leafs").** Build 1's cloud shader tiles its texture 2 x 2 (made for the smoke sheet), so each card showed cut-up
  repeats of the leaf, few and large, inside the bright glow ball. `tools/15` now hides the ball, rays, haze and cloud, keeps
  the soft glow at 30%, and adds 21 leaves (creased, curled sheets, 3.4-4.8 units) in three slightly tilted rings that turn
  round the hand's own axis (the magic node's Z runs wrist to fingertips, the hand lies at y +3.4; both skeletons measured),
  each leaf tumbling as it goes. Leaves are cut from the game's own textures **by path**: the lone ivy leaf of
  `farmhouse\ivy01.dds` (same spot in Bethesda's, Skyrim 202X's and Mari's Flora's) and the first leaf of
  `effects\FXAspenLeafAnim.dds`, two green to one gold. `TotemLeaf.dds` is gone from Patch Collection. Spin controllers sit on
  NiNodes only: the game converts this LE mesh's shapes at load. Rendered on a real hand mesh from three sides before
  deploying. Tuning: `RINGS`, `PER_RING`, `SIZE`, `GLOW_KEEP`, the brightness in `IVY` / `ASPEN`.
- Both unverified in game. Replaced files: `E:/Zenderal-backups/2026-12-27-raven-flight-leaf-hands/`.
- **Entangle (2026-12-27, curator: "Vines slow your enemies. Have vines wrap around enemies, slowing them by 25% for 5
  seconds")**: talent `dru16` off Bramble Growth, records `0xC30`-`0xC3F` (`write_entangle`; numbers in `ENTANGLE`). A passive
  (our reading, no trigger was named): the perk's constant ability runs `ZP_EntangleEffect`, which hears the player's weapon
  hits and spells through PO3 (no combat-hit-spell slot taken) and casts one of four vine spells on the enemy. An enemy already
  held (keyword `ZP_Entangled 0xC33`) is left alone until the vines fall; a spell counts only on an enemy in combat, so clouds
  and cloaks do not give the player away. The slow is Sting's venom's shape (Peak Value Modifier on `SpeedMult`, Recover, the
  keyword as its Association so two never add up).
  - **Vines** (`tools/16-build-entangle-vines.py` -> `EntangleS/M/W/L.nif`, Patch Collection only): nothing in the list or the
    game wraps an actor, so the mesh is ours, its textures the game's own by path (the vine strip of `DA13TendrilVines01.dds`,
    the ivy leaf of the totem hands). Vanilla's hit-art behaviour `Magic\BeginLoopEnd.hkx`: `mBegin` grows each vine in four
    pieces from the ground, `mLoop` tightens the coil, `mEnd` draws it back in. Rendered on a body before deploying.
  - **A hit art hangs at the feet unless it is tagged** `NiStringsExtraData "NamedNode&MagicEffectsNode"`: vanilla's body arts
    carry it (hence their bounds of -99..119 round the middle of the body); SummonTargetFX and these vines do not.
  - The size is picked from the enemy's bounds (S rats, M people, W low and wide, L over 180 tall); each cast logs
    `[ZP Entangle] <name> <tall> tall, <wide> wide: <spell>, held at once <bool>`. If the remote cast did not take after 0.25 s,
    the spell is applied as a hit's (`DoCombatSpellApply`).
  - Unverified in game. Next free Prophecy ID **`0xC40`**. Replaced files: `E:/Zenderal-backups/2026-12-27-entangle/`.
- **Totem hand art, build 3 (2026-12-27, curator: "the leafs are static ... I want them swirling around with a faint gust of
  wind, is there not an existing template", "smaller than what we have currently")**: build 2's leaves never turned (recording
  02:32:43). **No casting art of the game's moves a node with a lone `NiTransformController`** (all 82 hand and cast meshes
  read; the only lone ones sit in Karstaag's torch): the moving nodes are targets of the root's
  `NiMultiTargetTransformController`, have a track in every `NiControllerSequence`, a name in the object palette, and node flag
  `0x80`. `tools/15` now starts from Dragonborn's Whirlwind Cloak hands (`dlc2fxwhirlwindcloakhandeffects01.nif`, behaviour
  `Magic\CastingBasic.hkx`) and writes those tracks for 26 leaves (1.45-2.25 units, were 3.4-4.8; 10 climb from wrist to
  fingertips) and 6 bent wind streaks (`DarkSwirlStripParts.dds` by path, their alpha swelling on a copy of the template's own
  alpha controller). Every path repeats once a "turn", so idle, charge (speeds up, draws in), ready and cast (throws the leaves
  outward, new ones gather) join without a jump. The template's cloud rings and vapour ball are hidden: they swallowed the hand.
  - Mesh only, no record changed. Unverified in game. Replaced mesh + old tool: `E:/Zenderal-backups/2026-12-27-swirling-leaf-hands/`.
- **Twister split in two + Aspect of the Cat (2026-12-27 16:49, curator: "Change Aspect of the Snow leopard to 'Aspect of the
  Cat'"; "split Twister into 2 nodes: 1) Twister fires several small Twisters in a cone outward from the caster, knocking
  back enemies and dealing physical damage. 2) Tornado is 1 Single Large Twister that moves / tracks targets, dealing damage
  and knocking them up (can fire elemental spells to empower the Twister with Frost, Shock or Fire)")**. Block
  `TORNADO_RECORDS` `0xC40-0xC56` right after Entangle (`write_tornado`, `DRUID_LATE_NODES_5`); next free `0xC57`.
  - **Twister** (`dru8`, 53 Mana, Self): `ZP_TwisterCastEffect` RemoteCasts the gust spell `0xC43` from five FXEmptyActivator
    pairs fanned 14 degrees apart round the crosshair's heading (`ZP_Aim.CameraAim`; 90 units out, past RemoteCastAimFix's
    64), Whisper's Soul Cleave pattern: each gust is a Cone projectile `0xC46` on `meshes\Zenderal\Prophecy\TornadoGust.nif`
    (`tools/17`: Aero's `TornadoHazard.nif` at root scale 0.12, its six world-space particle systems hidden, the funnel's
    2.67 s fade-in cut to 0.15 s; into Patch Collection, not committed) that passes through every actor on its way: 25
    physical damage (`DamageResist`, NoRecast over 1 s) and `ZP_TwisterGustEffect`'s `PushActorAway` from the player
    (force 3; `ActorTypeBoss` only takes the damage).
  - **Tornado** (`dru17`, new node off Twister, 97 Mana, Self, 12 s): `ZP_TornadoEffect` on the player places ACTI `0xC49`
    (Aero's hazard mesh itself at ref scale 0.6) 300 units out on the ground (`ZP_Aim.GroundBelow`) and every 0.5 s
    `TranslateTo`s it at the nearest living hostile within 2500 (350 u/s), casts `0xC4A` (12 physical, `TargetActor`, no
    projectile: the Entangle pattern, so the kill is the player's) at every hostile within 190, and every 3 s throws those
    that are not bosses (`PushActorAway` from the tornado + an upward havok impulse of 90: Seismic Stomp's launch).
    **Empowerment**: the player's casts are heard as animation events (`BeginCastRight/Left`, `MRh/MLh_SpellFire_Event`); a
    spell carrying `MagicDamageFire/Frost/Shock` on an effect, cast while facing the tornado (35 degrees, 3000 units),
    switches the strike spell to `0xC4C` / `0xC4F` / `0xC51` (+12 fire + a 4/s x 4 s burn; +12 frost + the vanilla 30 % x 4 s
    slow `0B729F`; +12 shock + 12 Magicka) and puts a light of the colour on it (`0xC54-0xC56`). No projectile hit test: the
    hazard mesh's only collision is two 1-unit trigger boxes. Aero's mesh fades itself out from 9.6 s (its own keys), so
    12 s. The old Twister (Aero's `00086F`) is retired off saves by the Darkness DLL's `retiredSpells`; `RepairPowers` gives
    saves that hold `dru8` the new spell. Logs `[ZP Twister]` / `[ZP Tornado]`.
  - `dru13` is **Aspect of the Cat** (the creature stays Triumvirate's snow leopard). v3 layout: `dru17` at (0, 3.3) on the
    trunk. All unverified in game; knobs in `TWISTER_CONE` / `TORNADO`. **17:25 (curator: both say they were added but are
    not in the magic menu)**: their cast effects `0xC42` / `0xC48` carried `HideInUI` and no school, and the magic menu lists
    a spell by its effects' school and leaves out one whose only effect is hidden; now `MagicSkill: Destruction`
    (Elementalism) without the flag. Rule: a castable spell's own effect never takes `HideInUI`.
  - **Entangle slows 50 % since 2026-12-27 evening** (curator: 25 % "didn't seem to do anything"); `ENTANGLE['Slow']`. **And
    poisons: 3 a second for 6 s** (`ENTANGLE['Poison']`; MGEF `0xC57` `ZP_Prophecy_Entangle_Poison`, PoisonResist, the
    chaurus poison hit shader, appended to `TORNADO_RECORDS` because the Entangle block is closed) on all four vine spells;
    Unverified.
  - **17:35-17:55 (curator: "the Tornado has no sound, the Twisters are too dark and also have weird sound design. the hand
    art should be like the totem spells, there's no casting sound either")**: both cast effects carry the totems' leaf hands
    `0xC2C`, Triumvirate's green hand light and the Water Totem effect's draw / charge / ready sounds; `tools/17` brightens
    the gust funnel's sheets (`BRIGHTEN`: emissive multiple x3.5 on Tornado/TornadoIn, x2-2.5 on the edges, x4 on the
    outer flame, x1.6 on the back smoke - the hazard's sheets are near-black clouds the big smoke used to back); the gust
    projectile lost Aero's storm loop (five at once); **the curator's five severe-twister wind clips** (`Music\Zenderal
    Voiced\Zen FX\Twister & Tornado`, converted by `tools/07` into Patch Collection as `ZP_TwisterWind1-5.wav`, not
    committed) are SNDR `0xC58` (one at random, each cast's Release sound) and `0xC59` (`Loop: EnvelopeFast`, the tornado
    activator's `LoopingSound`; Aero's `StormLPMSD` shape; clip 1 until 18:35, then the curator's 40 s
    `MA_Beison_Winter_Heavy_Wind_in_Forest_3` as `ZP_TornadoWindLoop.wav`, "use this for the Tornado sound as it persists"). Unverified.
  - **18:05-18:15 (curator: "make twister just 1 (smaller than what we have now) twister" + "add a third spell that adds a
    storm cloud in the air above the player with large enough radius for lightning to strike from it on enemies that are
    within range of it")**: `TWISTER_CONE['Gusts'] = 1`, `tools/17` `GUST_SCALE 0.12 -> 0.08`, texts rewritten. **Storm Cloud**
    = node `dru18` (perk `0xC5A`, off Tornado, v3 at `(0, 3.5)`; the trunk now Twister 1.9 / Tornado 2.7 / Storm Cloud 3.5),
    `STORM_COST` 124, Self FF `0xC5B` + script MGEF `0xC5C` (`ZP_StormCloudEffect`, totem hands + sounds, Destruction 100):
    places ACTI `0xC5D` (**Storm Call's `Magic\StormHazard.nif`**, the shout's sky-wide cloud, sheets ~600-900 units up, ref
    scale `STORM['Scale']` 0.3, `LoopingSound` Alduin's storm ambience `101014`) on the player, plays its `mBegin` / `mLoop` /
    `mEnd` sequences, `TranslateTo`s it after the player each 0.5 s, and every `Every` 1.5 s RemoteCasts bolt spell `0xC5E`
    (Aimed, effect `0xC5F` = `ShockDamageBoltStormAimed 0E4CB6`'s shape with Storm Call's beam projectile `0E4CB5` + impact
    explosion `0EAFE3`; `Bolt` 35 shock + half as Mana) from a marker 900 units above one random living hostile within
    `Radius` 1800, flashing the shock LIGH `0xC56` there. 20 s. Next free `0xC60`.
  - **18:25 (curator: "Storm cloud doesn't put a cloud above the players head spanning outward")**: the log showed the
    script placing the cloud and landing 5 bolts, so the cloud was there but invisible: `StormHazard.nif`'s sheets rest at
    emissive alpha 0 / 0.01 and reach 0.75 only through the `mBegin` sequence, which the engine's hazard spawner drives and
    `PlaceAtMe` + `PlayAnimation` does not. **Rule: a hazard/FX mesh whose shaders start at alpha 0 needs its loop alpha baked
    before a script can place it.** New `tools/18-build-storm-cloud-mesh.py` bakes each sheet's `mLoop` alpha into its
    shader and writes `meshes\Zenderal\Prophecy\StormCloud.nif` into Patch Collection (not committed); the activator points
    at it, `STORM['Scale']` 0.3 -> 0.45 (sheets ~1000 up, ~3000 wide), the finish tail 4.2 -> 0.5 s. Deployed 17:53. Unverified.
  - **18:40**: Storm Cloud's Release sound is SNDR `0xC60` (`ZP_Prophecy_StormThunderSound`, the curator's 11 s
    `MA_Readsounds_Thunder_5` converted by `tools/07` as `ZP_StormThunder.wav`, "use this for the storm cloud after
    casting") instead of the twister wind; draw / charge / ready stay the totems'. Deployed 18:03.
  - **18:45-19:10 (curator: "a Channel spell called Gust that channel streams of wind and rocks, dealing physical damage
    with a chance to stagger every 5 seconds, balance the damage alongside a novice channel spell like Flames"; "use a
    similar wind effect to that used on the Druid spell hand art"; the wind-and-whoosh clip "mix this sound to the channel
    Gust spell")**: node `dru19` **Gust** (perk `0xC61`, off the tree's first node; **Twister now hangs off Gust**, so the
    trunk reads Gust 1.4 / Twister 2.1 / Tornado 2.8 / Storm Cloud 3.5 in v3). Spell `0xC62`: Concentration Aimed,
    `GUST_COST` 8 Mana/s, 0.75 s charge, on EGO's novice `_01E_FlameBite` (8 Mana/s, 4.6 fire/s): damage MGEF `0xC63`
    (`GUST['Damage']` 5 Health/s vs `DamageResist`, Flames' taper, totem hands + draw sound, ConcentrationCastLoop = SNDR
    `0xC66` = the curator's `ZP_GustWind.wav` via `tools/07`, `Loop: EnvelopeFast`) + stagger MGEF `0xC64`
    (`ZP_GustStaggerEffect`, NoRecast so it rides the target while the stream holds: every 5 s a 50% roll, non-boss,
    `staggerStart` at 0.5). PROJ `0xC65` = `SprigganConcProjectile`'s shape (Flame type, speed 1000, range 900, no light)
    on **`tools/19`'s `Zenderal\Prophecy\GustProjectile.nif`**: the spriggan spray with its three gradients swapped (leaves
    -> `gradsprigganorange`, vapour tube + glow -> `graddirt`) and its add-on nodes 77 (green mist) -> 19 / 21 / 19
    (Unrelenting Force's `MPSPushDirtDebris01` rocks and `MPSPushDust01` dust, spawning along the stream). Next free
    `0xC67`. Deployed 18:11. Unverified.
  - **19:15-19:30 (curator, five reports: Entangle's slow "doesn't seem to actually apply"; "no swirling gust of wind on
    the Gust ability"; Storm Cloud "still does not have any visuals above the players head ... should be right above the
    players head, not in the sky"; "no noise for firing the twister and tornado spells"; Gust's sound "comes and goes";
    "make a new wind effect for Twister ... a swirling twist of wind instead of the Tornado cone")**:
    - **Entangle**: the vine MGEFs were `PeakValueMod` on `SpeedMult`, which the engine never feels until the actor's speed is
      recomputed (Enderal's own `FrostSlowFix` nudges `InventoryWeight` for exactly this). Now Script archetype with
      `ZP_EntangleSlowEffect` (ModAV SpeedMult -Slow / +Slow with the nudge). **Rule: a SpeedMult effect needs the
      InventoryWeight nudge; PeakValueMod alone is inert.**
    - **Twister / Tornado release**: the curator's twister-wind clips open with 1.5-2.4 s of silence (measured), so the
      release sounded like nothing. `tools/07` learned a per-clip head skip and cuts 1.2-2.2 s off each.
    - **Gust loop**: the 6.7 s whoosh swelled and faded each loop. `ZP_GustWind.wav` is now a 12 s bed of the forest wind
      with the whoosh laid over the start, cut and faded at both ends to loop (`tools/07` `LENGTH`).
    - **Gust swirl**: `tools/19` build 2 adds three wind ribbons (`_windfx.helix`, the hand art's streak texture) wound round
      the tube's +Y axis, texture racing to the tip under lone U-offset controllers (new shared `tools/_windfx.py`).
    - **Twister**: `tools/17` rebuilt from scratch (`_windfx.blank_nif`): 4 outer + 3 inner wind ribbons wound up a vertical
      axis, 150 tall, opening from 9 to 40 units, each scrolling; no more funnel.
    - **Storm Cloud**: Storm Call's hazard mesh was never seen, at rest or baked - the shout's visible storm is its WEATHER.
      `tools/18` build 3 hides the hazard's sheets and draws three dark, soft-edged `CloudTile.dds` discs 330-400 units
      over the feet, 620 wide, drooping at the rim, each drifting under a lone U/V controller; the script places it at
      scale 1, bolts fall from `STORM['Height']` 330, strike radius 1800 -> 1100, and the start trace now logs
      `Is3DLoaded`, scale and height. Deployed 18:26 (meshes, wavs, plugin, two pex). Unverified.
  - **19:40 (curator: "storm cloud mechanically works but there's no actual cloud"; "Twister needs to swirl wider and more
    volume of swirls"; "Entangle still doesn't seem to actually slow enemies")**: the log said `3D loaded TRUE` at 25 units
    over the feet, and the mesh showed why: `tools/18`'s disc loop broke after its centre ring (28 vertices, 224 triangles
    into nothing, bound radius 0). Fixed and asserted (140 verts a disc, bound > 300). Twister: 7 + 5 ribbons opening to
    72 units, 170 tall. Entangle: no error in the log and the vine spells land; `ZP_EntangleSlowEffect` now traces
    `SpeedMult` before and after each application, to read next round. Deployed 18:33 (two meshes, one pex). Unverified.
  - **19:50 (curator: the clouds track "with some lag and jitter", "more cloud like rather than a sheet of mist"; Twister
    "doesn't fire where you aim ... make it a swirling projectile with a windy centre")**: the cloud is now **hit-effect
    art** on the Storm Cloud effect (ARTO `0xC67`, `MagicHitEffect`, `FXPersist` on `0xC5C`), so it rides the player's root
    node every frame; the activator `0xC5D` is `Effects\FXEmptyObject.nif` and only carries the storm's looping sound.
    **Rule: a visual that must follow an actor is a HitEffectArt / casting art, never a TranslateTo'd activator.** `tools/18`
    adds 30 camera-facing billboards (`NiBillboardNode` mode 0) of `fxcloudroundtile.dds` through the cloud's volume over
    the discs at 55% alpha. **Twister is an Aimed spell**: `0xC41` carries the gust's damage + throw effects (`0xC44` now
    holds school, hands and sounds) and the player's own aim fires the Cone projectile; `twme` `0xC42` /
    `ZP_TwisterCastEffect` are written but on no spell. `tools/17`: 8 + 6 + 5 ribbons wound round the flight axis,
    barrel-shaped (`_windfx.helix(bulge=)`), the core bright and fast. Next free `0xC68`. Deployed 18:50. Unverified.
  - **20:00 (curator's recording: the clouds "look worse. its just blocks / square of clouds")**: a frame showed a mosaic of
    hard-edged squares: `fxcloudroundtile.dds` is a seamless TILE, not a sprite, so a plain billboard quad is a square.
    **Rule: a `*tile` effect texture needs vertex-alpha falloff on the sheet; only `*puff*`/sprite sheets carry their own
    edge.** Puffs are now 14-segment fans with alpha 1 -> 0 at the rim, 18 of them at 280-440 units with their own texture
    offset and rotation. Mesh only (no plugin change), written 18:58. Unverified.
  - **20:10 (curator: "can we not have a real cloud instead of a layer of mist?")**: `tools/18` build 6 is a PARTICLE cloud.
    Template: `meshes\effects\fxvolumemist01.nif` (the simplest world-space smoke emitter: box emitter, spawn-on-death,
    colour fade, rotation, scale, no controller manager). Changes: the system set to LOCAL space (byte after the data ref
    in `NiParticleSystem`) so it rides the HitEffectArt; emitter box 1100 x 1100 x 150 with the emitter node at z 575
    (puff centres 500-650 over the feet, sprite radius 170 +- 50, so the undersides hang ~300 up; BoltHeight stays 330);
    160-particle `NiPSysData` taken from `fxcameraattachturbulentfog.nif` because it carries the 64-rect sub-texture table
    (count at byte 47) for an 8 x 8 sheet; a new `BSPSysSubTexModifier` (start 0, fudge 32, end 31, frame count 128 as the
    fog's) gives each puff a random frame from the first 32 of `textures\effects\fxsmokepuffanim04.dds` (the dense
    cumulus frames; rows 4-7 are the dissipating ones); birth 20/s, life 6 +- 2 (spawn modifier matched), sideways drift
    10 +- 6; colour fade in 30% / out 70% to alpha 0.9; initial rotation +- 0.35 rad, spin 0.02 (the puffs have a top);
    alpha property `0x10ED` (standard blend; the mist's `0x100D` is ADDITIVE, which is why vanilla mist glows pale);
    shader flags `E0000000 / 40000020` (Effect_Lighting: the scene lights the 0.30-grey emissive, so the cloud darkens
    with the sky). Editor marker hidden. Mesh only, written 20:12. Unverified. **Sub-texture sprites, not tiles, are how
    the game's own clouds and smoke get soft edges; the per-particle frame needs both the table in `NiPSysData` and the
    modifier.**
  - **20:20-20:30 (curator's clips)**: "add this sound when releasing Tornado (firing the spell) after charging the cast":
    SNDR `0xC68` `ZP_Prophecy_TornadoReleaseSound` = `ZP_TornadoRelease.wav` (tools/07: the 1.5 s MA_Negativist
    SoftDeepWhooshes_3 laid over severe-twister wind 1 with its silent 1.3 s head skipped, 7.7 s), the Release entry on
    `tnme` `0xC48` only; Twister keeps the random wind `0xC58`. "have this sound play during the casting wrap up for the
    wind spells": SNDR `0xC69` `ZP_Prophecy_WindChargeLoop` = `ZP_WindCharge.wav` (MA_Nataliya_Bermas Flag_Flapping_01,
    quiet first 4 s skipped, cut to a 6 s loop with fades; `Loop: EnvelopeFast`, so the release stops it) as the **Charge**
    sound of every wind effect (the shared `sounds` block: Twister's gust effect, Tornado, Storm Cloud; and added to Gust's
    `gcme`, whose 0.75 s charge runs before the concentration loop). The vanilla `MAGConjurationCharge050` is a 0.5 s
    one-shot; a looped SNDR is the shape for a charge longer than its clip. Next free `0xC6A` (the Gadgets session told).
    Deployed 19:32 (game closed). Unverified.
  - **20:45 (curator: "these new druid spells should scale with Elementalism. does the damage look competitive with other
    options?")**. How Enderal scales: NOT by skill level. The Elementalist perks are the only scaling: Arcane Might
    `069D0B`/`085605` (x1.12 / x1.11), Elemental Frenzy `069D0E` (fire/frost x1.15), Arcane Rage `069D10` (shock x1.18)
    and Electrocution `069D3B` are `ModSpellMagnitude` entries conditioned on `EPMagic_SpellHasKeyword`
    MagicDamageFire/Frost/Shock (`01CEAD/AE/AF`); the cost perks Elemental Apprentice/Adept/Expert/Unleashed Might key
    on `SpellHasCastingPerk` = the spell's `HalfCostPerk` tier (`DestructionNovice00 0F2CA8`, `Apprentice25 0C44BF`,
    `Adept50 0C44C0`, `Expert75 0C44C1`, `Master100 0C44C2`); the 2.1.4.4 Unleashed Might is cost-only (its old "0.13% per
    skill point" text in `perks.json` is stale). No perk in `reference/base` multiplies spell magnitude by the Destruction
    AV. **[verified]** Wind damage is physical and carried no half-cost perk, so none of that reached it. Now: KYWD
    `0xC6A` `ZP_WindMagic` on every wind damage effect (Twister's gust, Gust, Tornado's physical/fire/frost/shock/Mana/
    burn, the storm bolt); the Gust node's perk `0xC61` carries `PerkEntryPointModifyActorValue` `ModSpellMagnitude`
    `MultiplyOnePlusAVMult` Destruction x `WIND_SCALING` 0.005 on spells with that keyword (Arcane Might's tab shape,
    `PerkSkillBoosts 0CF788`'s modification) = +0.5% per Elementalism point; each spell names its tier's `HalfCostPerk`
    (Gust novice, Twister apprentice, Tornado expert, Storm Cloud master). Tornado's elemental hits are `Cast(Player, a)`,
    the storm bolt `RemoteCast(marker, Player, victim)`: perks apply to the first; the second is believed to use the blame
    actor's perks **[unverified]**. Damage check against EGO's winners (`arch-docs/magic` snapshot): Gust 8 Mana/s for
    5/s + stagger vs Flame Bite I 8 for 4.6/s (fine); Twister 53 Mana for 25 + knockback vs Firebolt IV 46 for 39, Ice
    Spike V 49 for 41, Fireball I 48 for 30 area (low: ~38 would match the rung); Tornado 97 Mana for up to 24/tick x 2
    ticks/s x 12 s per enemy caught (max 576, realistically ~half) vs Blizzard 205 for 900 (in line); Storm Cloud 124 for
    13 bolts x 35 = 455 over 20 s, one target a bolt, vs Lightning Bolt 124 for 60 (strong but slow and random). Numbers
    unchanged pending the curator. Next free `0xC6B` (the Gadgets session told; `0xC6D` since the Druidcraft fork below). Deployed 20:55 (esp + UI JSON, game
    closed). Unverified.
- **22:25 - Druidcraft drops a bare ingredient (curator: the mushroom pile's ground mesh never sat on the floor).**
  New corpse effect `0xC6B` + ingredient FLST `0xC6C`, script `ZP_DruidcraftEffect` (fork of Triumvirate's, compiled,
  asserted to hold `RemoveAllItems`/`Ingredients` and no `AshPile`); no "Remains" fern pile, no plant; the corpse's
  loot goes to the caster. Details in the Druid section. Next free `0xC6D`. Deployed when the game closed (esp +
  pex). Unverified.

## Shadow Clone: the second Shadow capstone (2026-12-26)

Curator: "add a 'Shadow Clone' mechanic to Shadow as a Capstone. When you attack from stealth with Nightblade 2 Shadow
Clones also spawn and do the same attack seconds later ... if the target is killed instantly they replenish half your
darkness and disappear." **Round 2 the same night** ("the shadows don't consistently spawn and don't seem to do
anything. instead of looking exactly like us with gear, just have them be a faceless shadow entity, have them spawn on
nightblades activation and strike the target with the player as the nightblade lands. They are armed with a dagger").

- **Node `shd8` Shadow Clone**, off Nightfall (`shd5`), an extra capstone (`EXTRA_CAPSTONES`, level 30) next to the
  woven one (`FAITH_CAPSTONE['Shadow'] = 'shd5'` keeps Nightfall there). Fixed IDs `0xC1C–0xC28`
  (`SHADOW_CLONE_RECORDS`, `write_shadow_clone`, after the Aspects block); next free Prophecy ID `0xC29`.
- **Trigger = a seventh effect of ours on the Nightblade proc `335B4F`** (Prophecy owns it): TargetActor like the
  dashes, the same full-meter + `IsPowerAttacking` gate, plus `HasPerk` Shadow Clone on the player, Duration 20 s.
  `write_shadow_clone` appends it to the proc file `write_nightblade` wrote, so it runs after `write_shadow`.
- **The shadow `0xC23`** (`ZP_Prophecy_ShadowClone_Shadow`): SureAI's fleeing civilian's record shape (no template, no
  head parts = the race's default head, never seen), NordRace `033899`, IsGhost, Unaggressive/Foolhardy, an iron dagger
  `0028D2` as its only item, named "Shadow". In game it wears Triumvirate's Shadowform silhouette shader
  `TVR_Walk_FXS_Shadowform 08A1D9` (fill black, violet edge: a faceless black figure).
- **`ZP_ShadowCloneEffect`** (on the enemy dashed to). "From stealth" = the player sneaking, or the enemy not yet in
  combat / not hostile (round 1's `IsSneaking()` alone was the likely "don't consistently spawn"). A dead enemy at the
  start: no shadows, the refund. Else `Count` 2 shadows `PlaceActorAtMe` on the enemy, moved 110 units behind-left and
  behind-right of it facing it, ghosts, the perk `0xC22` (Mod Attack Damage / Mod Spell Magnitude x0), the dagger
  equipped, held still, Shadowform shader for `LifeSeconds` + 1, Rift flash (`0xC20`), weapon drawn. After `StrikeDelay`
  0.4 s (the player's own landing) a dead enemy = refund + fade; else every shadow looks at the enemy, swings
  (`attackPowerStartInPlace`) with the release sound (`0xC21`), and 0.3 s later the strike spell `0xC1E` is `RemoteCast`
  from each, blamed on the player: Health damage = the player's equipped weapon base damage x `DamageMult` 2.0 (fists
  `Unarmed` 15 x 2), `SetNthEffectMagnitude`; Enderal's blame keywords, no absorb/reflect, the smoke as its hit shader.
  (Round 2 faded them 3 s later; round 3 below keeps them.)
- **A dead target** → the mod event `ZP_DarknessAdd` (float arg = points) returns `CLONE['Refund']` 5 Darkness = half
  the meter. **Darkness DLL 1.7.0**: `ModEventSink` on SKSE's mod-callback source answers `ZP_DarknessAdd` (rounded,
  negative takes, clamped, only while the Shadow root is known) on the task thread, logs `ZP_DarknessAdd +N: Darkness a
  -> b`. Compiled copy in `src/Prophecy/darkness/compiled`.
- **Round 3 (the same night; curator: "have the clones linger, if they get destroyed by enemies who are aggroed on them,
  they refund Darkness back to the player")**: the shadow is a real actor (IsGhost dropped), Aggressive, in PlayerFaction
  + `ZP_PlayerAllies 0xBF3`, Health `CLONE['Health']` 100 + 8 x player level set at its rise, `SetPlayerTeammate`; after
  the strike the mark script releases it (`SetDontMove(False)`, `StartCombat` on the enemy) and forgets it. Its own
  ability `0xC24`/`0xC25` (`ZP_ShadowCloneAbilityEffect`) wears the Shadowform shader, fades and deletes it at
  `Linger` 20 s (no refund), and on `OnDying` by anyone but the player or itself sends `ZP_DarknessAdd` for
  `DeathRefund` 2 Darkness, deleting the corpse 3 s later. Its own blows stay x0 (the perk): a decoy that draws the
  enemy's attacks. IDs now `0xC1C–0xC25`, next free `0xC26`.
- **Round 4 (2026-12-27 00:00; curator: "don't make the clones naked, give them the Veilwalker armor (keep them
  shrouded in black still) ... give them small health pools. the aim is to have them be easily destroyed as
  distractions and then refund darkness", then "make sure only 2 clones can be present at once")**: Health 30 flat
  (`CLONE['Health']`, no per-level); each shadow is dressed at its rise in the Set of the Veilwalker
  (`ZPS_Veilwalker_* 0x990–0x997` of `Zenderal - Prophecy Armor Sets.esp`, `DressVeilwalker` by `GetFormFromFile`: that
  plugin masters Prophecy, so Prophecy cannot master it; the set script is player-only; the plugin missing = a bare
  shadow); FLST `ZP_Prophecy_ShadowClone_Current 0xC26` holds the living shadows (added at the rise, removed by the
  ability at its fade or death): a new activation first fades any older pair, no refund (`FadeOld`). IDs `0xC1C–0xC26`,
  next free `0xC27`.
- **2026-12-27 00:11 (curator, after the first look: "the clones are still naked", "they triggered even though my
  nightblade skill failed due to distance")**: (1) SureAI's civilian record is on the OLD NordRace `033899`, which no
  Veilwalker addon renders for (`ZPS_Veilwalker_*_AA` list 2.1's playable races, `013746` among them): the shadow is
  now a 2.1 Half Arazealean `013746`. (2) The proc `335B4F` lands on the enemy whether or not its dash carries the
  player there (Range 50 feet; a failed dash still applied every effect), so the script first waits `StrikeDelay` and
  requires the player within `LandRange` 300 of the enemy; else `skipped: the dash did not land`, no shadows, no
  refund. The shadows therefore rise at the landing and swing at once.
- **2026-12-27 00:14 (curator: "the conditions for them spawning: A) Nightblade + Melee hit lands")**: the landing
  distance check is gone; the mark's script waits for `OnHit` on the marked enemy from the player with a Weapon source
  (fists count: the Unarmed weapon), not a bash, not blocked, no projectile, within `HitWindow` 3 s of the proc; the
  stealth check stays at the proc. The shadows rise at that hit and swing at once; the blade's kill (dead 0.1 s after
  the hit) = refund only. No hit = nothing, logged `waiting for the blade` with no follow-up.
- **00:20 (curator: "have 1 clone spawn, per time a crouched Nightblade melee is hit, up to a limit of 3 clones. the
  damage they deal is equal to the players current weapon")**: `Count` 1 shadow a hit, `Max` 3 living (`Living()`
  prunes the FLST of the dead and gone; a full roster = no new shadow, nothing else), crouched = `IsSneaking()` alone
  (the not-in-combat alternative dropped), `DamageMult` 1.0 = the weapon's base damage (fists 15). The first shadow
  rises straight behind the enemy, the next ones behind-left / behind-right (slot by living count). Linger, death
  refund and the blade-kill refund unchanged.
- **01:00 (curator: "the shadow clones are inconsistent on if they trigger / spawn or not", "often, nightblade triggers
  from crouch / stealth and nothing happens")**. The logs told it: Triumvirate's `TVR_BlinkStrikes_Script` casts the proc
  on EVERY attack start (the DLL's `proc ... outside a power attack` lines), and each cast re-applies the proc's effects,
  so the mark instance armed at the dash was replaced by a fresh `not crouched` one before the blow landed (three
  `waiting for the blade` lines with no follow-up at 01:11-01:12). **The trigger moved into the Darkness DLL (1.8.0)**,
  which already knows the real, spent dash: at the spend it records the enemy and whether the player was crouched
  (`IsSneaking()` then, or seen sneaking by the 250 ms tick within 1.5 s); the player's next weapon hit on that enemy
  within `cloneWindow` 3 s (a Weapon source, not a bash, not blocked) sends the mod event `ZP_ShadowCloneHit` (sender =
  the enemy, numArg 1 = already dead) once. The perk now carries a constant ability `0xC27`/`0xC28`
  (`ZP_ShadowClonePlayerEffect`, `RegisterForModEvent`) that raises the shadow or refunds; the proc carries no effect of
  ours any more (`clonemark 0xC1D` retired, `ZP_ShadowCloneEffect` deleted). JSON: `nightblade.cloneWindow` /
  `cloneSneakOnly`. DLL log: `Shadow Clone: dash on X crouched - waiting for the blow` / `<weapon> hit on X ... sent`.
  IDs `0xC1C–0xC28`, next free `0xC29`.
- **2026-12-27 20:45 (curator: "the Shadow clones still don't reliably spawn, lets remove the requirement for stealth /
  crouch and have any Nightblade infused attack trigger the Clone")**: `nightblade.cloneSneakOnly` is now `false` in
  `ZenProphecyDarkness.json` (tools/01 writes it; no DLL change: 1.8.0 reads the knob), so EVERY spent Nightblade dash arms
  the clone and the next weapon blow on that enemy within `cloneWindow` 3 s raises the shadow. The shd8 text no longer
  says "from a crouch". The day's Darkness log (20:38 launch) had no `Shadow Clone: dash` line at all, so the earlier
  "don't spawn" reports are still undiagnosed: the next log's `dash on X` / `hit on X ... sent` / `past the window` lines
  say which gate bites. Deployed 20:55. Unverified.
- **01:30-01:40**: a shadow once rose bare (curator: "just a dude in the armor now, no shadowy veil", then "its back
  now"): the ability's `OnEffectStart` runs before the actor has its 3D, and an effect shader played then attaches to
  nothing. Both scripts now wait for `Is3DLoaded()` (ability up to 3 s, the rise up to 1 s) before the Shadowform
  shader. **Puff of black smoke** (curator: "when killed the clones need to disappear in a puff of black smoke, also
  appear the same way"): `FXDragonPriestSmallExplosion 0EBB73` (Zen's dark burst, no damage) placed at the shadow as
  it rises and, by the ability's `Puff()`, at its death and at its fade (shroud stopped, body faded out).
- v3 layout: `shd8` at (0, 5.8), past Nightfall's point.
- Logs `[ZP Shadow Clone] N shadows beside <enemy>` / `N strikes of <dmg> on <enemy>` / `skipped: ...` /
  `already dead` / `died under the blade`.
- Round 1 (the same evening, deployed 22:59, replaced 23:27): copies of the Player base in the player's gear, 1.5 s
  behind the player, dashing one after the other 1.5 s apart; the curator saw them rarely and saw no effect.
- **Unverified in game.** Open: whether a `SetDontMove` ghost plays the power-attack swing (the strike spell lands
  regardless); the silhouette's read at 110 units from the enemy.

## Rage DLL 1.50.0 (`also` chains on wand casts since 23:30; `scaled` extra spells with their own curve power since 23:55; `unlessRecent` cast guard since 00:10; wand `scale.steps` since 00:35): a second cast table for the wand (2026-12-29)

`ZenProphecyRage.wand.json` (written by the Sorcery Wand overlay, [`SorceryWand.md`](SorceryWand.md)): `keyword` + `casts` in the bladestaff table's shape. The PIE handler picks the staff's table when the attuned staff is in the right hand, else the wand's when a wand is; the wand's spells join `bladestaffScaledSet` (Elementalism scaling at the hit). No other change. Deployed to Patch Collection 2026-12-29 ~21:00 (old DLL in `E:/Zenderal-backups/2026-12-29-rage-1470/`); unverified.

- **2026-12-30 15:20 (curator: "make it so Storm Cloud does not target non-aggressive animals, anything not hostile to the
  player it doesn't automatically strike" + "double its duration too")**: `ZP_StormCloudEffect.Pick` gates each candidate on
  a new `Threatens(a)`: `IsHostileToActor` alone counted faction enemies that never fight (deer and most animals are
  Aggression 0), so a strike now needs Aggression >= 1 (Aggressive or above) or the actor already targeting the player
  (`GetCombatTarget() == Player`, so an unaggressive animal that fights back is still struck). `STORM['Seconds']` 20 -> 40
  (spell `0xC5B` duration, node text). Recompiled, regenerated (tools/01 15:18), deployed into Patch Collection with the
  game closed; `ZenProphecyUI.json` regenerated (`ProphecyV3/tools/01`, the menu text said 20 until then; the Gadgets session caught it) and deployed with it; unverified.

- **Necromancy is shown as "Occult" since 2026-12-31** (`TREE_DISPLAY`, as Gadgets → Artificer; the key `Necromancy` stays for files, shapes, the Deathbinder set and the background `Necromancy.dds`; `TREE_COLOR` carries an `Occult` entry). Curator's brief: keep the tree's talents and add **Marvellite - Forbidden Witchcraft**'s thirteen soul spells (Nexus 204590, 1.0.6, modification permission held by the curator) cast through a new weapon - a floating crystal orb shrouded in dark flames, worked like the Sorcerer's Wand (own plugin mastering FW, a third Rage DLL payload table, OAR on the orb keyword, gifted by `GiftFile/GiftFormID`). Research, spell-to-attack map and the open decisions: `outputs/occult-plan-2026-12-31.md`. FW is installed as an UNTICKED MO2 mod for the smoke test; its plugin is serialized in `reference/mods/ForbiddenWitchcraft/`. Deployed esp + ZenProphecyUI.json 01:48; rename unverified in game.
- **Soulglass, the Occult orb (2026-12-31 morning, built, NOT yet deployed - the game was running):** the curator picked **C** of three renders (`outputs/occult-orb-renders-ABC-2026-12-31.png`: a soul-gem crystal, a dark-energy sphere, Skyrim's Sigil Stone) and the magic **violet** (Forbidden Witchcraft's Colour preset 1 in `Zenderal - Settings/MCM/Settings/Marvellite - Forbidden Witchcraft.ini`, with crime off and bystander deaths off: "hunger tamed, orb-only, keep both legions"). Everything lives in **Prophecy itself** (no second plugin: FW is not a master, as the wand's plugin is not). `tools/20-build-occult-orb.py`: the game's own `meshes/clutter/quest/sigilstone.nif` edited byte for byte (`tools/_nifblocks.py`: root scaled 0.36 and moved to WEAPON-local (0.5, 0, 8) - the palm's normal is the WEAPON node's +z, measured from the skinned hand through the skeleton; the fire scrolls and cloud spheres' emissive colours retinted; the stone's diffuse and glow map replaced by our violet copies `textures/zenderal/prophecy/orb/sigil_d/_g.dds`) -> `src/Prophecy/orb/` (gitignored, manifest-shipped). Records (fixed IDs after the wand block): keyword `ZP_OccultOrb` 0xC73, first-person static 0xC74, weapon `ZP_Prophecy_Soulglass` 0xC75 (the wand's shape: OneHandSword on both hands, Skill Destruction, damage 1); nodes **occ1-occ10** 0xC76-0xC7F (Soulglass root = gift via GIFTS + the Soul Offering power 0xC9E; Hands of the Grave / Ravenous Swarm / Cursed Bond / Wave of Subjugation = FORWARD/LEFT/RIGHT/BACK power attacks; Marionette, Restless Legion, Death Pact, Procession of the Dead, The Long Night = shout talents 0xC80-0xC9D via `convert_powers_to_shouts` on **`ZP_CastFromFileEffect`** (new script: GetFormFromFile the FW spell, cooldown + fever as Legion's); Custody of Souls not built yet. Next free ID **0xCA0**. The strikes: `ZenProphecyRage.orb.json` (tools/01 `write_occult`, ORB_CASTS: Spear light / Soul Reap standing power / Spectral Step sprint on the root, the four directions on their talents) read by **ZenProphecyRage.dll 1.52.0** (third cast table, no Elementalism scaling: FW's own DLL scales its spells). `tools/21-build-occult-orb-anims.py`: OAR submod `Zenderal Occult Orb` on the keyword, priority 139334100+ - `1hm_idle` = vanilla `mrh_chargeloop` (hand up, palm forward), every attack = Enderal's `shout_casttotarget` annotated with MCO's tags + the PIE payload (hkx_annotate), directions on Keytrace 801-804. First person: `ZenICSheatheFix.ini` Weapon3 = the keyword (head camera on attacks). Layout: the orb nodes added to the Necromancy shape (left of the snath). FW's spells are Self-cast triggers its DLL answers, so a hand-free cast is a real cast; the Dawnguard.esm lookup and Marionette's missing `DLC2VoiceBendWillEffectScript` are still the smoke-test questions. No cards yet for the 10 nodes.
- **Soulglass, tests 1-3 (2026-12-31 10:58-11:17):** test 1 played the sword movesets (the mod-level `config.json` OAR needs was missing, as the wand's first person once was) and dropped a 13-unit stone at the player's feet (the Sigil Stone's BSX 195 + its Havok body: now BSX 1 and no collision; the scale/offset moved from the root to the BSOrderedNode that parents every shape, which the engine applies). Test 2: the right size, STILL at the feet, WEAPON childless in the DLL's diagnostic: the mesh had no `Prn` (traps.md; the docstring had claimed the wand lacks one - it carries `Prn` = `WeaponSword`); tools/20 now appends the NiStringExtraData. The casts DO fire (Rage log: 28 Spear, 38 Soul Reap, 4 Spectral Step; FW's log `cast without hands: request 13`, `spear: gathering ... leaves after 0.33 s`), the idle is `mrh_chargeloop`, but every held direction cast Soul Reap: Key Utils' Keytrace effects never fire in this list (SorceryWand.md), so tools/21's direction folders now want `IsMovementDirection` OR DMK's `DirecionalCycleMoveset` as the wand's user.json does. FW's own log: `form 010FA0 / 0141AD not found in Dawnguard.esm` (harmless so far), the grimoire sold by the three Khajiit caravans (merchant chests not found: no grimoire vendor in Enderal; the MCM gives it). **ZenProphecyRage.dll 1.53.0** adds the cast flare: orb.json's `flare` (0.5 s; `SigilStoneFlareFx` x2.5, `SigilStoneDarkness` x1.7) scales those nodes of the orb's 3D on every orb cast and restores them on the DLL tick (re-looked up by name, no held pointers). FW ticked in the Ultra profile 11:05 (modlist/plugins/loadorder, its esp just before Prophecy's). Test 4 (11:30): spells fire, "but you're still treating the Orb as a melee weapon in its animations".
- **Soulglass in the LEFT hand (2026-12-31 11:45, deployed, unverified):** curator: "it needs to have the idle and casting animation of a spell", "make it one handed so a spell or weapon can be used in the other hand", "have it be a left hand weapon". The WEAP is EquipmentType LeftHand (013F43); the mesh offset is (-0.5, 0, 8) in SHIELD's frame (a left-hand weapon hangs from SHIELD, which is WEAPON mirrored in x; the palm still faces +z - finger bend measured on the skeleton + malehands skin). tools/21 is now the graph's own left-hand attack states, no MCO/DMK (those own the right hand): `Attacks/` = 1hm_attackleft(.intro) + the 16 walk/run AttackLeft variants and the left sprint attack = Enderal's `mrh_release` (0.6 s) with PIE.$Spear / $SpectralStep + attackStop; 1hm_attackpower / fwd / bwd / left / right (the LeftHand_AttackPower* states play them by held direction) + the left power sprint = the talent cast `shout_casttotarget` with $SoulReap / $HandsOfTheGrave / $Wave / $RavenousSwarm / $CursedBond / $SpectralStep, gated on the keyword in the left hand; `Stance/` (left keyword AND right hand IsEquippedType 0) = Enderal's `mrh_idle`, the `mag_*` walk/run/strafe/turn set, `magic_sprintforward`, `mrh_equip`/`mrh_unequip` annotated with the sword clips' draw/sheathe events (the vanilla attack clips carry no annotations: their events are behaviour triggers). First person: the 1P `mrh_idle` on the same gates; ZenICSheatheFix's head camera already matches either hand. **ZenProphecyRage.dll 1.54.0**: the orb table on either hand's keyword, cast from the hand that holds it (kLeftHand / LMag), the flare searched under WEAPON then SHIELD. Open: the right hand holding a sword keeps its moveset (by design); with a right-hand SPELL the game's weapon+magic stance plays; sheathed, the orb sits on the hip (Prn WeaponSword).
- **Soulglass is a staff-class focus (2026-12-31 12:05):** the left-hand sword build still read as a melee weapon ("pressing the left hand attack with an orb equiped has the character swinging thin air"; "I still want the Orb to be an equippable item, but the animations are the same as spell casting"). The engine plays casting animations only for spells and staffs, so the WEAP is now AnimationType **Staff** (the vanilla Staff of Fireball's shape, EquipmentType LeftHand, keywords ZP_OccultOrb + WeapTypeStaff + VendorItemStaff, no damage) with its own staff enchantment **0xCA0** `ZP_Prophecy_Soulglass_Ench` (StaffEnchantment, FireAndForget, charge 0.5 s, cost 0 on a 3000 charge: never drains) whose effect **0xCA1** is a Self Script no-op. The game plays the staff charge/release in both views and casts the enchantment; **ZenProphecyRage.dll 1.55.0** hears that cast (TESSpellCastEvent + BeginCastLeft/Right timing) and casts the ORB_CASTS payload: a tap = Spear, a charge held >= orb.json `holdSeconds` (1.0) = the movement direction's spell (forward Hands of the Grave, back Wave, left Ravenous Swarm, right Cursed Bond, none Soul Reap), sprinting = Spectral Step; the talent gates, Mana and the flare as before. Next free ID **0xCA2**. The mesh sits (0, 12, 1.5) up the grip axis (above the fist, thrust forward on a cast), `Prn` WeaponStaff. tools/21, the OAR submod and the ZenICSheatheFix Weapon3 line are REMOVED (no clips of ours remain; a staff has first-person casting). Talent texts reworded ("charge the cast moving FORWARD"). Unverified: the LeftHand equip type on a staff (fallback EitherHand), the staff idle's look with no shaft, whether the no-op enchantment's cast dispatches TESSpellCastEvent (fallback: the MLh_SpellFire_Event graph event).
- **Soulglass is a worn item with a hidden spell (2026-12-31 ~12:40):** the staff build played the staff set ("the idle and casting animation is not a spell": it is what the Flintlock pistols use), and its log showed every cast `after 0.00 s` (a staff holds no charge; the BeginCast graph stamps never fired), so no directional cast ever chose. The engine plays the spell idle/charge/release only for a SPELL in the hand, so: **ARMO 0xCA2** `ZP_Prophecy_Soulglass` (biped slot 48 = 0x40000, no armature, the stone its inventory model, keyword ZP_OccultOrb) is the equippable item; **ZenProphecyRage.dll 1.56.0** (TESEquipEvent sink) puts **SPEL 0xCA3** `ZP_Prophecy_SoulglassCast` (Self, FF, 0 Mana, charge 0.5 s, EitherHand, MenuDisplayObject vanilla) into the LEFT hand while it is worn, AddSpell/RemoveSpell around it, and takes the orb off when the spell is put away; the spell's effect **MGEF 0xCA4** does nothing but carry **ART 0xCA5** `ZP_Prophecy_SoulglassHand` = `soulglass_hand.nif` (tools/20: the stone at (0, -6.5, 0) in the hand magic node's frame, i.e. 6.5 units above the open palm) as its casting art, so the orb floats over the palm in the magic idle in 1P and 3P and goes forward with the hand on release. The DLL maps the spell's TESSpellCastEvent to the payload as before, timing the hold from the Left Attack/Block button press (InputSink) rather than a graph event. **The cast flare is removed** ("the Orb expand[s] into a blob on firing? remove that"): no `flare` key in orb.json. **Violet flames**: the stone's two FXFireScrollTile02 fire scrolls now emissive (0.50, 0.12, 1.0) x2.5 (vanilla dark red x0.78) and the cloud spheres (0.06, 0, 0.12). STAT 0xC74, WEAP 0xC75, ENCH 0xCA0, MGEF 0xCA1 RETIRED (never reused); next free ID **0xCA6**. The gift is a NEW slot (index 4; slot 3, the weapon's, retired with perk index -1), so a save that already received the weapon gets the worn orb. VERIFIED 12:27 (Rage log): the armor equips and binds the spell ("worn -> spell in the left hand"), the game casts it with the real magic charge and release, the input direction reads right.
- **Tap vs hold, and the poses (2026-12-31 ~12:50):** the 12:27 log showed every cast `after 1.0-9.7 s`: 1.56.0 timed the hold from the button press to the TESSpellCastEvent, and a fire-and-forget spell fires only after its 0.5 s charge + release, so a tap could never be a tap ("I can no longer light attack with the orb"). **ZenProphecyRage.dll 1.57.0**: the hold is the Left Attack/Block button's own press-to-release time; on release while the left caster is mid-cast of the orb spell, a tap (< holdSeconds) casts **$Spear at once** and a sprint **$SpectralStep at once** (the game's own cast that follows ~1 s later is ignored for 2.5 s); a longer hold samples the movement input at the release and casts the direction spell (none = Soul Reap) when the game's cast fires. **Poses (curator, from his recording: the charge pose = palm up, orb above it, as the resting pose; the channelling push as the cast, orb in front of the hand):** tools/21 (rewritten) writes an OAR submod `Zenderal Occult Orb/Soulglass` (priority 139334100, `IsEquipped` SPEL 0xCA3 left) in both views that swaps the game's own left-hand clips: `mlh_idle`, `mlh_readyloop`, `mlh_precharge` <- `mlh_chargeloop`; `mlh_release` <- `mlh_aimedconcentration` (2.8 s 1P / 3.2 s 3P). No annotations (none in the sources). Unverified: whether the release state waits for the long concentration clip (a slow cast rate: then RELEASE_SOURCE back to mlh_release, 0.83 s, the same push), the first-person readyloop, that CFPAO's low-priority (2) per-spell 1P magic submods never match the hidden spell.
- **Self-cast clips + the cradle (2026-12-31 ~13:00):** the first pose swap was WRONG (curator's screenshot: back of the hand to the camera, fingers curled): the hidden spell is self-targeted, so the game plays the SELF-cast set (mlh_selfprecharge, mlh_selfchargeloop = the palm-up hold he pointed at, mlh_selfrelease), and I had put the AIMED chargeloop on the idle. tools/21 now swaps mlh_idle + mlh_readyloop <- mlh_selfchargeloop and mlh_selfrelease + mlh_release <- mlh_aimedconcentration (the submod folder is wiped before writing). **Cradle** ("I want the hand to be under the orb, cradling it"): measured on the skeleton, LMag sits at the knuckles 4.3 units out of the palm with the hand's own axes (NPC L Hand frame: fingers +z, palm -y; LMag (-0.5, -4.29, 8.75)), so the old (0, -6.5, 0) put the stone 10.8 out, past the fingertips; tools/20 HAND_OFFSET is now (0.5, -0.7, -3.0) = hand-frame (0, -5.0, 5.75), the stone's centre over the middle of the palm, 5 out, the cupped fingers round its lower half. Deployed 12:5x. OPEN: "the projectile spells need to fire from the orb": FW's DLL logs every DLL-made cast as `cast without hands` and launches from a node of its own choosing (its strings: NPC Head, NPC L/R Hand); it knows a hand only for its own spell equipped there (`hand state`). **ZenProphecyRage.dll 1.58.0** answers that: orb.json casts carry `fromHand` (tools/01 ORB_FROM_HAND = $Spear) and a top-level `art` (0xCA5); for a fromHand cast the DLL equips FW's own spell in the orb's hand (EquipSpell, AddSpell first if unknown, never removed), casts it from that hand, and puts the hidden spell back, all under the equip-sink guard; at load FW's Spear effect (MVL_FW_LanzaEfecto, no casting art of its own) is given the orb as its casting art at runtime (no file touched) so the orb never blinks during the swap. Built 12:53, staged in rage/compiled; DEPLOY PENDING (game running at 13:05). Deployed 13:01 (with the below). Unverified: FW's log should stop saying `cast without hands` for the Spear and the spear should leave from the orb.
- **The open palm (2026-12-31 13:01):** the self-cast charge loop raised the hand high with the palm to the face (his 12:58 recording: "not what I asked for"); his reference pictures: at rest the hand out in front at chest height, open palm UP, the orb hovering above it; casting, the arm straight out, palm still up, the orb above it. tools/21 now swaps `mlh_idle`, `mlh_readyloop`, `mlh_selfprecharge`, `mlh_selfchargeloop` <- **`mlh_selfconcentration`** (Healing's palm-up hold, 1P 3.67 s / 3P 4.17 s) and keeps `mlh_selfrelease` + `mlh_release` <- `mlh_aimedconcentration` (no game clip extends the arm with the palm up; a custom clip, the Flames pose with the hand bones rolled palm-up, is the next step if he wants the picture exactly). **Clipping:** at 5 units out the stone (visible radius 5.2-5.7: bsphere 6.5-7.2 x shape 2.23 x 0.36) sat in the hand; tools/20 HAND_OFFSET is now (0.5, -5.7, -3.0) = hand-frame (0, -10, 5.75), ~4.5 clear of the palm. All deployed 13:01: 12 clips, soulglass_hand.nif, DLL 1.58.0, orb.json. REMIND: the rest pose in both views, the hover height, the Spear from the hand (FW log), the cast rate with the 3 s push clip.
- **The orb's hands (2026-12-31 ~13:20):** "one of the spells from the pack adds hands that come out of the ground with smoke [Hands of the Grave] ... tiny little hands with smoke reach out of the orb as part of its effects ... randomise multiple hands from different angles of the orb". FW's pit (`fosa01.nif` in its BSA) is ONE skinned arm (`MVL_Costra00`, 26-bone chain `MVL_X00..X25`: X10 the wrist, X11/14/17/20/23 the finger roots, fingertips ~150 units up its +z) plus unit smoke/ash/eye quads, all posed and scaled by FW's DLL at runtime (no controllers in the nif). tools/20 `add_hands` copies the arm (shape, shader, texture set, alpha, skin data/partition/instance, bones) SIX times into `soulglass_hand.nif` under holders `ZP_OrbHand0..5` (children of the stone's ordered node, on the glass at radius 13.5 in six directions, each rotated so its +z points out of the stone, scale 0.067 so the arm is ~10 units in that frame against the stone's 14.5), with three violet-tinted smoke billboards each (`ZP_OrbHand{i}_Smoke{j}`, FW's `MVL_Humo32` quad on FWHumo.dds, emissive (0.55, 0.25, 0.85), base scale 12 at the wrist). Copied property blocks get their name index cleared (FW's indices pointed into our string table: the first build's verifier threw). FW's textures are referenced from FW's own BSA (nothing copied); the arm geometry IS copied, under MarVell117's modification permission to the curator: **credit MarVell117 (Marvellite - Forbidden Witchcraft) for the hands.** **ZenProphecyRage.dll 1.59.0** animates them from orb.json `hands` (count 6, everyMin/Max 2-6 s, rise 0.9 / hold 1.6 / sink 0.7 s, curlDegrees 35, swayDegrees 12, smokeRise 1.5, smokeScale 2.0, inset 10): each holder is hidden (scale 0.0001) at first sight, then at random times up to three arms rise out of the glass (scale and an inward offset eased out), fingers curl and the wrist sways while out, smoke puffs rise from the wrist, then the arm sinks back; one state drives both the 1P and 3P orb. Nif verified structurally (340 blocks, every string/skin/child ref in range); UNVERIFIED in game: skinned geometry under a casting art, the hand size, the smoke look. **CRASH on the first equip (13:19, crash-2026-12-31-13-19-57):** access violation writing to 0xC in the nif loader, a BSLightingShaderProperty of soulglass_hand.nif on the stack. Cause: clearing the copied properties' name index at offset 0, but a BSLightingShaderProperty starts with the SHADER TYPE (name at offset 4), so the six arm shaders read type 0xFFFFFFFF, the engine created no material and wrote into the null. tools/20 now clears offset 4 for lighting shaders and asserts the type stays 2 (Glow Map); redeployed 13:2x. Trap recorded in traps.md.
- **Round 13:27 (his recording + screenshot) -> 1.60.0 (2026-12-31 ~13:40):** three faults. (1) **Pose:** `mlh_selfconcentration` in 1P is a raised hand, fingers up, palm sideways, the orb BESIDE it ("the orb isn't being cradled ... the hand is beneath the orb in this reference"). Re-reading his 12:30 recording frame by frame: the pose he pointed at ("once the casting animation starts and the hand palm faces upward and the orb too, I want that to be the resting position") is the 1P **`mlh_selfchargeloop`**, the cupped hand raised in front with the orb floating above the palm; his 12:58 "not cradled" complaint was the orb's position then (5 units out, inside the hand), not that clip. tools/21 REST_SOURCE is back to `mlh_selfchargeloop` with the 10-units-out offset. (2) **The spear's origin, now from FW's disassembly** (capstone): FW's `Sostiene(player, spell)` returns true only when a hand caster's `currentSpell == the FW spell` AND its `state` is 5, 6 or 7; the spear code calls it synchronously at effect start (inside our CastSpellImmediate) and logs `cast without hands` otherwise, then launches from its own node (his video: from the right). Every build so far failed that check (1.56 at the game's cast event, 1.57 at the release, 1.58's EquipSpell swap interrupts the caster to state 0); Wave passed only because FW re-checks it frames later. 1.60.0 sets the orb hand caster's `currentSpell` to the payload and its `state` to 6 for the duration of the cast and restores both; the EquipSpell swap and the runtime castingArt edit are gone. (3) **Tap:** "the spear doesn't trigger on tapping ... it still requires the casting bar to fill": short taps logged nothing because the release handler required `caster->state != kNone`; 1.60.0 drops that and the hidden spell's ChargeTime is 0.0 (no bar). Rule as he stated it: tap = Spear at once; hold ~1 s and release = standing Soul Reap, moving forward/left/right/back = Hands of the Grave / Ravenous Swarm / Cursed Bond / Wave; sprinting = Spectral Step. **Clouds:** "add small dark clouds around the orb, use the same clouds as the spells" — eight of FW's smoke quads (FWHumo.dds), tinted near-black violet, in billboards `ZP_OrbCloud0..7` round the stone at radius 18.5 (tools/20); the DLL orbits them slowly with a bob and a pulse (orb.json `clouds`).
- **The reach pose, built the rig's way (2026-12-31 14:00-14:40):** his generated reference (13:55, "this is what I want"): the left arm held out forward at chest height, slightly bent, palm up, the orb just above the palm. The first cut (14:05) re-solved the arm with a plain IK and split the hand's roll onto the forearm twist bones; in game the arm was "warped and twisted" and the hand bent back. Measured on the game's own clips (mlh_idle/selfchargeloop/selfconcentration/aimedconcentration/release): the forearm and BOTH twist bones carry no roll at all (0..-6 deg from the reference pose), the elbow is a pure hinge about the forearm's reference-local -x (45..83 deg), and the arm's roll lives in the upper arm (-5..-96 deg) and the hand's own twist (-38..+57 deg). `tools/_orbpose.py` (called by tools/21 for every slot) now solves it that way: scan the elbow swivel, fix the upper arm's roll by the hinge (its axis must be normal to the shoulder-elbow-hand plane), re-bend the clip's own forearm about the hinge, let the hand take the rest, and pick the swivel plus a little palm roll / finger yaw slack that keeps the hand's twist <= 70, swing <= 50 and the upper arm's roll in -130..10 (the rig has no supination bone: palm-up forward sits at the hand's twist edge, and the 3P palm tilts ~30 deg inward at best); later frames search near the previous solution so the wrist never flickers. Roles per slot: idle/readyloop = the picture (reach 0.88 of the arm), selfprecharge = draws the arm back to 0.80 on its own clip, selfchargeloop = holds it back, selfrelease (and release, on the self clip's body: the aimed clip's lunge flips the solver) = thrusts to 0.96 rising a little, peaking at 35 % and easing back. Fingers 60 % open. Only LUar/LLar/LHnd + fingers change (asserted), written with anim_skyrim + the source's float tracks. **The orb's "different" look** (14:05) was the eight dark clouds at radius 18.5 merging into a grey rim round the glass: now scattered at 26-40 (1-2 orb radii off), smaller. **The spear, settled by disassembly (14:30, full report in the session scratchpad `fwcheck/`):** FW's `cast without hands: request N` is NOT a hand check. FW pairs the engine's TESSpellCastEvent (+1) and TESMagicEffectApplyEvent (-1) per spell in a 350 ms debouncer; whichever arrives first dispatches the spear request, the second is swallowed, and an apply event with no spell-cast event before it only adds that log line: the request is identical. Its real hand-state check (`Sostiene`, four casting sources, currentSpell == spell and state 5..7) is only ever asked about two of its own spells (0x80A/0x81D: that is why Wave logged `hand state 6`). And the spear never leaves from a hand at all: its gathering point is FW's own function (RVA 0xAB860: the player's position + 92 up + an offset along the heading), called from the gathering (LanzaLanza, call at RVA 0x4D901) and the launch (MueveLanzas, 0x5DD4B). So 1.56-1.61's caster dressing could never work. **1.62.0** re-points both call sites with the SKSE trampoline (`FWSpearOrigin`, installed at kDataLoaded, guarded byte for byte: both E8 calls must reach 0xAB860 and it must start with FW 1.0.6's prologue, else it logs and leaves FW alone): within a second of an orb `$Spear` cast the point becomes the orb stone's world position (the parent of `ZP_OrbHand0` in the 3P model). The fire-and-forget payloads now cast through the instant caster plainly; the dressing stays only for Wave (concentration through the hand caster). **1.62.0 killed the load** (`SKSE/Trampoline.cpp(215): displacement is out of range`): the SKSE trampoline is allocated next to SkyrimSE.exe and a rel32 call from FW's DLL cannot reach it. 1.62.1 tried `SKSE::Trampoline::create(size, fwModule)` and died the same way: CommonLib scans upward from 2 GB BELOW the module and keeps the first free block, which is just out of range of call sites above the base. **1.62.2** places the two 14-byte stubs (`jmp [rip]` + address) itself: scan upward from 2 GB below the lower site, keep the first free granule within rel32 range of BOTH sites, patch the two displacements with VirtualProtect; every failure logs and leaves FW alone, nothing aborts. Windows.h (via Detours) turns `REX::W32::MEM_FREE` etc. into macros, hence the literal constants. Trap recorded in traps.md. **1.62.3 (15:05):** the 15:00 log showed the hook installed (`stubs at 0x7FFDA8490000 (-985 MB from FW's base)`, `points hooked`) and every tap marked, yet no `moved` line: the redirect read the THIRD-person orb node while the player was in first person, and the hidden model's nodes are not kept in the world (the 400-unit sanity check bailed silently). Now it reads the orb of the view the player is in (`PlayerCamera::IsInFirstPerson`) and logs every bail reason a few times. UNVERIFIED.
- **The wrist is never invented (15:10, after his 15:03 recording: "the arm is crooked and warped in first person"; "moving / running / sprinting also move the orb to the side"):** (1) the free hand turn the solver had chosen (-70 deg of hand twist, the direction the game's clips never use) sheared the first-person wrist. `_orbpose` now takes every hand rotation from a LIBRARY of the view's own mlh_* clips (every third frame, 486/517 wrists, built by tools/21 with the fingers of the same frame) and searches wrist x elbow swivel for the palm closest to up: 3P uses mlh_pretelekinesis's palm-up hand (0.97), 1P mlh_wardcharge's (0.92, elbow swung out 35 deg, the one window the 1P clips do not cover). The wrist is held for the whole clip; only the arm moves. (2) The Self-spell ready pose the game plays while MOVING, `mlh_selfreadyloop` (+ its lead-ins `mlh_preready`, `mlh_preselfcon`), was not in the swap table, so every step swung the arm out to the side: 18 clips a view now, each rest on its own body motion. Deployed 15:15: WRONG AGAIN (his screenshot: hand at the left edge, elbow swung inward, "that's not how elbows work"; 3P "raised too high").
- **Rendered before deploying, and the rig finally understood (15:30-15:50):** `tools/21` scratch renders (`build/tmp/orbvid4/poses*.png`, a stick figure from the 1P `Camera1st` bone) reproduced his screenshots, so the pose is now judged in the render first. Three facts, all measured on the game's clips: (1) the hand bone's z is the forearm axis and the palm is -y (fingers curl toward -y, thumb at -x); (2) with the fingers forward, a positive hand twist turns the palm DOWN, so palm-up needs about -90..-100 of hand twist (the vanilla 3P self-release reaches -66); (3) **the game drives the ForearmTwist bones from that twist: Twist1 (near the wrist) rolls 1.0x the hand's twist about its local x, Twist2 0.5x, every frame** (my earlier "never rolled" reading was wrong). `_orbpose` now: 1P is CONSTRUCTED, not searched: the hand at a fixed spot in the camera's frame (rest (-4, 34, -11) right/forward/up, charge pulled back to y 27, release thrust to y 40), elbow swung 20 deg OUTWARD like the aimed-ready pose, the hand set to palm-up with the fingers 15 deg up, and the twist bones set from the resulting hand twist (-101). 3P keeps the authored-wrist library search (pretelekinesis's palm-up hand), with the reach lowered to shoulder height, a little left and nearly straight (his reference picture) and the twist bones set the same way (-68). Deployed 15:50: the curator's screenshots confirmed BOTH views (3P "I want this" matched; 1P palm-up orb straight ahead).
- **16:00-16:30 follow-ups:** 1P arm moved 11 units left so the orb clears the crosshair (CAM_HAND x -15); 3P hand lowered to 14 units below the shoulder (REACH_DIR up -0.42); `twist_about` now normalises to (-180, 180] (a negative-scalar quaternion had sent 244 deg to the twist bones and flipped the release clip 180 deg in one frame); **the 1P magic MOVEMENT clips** (`mag_walk*`/`mag_run*` 18, `magcast_*` 18 = charge pose, `magic_sprintforward`, `magic_lhand/rhand_1stp_walk/run`) are whole-arm absolute clips the game plays on the move, so tools/21 now gives all 41 the camera-relative orb arm (1P only; the walk/run clips carry the shoulder 5-7 units behind the camera, so the hand pulls in to 93% of the arm there): 59 clips total. Orb look: clouds 3.5x larger (6-11 world units) and black (0.02, 0.005, 0.035), orbit 5 s (was 9), stone darkened (runes 0.30/0.09/0.52, flames 0.28/0.06/0.58 x1.5, diffuse V x0.55). Deployed 16:30. 16:45 ("we lost the arms", "more mist"): the 15:52 log shows all 6 holders found, so the hands were only hidden behind the new black clouds: now every 0.6-2 s, up to 4 out, inset 4 (was 10) so more of each arm clears the glass; plus 8 MIST veils (ZP_OrbCloud8-15, grey-violet 0.16/0.09/0.24, scale 9-12.5, radius 22-30 hugging the glass) next to the 8 black clouds, orb json clouds count 16. Deployed 16:45, UNVERIFIED. The spear-origin hook is VERIFIED in the 15:37 log (`launch point moved to the first-person orb`): FW's own point was already the same spot in first person, so the fix matters in third person.
- **The arms that never were, the clouds measured, the Spear tamed, the whisper (2026-12-31 ~17:00-17:30, all deployed with the game closed, UNVERIFIED):** (1) curator: "clouds were not hiding the arms" / "so your assumption was wrong there". The Hands-of-the-Grave arms had NEVER drawn: `add_hands` copied FW's arm SKINNED (NiSkinInstance on 26 custom `ZP_OrbHand{i}_X##` bones), and a worn nif's skinned shapes are pulled out to the actor skeleton and bound by bone NAME, so shapes on bones the skeleton lacks never render (FW uses the same arm in a world-placed activator, where it works). `tools/_orbarm.py` (new) bakes the arm RIGID with PyNifly: `bone_world(b) @ skin_to_bone(b) @ v == v` on the bind pose (measured, 1e-3), so each vertex goes to its dominant bone's group and into that bone's space; seven pieces per arm, one per bone group the DLL moves (X00 the arm, X10 the wrist, X11/14/17/20/23 the finger chains), parented to the bone nodes so the curl and sway still work; FW's Glow Map shader + alpha per piece, no skin anywhere (530 blocks, 42 pieces, every ref in range). (2) "the clouds you added were a bit small" (his close-up: specks): FW's `MVL_Humo32` smoke quad is **1 x 1 unit**, not the 3.5 I had read off its node in the pit, so every cloud, mist veil and hand puff was 3.5x too small again: `CLOUD_SCALES` 21-30 (black, 8-11 world units against the stone's ~10) and 34-47 (mist), `SMOKE_SCALE` 150 (3.6 world units a puff). (3) "lower its damage by 80% and give it a cooldown ... 2 seconds": the Spear carries no magnitude in FW's records (MGEF `000880` NoMagnitude; the damage is FW's DLL's, from its ini `SpearDamage = 110`), so Prophecy ships an **override of FW's ini** (`src/Prophecy/data/SKSE/Plugins/MarvelliteForbiddenWitchcraft.ini`, SpearDamage 22, everything else MarVell117's line for line; manifest + Patch Collection, which outranks FW) and **Rage 1.63.0** refuses a Spear tap within `spearCooldownSeconds` (orb.json, 2.0) of the last one, logging `tap ignored, the Spear is cooling`; the game's own cast that follows is still swallowed. (4) "add this sound when the Orb casting is charging and loop it while the spells are held charged" (his `MA_WOWSound_Whispery Voice Incantation 03.wav`): `tools/07` `LOOPS` cuts a 7 s seamless loop (body 0.5-7.5 s, the first 0.5 s crossfaded from the clip's next 0.5 s; mono, -3 dBFS; the clip fades out from 7 s) into Patch Collection's `Sound/FX/ZenProphecy/ZP_SoulglassWhisperLP.wav`; **SNDR 0xCA6** `ZP_Prophecy_SoulglassWhisperLP` (MAGConjureReadyLP's shape: Magic category, mono output model, Loop) is NOT on the hidden spell's SNDD slots (its charge would whisper on every Spear tap) but started by **Rage 1.64.0** `OrbWhisperTick` when the orb hand's caster has been charging/ready for `holdSeconds` since the button went down, and faded out (orb.json `whisper.fadeMs` 250) the moment the caster leaves those states or the spell leaves the hand; logged `whisper starts` / `whisper stops`. tools/01's orb.json now carries the live hands/clouds values (0.6-2 s, 4 out, inset 4; 16 clouds, 5 s) that had been hand-tuned in `data/`, plus `spearCooldownSeconds` and `whisper`. Next free Prophecy ID **0xCA7**. Everything in Patch Collection (DLL 1.64.0, orb.json, the ini, the esp, the hand nif). Trap recorded: skinned custom-bone shapes in a worn nif.
- **17:40-18:00 round (curator's 16:28-16:34 log read: the Spear cooldown and the whisper VERIFIED - `tap ignored, the Spear is cooling`, `whisper starts (held 1.01 s, caster state 3)` / `stops` on the release; one 1.00 s hold read as a tap after the whisper had started, a harmless edge):** (1) "clouds now too big": `CLOUD_SCALES` x0.55 (black 11-16, mist 19-26). (2) "I still don't see arms ... they simply don't work": still no rise in any log, so **Rage 1.64.1** traces the first three rises per view (holder world transform, every child's culled flag / world scale / geometry); and the one mechanical fault visible in the rigid build is fixed: FW's arm shader is `0x82400003` = Specular | **Skinned** | Own_Emit | Remappable_Textures | ZBuffer_Test, and a Skinned lighting shader on unskinned geometry binds the skinning technique with nothing to feed it; `_orbarm.py` clears the bit and asserts. (3) "raising in volume by at least 50%": the whisper's SNDR StaticAttenuation 10.13 -> 4.0 dB and the loop cut at -1 dBFS (~2.5x). (4) "remove the spears knockdown": the ini override's `SpearForce = 0` (FW: "0 = stagger only"). (5) "wave of subjugation isn't triggering and holding correctly": Wave is a CONCENTRATION spell cast once at the release, so it ran one tick (log: `caster state after 0`; FW's `wave not held`). **Rage 1.65.0** `OrbHoldTick`: a hold that has passed `holdSeconds` with the live direction reading back casts $Wave AT ONCE and keeps the orb hand's caster dressed (`currentSpell` = Wave, state kCasting, which FW's per-frame `Sostiene` wants) every 20 ms until the button is let go (`Wave hold starts/ends` logged; the hidden spell's own release cast is ignored; the whisper keeps going through it). (6) "when Ravenous swarm is charged and ready to fire play this sound as a tell" / "for cursed bond add [the gasp]": a per-cast `tell` sound in orb.json (`casts.$RavenousSwarm.tell`, `$CursedBond.tell`): the first time a charged hold's live direction lands on that cast, the one-shot plays on the player (`{tag} is charged: tell ... plays`). SNDR **0xCA7** `ZP_Prophecy_SwarmTellSD` (his Young Child Ghost Laughing 4) and **0xCA8** `ZP_Prophecy_BondTellSD` (Haunting Breath Gasp 10), MAGConjureFireSD's shape at 4.0 dB; tools/07 converts both into Patch Collection. Then Hands of the Grave's tell ("add this for the hands"): SNDR **0xCA9** `ZP_Prophecy_HandsTellSD` on his Scary Ghost Moans and Screams 5 (`casts.$HandsOfTheGrave.tell`; the DLL is generic, no rebuild). Wave's tell ("add this for Waves"): SNDR **0xCAA** `ZP_Prophecy_WaveTellSD` on his Scary Horror Hits 10, played by **Rage 1.65.1** as the Wave hold begins (the Wave never waits for a release, so its tell is the start). Next free Prophecy ID **0xCAB**. The 1.65.1 build finished with the game running: deploy parked.
- **The Wave hold, read from his 16:50 log (Rage 1.65.0): `Wave hold starts (held 1.02 s, caster state 3)` -> `left-hand caster was in state 3, interrupted first` -> `restored to 0` -> `Wave hold ends after 0.02 s (the caster left the cast)`; FW's log never mentions the wave.** The generic cast path (1.26.1's "a hand caster left in a cast state refuses the next immediate cast") interrupted the charging caster and the 1.60.0 dressing restored it to 0 after the call, so the hold tick saw a dead caster and FW's per-frame hand check never saw the Wave. Curator: "it's a channeled spell right? then you need to treat it as such, because it doesn't trigger once the casting bar fills". **Rage 1.65.2**: for the held Wave the cast path skips the interrupt and leaves the hand caster dressed (currentSpell = Wave, kCasting) after the cast; the hold tick re-asserts that every 20 ms; `OrbWaveHoldEnd` ends the channel with `InterruptCast(false)` and hands the hidden spell back. The tells worked (`$RavenousSwarm is charged: tell  plays`; the EditorID prints empty - a Spriggit-built SNDR has no EditorID at runtime, cosmetic). Still no `rises` line in that log (1.64.1's trace was not yet loaded: the session ran 1.65.0... it was: no rise logged in 4 minutes with the orb drawn is itself evidence - read the next log). Deploy waits for the game to close.
- **The arms DO render (18:25, curator: "only 1 does and its at the top of the Orb, its so small its barely noticeble"; "it needs to be varied in placement and larger in size"):** the Skinned-shader diagnosis was right. The rest were never seen because at scale 0.067 an arm is 10 units in the stone's frame, rooted at radius 13.5 inside a stone of radius 14.5, under the mist veils at 22-30; and FWFosa.dds is near black (mean 24/255, glow map 18/255), so what did clear the glass was black on black. tools/20: `HAND_SCALE` 0.25 (37.5 units = 13.5 world, 2.6 stone radii, through the mist into the black clouds), the smoke puffs fixed at 10 units whatever the arm scale; `_orbarm.py` bakes the pieces as a Default shader with Own_Emit = a flat violet emission (0.55, 0.22, 0.95) x1.2 instead of the dim Glow Map. **Rage 1.65.3**: every appearance draws its own random direction on the stone (OrbHandState::dir, never into the palm at +y), the holder's rotation rebuilt so its +z points that way and its translate = dir x the authored radius; the six holders are now just six slots. The full-extension trace prints the direction. 1.65.2 deployed 18:3x (game closed); 1.65.3 + the mesh deployed 18:45. **18:50 screenshot: the arms render violet from random spots, far too big at 0.25 ("reduce by 55%"): `HAND_SCALE` 0.11 (5.9 world units, 1.1 stone radii); clouds x0.8 again ("a slight more"). Mesh queued behind the next close.**
- **17:05 log (Rage 1.65.3): the channelled Wave WORKS** - `Wave hold starts` -> FW `hand state 6 with Wave of Subjugation` / `wave held: 10 souls, aimed at nobody` -> 15.12 s later `Wave hold ends (button released)` -> FW `wave released: 10 souls sink`. **But afterwards no hold ever charged again** (curator: "couldn't charge any spells after doing Waves once", "something locked me out of casting"): every later `hold N s released ... waiting for the cast` and taps still fired (the instant caster, hand state 0), so the engine's own charge of the hidden spell never started after 1.65.2's `InterruptCast(false)` from outside at the release. **Rage 1.65.4**: at the button release the engine is left to finish the channel itself (a hand in kCasting with a concentration spell ends on the release as any Wave would), `OrbHoldTick` hands the hidden spell back once the state leaves kCasting (interrupts only if the engine has not ended it in 0.5 s); every hold end also resets the one-hour ignore window; a hold released with the hand at state 0 logs the graph's IsCasting*/bWantCast* variables. Deployed behind the next close; UNVERIFIED.
- 19:10 "arms a little smaller again and less frequent": `HAND_SCALE` 0.085 (4.6 world units); orb.json hands everyMin/everyMax 1.5-4.0 s (was 0.6-2.0), maxOut 2 (was 4). Then 19:20 "the arms also seem to have a cloud attached to the hand, remove that": `HAND_SMOKES` 0 in tools/20 (the 3 puffs per arm gone, 458 blocks; the DLL skips smoke nodes it cannot find). Mesh + json queued behind the next close.
- **19:30 the orb's casts redesigned (curator: "keep the spear as the light attack; everything else make a spell you normally select in the magic menu for the Right hand, they can only be cast when the Orb is in the left hand"; "you can give the right hand the effects the base spell mod gives"; "make cursed bond be the charged spell for the left hand Orb"; "keep spear as the left click light tap"; "balance the mana cost of all the spells as they all seem a little too strong"). Rage 1.66.0 + tools/01:** the left-hand orb keeps two casts, a tap = Spear of the Damned (20 Mana, 2 s cooldown) and a hold until the bar fills = Cursed Bond (60 Mana, the gasp tell at the full bar; `OrbTagForDirection` always answers `$CursedBond`); the direction mapping, the sprint cast and the whole Wave-hold machinery (1.65.0-1.65.4) are gone. The other five are Forbidden Witchcraft's OWN spells for the right hand, listed in orb.json `rightHand` (Soul Reap 45 and Spectral Step 30 with Soulglass, Hands of the Grave 55, Ravenous Swarm 70, Wave of Subjugation 12/s with their talents): `OrbSpellsSync` (every 1 s) AddSpells each while its talent is owned and RemoveSpells it when not (a respec); their Mana is a runtime `costOverride` on FW's record (FW's own 8-12 were a fraction of Enderal's: EGO's aimed spells 39-85 at the median, Firebolt I-VI 17-68); a right-hand charge of one of them without the orb spell in the left hand is `InterruptCast` with the HUD notice "Soulglass must be in your left hand."; the whisper loops through a right-hand charge too and the Swarm/Hands/Wave tells play once at the full bar (the Wave's as the channel begins). FW's grimoire is not in the list, so the DLL is the only source of these spells. The talent texts (occ1-occ5) say so. UNVERIFIED; the FW log should show the Wave held from the right hand natively.
- **19:50, his 17:26-17:34 session on 1.66.0 WORKED** (curator: "ok almost perfect"; FW's log: `bond: Unsent Squire is bound` / `suffers 12`, `spear: ... 2 pierced`). Then: "the mana cost is too low"; "Spectral step lets not add as a spell but ... sprinting and tapping left hand attack while holding the orb, like it was before"; "lower the damage on the spear even more and increase the casting cost of everything else by 50%"; "add a small health cost to the actual spells (not the orb light attack)"; "add a small health leech from the damage dealt by the Spear on enemies effected by cursed bond, this should compensate the health cost"; "all effectiveness and damage should scale with Entropy stat similar to Elementalism and the Sorcery talents"; "reduce the size of the black clouds swirling around the orb by another 20%". **Rage 1.67.0 + tools/01 + the ini:** Spectral Step back on the sprint tap (45 Mana, 8 Health, an orb cast again); Mana x1.5 (Bond 90, Soul Reap 68, Hands 83, Swarm 105, Wave 18/s; the Spear stays 20); `health` per cast (Bond 15, Step 8, Reap 12, Hands 14, Swarm 18, Wave 3/s), taken at the cast (orb casts in CastTags, right-hand F&F at the TESSpellCastEvent, the Wave four times a second while channelled), never below 5 Health; the Bond leech: `OrbBondRemember` (the crosshair actor, else the combat target, else the nearest hostile in a 0.5 rad cone within 1800, plus everyone within 900 of it, for 20 s = FW's BindRadius/BindTime) and `OrbBondLeechTick` (for 2 s after a Spear tap, half of every drop in a remembered victim's Health is restored to the player; any damage in that window counts, a known approximation); FW ini `SpearDamage` 22 -> 15, `SkillScaling` 0.5 -> 1.0 (every FW spell doubles at Conjuration 100, which IS Enderal's Entropy: FW's one knob is linear from level 15, the Sorcery curve is 0.15 -> 1.0 quadratic, so "similar" in the stat, not the shape); clouds x0.8 again (`CLOUD_SCALES` 7-17). UNVERIFIED.
- 20:05 "remove spectral steps health cost and lower the mana cost to 15": Step 15 Mana, 0 Health (orb.json).
- **18:15 round (Rage DLL 1.68.0, built + deployed to PC with the game closed; UNVERIFIED):** four curator asks after his screenshot. (1) "the orb isn't dark enough and has this see through globe thats quite noticable": the globe is the Sigil Stone's `Fx_SphereAdditive` shape (environment-mapped glass shell, BSLightingShaderProperty type 1): `tools/20` now scales that block to 0.0001 (kept so nothing renumbers); `DIFFUSE_DIM` 0.55 -> 0.32, `RUNE_GLOW` x0.7, `DARK_FLAME` x0.6, `FLAME_MULT` 1.5 -> 1.0; 67 orb files redeployed. (2) "Cursed bond doesn't target enemies with lock on": True Directional Movement's API (`src/TrueDirectionalMovementAPI.h`, ersh1's header, requested at kPostPostLoad as `IVTDM1`); while TDM's lock is on, the DLL writes the locked actor into `CrosshairPickData::target/targetActor` right before every orb cast and every tick a right-hand orb spell is charging, so FW's own "whoever you aim at" sees the lock (FW's pick helper at RVA 0x8C7C0 reads the crosshair pick: `OrbAimAtLock`). The DLL's own Bond anchor (`OrbBondRemember`) also prefers the lock. Log: `Orb: $CursedBond aimed at the lock-on target X`, `True Directional Movement API acquired`. (3) "make Waves of subjugation not be able to lift / stun lock Bosses / unique enemies": FW's `WaveLift` is global and its lift decision takes no per-target input, so the DLL refuses the cast instead: while the right hand charges or channels a concentration orb spell (the Wave) and the aimed actor (lock, crosshair, combat target) is unique (`TESNPC::IsUnique`) or carries `ActorTypeBoss` (Enemy Threat's 91 bosses), `InterruptCast` + "The souls cannot hold this one." once per second; orb.json `waveImmune {unique, keywords}`. (4) "make Ravenous Swarm only last 8 seconds and extend per kill by 2 seconds": the ini override sets `SwarmTime = 8` (FW's loader clamps it to >= 4). **The +4 s per kill is hardcoded** and was NOT found in a bounded disassembly pass (no 4.0 literal in the swarm tick's time-limit writes; the elapsed/limit pair sits at +8/+0xC of the swarm entry): it stays at FW's 4 s per kill. Talent texts occ3 (8 s) and occ5 (bosses refuse) updated; next free ID still 0xCAB.
- 18:25-18:30 orb tone: the 18:15 build read as "a little 1 toned now, I like having the light marbling in it still", then (showing the 0.55-dim round) "this tone was good with some darker tones". `tools/20` replaces the uniform `DIFFUSE_DIM` with `DIFFUSE_CURVE = (0.30, 0.60)`: brightness x (lo + (hi - lo) * v^2), so the bright veins keep roughly the 0.55 round's brightness and the dark texels drop to 0.30; `RUNE_GLOW`, `DARK_FLAME` and `FLAME_MULT` back to that round's values (0.30/0.09/0.52, 0.28/0.06/0.58, 1.5); the glass shell stays removed. Deployed when the game closed; unverified.
- **18:40 Entropy damage curve (Rage DLL 1.69.0, deployed; UNVERIFIED).** Curator: "I only have 5 entropy stat and the damage of things is too high for only 5", "it needs to hit 25 before dealing ok damage". FW's `SkillScaling` only ADDS from level 15 (gain 1 + s(skill-15)/85), so the ini values were the floor. Now the DLL rewrites six FW damage settings once a second from the player's Conjuration (Enderal's Entropy): value = ini base x curve(E) / FW's own gain, curve = 0.15 + 0.85 x ((E-1)/99)^1.5 (15% at 1, 22% at 15, 27% at 25, 44% at 50, 100% at 100; Elementalism's shape with a gentler power). Knobs (FW 1.0.6 ini globals from the disassembled loader, `tools/01` `FW_DAMAGE_KNOBS`, orb.json `damageCurve`): SpearDamage 0x1BB4BC, PitDamage 0x1BB4D4, SwarmDamage 0x1BB4E4, ReapDamage 0x1BB4F0, MarchDamage 0x1BB528, NightGuardDamage 0x1BB554. Safety: before the first write every live value must equal the shipped ini's (else `damage curve OFF` in the log and nothing is touched: another FW build or ini). FW's hardcoded "plus X% of the victim's health" parts do not scale. Durations/reach keep FW's gain. Log: `Orb: Entropy N: FW damage xS ... (= P% of the full values)`.
- **18:55 orb look settled by picture:** the 18:30 contrast build read in game as a flat painted purple ("lost that marbled Orb look"); the curator sent the picture he wants = the 0.55 round WITH the glass shell (the marbling is the stone's diffuse at 0.55 under the environment-mapped `Fx_SphereAdditive` shell and its top highlight). `tools/20`: `DIFFUSE_CURVE (0.55, 0.55)`, `GLASS_SCALE 1.0`, glow/flame at that round's values. Deployed when the game closed. Lesson: the "see through globe" complaint and the marbled look are the same shell; dim the stone, never remove it.
- **19:55 "it doesn't look like you changed it" (his 19:44 launch was after the 19:41 deploy, so it WAS the new build):** the 18:55 restore wrote the shell's scale as 1.0, but the vanilla `Fx_SphereAdditive` is at 2.2287 like every other sphere of the stone, so the glass sat hidden inside the stone: no highlight, flat purple. `tools/20` now asserts the vanilla 2.2287 and leaves it. Redeployed when the game closed. Still unverified against his picture; if it is still too dark the next lever is `DIFFUSE_CURVE` upward (his picture may be the pre-16:20 brightness: diffuse 1.0, glow 0.62/0.22/1.0, flames 0.50/0.12/1.0 x2.5).
- **20:05 "wave of subjugation should be a capstone":** occ5 now follows Procession of the Dead (occ9; the tide the Wave grows from) instead of Soulglass, is in `EXTRA_CAPSTONES` (level 30, `CAPSTONE_LEVEL`) and sits at the blade's far edge past the Long Night in the layout (-5.4, 3.4); text gains "the orb's crowning spell". The Occult line is Soulglass -> Ravenous Swarm -> Restless Legion -> Procession -> Wave. Regenerated, deserialized and deployed (esp + UI json) with the game closed; unverified. Same message: "the powers from the mod like Marionette seem to have very long cooldown, I've been unable to actually test them": the five Occult shout talents use the tree-wide `SHOUT_COOLDOWN` 200 s (the Long Night `LONG_COOLDOWN` 600 s), the same as every other tree's; FW's log shows Death Pact fired (`pact: over (time)` 20:01) and Marionette never did (`0 puppets` throughout). Testing tip given: `player.setav ShoutRecoveryMult 0` in the console removes every shout cooldown for the session (set it back to 1).
- **20:30 "the powers never reset their cooldowns" (the five Occult talents):** his FW log shows them firing (`march: over` 20:13:40, `pact: sealed for 300 s` 20:13:46, `legion: calls 5 bodies` 20:13:57, nothing for a puppet) and the Papyrus log has no Prophecy error, so the hidden cooldown effect or its display is the suspect; the script refuses silently with only a notification, which the logs cannot see. **Finding that changes the design:** Enderal ALREADY gives every shout its own timer. `_00E_Game_TalentCooldownSC` (`ScriptsEnderal`, on the player through `_00E_Game_AbTalentCooldown`, hooked by `_00E_Game_TalentControlSC.OnSpellCast`) saves the equipped shout's remaining voice recovery when another shout is equipped and restores it on re-equip. So the 2026-11-05 premise behind the hidden cooldown spells ("a shout's RecoveryTime is one clock shared by every shout") does not hold in Enderal. The five Occult shouts now use the native way (`convert_powers_to_shouts(..., native_cooldown=True)`): the word's `RecoveryTime` IS the cooldown (200 / 600), the HUD shows it, and the effect carries no `CooldownSpell`/`CooldownEffect` (`ZP_CastFromFileEffect` skips both when empty; the cooldown spell/effect records `0xC82/0xC83` etc. are still written, unreferenced). Deserialized + deployed with the game closed; unverified. The other seven converted talents (Wrath, Force of Nature, Legion, Fan the Hammer, Ice Shot, Veil Wyrm gates, Stomp) keep the hidden-spell design for now: migrate them the same way if the curator wants the HUD timer there too.
- **20:45 "they all have the same cooldown so if I use one i can't use the others, that is not what I want at all":** in his game Enderal's cooldown script did NOT separate the shouts (the voice recovery was shared as the November note said; `_00E_Game_TalentCooldownSC` only saves/restores on equip and evidently does not run for these), so the 20:30 native design is withdrawn. New design, independent of both the voice recovery and magic effects: each Occult shout talent keeps its own ready time in a GlobalFloat (`<EditorID>_ReadyAt` 0xCAB-0xCAF, game days; next free ID 0xCB0). `ZP_CastFromFileEffect` gains `ReadyAt` / `CooldownSeconds` / `TimeScale` (00003A): refuses with `<NotReady> (N s)` while game time is before ReadyAt, else stamps now + seconds x TimeScale / 86400 and casts (sleeping/waiting shortens a cooldown; a relaunch does not break it, unlike real time). Word `RecoveryTime` back to 3 s; the hidden cooldown spell stays unwired; the script keeps the old `CooldownEffect` path for the other talents. Recompiled (Zen Traits source = the Patch Collection's `Source/Scripts`), deserialized, deployed with the game closed; unverified. Earlier "never reset" (old design) stays unexplained.
- **20:55 the Occult unlock path** (curator: "Soulglass > Curse Bond > Ravenous Swarm + Hands of the Grave (as branching nodes, Spectral step as an off shoot node), soul reap + Death pact + procession of the dead after and then: Long night of solace, Waves of subjugation and Restless legion are capstones"; "add in some mana regen and flat health nodes too"): Spectral Step (occ11, perk 0xCB0) and Soul Reap (occ12, 0xCB1) are talents of their own now (orb.json gates `$SpectralStep` / `$SoulReap` on them; Soulglass alone = the Spear); four stat talents `OCCULT_STATS` 0xCB2-0xCB5 with abilities 0xCB6-0xCB9 (Grave Vigour +25 Health off the root, Whispering Well +10% Mana regen after Procession, Deathless Flesh +25 Health after Soul Reap, Soulfed Mind +10% Mana regen after Death Pact). Path: Soulglass -> Cursed Bond -> {Swarm, Hands, Spectral Step}; Swarm -> Soul Reap -> Deathless Flesh -> **Restless Legion** (capstone); Swarm -> Procession -> Whispering Well -> **Wave** (capstone); Hands -> Marionette / Death Pact -> Soulfed Mind -> **The Long Night** (capstone, needs Marionette too). `EXTRA_CAPSTONES` += occ7, occ10 (LevelReq 30 verified in the quest list; perks 186). Layout: all 16 Occult nodes placed by hand in ProphecyV3 tools/01. Next free Prophecy ID 0xCBA. Card prompts for the six new talents appended to the prompt sheet. Deployed (esp + UI json + orb.json), unverified.
- **21:05 "this needs tidying up there's lines overlapping with each other"** (screenshot): two causes. (1) A generator bug: `weave_stats` puts a tree's W2 stat talent before `ns[-1]`, and since the Occult nodes were appended to the Necromancy list, Bone Armour had slid in front of the LAST Occult node (The Long Night this morning, Soulfed Mind at 20:55) and Legion of the Damned had lost it; `FAITH_CAPSTONE['Necromancy'] = 'nec5'` pins it. (2) The Occult capstones sat inside the scythe's blade. New hand layout in ProphecyV3 tools/01 (blade swung higher: Bone Armour (-1.6, 4.5), Legion of the Damned (-3.6, 4.9); the orb cluster in four tiers with the three capstones in a row beneath the blade) and a new `src/ProphecyV3/tools/02-render-map.py` that draws any tree from the UI json (the game's mx/my) and asserts no two edges cross, no node within 0.6 of a foreign edge, none closer than 0.9: clean. Deployed esp + UI json, unverified in game.
- **21:10 Occult cards:** the curator's ten PNGs (`…/.codex/generated_images/…/New Prophecy icons 2.0`, 1254 px square) converted with tools/02 to `ProphecyPics/ZP_Prophecy_{Soulglass,CursedBond,HandsoftheGrave,RavenousSwarm,WaveofSubjugation,Marionette,RestlessLegion,DeathPact,ProcessionoftheDead,TheLongNight}.dds` and deployed to the PC (131 cards). Spectral Step and Soul Reap followed at 21:20 (133 cards); stat talents never have cards.
- **21:30 "this should also apply to legendary enemies, unique named enemies and bosses" (the Wave refusal):** Rage **1.70.0**: `waveImmune.spells` in orb.json, actors carrying one of the listed spells are immune too (`Actor::HasSpell`). Legendary Enemies Enhanced marks a legendary by adding `LegendaryEnemies_MutationMonitor 000803:EnderalLegendaryEnemiesEnhanced.esp` (its `LegendaryEnemies_Script.pex`, disassembled with tools/pexdis.py: the roll adds MutationMonitor + BuffAb, VFXAb optional, SetDisplayName optional). Unique = the NPC's Unique flag (already), boss = `ActorTypeBoss` (already, Enemy Threat's 91). A missing plugin is only logged. The refusal still keys on the AIMED actor: a boss standing inside the Wave's area while a bandit is aimed is still lifted (FW decides the area's targets). occ5 card text updated. Built, deployed DLL + esp + jsons, unverified.
- **21:40 "have it only work on lesser enemies, the tag we have where they have to be under your level":** Rage **1.71.0**: `waveImmune.aboveLevel` (default true): an aimed actor whose level is above the player's is refused too, the Cryo Grenade's lesser-enemy rule (`ZP_CryoFreezeEffect`: level <= player's, no ActorTypeBoss, not Unique) plus the legendary marker. The refusal log line now prints both levels. Card text: "Only lesser enemies can be held: anyone above your level, bosses, legendary enemies and the unique are refused by the souls." Deployed DLL + esp + jsons, unverified.
- **21:50 "In the descriptions to the Soulglass and Cursed bond can you explain the mechanic, of tap to fire Spear (rename this to Eldritch blast) and also grant the same bonus synergy we had with Witchbolt":** the Spear is **Eldritch Blast** on the cards (occ1 explains equip -> floats over the left hand, tap the left cast key = Blast at 20 Mana / 0 Health / one per 2 s, hold = the charged casts; occ4 explains hold-until-full = Bond at 90/15 and the Blast's leech; an assert after `ORB_CASTS` keeps the quoted numbers honest). FW's spell keeps its own name (never shown). Rage **1.72.0** `blastBonus` in orb.json = Reversal Shadow's rule: a victim burning with Triumvirate's `TVR_Warlock_Balefire_Effect_WitchBolt 1BEBB6` takes +20 flat from every Blast. FW deals the Blast's damage in its own code, so the DLL snapshots every live actor within 5000 that carries the effect when the tap fires (`OrbBlastWatch`, in the cast task) and for 2 s pays the bonus once to each whose Health dropped (`OrbBlastTick`, after the Bond leech in the 1 s sync); the Bond leech sees the bonus like any Blast damage. Flat, not on the Entropy curve (the original is flat too). Deployed DLL + esp + jsons, unverified.
- **21:11 crash while loading a save** (first launch with everything since 20:34): `crash-2026-12-31-21-11-55.log`, access violation in the save-load thread (`BGSSaveLoadManager`, `BSSaveDataSystemUtility::Entry` on the stack, no mod frames; Engine Fixes only in the stack scan). Papyrus log was 2 s into binding the save's script properties, no Prophecy line at all. Our YAML round-trips (Spriggit re-serialize of the built esp: ReadyAt/TimeScale present, no duplicate FormIDs). Not attributable from the log; if it repeats on the same save, bisect: Rage back to 1.69 first (rebuild from git + the two OrbWaveImmune edits reverted), then the esp. The 20:18 crash the same evening was Immersive Equipment Displays + Light Placer (BSTriShape on `ImpExtWall01`), not ours.
- **Card art prompts, Occult (2026-12-31 18:50):** the ten new Occult majors (Soulglass, Hands of the Grave, Ravenous Swarm, Cursed Bond, Wave of Subjugation, Marionette, Restless Legion, Death Pact, Procession of the Dead, The Long Night) have no `ProphecyPics/<EditorID>.dds`. Sheet: `outputs/art-prompts-prophecy-occult-2026-12-31.md` (copy in the curator's `Pictures/Zenderal New Icons/`), STYLE - OCCULT = the Legion of the Damned / Soulrender cards' linocut look, bone-grey on black with ONE accent, deep violet soul-light (the orb's colour), the crowned lich as the recurring caster, Soulglass drawn over the LEFT palm. PNGs to `outputs/trait-icons/`, then `tools/02-convert-thumbnails.py`.
- **Card art prompts, 2026-12-30 evening:** 33 major talents have no card (`ProphecyPics/<EditorID>.dds` missing in Patch Collection): the 9 Druidic rework nodes (Gust, Tornado, Storm Cloud, Entangle, the 4 Aspects, Full Moon), Shadow Clone, the 6 Sorcerer's Wand nodes, and the 17 Bladestaff-Sorcery + Gadgets nodes already prompted on 2026-12-11's `NEW-TALENT-PROMPTS.txt`. One sheet covers all of them: `outputs/art-prompts-prophecy-2026-12-30.md` (copy in the curator's `Pictures/Zenderal New Icons/`), style blocks matched to the existing cards per tree (Druidic = moss green on bark, leaf-clad figures; Shadow = black hooded assassin, moon-silver glints; Sorcery = icy cyan, the pointed-hood sorcerer; Gadgets = pale teal clockwork). PNGs go to `outputs/trait-icons/`, then `tools/02-convert-thumbnails.py`.
- **Card art, 2026-12-30 night:** 21 of the 33 cards drawn by the curator (ChatGPT, from the sheet above; sources archived as `outputs/trait-icons/ZP_Prophecy_<EditorID>.png`, originals in the curator's `.codex/generated_images/.../New Prophecy icons 2.0` as `Druid-01..09`, `Sorcerer-NoBlueEyes-01..12`): the 9 Druidic rework nodes, the 6 wand nodes, and Flame/Frost Attunement, Misty Step, Breath of Flame, Mantle of Flame, Frostwind. Converted by `tools/02` into `src/Prophecy/assets/interface/ProphecyPics/` and installed in Patch Collection (109 cards). Still without a card (12): Chaff, Juggernaut Chassis, Silent Mender, Landmines, Cryo Grenade, Starling Power Armor, Shadow Clone, Arcane Bladestaff, Storm Attunement, Winter Skin, Storm Call, Lightning Cowl.
- **Card art, 2026-12-30 23:50:** the curator's second batch, 23 PNGs already named by EditorID: the 11 remaining Bladestaff-Sorcery + Gadgets cards (Arcane Bladestaff, Storm Attunement, Storm Call, Lightning Cowl, Winter Skin, Chaff, Juggernaut Chassis, Silent Mender, Landmines, Cryo Grenade, Starling Power Armor) and fresh versions of the 12 wand / flame / frost cards from the numbered batch, which now replace them (the numbered versions kept as `outputs/trait-icons/old-2026-12-30-numbered-*.png`, outside the converter's pattern). Converted and installed in Patch Collection (120 cards). Shadow Clone followed at 23:55 (121 cards): **every major talent now has a card.**

**2027-01-01 12:17: talent implements are worthless.** Curator: "The value of Soulglass, Wand and Bladestaff should be 0 so people can't exploit respec to sell the item" (a respec refunds the talent and the talent hands the implement out again, so gold value = a sell loop). `tools/01`: Soulglass ARMO `0xCA2` Value 900 -> 0, Arcane Bladestaff WEAP `0xB96` Value 600 -> 0; the eight Hogwarts wands are SorceryWand's (its generator, see that doc). Read back from the built esp (DATA value 0 on both). Esp + UI json deployed to Patch Collection, game closed. No save impact: gold value is a base-record field.

**2027-01-01 13:10: reforging the Arcane Bladestaff at any blacksmith forge.** Curator: "lets allow user to reforge their wand and Bladestaff to the other models at a blacksmith forge". `tools/01` `write_bladestaff_models`: the staff in each of Shepiao's other ten Bladestaff of Skyrim meshes (the mod is ticked in Ultra, its plugin never loads; `reference/mods/BladeStaff` serialized for lookup) - STAT + WEAP per material `0xCBA-0xCCD` (`BLADESTAFF_MODELS`, copies of 0xB9C/0xB96 with mesh, name `Arcane Bladestaff (Iron)`... and Skyrim material keyword swapped; Nordic/Stalhrim/Dragonbone carry none, theirs are DLC-stub keywords; bounds = ours, not Shepiao's odd ones) and 110 COBJs `0xCCE-0xD3B` at `CraftingSmithingForge 088105`, one per ordered pair: Items = the eaten staff x1, condition `GetItemCount` it >= 1 (so only the staff you carry offers its ten recipes), CreatedObject the other. Free (the staff is worth 0). The original 0xB96 is now named `Arcane Bladestaff (Elven)`. Every variant carries `ZP_Bladestaff 0xB95`, which is all the Rage DLL, the OAR overlay, the NASC fork and the hit detour key on; the root's gift and the effigies' staff stay 0xB96. **Next free Prophecy ID 0xD3C.** Wands: SorceryWand.md, same minute. Built clean (no duplicate FormKeys), esp + UI json deployed to Patch Collection, game closed; unverified in game (forge menu, 1P mesh of each variant, combos on a reforged staff).

**2027-01-01 19:50: Firearms reordered with two roots; Artificer's Tinkerer a side talent; Elemental Rounds 25.** Curator: "Blade and barrel is starting node for pistols followed by Ricochet rounds / Bleeding Shot for Muskets / Buff Elemental Rounds to 25 damage / have Quick reload as the 3rd node / Players can choose to start on muskets or pistols", then "for Artificer allow Utility Droid to be chosen as a 2nd node make Tinkerer a side optional node". Firearms in `tools/01` TREES is now Bleeding Shot (root) -> Elemental Rounds -> Quick Reload -> Run and Gun -> Hardened Nerves -> Deadeye (the musket line) and Blade and Barrel (root) -> Ricochet Rounds -> Hair Trigger -> Point Blank -> Coup de Grace -> Fan the Hammer (the pistol line); Steady Aim has both roots as parents (ZP_ProphecyMenu's ParentA/ParentB are OR), Leather Duster off Bleeding Shot, Quick Breath off Elemental Rounds, Powder Lungs off Quick Reload, Bandolier off Run and Gun. Gadgets: Smokescreen, Utility Droid, Landmines, Cryo Grenade, Tinkerer and Toolbelt all hang straight off Explosive Tripwire; nothing needs Tinkerer. Both trees left `STAT_NODES`/`weave_stats` for `HAND_STATS` (their stat talents written into TREES by hand, in the 2026 woven order, `gst6`/`dst6` in `HAND_W2` so Deadeye and Overclock stay level-30 capstones). **Every one of the 186 perk FormIDs is unchanged** (quest Perks array compared before/after: identical; only ParentA/ParentB of 12 talents changed), so saves keep their talents; a save that holds talents whose parents moved (say Quick Reload without Elemental Rounds) simply keeps them. `ELEMENTAL_FIRE = 25` feeds the musket hit spell (`GunHitSpell 0x910`) and Hair Trigger's pistol hit spell (`0xB17`) and the card text. Layout: Firearms shape redrawn (musket line the top stroke, pistol line a sling under it, Steady Aim the butt plate between the roots), Tinkerer moved to the nut's centre; `02-render-map` reports no crossings for both. Built clean; esp + UI json deployed to the Patch Collection 19:47 (game closed, cmp identical); unverified in game (two spokes on the dial, both roots buyable at once, Elemental Rounds 25 on a musket hit).

**2027-01-01 20:15: Bleeding Shot's musket bleed moves into the Rage DLL (1.73.0); pistols scale with Marksman; Firearms audit.** Curator: "Bleeding shot doesn't apply its Damage over time", then "please check all the Firearm talents actually work" and "also try add a scaling damage curve with pistols with the marksman stat". His Rage log (20:02-20:09) shows a musket in hand 20:04-20:06 (`bPerkQuickDraw false -> true (musket in hand: true)`), then dagger + pistol. The 2026-11-08 Papyrus relay (`0xB4A` + `ZP_CastOnTargetEffect`) was never verified and there is no Papyrus log (logging is off in Ultra since this morning), so rather than guess at the relay the bleed now goes the way Hair Trigger's pistol bleed does, which GreaseLord saw work in November: `MusketTalents` in the DLL, on the player's `TESHitEvent` whose source WEAP `IsCrossbow()` (every musket: 54 crossbow-type records across DAR Rifles, Ordo's two plugins, all with `WeapTypeBow` too), once per victim per 0.15 s, `CastSpellImmediate` of `ZP_Prophecy_SeismicStomp_Bleed 0x933` with Bleeding Shot owned and the target alive; JSON `muskets` (`bleedingShot`, `elementalRounds`, `bleedSpell`). The relay effect left the gun hit spell `0x910` (13 effects now; the MGEF record stays, unused). **Every musket hit is logged** (`musket hit on X with W: Bleeding Shot cast (bleeding now: true/false), Elemental Rounds owned/not`), and Hair Trigger's cast is logged the same way (`pistols.bleedEffect 0x934` read back) - the next log is the verification. **Marksman curve:** every player pistol shot adds `marksmanMax x (Marksman/100)^marksmanPower` of the shot's damage (`PISTOL['MarksmanMax'] 1.0`, `MarksmanPower 1.5`: +6% at 15, +35% at 50, +100% at 100) through the existing bonus-damage spell `0xB19`, talent or not, because the shot is a flat enchantment magnitude the skill never touched (bows and muskets scale through the weapon formula); logged per shot with the shot's base. Marksman is `ActorValue::kArchery`.

*Firearms audit (static + today's log), per talent:* Quick Reload = ability `0x97C` (WeaponSpeedMult x1.3, crossbow-type) + `bPerkQuickDraw` set by the DLL - the flag flipped in today's log, the graph binding was verified 2026-10-22. Elemental Rounds = the gun hit spell's fire (25), perk entry gated on item type 12 + `WeapTypeBow` - the curator saw its fire in November (on bows, pre-gate), muskets satisfy both gates (checked); landing on a musket hit after the 2026-11-17 gate is not yet observed. Bleeding Shot = the DLL now (above). Run and Gun = `bPerkQuickShot` via the same tick - not exercised in today's log (only QuickDraw flipped: talent not owned, or Enderal's own Ranger-type perk 069CD4 owned, which makes the DLL stand aside). Deadeye = Ordinator's Snipe effects on the gun hit spell + its gated entries; the curator heard its shot sound 2026-10-23, post-gate unverified. The six stat talents = PerkAbilityEffect abilities, the mechanism of all 66 stat talents. Ricochet Rounds = VERIFIED today (two bounces logged). Hair Trigger = +25 chance in `Ricochet()` (in the chance sum) + the hit spell, now logged. Point Blank / Coup de Grace = bonus spell + stagger on the pistol hit; no bonus line today (none close / Coup not owned) - with the curve every shot now logs, so the next log shows them. Blade and Barrel = VERIFIED today (`melee hit ... reload sent`, marker on/off); its x1.25 melee entry on the marker ability is not measured. Fan the Hammer = `FanActive()` makes every hit ricochet + the Flintlock script's 0.1 s timer reloads + the slow-time spell; nothing in today's log, unverified. Built (`build-1730.log` clean), `compiled/ZenProphecyRage.dll` updated; DLL + JSON + esp + UI json deployed to the Patch Collection 20:20 (game closed, cmp identical).

**2027-01-01 20:35: Elemental Rounds heads the musket line; its hits strip half the target's armor (Rage DLL 1.74.0).** Curator: "have Elemental Rounds be the starting node, add a 50% armor strip / pen to the muskets once shot with an elemental round", then "Elemental rounds > quick reload > Run and gun > Bleeding shot". Musket line now Elemental Rounds (root) -> Quick Reload -> Run and Gun -> Bleeding Shot -> Hardened Nerves -> Deadeye; Steady Aim off Elemental Rounds or Blade and Barrel; the side stats keep their talents (Quick Breath off Elemental Rounds, Powder Lungs off Quick Reload, Bandolier off Run and Gun, Leather Duster off Bleeding Shot). Perk IDs unchanged (quest array compared: identical), six parent links moved. **Armor strip:** `write_elemental_sunder` - MGEF `ZP_Prophecy_ElementalRounds_Sunder 0xD3C` (Script archetype on `ZP_CryoSunderEffect`, `ArmorFraction` `ELEMENTAL_SUNDER['Armor']` 0.5: takes half the target's DamageResist and gives exactly that back when it ends; a new hit replaces the running one, the script's 0.3 s wait lets the old one restore first; `IsHostileToActor PlayerRef` so followers are spared) + spell `0xD3D` (TargetActor, Duration `ELEMENTAL_SUNDER['Seconds']` 10). The DLL's `MusketTalents` casts it on every musket hit with Elemental Rounds owned (JSON `muskets.sunderSpell`), muskets only as asked - pistols get the fire through Hair Trigger, not the strip. The log line now ends with the victim's armor after the cast (`armor N`; the script cuts 0.3 s later, so the number is the pre-cut value - a second hit within 10 s shows the cut one). Card text: "...and strip half the target's armor for 10 seconds (the fire reaches your pistol shots too, once you know Hair Trigger)". Firearms shape: the top stroke reordered to match, no crossings. **Next free Prophecy ID 0xD3E.** Built (`build-1740.log` clean), `compiled/` DLL updated, DLL + JSON + esp + UI json deployed to the Patch Collection 20:35 (game closed, cmp identical); unverified in game.