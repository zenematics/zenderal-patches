# MasterTomesPatch → `Zenderal - Master Tomes Patch.esp`

## Current summary

Fits the Master Tomes quest mods to the list. So far only Sunfire's Light 1.0.1: Magister Sunwright's two tome lists.

- **Ships:** `Zenderal - Master Tomes Patch.esp` (ESL)
- **Block:** none
- **Owns:** `_SFL_Sunwright_LightMagicTomes 000A06`, `_SFL_Sunwright_MasterTomes 000A07`
- **Load directly after** `Master Tomes - Sunfire's Light.esp`.
- **Generated:** `tools/01-sunwright-tomes.py`. Run it after Magic Patches 02–14 and before Magic Patches 24, which asserts
  that his Master list is complete.
- **Status:** builds and round-trips. Unverified in game.

## What it does

The lists drop the 5 tomes EGO retired or that move to his Master list, and gain Apocalypse's, Kata's and Triumvirate's
Light Magic: 47 tomes by level, and 20 Master tomes that stay behind his quest (global `000A08`). The rules are in
[MagicPatches](MagicPatches.md), "Sunwright's tomes".

## Why its own plugin (2026-12-28)

The lists were in Magic Patches while the quest mod was `The Sunfire's Light.esp`. The Nexus release is named
`Master Tomes - Sunfire's Light.esp` and loads near the end of the list, after Reversal Shadow, Prophecy and Unresolved
References Cleanup, which must load after Magic Patches. Magic Patches therefore cannot master it, and the Co-op profile
does not have the quest at all. The two lists' contents and FormIDs did not change between the versions.

## To do

The Writing on the Wall (Talia, Elementalism) and The Hollow Man (Isra, Entropy) have shops built the same way.
