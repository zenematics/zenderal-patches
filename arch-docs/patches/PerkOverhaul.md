# PerkOverhaul

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Perk Overhaul.esp` + `.pex`
- **Block:** `0x800–0x8FF`

Class perk rework on top of EGO, one class at a time. Blade Master `069D52`: crit +25 (EGO +10), sword/dagger crits heal 10 via PE `OnCriticalHit`. 13 Trickster archery MESGs name muskets (text only; generated `tools/01`). Replica `069CD6`: +30% per bow/musket hit to drop one ammo on the target (PE `OnWeaponHit`). Vagrant light armor (2026-11-13, `tools/02`): Wind Walker/Perfect Fit/Snakeblood/High Dexterity get As a Leaf / 10% cheaper spells / Into the Maelstrom / Wardancer (global `0x804`, ability `0x805`–`0x806`); live copy in Patch Collection. Infiltrator Pickpocket `069D39` (2026-11-20, `tools/03`): Ordinator's Thief's Eye + Crime Wave via start-game quest `0x807` (HasPerk check, PERK not overridden), jewel/gem FLSTs `0x808`–`0x80D` from EGO's loot lists; MESG `069D85`. Ten more Ordinator thief add-ons (`tools/04`, `0x80E`–`0x81B`, quest `ZEN_PO_Thief 0x81A`): **owns** Swindler, Silent Feet, Pickpocket, Warrior of the Shadows, Knife Thrust, Expert Locksmith, Master Thief PERKs + 10 Infiltrator/Trickster MESGs; run tools 01 → 02 → 03 → 04 → 06. **Concoctions** (2026-12-27, `tools/05` meshes, `06` records, `0x81C`–`0x89D`, next free `0x89E`): the Vagrant memory Experimenter `069D16` also teaches six thrown oils (Fire/Ice/Shock/Poison/Corrosive/Silver), brewed at the alchemy bench through a second crafting menu (SureAI's smelter pattern: Activate choice + our bench in the ability cell) and thrown with the power *Throw Concoction* (hold = choose) via Prophecy's `ZP_GadgetThrow` (needs its `.pex`, no master); fire/shock/poison damage scales with Alchemy; the first build's six floating memory stars are retired IDs; unverified in game. **Owns** each reworked PERK and its Hero Menu MESG (change both). Needs powerofthree's Papyrus Extender; load after EGO. Unverified in game

- **Source:** `src/PerkOverhaul/`
- **Ships:** `Zenderal - Perk Overhaul.esp` (ESL; masters `Skyrim.esm`, `Update.esm`, FS, `Enderal SE - Gameplay Overhaul.esp`) + `ZEN_PO_BladeMasterCritHealSC.pex`
- **Requires:** powerofthree's Papyrus Extender (`PO3_Events_AME.RegisterForCriticalHit`)
- **FormID block:** `0x800–0x8FF` reserved for the overhaul; `0x800–0x81B` used
- **Status:** built 2026-10-21, Spriggit round trip identical (bar property sort order). **Unverified in game.**

Zenderal's rework of Enderal's class perk trees, on top of EGO. One plugin that grows class by
class; every perk it touches is EGO's winning record copied verbatim with only the reworked values
changed. Before adding a perk, run the live overrider scan (below) — if another list plugin touches
the PERK or its MESG, this plugin must forward it too.

## How Enderal shows a perk

Each class perk is a PERK plus a MESG (`_00E_Message_<Class>_<Perk>`) that the Hero Menu shows as
the description and unlock button. **Change both** — the PERK's own `Description` is not what the
player reads. EGO overrides the MESGs with its own English text (and German PERK names; EGO is not
localized), so copy the MESG from `reference/mods/EGO/Messages/`, not from base.

## Blade Dancer

### Blade Master — `069D52` (PERK) / `069E31` (MESG)

Report (2026-10-21): Blade Dancer feels weak next to two-handed.

| | Base Enderal | EGO | Zenderal |
|---|---|---|---|
| Weapons | one-handed swords (`WeapTypeSword 01E711`) | swords **or** daggers (`+ WeapTypeDagger 01E713`) | EGO's |
| `CalculateMyCriticalHitChance` | +10 | +10 | **+25** |
| On crit | — | — | **+10 Health** (sword/dagger crits only) |

**[verified]** in `reference/base/Skyrim/Perks/` and `reference/mods/EGO/Perks/`. Live scan of the
`Ultra` profile: only EGO overrides `069D52` and `069E31`.

The heal is a perk `Ability` entry → `ZEN_PO_BladeMasterCritHealAb 000800` (SPEL, Ability) →
`ZEN_PO_BladeMasterCritHealME 000801` (MGEF, Script, HideInUI; copied from Enderal's
`_00E_AbEnterBleedout 0F8628`) → `ZEN_PO_BladeMasterCritHealSC`. The script registers for Papyrus
Extender's `OnCriticalHit` on effect start, and on each crit whose aggressor is the perk's owner and
whose weapon carries `WeapTypeSword`/`WeapTypeDagger`, `RestoreActorValue("Health", HealAmount)`
(`HealAmount` = 10, a property on the MGEF). There is no vanilla perk entry point or condition for
"this hit was a crit", which is why this needs PE.

Unverified: whether PE's `CriticalHit` event source fires for NPCs (the engine's `CriticalHit` event
feeds the player's crit stat) — irrelevant here, since the script ignores any aggressor that isn't
the ability's owner.

## Trickster (archery)

### Musket wording on the archery Hero Menu texts (2026-10-22)

Request: the archery perks' text should name muskets. **Text only — every archery perk already
applies to muskets [verified]:** Ordo Legionis' muskets are crossbow-type WEAPs (`AnimationType:
Crossbow`, `GetEquippedItemType` 12) that also carry `WeapTypeBow 01E715`.

| MESG | Perk | Why muskets already count |
|---|---|---|
| `066858` Strong Bowstring | `069CF0`/`085AB5` | `HasKeyword 01E715` |
| `066856` Skilled Hands | `06685F` | Enderal SE - Crossbows' copy: item type 7 **or** 12 |
| `066857` Eagle Eye | `066867` | `HasKeyword 01E715` |
| `069D6F` Concentration | `069CD2` | `HasKeyword 01E715` |
| `05BD2E` Thief Apprentice | `069CD1` | EGO ability `001DAA`: item type 7 or 12 |
| `069D70` Ranger | `069CD4` | `bPerkQuickShot` graph flag (crossbow reload root reads it) |
| `069D71` Rapid Shot | `069CD5` | `PerkAbQuickShot 106642` (Crossbows' copy: 7 or 12) + `bPerkQuickDraw`, which plays the crossbow reload at 1.3× ([`Prophecy.md`](Prophecy.md)) |
| `069D73` Expert Locksmith | `069CD7` | `HasKeyword 01E715` |
| `069D74` Fatal Shot | `069CEA`/`085AB2` | `HasKeyword 01E715` |
| `069D75` Master of the Bowstring | `069CED` | `HasKeyword 01E715`; slow-time ability `103AD8` unconditioned |
| `069D76` Eye of the Storm | `069CEC`… | EGO's spell `03A472`: item type 7 or 12 |
| `069D77` Shadow Player | `069CEE` | `HasKeyword 01E715`; EGO ability `001DEF`: 7 or 12 |
| `069D78` Master Thief | `069CEF` | arrows' stagger: the perk's ability, no weapon check |

Live scan: EGO is the only other plugin on any of these MESGs (base Enderal wins `066857`, `069D70`,
`069D75`). Left out: Flame Shot `069D6E` (owned by [`FlameShot`](FlameShot.md), already says
"flame musket balls") and Replica `069D72` (lockpicking only). Only the MESGs changed — PERK
`Description`s untouched, so no PERK overrides (Skilled Hands' PERK is Crossbows', which this plugin
does not master). Rapid Shot keeps EGO's "20%" although the effect is ×1.3.

Generated: `python -I src/PerkOverhaul/tools/01-build-archery-musket-text.py` (copies the winning
MESG, asserts each replacement matches once). The three base-sourced records keep all their languages
in the YAML; Spriggit writes only English into this non-localized plugin, so a round trip collapses
them — expected.

**Wording (2026-10-26, curator):** every node that works with both says **"muskets or bows"** (musket first;
"musket balls or arrows" for the ammo), Replica's PERK description included. Noticed then: the MO2 mod
`Zenderal - Perk Overhaul` was **disabled** in the Ultra profile (`-` in `modlist.txt`) while its plugin was
ticked, so none of this patch was in game.

### Replica — ammo recovery (2026-10-23)

Request: Replica (`069CD6`, base Enderal's: `ModLockpickingKeyRewardChance` 100) also gives a 30% chance
to recover ammo used on a now-dead target.

How the engine already does it: a bow/crossbow projectile that hits an actor is put into the target's
inventory with probability `iArrowInventoryChance 10EAD8` — 33 in base Enderal, **25 under EGO
[verified]** — which is why arrows and musket balls sometimes turn up on corpses. Replica adds a second,
independent roll on the same principle:

`PerkAbilityEffect` → `ZEN_PO_ReplicaAmmoRecoveryAb 000802` (SPEL, Ability) →
`ZEN_PO_ReplicaAmmoRecoveryME 000803` (MGEF, Script, HideInUI) → `ZEN_PO_ReplicaAmmoRecoverySC`.
The script registers for Papyrus Extender's `OnWeaponHit` (fires for hits *by* the effect's owner). On
a hit with a projectile, on an actor, from a weapon carrying `WeapTypeBow 01E715` (bows, crossbows,
muskets, pistols), it rolls `Chance` (30) and adds one of the owner's equipped ammo
(`PO3_SKSEFunctions.GetEquippedAmmo`, skipped if not playable, e.g. bound arrows) to the target's
inventory, silently. Per hit, not per kill — the ammo sits in the target's inventory until it is looted
(a living archer target could in principle shoot it back, as with the engine's own roll).

Hero Menu MESG `069D72` (base Enderal's, no overriders) gets the line through `tools/01`; the PERK's own
English description is hand-edited to match. Unverified in game.

## Vagrant (light armor), 2026-11-13

Request: compare Enderal's light armor perks with Ordinator / LoreRim and rework them. Enderal has no light armor
tree: its seven light armor perks sit in the **Vagrant** tree among the potion perks (Suitable Armor I/II, Wind
Walker, Lightweight, Perfect Fit, Snakeblood, High Dexterity). Live scan: EGO wins the four reworked PERKs and their
four MESGs (FS also touches `069CFC`, EGO loads later). **EGO turned every "only light armor" check into "no heavy
armor worn"** (`WornHasKeyword ArmorHeavy 06BBD2 == 0`), so these work in clothes or naked too; every new entry
uses that same rule in place of Ordinator's all-slots check. EGO had already removed Snakeblood's +5% armor and
already shows Perfect Fit's real 30% in the Hero Menu (the PERK descriptions are EGO's stale German, unread).

| Perk | Added (source) | How |
|---|---|---|
| Wind Walker `069CF5` / MESG `069D8F` | half damage from power attacks while sprinting (Ordinator As a Leaf; EGO's no-stagger-while-sprinting half was already there) | `ModIncomingDamage` x0.5, IsSprinting + no heavy, attacker IsPowerAttacking |
| Perfect Fit `069CF8` / `069D94` | spells cost 10% less (Requiem/LoreRim's Agile Spellcasting idea) | `ModSpellCost` x0.9, no heavy |
| Snakeblood `069CFA` / `069D97` | 10% less damage from attackers other than the last hostile actor (Ordinator Into the Maelstrom, its exact `IsLastHostileActor == 0` trick) | `ModIncomingDamage` x0.9 |
| High Dexterity `069CFC` / `069D9A` | +20% attack and critical damage while not struck (Ordinator Wardancer) | `ModAttackDamage` + `CalculateMyCriticalHitDamage` x1.2, no heavy + `ZEN_PO_HighDexterityStruck 804 == 0`; ability `805` → MGEF `806` → `ZEN_PO_HighDexterityWardancerSC`: an unblocked hit from a hostile actor sets the global to 1 for 6 s (a new hit restarts it) |

High Dexterity keeps EGO's dodge: 15%, or 25% with Forgotten Stories' four-piece light set bonus
(`_50E_LSet_4Pieces_ME 02EF62`); it has no melee check, so its text now says "incoming attack". Ordinator's
Wardancer is driven by its compiled `ORD_Initiative_Script` (not decompiled here); ours is a fresh, smaller script.
Generated: `python -I src/PerkOverhaul/tools/02-build-light-armor.py` (EGO's records + appended entries; each text
replacement must match once). Round trip identical. **Deployed into Patch Collection** (it carries this plugin since
2026-11-12; the standalone MO2 mod is gone). LoreRim's own guide pages were 404 on 2026-11-13, so only its Agile
Spellcasting idea is used. Unverified in game.

## Infiltrator: Pickpocket — Thief's Eye + Crime Wave, 2026-11-20

Request: add Ordinator's pickpocket perks to the thief trees. First piece built: Ordinator's **Thief's Eye**
(Pickpocket 30) and **Crime Wave** (Pickpocket 80) on the **Pickpocket** node (PERK `069D39` / MESG `069D85`), whose
EGO version is unrelated to its name ("12% less likely to be detected while sneaking with a melee weapon"). Credit:
Ordinator by Enai Siaion (open permissions with credit, never in paid mods).

| | Ordinator | Zenderal |
|---|---|---|
| Trigger | entering a major city (Skyrim location keywords) | entering a location, or a parent location, with Enderal's town keywords `_00E_Theriantrophist_NoTransformLocationTown 02EAA6:FS` / `_00E_Phasmalist_NoSummonLocationTown 01E9FC:FS` (the 59 towns Read the Room Enderal uses) |
| Mark | random citizen on the streets, 300 s | random actor within 3000 units: `ActorTypeNPC`, alive, loaded, not a child, guard, teammate, in combat or hostile; Enderal's gold quest shader `_00E_Questshader 074B0B` (EGO SE - Quest Shader wins it), 300 s |
| Loot | valuables by Pickpocket skill | gold 20–40 + 2 × skill; one jewel from tier `skill / 25` (EGO's `01E`–`04E_Schmuckstck`, flattened); Pickpocket 40+ also a gem (`02E_Edelsteine`, 75+ `03E_Edelsteine`) |
| Cooldown | 12–60 h | 0.5–2.5 in-game days from the first mark |
| Crime Wave | after you pickpocket or speak to the mark, a new one, up to 4 times | same: the player activating the mark (talk or pickpocket) or taking any item from it marks the next one 4 s later, up to 4 more |

Untaken valuables are removed when a mark's 300 s run out (never from a dead mark). The previous mark keeps its
valuables for the rest of its own 300 s (alias `PreviousMark`), so talking to a mark and robbing them afterwards
still works; a third mark cleans up the first early.

**The PERK is not overridden:** quest `ZEN_PO_ThiefsEye 807` (start game enabled, so existing saves get it) checks
`HasPerk(069D39)` on every location change (player alias). Records: `808`–`80B` `ZEN_PO_ThiefsEyeJewels1`–`4`,
`80C`–`80D` `ZEN_PO_ThiefsEyeGems1`–`2` (FormLists generated from EGO's winning LVLIs; FS's class jewellery from
EGO's `_Forbidden` sublists included), MESG `069D85` (EGO's text + the new paragraph). Scripts
`ZEN_PO_ThiefsEyeSC` (quest; 1 s tick under an `InTick` guard, counters instead of real time so saves keep them),
`ZEN_PO_ThiefsEyePlayerSC`, `ZEN_PO_ThiefsEyeMarkSC` (`OnActivate` / `OnItemRemoved`). Needs PO3
(`GetParentLocation`: town districts). Live scan: only EGO touches `069D39`/`069D85` and the six LVLIs (+ Bug Fixes on
`04C981`, under EGO). Generated: `python -I src/PerkOverhaul/tools/03-build-thiefs-eye.py`. Deployed into Patch
Collection 2026-11-20. **Unverified in game.**

## Infiltrator / Trickster: ten more Ordinator add-ons, 2026-11-20

Same day, curator: "Build all 10". Entry points and conditions are copied from Ordinator's own records
(`reference/mods/Ordinator/Perks`) minus its rank/perk gates; the PERKs are the winning records (EGO, else base
Enderal: Master Thief) with entries appended. Live scan: EGO is the only overrider of these PERKs/MESGs (FS also
touches Bloodlust `069D38`, under EGO); base Enderal wins Fence, Roll and Master Thief.

| Node (PERK / MESG) | Added (Ordinator perk) | How |
|---|---|---|
| Swindler `069D36` / `069D82` | Cutpurse, Brotherhood Cocktail | `ModPickpocketChance` +25 on items with `VendorItemKey 0914EF` / `VendorItemJewelry 08F95A` (Ordinator's value is 50 against its own "25%" text; we use 25); `ShouldApplyPlacedItem` 1 on poisons |
| Bloodlust `069D38` / `069D84` | On the Run | player alias `OnItemAdded` from a living, non-teammate actor while sneaking = a pickpocket → spell `814`: SpeedMult +25 (`815`, `ZEN_PO_SpeedRefreshSC` nudges CarryWeight so the speed applies) + CarryWeight +1 (`817`), 10 s, hidden perk `816` `ModDetectionSneakSkill` +200 |
| Pickpocket `069D39` / `069D85` | Right Behind You | `ModDetectionSneakSkill` +30 within 320 units of the detector, +15 at 320–640 |
| Warrior of the Shadows `069D3C` / `069D89` | Death's Emperor, Doomed to Plunder | Cursed Coin `818` (gold coin model, value 0) given once by the alias script when the perk is owned; `ModAttackDamage` + `CalculateMyCriticalHitDamage` ×2 on a target carrying it; `AddLeveledListOnDeath` gold list `819` (100/150/200/250/300) |
| Silent Feet `069D37` / `069D83` | Fog of War | `ModDetectionSneakSkill` +15 if the detector fights the player (`GetCombatTargetHasKeyword PlayerKeyword 099306`), +30 if it fights someone else |
| Roll `069D35` / `069D81` | Dodge Roll, Dynamic Entry | Enderal's Roll = vanilla `SilentRoll 105F23` (the class menu adds it, `AdditionalPerk`); a roll is the sprint start while sneaking, animation event `tailSprint` (Ordinator's own trigger) → spells `80E` (1 s, hidden perk `810`: incoming damage and spell magnitude ×0) and `811` (3 s, hidden perk `813`: `ModAttackDamage` ×1.5). PERK not overridden (it has no effects) |
| Fence `069D34` / `069D80` | Lawless World | every 24 game hours, each crime faction in FLST `81B` (the four with `TrackCrime`: Ark, Riverville, Duneville, Undercity) loses `ceil(bounty × Pickpocket/200)` of its non-violent bounty (`SetCrimeGold`). PERK not overridden |
| Knife Thrust `069D30` / `069D7C` | Backstab | daggers ×1.25 damage and crit damage when the target's `GetHeadingAngle(player)` is ≥ 135 or ≤ −135 |
| Expert Locksmith `069CD7` / `069D73` | Locksmith | `SetLockpickStartingArc` 25 |
| Master Thief `069CEF` / `069D78` | Seen This Before | Activate choice "Bypass Lock" on locked refs with `GetLockLevel` ≤ 75 (Expert), fragment `PRKF_ZEN_PO_SeenThisBefore_00069CEF`: `Lock(False)` + `Activate`; Ordinator's shape exactly (fragment 0, no Run Immediately). Its "100 locks → 2 perk points" half is left out (Enderal's memory points) |

Script-driven parts live on quest `ZEN_PO_Thief 81A` (start game enabled, player alias `ZEN_PO_ThiefPlayerSC`).
Records `0x80E`–`0x81B`. Generated: `python -I src/PerkOverhaul/tools/04-build-thief.py`. **Run order 01 → 02 → 03 →
04**: 04 appends to the MESGs 01 (`069D73`, `069D78`) and 03 (`069D85`) write, and refuses an already-patched one.
Round trip identical bar defaults and property order. **Unverified in game.** Open questions for the first test:
whether `tailSprint` fires for the sneak roll in Enderal's graphs, and whether Brotherhood Cocktail's placed poison
applies (vanilla's Poisoned perk `105F28` is absent from Enderal, so nothing else sets this entry point).

### First tester report (2026-12-09)

- **Thief's Eye: no mark in two laps of the Ark.** The search only ran on `OnLocationChange`, and a town's streets
  are one location (all of the Ark's outdoors is `CapitalCityLocation 0A1A12`): walking the districts never asked
  for a mark. The player alias now also asks every 45 s (10 s after a load), and the quest logs
  `[ZP Thief's Eye]` when it looks, fails and marks.
- **Cursed Coin doubled the inventory's damage numbers** (the hits themselves were right). The inventory's damage
  preview runs `ModAttackDamage`/`CalculateMyCriticalHitDamage` with the player as the target, and the player
  carries the coin; both entries now also need `GetIsReference PlayerRef == 0` on the target tab.
- Fog of War, Right Behind You and On the Run's sneak part could not be judged by the tester (sneak already strong);
  On the Run's speed works, the coin's damage and gold work. Unverified: the new build.

## Concoctions (2026-12-27)

Six oils to throw: Fire, Ice, Shock, Poison, Corrosive, Silver, as vials of glowing liquid. The first build hung six memory
stars in the meditation; the curator saw them **float in the air** and redesigned it the same day: "include Concoctions as
an existing perk's additional benefit", recipes made at the alchemy bench, one power "Throw Concoction", damage scaling with
Alchemy. **The host perk, the numbers and the recipes are Claude's.**

**Host: Experimenter `069D16`** (+ MESG `069D93`), base Enderal's records, overridden by nothing else in the list. It already
unlocks a recipe (Ambrosia). Now **owned** here.

| Oil | Recipe (makes 3): 1 Lube Oil + 1 | Effect (radius 250, hostile enemies only; A = Alchemy) |
|---|---|---|
| Fire | Coal | 5 + A/5 a second, 8 s, fire |
| Ice | Frost Salts | 40% slow 8 s; lesser enemies frozen 4 s |
| Shock | Firefly | 4 + A/5 a second, 6 s, shock; lesser enemies paralysed 2 s |
| Poison | Spider Egg | 1 + A/10 a second, one more layer every 3 s up to four, 12 s in all |
| Corrosive | Salt | armor to 0 for 20 s |
| Silver | Silver Ore | undead and ghosts, 20 s: the player's non-silver weapons get EGO's silver numbers, magic resistance to 0 |

Lesser = no higher level than the player, not `ActorTypeBoss`, not unique. No cooldown: the vials are the limit.

- **The bench.** The alchemy menu cannot show recipes, so this is SureAI's smelter pattern (`_00E_SE_DismantlePerk 014CFA`):
  three Activate choices on any furniture with `isAlchemy 04F6E6` (Return / Brew concoctions / Brew potions). "Brew
  concoctions" activates a markerless crafting furniture of ours (`0x890`, ref `0x891` in the ability cell `01A01A`, which only
  Skyrim.esm and FS define) whose keyword `0x88F` lists the recipes. SureAI's conditions kept, plus: silent while his own
  quest-potion perks (`014CF6`, `014CF7`) are on the player.
- **The power** (`0x88C`) is given and taken by quest `ZEN_PO_ConcoctionsQuest 0x88B` (`HasPerk`), because a perk ability added
  to a perk the save already has never applies. Tap = throw the readied oil, hold the shout key 0.4 s = choose (MESG `0x88E`,
  only what is carried). The choice also opens when none is readied or it ran out and more than one kind is carried.
- **Throw chain:** `ZP_GadgetThrow.Run` (Prophecy's script, in Patch Collection; no master) -> throw spell / effect / projectile
  -> explosion -> placed `ZEN_PO_OilBurstSC`, which picks the enemies, sets the damage from Alchemy (SKSE) and casts the oil's
  spell. Log: `[ZP Oils]`.
- **Silver Oil** is perk entries on Experimenter (`silver_entries()`), for targets carrying the oil's effect: EGO's own
  multipliers from `001D3F` / `001D26`, skipped for silver weapons and silver arrows. So only the player's weapons gain.
- **Meshes:** `tools/05` (generated, not committed): lathed flasks over Enderal's `PoisonBottle.nif`, glow-map liquid, also the
  items' models; two recoloured copies of the dummy's poison burst. `*\zenderal\perkoverhaul\*` is in PGPatcher's blocklist.

IDs: `0x81C`-`0x88A` first build (its perks, powers, messages, stars and quest are **retired, never reuse**: `RETIRED` in
`tools/06`), `0x88B`-`0x89D` this one; next free `0x89E`. A save that bought one of the old stars does not get that point back.
Run 01 -> 02 -> 03 -> 04 -> 06. **Unverified in game.** First test: the choice at an alchemy bench, the recipe list opening,
tap / hold on the power, each vial flying and bursting.

## Regenerating / checking overriders

```
python -I src/PerkOverhaul/tools/00-scan-overriders.py 069D52 069E31   # every enabled plugin touching these Skyrim.esm IDs
```

Same master-aware binary walk as `src/MaceSpeed/tools/00-scan-maces.py`, generalised to any
Skyrim.esm FormID. The records themselves are hand-edited copies of EGO's (no generator yet).

## Compiling

`papyrus-compile`'s recipe failed silently on 2026-10-21 (even on a known-good script). The cause, found
2026-10-24: **any missing `-i` folder** makes the compiler drop its output with no error, and two
`tools.json` import paths had gone stale (see [`papyrus.md`](../workspace/papyrus.md#gotchas)). Fixed in
`tools.json`; the config recipe compiles again.
