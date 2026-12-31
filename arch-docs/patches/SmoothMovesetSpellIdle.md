# SmoothMovesetSpellIdle

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** 17 OAR `config.json` in Patch Collection (generated)
- **Block:** none

One-handed weapon + spell in the left hand: the player stood up and crouched again every 1.3 s (curator 2026-12-26). That pair plays `MLh_Idle`, and Smooth Moveset's Start/move submods ship it without the `Smooth_*` annotation that lets the Loop submod take over (5 families). Loops accept a left spell/scroll, move submods refuse it. **Stance Overlays' `user.json` copies win over those configs and blocked the Loop, not the Start, in F1-F3: the first build did nothing; run StanceMovesets `tools/01` after this `tools/01`, then both `02`** (2026-12-27; before editing any OAR `config.json`, look for a `user.json` of that submod in every enabled mod). **Third build the same day:** the calm Loop waits out the Start after a draw (effect `801`'s age, `MagicEffectElapsedTime`): the draw's crouch had snapped upright. Unverified in game

- **Source:** `src/SmoothMovesetSpellIdle/tools/01-build-spell-idles.py`
- **Ships:** 17 edited OAR `config.json` in `Zenderal - Patch Collection` (`Smooth Moveset - 1hm / Axe / Dagger / Katana / Mace`)
- **FormID block:** _(none)_

## What it does

Curator's recording (2026-12-26): dagger in the right hand, spell in the left, third person, in combat: the character
stands up and drops into the crouch again every 1.3 s, for good. After this the combat idle holds.

## Cause [verified in files and in the recording's OAR Animation Log]

With a spell in the left hand the graph plays `MLh_Idle`, not `1HM_Idle`. The log showed `MLh_Idle` looping on
`Smooth Moveset - Dagger / Dagger Combat idle Start`. Smooth Moveset's idles hand over through annotations: the Start
clip sends `Smooth_Combat`, Dynamic Animation Casting turns effect `804` on, and only then may the Loop submod play.
All its Start and move submods ship an `mlh_idle.hkx` **without any `Smooth_*` annotation** (their `1hm_idle.hkx` has
it), in all five one-handed families, so the player never leaves Start (or, out of combat, move).

NPCs were already exempt (their Start submods are off, their Loops ignore the states), so only the player had it.

## Mechanism

Conditions only, on Patch Collection's copies (the winning ones, already carrying the NPC idle and menu loop fixes):

- 12 Loop / Loop2 submods: both OR groups testing a Smooth state also accept a spell or scroll in the left hand. Loop
  outranks Start, so the crouch is entered by the blend instead of the Start flourish.
- 5 move submods: refuse the spell hand.

"Spell hand" = graph variable `iLeftHandType` == 9 (as ZenParryTrace logged it) or OAR equipped type 12-17.

Smooth's clips were not re-annotated: that would redistribute its animations.

## Postmortem: the first build did nothing (2026-12-27)

Curator: "the idle still breaks". OAR takes a submod's `user.json` over its `config.json`, and
`Zenderal - Stance Overlays` ([`StanceMovesets`](StanceMovesets.md)) ships one for every Smooth submod in its idle
chain: a copy of the config as it was when its `tools/01` last ran, plus a block per stance. So the edited configs were
never read. Behind it sat the actual cause in a stance: those blocks switched the Loop off in F1-F3, but the
`... Combat idle start` submods test no Smooth effect and had been missed, so Start was the only idle left. Now
StanceMovesets' `tools/01` keeps a Loop on for the spell hand and blocks the combat Starts too.

**Rule: before editing an OAR `config.json`, look for a `user.json` of the same submod in every enabled mod.**

## The draw snapped upright (third build, 2026-12-27)

Curator's recording: the draw ends in a low crouch, then the body jolts to the standing idle in ~0.15 s. Letting the
Loop play without any Smooth state also let it skip `Non-Combat idle Start`, the clip that rises out of that crouch
(and in F1-F3 Stance Overlays had that Start off). The Start's `mlh_idle.hkx` sends no `Smooth_loop`, so the hand-over
is timed instead: `weaponDraw` puts effect `801` on, and each Non-Combat Loop refuses the spell hand while that effect
is 0.2 to N seconds old (OAR 3's `MagicEffectElapsedTime`; N = end of the draw + `Smooth_loop`'s time in the `1hm_idle`
twin: dagger 3.5, axe / mace 4.2, katana 3.2). The 0.2 is a failsafe: if the age never ran, the Loop plays at once,
as before, instead of the Start replaying forever. Stance Overlays keeps the Non-Combat Starts on for the spell hand.
Swords have no Non-Combat Start in Smooth Moveset, so theirs still blends straight to the Loop.

## Known gaps / open

- Third build unverified in game (incl. that the engine ages a constant effect); `tools/02` checks it offline: no
  Start or move idle wins except the Non-Combat Start right after a draw. OAR reads configs at start: restart the game.
- `1hm Non-Combat idle Loop2` stays disabled (curator's choice, 2026-11-12); the generator keeps the flag.

## Install / regenerate

`python src/SmoothMovesetSpellIdle/tools/01-build-spell-idles.py` (idempotent; `--check` verifies only) after anything
rewrites Patch Collection's Smooth Moveset configs or after a Smooth Moveset update, **then
`src/StanceMovesets/tools/01-build-stance-overlays.py`**, then both `tools/02` (this one takes ~40 s). It stops if an `mlh_idle.hkx`
gains a Smooth annotation. Configs before the change: `E:/Zenderal-backups/2026-12-26-smooth-spell-idles/`.
