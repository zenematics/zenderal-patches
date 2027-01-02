# MasterTomesPatch → `Zenderal - Master Tomes Patch.esp`

## Current summary

Fits the three Master Tomes quest mods to the list: Sunfire's Light 1.0.1, The Writing on the Wall 1.0.2 and The Hollow
Man 1.0.1.

- **Ships:** `Zenderal - Master Tomes Patch.esp` (ESL)
- **Block:** none
- **Load order:** the three quest mods directly after `Zenderal - Magic Patches.esp`; this patch directly after
  `Zenderal - Pathless Hand.esp`. Only for profiles that have all three quests.
- **Generated:** `tools/01-sunwright-tomes.py` (after Magic Patches 02–14, before its 24), then `tools/02-quest-shops.py`
  (after Magic Patches 24).
- **Status:** builds and round-trips. Unverified in game.

| Merchant (quest) | Sells from the start | After the quest |
|---|---|---|
| Sunwright (Sunfire's Light) | 45 Light Magic tomes by level | 17 Master |
| Talia Flamedrink (The Writing on the Wall) | 57 Elementalism tomes by level | all 22 Master |
| Isra (The Hollow Man) | 60 Entropy tomes by level | 26 Master |

Triumvirate's tomes are off sale for now (2 + 3 of Sunwright's, 2 of Isra's): Magic Patches `tools/30`, which must run after
`01` and `02` here. See [MagicPatches](MagicPatches.md#triumvirate-tomes-off-sale-for-now-2026-12-29).

Torius and Aurora keep their lower tiers, and Mysticals. Their Master tier (Level 15) is removed **in this
plugin only**, so a profile without the quests still has it.

## Shops (2026-12-28)

The mods' lists were built from base Enderal's tomes. 21 of Talia's and 6 of Isra's teach spells EGO retired; those are out,
with Fireball III and Chain Lightning III (sold nowhere, Magic Patches `tools/24`), the Novice/Apprentice tomes another
merchant of ours always stocks, and base Enderal's Deathstorm tome. The lower ranks Torius and Aurora sell are added.
Sunwright's rules are in [MagicPatches](MagicPatches.md), "Sunwright's tomes".

**The Hollow Man 1.0.1 (2026-12-29)** changed one record: `_THM_Isra_EntropyTomes 000B04` no longer sells Summon Cuthbert
(`01C910`, the reward of "Cuthbert's Legacy") or Summon Panda (`02E3B2`, from the Sun Temple storage's secret chest). This plugin
overrides that whole list, so a build made from 1.0.0 (62 entries) puts both back on sale; the current one has 60. To rerun `02`
while the Triumvirate hold lasts, first restore Magic Patches' lists as they are before its `30`, then run `30` again.

## Rewards (2026-12-28)

Four reward choices handed out a retired tome. Fire, Frost and Lightning (The Writing on the Wall) now give Fireball III,
Frostwind III and Chain Lightning III. Life Absorption VI (Sunfire's Light) has no Master rank under EGO and became Aegis
(Rank IV). The choice "Boon (Rank VI)" is now named (Rank V), which is what EGO calls the tome it gives.

Two of Isra's choices were swapped for Master spells she sells (curator): Deathstorm → Chaos Nova III, because its base
Enderal tome skips the perk check of EGO's Mystical tome, and Soil Elemental II → Summon Oorbâya II, because it is only
Expert under EGO and sold elsewhere. Her spoken reply is the same for every choice.

The five Entropy tomes SureAI placed by hand in the world stay, as exploration rewards (curator).

## The market door (2026-12-28)

The Undercity market's dead door `0CC545` is the way into Isra's shop. This plugin repeats The Hollow Man's door and its two
"Closed!" signs under Reverb and Ambiance Overhaul's cell header.

[PathlessHand](PathlessHand.md) used the same door for The Honest Penny. Its source here (`ab2aeb02`, 2026-12-29) has moved the
Penny to the Old Marketplace, no longer touches this cell, and unlocks `0CC545` once on older saves
(`PH_HideoutQuest.MoveEntrance`). With an older Pathless Hand installed, the Penny cannot be entered from the market and its
script locks `0CC545` for anyone outside the guild (console: click the door, `unlock`). Unverified in game.

If a separate door is ever needed: the stall's north side wall fits one at `2350, 1569, -370.44`, rotation `2.841`
(checked in renders).

## Why its own plugin

Magic Patches cannot depend on mods the Co-op profile does not have.

## Load order, and why

- **Not at the bottom.** Sunfire's Light and The Writing on the Wall carry a copy of the Vyn worldspace record. Loaded last,
  they beat Occlusion, DynDOLOD and Vyn Full Extend (whose larger bounds were lost).
- **After** Enderal Apothecarii Monastery (master of The Writing on the Wall), EVGAT's monastery patch, Kata Hidden Powers,
  Reverb and Ambiance Overhaul and the TAT CM fixes, which touch the same cells.
- **Before** our Vyn fix chain and Pathless Hand.
