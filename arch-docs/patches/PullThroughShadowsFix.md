# PullThroughShadowsFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** recompiled `TVR_Pull_Script`
- **Block:** none

Triumvirate's Pull Through Shadows slid the target with `TranslateTo`, which actors fight: failed pulls, slow stretched pulls, pulls seconds late (evLRise 2026-11-29). Now `MoveTo` in front of the caster; logs `[ZP Pull]`. Its condition `GetDistance(None)` is unchecked. Live copy in Patch Collection. Unverified in game

- **Source:** `src/PullThroughShadowsFix/Scripts/source/TVR_Pull_Script.psc`
- **Ships:** one recompiled script (no plugin); live copy in Patch Collection (`Scripts/` + `Scripts/Source/`)
- **FormID block:** none
- **Status:** built and deployed 2026-11-29. Unverified in game.

## Why

Player report (evLRise, 2026-11-29): Triumvirate's Pull Through Shadows (`30D2A4`, granted by Prophecy's Shadow
tree) "often fails to pull. Sometimes it pulls enemies slowly, kinda like a gravity effect, and their bodies are
distorted. Sometimes it works and teleports enemies to you. Sometimes it teleports them after a few seconds."

Its pull effect `30D2A3` runs `TVR_Pull_Script` (closed; disassembled from `Triumvirate - Mage Archetypes.bsa` with
`tools/pexdis.py`): one `akTarget.TranslateTo(<96 units in front of the caster>, speed 20000)`, nothing else. A
translation on an actor competes with its character controller, AI movement and ragdoll/stagger (the same effect is a
Stagger archetype), which gives exactly the four reported outcomes. No other mod in the list ships the script.

## Fix

Same three properties (`TVR_Speed` kept, unused), so saves and the record are untouched. `OnEffectStart` now does
`StopTranslation()` + `MoveTo(caster, offset in front)` + `SetAngle` to face the caster, then Triumvirate's hit sound,
and logs `[ZP Pull] <target> pulled from <d1> to <d2>`.

## Open

The effect's own condition is `GetDistance(None) >= TVR_Walk_Global_DistanceMin (107)` (raw CTDA: function 1,
parameter 0). What the engine returns for a null reference is unchecked: if pulls still fail, look for missing
`[ZP Pull]` lines (= the effect never started) and override `30D2A3` without that condition.
