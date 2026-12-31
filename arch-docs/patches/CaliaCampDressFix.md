# CaliaCampDressFix

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** recompiled `_00E_MQ11a_Functions` + `_00E_MQ11a_CaliaAliasScript`
- **Block:** none

The Black Stone (MQ11a), Calia wounded at Castle Dal'Galar: found dressed, then in her underwear by the fire after "make a bed and fire" (player report 2026-12-08: the other way round). `WakeUpPlayer` strips her again after the wake-up wait (the first `UnequipAll` ran before her 3D), `FadeBackEverything` re-applies her outfit instead of stripping, the alias's Unconscious `OnLoad` strips only while `MQ11a_CaliaCamp < 2`; logs `[ZP Calia camp]`. Forked from SureAI's source; live copy in Patch Collection. Unverified in game

**Ships:** recompiled `Scripts/_00E_MQ11a_Functions.pex` and `Scripts/_00E_MQ11a_CaliaAliasScript.pex` (+ source),
script-only. The live copy is in `Zenderal - Patch Collection`. **Status:** built and deployed 2026-12-08; both
compile clean with this folder first in `-i` (the `.pex` carries the fork's `[ZP Calia camp]` strings), with the same
properties as SureAI's scripts. **Unverified in game.**

## The report

A player, forwarded by the curator (2026-12-08), after the
[`MalphasBlessingUnderwear`](MalphasBlessingUnderwear.md) fix: *"when you find her, she's in a bedroll and then when
you select (make bed and fire for calia) it cuts to black and now she's just in her underwear. It should be the other
way round."*

## What SureAI's scripts do

The Black Stone (MQ11a), after the Kilean mercenaries at Castle Dal'Galar
(`papyrus-source/enderal-2.1.4.4/.../_00e_mq11a_functions.psc`):

- `WakeUpPlayer` calls `_00E_MC_CaliaREF.UnequipAll()` before the player wakes, while the screen is black.
- `PrepareBed` → `MoveCaliaToMadeBed` (`_SafeMoveNPCtoFurniture` + `Reset()`, which re-equips her outfit, a SureAI
  tracker fix) → `EnableBed` → `FadeBackEverything`, which calls `UnequipAll()` again.
- `_00E_MQ11a_CaliaAliasScript`, state `Unconscious` (stages 165–214), strips her on every `OnLoad`.

So SureAI meant her undressed throughout. In the list she is found dressed: the first `UnequipAll()` runs while her
3D may not be in yet and does not stick (the alias's `OnLoad` does not fire, she is already loaded). After the camp,
the second call works, so she ends up in her underwear by the fire — backwards.

## The fix

Every changed line is marked `; ZP`:

- `WakeUpPlayer`: `UnequipAll()` once more after the 4 s wake-up wait, then logs what she wears on the body slot.
- `FadeBackEverything`: `SetOutfit(_00E_MC_Calia_Outfit)` instead of `UnequipAll()` (the property is already on the
  script), then logs.
- Alias `OnLoad`: strips only while `MQ11a_CaliaCamp < 2` (before the camp is made; the same global already gates
  her bloody shader there), so loading a save by the fire keeps her dressed.

Curator's reading of "the other way round": undressed while wounded, dressed once she rests by the fire. If it was
meant otherwise, the change is two lines.

## Checking it

Papyrus log: `[ZP Calia camp] found: wearing body None` after waking up, and
`[ZP Calia camp] made bed: wearing body [Armor ...]` after the camp fade.
