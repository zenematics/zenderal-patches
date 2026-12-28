# MasterTomesPatch → `Zenderal - Master Tomes Patch.esp`

## Current summary

Fits the three Master Tomes quest mods to the list: Sunfire's Light 1.0.1, The Writing on the Wall 1.0.2 and The Hollow
Man 1.0.0.

- **Ships:** `Zenderal - Master Tomes Patch.esp` (ESL)
- **Block:** `0x800` Isra's door, `0x801` its sign; next free `0x802`
- **Load order:** the three quest mods directly after `Zenderal - Magic Patches.esp`; this patch directly after
  `Zenderal - Pathless Hand.esp`. Only for profiles that have all three quests.
- **Generated:** `tools/01-sunwright-tomes.py` (after Magic Patches 02–14, before its 24), then `tools/02-quest-shops.py`
  (after Magic Patches 24).
- **Status:** builds and round-trips; the door was checked in renders. Unverified in game.

| Merchant (quest) | Sells from the start | After the quest |
|---|---|---|
| Sunwright (Sunfire's Light) | 47 Light Magic tomes by level | 20 Master |
| Talia Flamedrink (The Writing on the Wall) | 57 Elementalism tomes by level | all 22 Master |
| Isra (The Hollow Man) | 62 Entropy tomes by level | all 28 Master |

Torius and Aurora keep their lower tiers, Mysticals and Triumvirate tomes. Their Master tier (Level 15) is removed **in this
plugin only**, so a profile without the quests still has it.

## Shops (2026-12-28)

The mods' lists were built from base Enderal's tomes. 21 of Talia's and 6 of Isra's teach spells EGO retired; those are out,
with Fireball III and Chain Lightning III (sold nowhere, Magic Patches `tools/24`), the Novice/Apprentice tomes another
merchant of ours always stocks, and base Enderal's Deathstorm tome. The lower ranks Torius and Aurora sell are added.
Sunwright's rules are in [MagicPatches](MagicPatches.md), "Sunwright's tomes".

## Rewards (2026-12-28)

Four reward choices handed out a retired tome. Fire, Frost and Lightning (The Writing on the Wall) now give Fireball III,
Frostwind III and Chain Lightning III. Life Absorption VI (Sunfire's Light) has no Master rank under EGO and became Aegis
(Rank IV). The choice "Boon (Rank VI)" is now named (Rank V), which is what EGO calls the tome it gives.

## Isra's door (2026-12-28)

The Hollow Man and [PathlessHand](PathlessHand.md) both made the Undercity market's dead door `0CC545` their way in, so
the later plugin shut the player out of the other's interior. Pathless Hand keeps it: it is in saves and Brakk stands
outside. The market's other dead door, `0CC546`, is boarded up behind the Ratbar. Isra gets a new door on the north side
wall of the same stall, which Pathless Hand already opens up, and a "Closed!" sign on it hung on her quest's marker
`000D40`, so it goes when the quest ends, as the originals did. Her shop's exit leads back to the new door.

This plugin's copy of the market cell carries Pathless Hand's header (Reverb and Ambiance Overhaul's acoustics).

## Why its own plugin

Magic Patches cannot depend on mods the Co-op profile does not have.

## Load order, and why

- **Not at the bottom.** Sunfire's Light and The Writing on the Wall carry a copy of the Vyn worldspace record. Loaded last,
  they beat Occlusion, DynDOLOD and Vyn Full Extend (whose larger bounds were lost).
- **After** Enderal Apothecarii Monastery (master of The Writing on the Wall), EVGAT's monastery patch, Kata Hidden Powers,
  Reverb and Ambiance Overhaul and the TAT CM fixes, which touch the same cells.
- **Before** our Vyn fix chain and Pathless Hand.
