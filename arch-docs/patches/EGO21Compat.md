# EGO21Compat

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - EGO 2.1 Compatibility.esp`
- **Block:** none

Enderal 2.1 moved the playable Half Arazealean/Qyranian to `013746`/`013748`; EGO still makes the old `033899`/`033898` playable (duplicate races). **Owns** all four RACEs: DS Unique Races' record on the new ones, minus Playable on the old. Must load after DS Unique Races. **Owns** the 4 EGO-won ARMAs that lost 2.1's races (`145879` Righteous Path boots, `14587A`, `0E35C7`, `14483D`; invisible on the player; `tools/00` scans the load order), and since 2026-11-01 the mod-defined ARMAs listing only the old races (Kata's Arcanist set and spellbooks, EAM; 16 since 2026-11-11: Pretty 2.1 lists both 2.1 races itself, so its 6 ARMAs and the 3 Pretty masters were dropped). EGO's 75 NPC / 1 FLST old-race refs not yet remapped. Since 2027-01-01 it also **owns** Sheer Cap `04DA23` and Whisperweed `034934`: eating one no longer paralyses the player (`tools/03`). Generated. Unverified in game

- **Source:** `src/EGO21Compat/` (generated — run `tools/01-build-race-overrides.py` and
  `tools/00-scan-arma-races.py` → `tools/02-build-armor-addons.py`; `tools/03-build-paralysis-ingredients.py`; never hand-edit `Races/`, `ArmorAddons/` or `Ingredients/`)
- **Ships:** `Zenderal - EGO 2.1 Compatibility.esp` (ESL)
- **FormID block:** none (overrides only)
- **Status:** races done 2026-10-20, built and deployed; **unverified in game**. 4 armor addons done
  2026-10-22; 22 mod-defined addons (Kata, Pretty, EAM) added 2026-11-01, built and deployed; unverified
  in game. NPC / FormList remaps not started (see "Still to do").

## Why it exists

Enderal 2.1 moved its playable **Half Arazealean** and **Half Qyranian** off the FormIDs 2.0 used
onto the vanilla ones (changelog line 139):

| 2.0 playable | 2.1 playable | 2.1 fate of the old record |
|---|---|---|
| `NordRace 033899:Skyrim.esm` | `NordRace 013746:Skyrim.esm` | `NordRaceOBSOLETE`, Playable flag removed |
| `RedguardRace 033898:Skyrim.esm` | `RedguardRace 013748:Skyrim.esm` | `RedguardRaceOBSOLETE`, Playable flag removed |

**[verified]** against `reference/base-2.1.4.4/{Skyrim,EnderalFS}/Races/`: in 2.1 each old/new pair is
identical except for FormKey, EditorID, the Playable flag and the order of the translated strings.
2.0's `033899` is the same record as 2.1's `033899` except for the EditorID and the Playable flag.

EGO 1.93.1 was written for 2.0, so all three of its race plugins still override the old FormIDs with
Playable set (binary scan of the Ultra load order, 2026-10-20):

- `Enderal SE - Gameplay Overhaul.esp` (load position 56)
- `EGO SE - Increased Carry Weight.esp` (122)
- `EGO SE - DS Movement Stamina UNIQUE RACES.esp` (291) — wins

No list plugin overrides `013746`/`013748` except FS. Character creation therefore showed each race
twice: 2.1's with vanilla Enderal stats, and EGO's obsolete copy.

## What it does

For each race it writes two copies of the **winning** EGO record (DS Movement Stamina UNIQUE RACES;
it is what 2.0 players actually played, ICW's and EGO's values are already folded into or overridden
by it):

- onto the **2.1 playable** FormID — verbatim, with 2.1's EditorID. The race chargen offers now has EGO's stats.
- onto the **obsolete** FormID — verbatim minus `Playable`, with 2.1's `*OBSOLETE` EditorID. Chargen
  lists it once, and any NPC EGO still assigns to the old race keeps EGO's stats.

Masters: `Skyrim.esm`, `Update.esm`, `Enderal - Forgotten Stories.esm` (two head-part preset NPCs
`03029B`… live there), `EGO SE - DS Movement Stamina UNIQUE RACES.esp` (mastered only to force load
order — no record of it is referenced). Since 2026-11-01 also the six plugins whose own armor addons it
overrides (see "Mod-defined armor addons").

The source `reference/mods/EGODSRaces` matched a fresh serialization of the installed plugin
(2026-10-20). Re-serialize and re-run the generator whenever DS Unique Races or EGO updates — and
retire this patch once EGO ships 2.1-aware races.

## Armor addons (2026-10-22)

Reported: Boots of the Righteous Path invisible on the player. EGO's 2.0-era override of their addon
`03E_24_BootsOfTheRighteousPathAA 145879` is 2.1's record minus `013746`/`013748` in
`AdditionalRaces` (it keeps the old `033899`/`033898`), so on a 2.1 Half Arazealean / Half Qyranian
the boots equip and render nothing.

`tools/00-scan-arma-races.py` (read only) compares every winning ARMA in the Ultra load order with
the Skyrim.esm / FS record it overrides. **4 of 919** winners lose a 2.1 playable race, all EGO:

| Addon | Armor |
|---|---|
| `03E_24_BootsOfTheRighteousPathAA 145879` | Boots of the Righteous Path (+ Forged) |
| `01E_07_SteelShieldAA 14587A` | Steel Shield |
| `02E_18_PyreanShieldAA 0E35C7` | Pyrean Shield |
| `_50E_LSet_VenturerArmorAA 14483D` | Venturer armor |

`tools/02-build-armor-addons.py` writes EGO's record verbatim with the two races inserted in FormID
order, as 2.1 has them. **[verified]** on the built plugin: each record equals EGO's installed one
subrecord for subrecord plus two `MODL`. 13 further EGO addons (Skaragg/Starling/Bonejudge/Wanderer/
Thalmor/Redguard/Yarl/barkeeper/blacksmith shoes, Venturer gloves) also lack the races in EGO, but
`Audio Overhaul - Enderal patch.esp` or a Pretty plugin wins them with both races present — they are
fine and deliberately not overridden. Re-run 00 → 02 after EGO or any armor mod changes.
Unverified in game.

## Mod-defined armor addons (2026-11-01)

Reported (MadArthur): with the Arcanist robe on, the character looked naked. The item was Kata's
**Arcanist Robes** (`Kata_ArcanistSet_Robes 0098CF:KataPUMB_SpellPackage.esp`, crafted from a
Handicraft 20 blueprint), not Enderal's own bloody "Arcanist Robe" `0EAD54`, which checked out
(winning records consistent, all races, meshes and textures present). Its addon
`Kata_NehrimeseSet_RobesAA 0098CE` lists the old `033899`/`033898` and not `013746`/`013748`.

The 2026-10-22 scan only compared addons that Skyrim.esm or FS define, so new addons from mods were
never checked. `tools/00` now also reports, for those, every winner that lists an old race without its
2.1 twin. **22 of 1,890** winning addons did, none overridden by anything (each mod's own record wins):

| Plugin | Addons |
|---|---|
| `KataPUMB_SpellPackage.esp` | 11: the Arcanist/Nehrimese set `0098C8`/`CA`/`CC`/`CE`, Black Mage robe `00571D`, 6 hip spellbooks `00223F`–`002245` |
| `Pretty Holy Order Armory.esp` | 4: High Mater's hat `000803`, Arcanist boots `000804`, Novice boots `000805`, Mage's boots `00080F` |
| `EAM SE - Enderal Apothecarii Monastery.esp` | 4: EAM's Righteous Path set `05041C`–`05041F` |
| `Pretty Common Armory.esp` | 1: reinforced hide shield `000800` |
| `Pretty Mages Armory.esp` | 1: Kurmai robe `000800` |
| `KataPUMBSpellPack.esp` | 1: Warlock hood `002E50` |

`tools/02`'s `MOD_ADDONS` writes each mod's record verbatim with each 2.1 twin inserted right after its
old race (these lists are not sorted, unlike Enderal's). Sources: `reference/mods/{Pretty/*, EAM,
KataPUMB}` (each addon checked identical to a fresh serialization of the installed plugin, 2026-11-01)
and the new `reference/mods/KataPUMBSpellPackage`. Six more masters, all of which load before this
plugin in Ultra (EAM 92 … Pretty Holy Order 257; this plugin 276). Built plugin round-trips to the
source; deployed to Patch Collection's copy (the live one) and the standalone mod; after deploy `tools/00`
reports 0 of 1,890. Unverified in game.

## Still to do (the rest of EGO vs 2.1)

`reference/mods/EGO` still points at the old races in **75 NPCs, 18 ArmorAddons and 1 FormList**
(ArmorAddons done 2026-10-22, above — only 4 actually won).
Those overrides revert 2.1's own remap of the same records. With this patch the stats are equal, so
the visible risk is mostly in conditions and scripts that test `GetIsRace 013746`/`013748` (2.1)
against an NPC EGO left on `033899`/`033898`, and armor addons that list only the old race. Each needs
the EGO record forwarded with the race swapped. Do this after a chargen check in game.

**Chargen verified in game 2026-10-20:** each race is listed once.

**Paused 2026-10-20 — where the remap stands.** A binary scan of the whole Ultra load order (scratchpad
`racescan.py`, output `racescan.json`) found **849 winning records** that still contain `033899`/`033898`:
726 ARMA, 84 NPC_, 24 INFO, 12 FLST, 2 MGEF, 1 SPEL. Winners include `Skyrim.esm` (296) and FS (39)
themselves, so 2.1 still references the old races in many places. For ARMAs that is normal, since an
addon may list both races. **Next:** filter to the records that reference the old race **but not** the
2.1 one (ARMAs missing `013746`/`013748`, NPCs whose `Race` is old, conditions with `GetIsRace` on old
only). Only those break. Then forward each winner with the new race added or swapped.

## Related

- [`Fuse00ArmorRaces`](Fuse00ArmorRaces.md) added `033899`/`033898` to Fuse00's addons for 2.0.
  On 2.1 the addons' own `013746`/`013748` already match the playable races, so that patch is redundant
  (harmless) on 2.1.
- Migration log: [`../workspace/enderal-update-migration.md`](../workspace/enderal-update-migration.md).

## Werewolf script (2026-10-20)

`_00E_Theriantrophist_PlayerAsWerewolf` (2.1 expects version 2): EGO's 2.0-era copy wins over 2.1's and
has no `_GetScriptVersion`, so EnderalSE.dll popped *"overwritten by a mod"*. 2.1 also rewrote the
script (`Transform(aTransformEffect, duration)` signature, timer-based transform back, non-SKSE
fallbacks), so EGO's copy also runs 2.0 logic against 2.1 callers.

`Scripts/source/` = a three-way merge: base 2.0.12 source, ours 2.1, theirs EGO's shipped `.psc`. Two
conflicts in the stat block were resolved to EGO (its rebalance makes claw damage independent of weapon
strength). One merged line was reverted: EGO's source predates 2.0.12, so its `Game.UnlockAchievement`
is an old base, not a design choice — 2.1's `Steam.UnlockAchievement` is kept. The result differs from
2.1 only in EGO's edits (AlchemyPercentageDmg 0.25, StaminaPercentage 0.06, BalancingDamageMalusPercent
5, restore stamina/magicka on transform, 115/90 attribute thresholds, claw damage formula, damage resist
not stacking the pre-transform value). *Enderal SE - Bug Fixes*' copy (its stamina fix is a subset of
EGO's) is superseded. Compiled clean; deployed to this mod's `Scripts/`, which sorts above EGO.
Unverified in game.

**2026-11-11 (Pretty Enderal Armory 2.1):** Pretty 2.1 lists `013746`/`013748` on its own six addons (Common `000800`, Mages `000800`, Holy Order `000803`/`804`/`805`/`80F`), so `tools/02`'s `MOD_ADDONS` drops them (22 → 16 mod addons, 20 ARMA overrides in all) and the three Pretty masters are gone; the overrides would only have reverted Pretty 2.1's own records. Every other record unchanged (built plugin compared record by record). Redeployed to Patch Collection (the only live copy); `tools/00` reports 0 of 1,939 winning ARMAs missing a 2.1 race.

## Eating Sheer Cap froze the player for good (2027-01-01)

Discord reports (2026-11-02 and 2026-12-31): eating an ingredient whose effect is Paralyze, Sheer Cap for one, freezes
the player permanently; only a reload helps.

**What the records say.** EGO made `AlchParalysis 073F30` the FIRST effect of Sheer Cap (1 s) and Whisperweed (2 s; the
winning copy is *Immersive Replacements*'). Eating applies the first effect, so these two are the only ones that
paralyse when eaten; five more carry it later in the list. The effect itself is short, so the get-up is what fails.

**The cause of the failed get-up is NOT confirmed.** Ruled out by reading:
- `ZenAirborneGetUpFix` hooks `Character` only, not the player.
- The get-up clip replacers (Super Fast Get Up, D13): `GetUpEnd` / `GetUpExit` are timed from the clip's end.
- Immersive Interactions' ingredient grab + 1-in-3 cough: both events live in `mt_behavior`, and the live `0_Master`
  graph only leaves `GetUpFromRagdoll` on `GetUpExit`.
- Eating Animations and Sounds (its KID files tag ALCH only) and the peace weed script (pipe only).

Not ruled out: Ultimate Animated Potions NG. Its equip hook's item filter was not decoded, so it may act on ingredients.

Open lead: in `0_Master`, `Ragdoll` enters `FullyRagdoll` only while `i1stPerson == 0`; with 1 it goes to
`Default_State`, where `GetUpBegin` has no listener. The original graph has the same condition. If first-person
players freeze on OTHER paralysis too, start there, with Improved Camera.

**Fix.** `tools/03` copies each winning record and adds `GetIsID Player == 0` to that first effect. The effect stays on
the ingredient, so poisons are still brewed from it and still paralyse enemies. Paralysis from any other source (an
enemy's poison or spell) is untouched and may still freeze the player. New master: EGO. Every other record is unchanged
(round trip compared). Deployed to Patch Collection; backup in `E:/Zenderal-backups/2027-01-01-paralysis-ingredients`.
Unverified in game, including whether eating still reveals the Paralyze effect.
