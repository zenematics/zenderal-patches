# NpcBubbleWards → `Zenderal - NPC Bubble Wards.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - NPC Bubble Wards.esp`
- **Block:** none

Curator's request (2026-11-19, tester report): NPCs cast Levin's Enderal Spell Ward Rework's fire-and-forget bubble, like the player (the rework, `WardsShellVariantEnderal.esp`, changes only the player's six ranks). **Owns** the 9 NPC ward SPELs: EGO's `NPCWard1`–`4` (`013018`/`072319`/`0211F0`/`07231B`), base `_01E`/`_10E_SpellSpellWard_NPC` (`048013`/`047FF5`), FS `_30E`–`_50E` (`00F4F9`/`FA`/`FD`): winners verbatim with the shell effects (`000800`/`000805` + `000803`), charge 0.3, duration/cost from the nearest player rank. **The combat AI picks its ward caster by WardPower + self + not hostile, never casting type** (SkyrimSE.exe 1.7.104: table `0x20B98D0`, lookup `0x832D20`). Masters EGO + the rework. Own MO2 mod, not ticked yet. Generated (`tools/00` scan → `01`). Unverified in game

- **Status:** built 2026-11-19; the binary reads back as intended (9 fire-and-forget spells with the shell
  effects). xEdit not run. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7, no new records. Nine SPEL overrides.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Enderal SE - Gameplay Overhaul.esp`,
  `WardsShellVariantEnderal.esp`.
- **Load after** EGO and `WardsShellVariantEnderal.esp` (the masters enforce it). Nothing else in the list touches
  these nine records.
- **Ships in:** its own MO2 mod `Zenderal - NPC Bubble Wards` (deployed 2026-11-19, not ticked yet). It needs
  ticking in Ultra (and the co-op profile) and either a Wabbajack Include rule or a move into Patch Collection
  before the next compile.

## The report

A tester (cptflame, Discord, 2026-11-18): NPCs cast the vanilla front-facing ward, while the player's ward is a
fire-and-forget bubble, and no vendor sells the front-facing ward. The curator (2026-11-19): "Give enemies Bubbles
over standard".

## Cause

The list installs **Levin's Enderal Spell Ward Rework 2.0** (Enderal Nexus 685, by LevinLozenges, installed
2026-10-15). Its plugin `WardsShellVariantEnderal.esp` (ESL, HEDR 1.70, masters only Skyrim.esm) overrides the
player's six Spell Ward ranks and nothing else on the spell side:

| Rank | Spell | Cast | Cost | Ward | Duration |
|---|---|---|---|---|---|
| I | `_01E_SpellSpellWard 085607` | Concentration → FireAndForget | EGO 6/s → 32 | EGO 40 → 38 | 10 s |
| II | `_10E_SpellSpellWard 085654` | 〃 | 11/s → 56 | 55 → 58 | 11 s |
| III | `_20E_SpellSpellWard 085655` | 〃 | 17/s → 98 | 75 → 86 | 12 s |
| IV | `_30E_SpellSpellWard 0F858C` | 〃 | 24/s → 140 | 105 → 121 | 13 s |
| V | `_40E_SpellSpellWard 0F858E` | 〃 | 32/s → 203 | 140 → 154 | 14 s |
| VI | `_50E_SpellSpellWard 0F858D` | 〃 | 41/s → 240 | 180 → 198 | 15 s |

It builds them on base Enderal's numbers (cost ×3.5, Rank VI ×3; ward ×1.1), not EGO's. The tomes still teach the
same six FormKeys, so every tome in the list now teaches the bubble. The mod's page says outright that only the
player's wards change. NPCs cast their own records, which it never touches:

| NPC ward | Winner | Carried by |
|---|---|---|
| `NPCWard1 013018` | EGO | 41 NPC records |
| `NPCWard2 072319` | EGO | 19 |
| `NPCWard3 0211F0` | EGO | 20 |
| `NPCWard4 07231B` | EGO (EGO's own record) | 2 |
| `_10E_SpellSpellWard_NPC 047FF5` | base Enderal | 19 |
| `_01E_SpellSpellWard_NPC 048013` | base Enderal | none found |
| `_30E/_40E/_50E_SpellSpellWard_NPC 00F4F9/FA/FD` | FS | none found |

(Counts from the winning NPC_ `SPLO` entries; no LVSP holds a ward.) One NPC already had the bubble: EGO gave
Commander Silvas (`_00E_MQ12b_SC5_NehrimeseBattlemage 129522`, the Black Light siege) the player's
`_30E_SpellSpellWard` in place of base Enderal's `_10E_SpellSpellWard_NPC`.

### The shell ward's effects

`ShellWardSelf0 000800` (and `ShellWardSelf25/50/75/100`, which differ from it only in `MinimumSkillLevel`):
Value Modifier on WardPower, FireAndForget, Self, vanilla flags plus `NoRecast` and `PowerAffectsMagnitude`,
condition `HasMagicEffectKeyword MagicWard 01EA69 == 0`, hit art = the bubble `000815`, script
`ANDR_ShellDispellScript` (start/hit/break/end explosions; dispels itself on `OnWardHit` status 2 = broken).
`ShieldWardSelf0 000803`: Peak Value Modifier on DamageResist, the armour half. Vanilla's wards are Accumulate
Magnitude on WardPower, concentration (`WardConcSelf0 00014C`, `WardConcSelf50 05AD61`, `ShieldConcSelf 0FCC62`).

## Will the AI cast a fire-and-forget ward? (engine, disassembled)

Checked in `SkyrimSE.exe` 1.7.104 with capstone before building, so a dead mechanism does not cost a test ride.
RVAs are for that exe.

- The combat AI's spell casters are classes `CombatMagicCasterWard` (vtable `0x194AE58`), `…Restore`, `…Armor`,
  `…Offensive`, and 12 more, found through their RTTI.
- Which caster a spell gets comes from a static table at **`0x20B98D0`**: 23 entries of 48 bytes,
  `{archetype, actor value, self flag, hostile flag, score, descriptor, creator}`. Function `0x833180` loads it into
  a hash map and files every Value Modifier entry under Dual Value Modifier, Absorb, Accumulate Magnitude and Peak
  Value Modifier too. The ward entry is **Value Modifier, AV 63 (WardPower), self, not hostile** → creator
  `0x839CB0` (`CombatInventoryItemMagicT<…, CombatMagicCasterWard>`).
- The lookup (`0x832D20`) builds its key from the effect's archetype (`EffectSetting+0xC0` on 1.7.104), primary
  actor value (`+0xC4`), a hostile test and the self flag, then again for the secondary actor value. **Casting type
  is not part of the key.** So the shell ward's Value Modifier effect gets the same ward caster as vanilla's
  Accumulate Magnitude one.
- The ward caster's start check (`0x8343C0`) refuses only when the actor can't afford the cost (`0x8339F0`),
  already carries an active effect from this spell (`0x833BB0`), or fails the target check (`0x833B00`); then come
  the incoming-threat checks. Nothing reads the casting type.

Expected in game: a mage raises the bubble when spells come at it, keeps it 10–15 s or until it breaks, and does
not recast while it is up.

## Fix

Each NPC ward spell is its winning record verbatim, with:

- `CastType` Concentration → FireAndForget, plus the shell mod's `ChargeTime: 0.3`;
- its effects swapped: `WardConcSelf0` → `ShellWardSelf0`, `WardConcSelf50` → `ShellWardSelf50`,
  `ShieldConcSelf` → `ShieldWardSelf0`; magnitudes kept (EGO's NPC tuning);
- duration and cost from the player rank of nearest strength (the base Enderal ward magnitude closest to the NPC
  spell's): that rank's shell duration, and the NPC's own per-second cost × that rank's shell/base cost ratio,
  rounded half up.

| NPC spell | Ward | Nearest rank | Cost | Duration |
|---|---|---|---|---|
| `NPCWard1` | 75 | III | 6/s → 21 | 12 s |
| `NPCWard2` | 100 | IV | 10/s → 35 | 13 s |
| `NPCWard3` | 130 | V | 15/s → 53 | 14 s |
| `NPCWard4` | 170 | VI | 21/s → 63 | 15 s |
| `_01E_SpellSpellWard_NPC` | 35 | I | 9/s → 32 | 10 s |
| `_10E_SpellSpellWard_NPC` | 53 | II | 16/s → 56 | 11 s |
| `_30E_SpellSpellWard_NPC` | 110 | IV | 40/s → 140 | 13 s |
| `_40E_SpellSpellWard_NPC` | 140 | V | 58/s → 203 | 14 s |
| `_50E_SpellSpellWard_NPC` | 180 | VI | 80/s → 240 | 15 s |

No Depth Concentration effects: the NPC spells never had them, and they are conditioned on the player's
Thaumaturgy perks.

**Left alone on purpose:** Apocalypse's Xivilai Ward (`00F227`, on the player's conjured Xivilai Sorcerer),
`WardSteadfastLeftHandUNUSED 07231A` (only on Apocalypse's Kyrgar the Hidden, an essential unique NPC),
`ShieldLesserUNUSED 0FCC61`, Deflection's script-cast `FL_Ward`, and the Spell Breaker's enchantment. Prophecy's No
Distractions casts the player's Rank II and is unaffected.

## Regenerating

```powershell
python -I src/NpcBubbleWards/tools/00-scan-winners.py
python src/NpcBubbleWards/tools/01-build-npc-bubble-wards.py
```

00 scans the live Ultra load order and writes `tools/winners.json` (each target's override chain and its winner's
binary cost, cast type and effects), plus a list of every winning SPEL with a WardPower ward effect, so a new NPC
ward from a later mod shows up. 01 refuses to run if a winner changed or the `reference/` YAML it copies differs
from the live binary, and asserts every edit by count. After a Spell Ward Rework update, re-serialize it into
`reference/mods/WardsShellVariantEnderal/` first (done 2026-11-19).

## Testing in game

Spawn a mage that carries one of the wards, e.g. `player.placeatme 0D93EA` (`_26E_Magier01`, `NPCWard2`), and hit
it with spells. Expected: the shell mod's bubble (sparks on hit, a burst when it breaks) instead of a front-facing
ward, and no recast while it is up.
