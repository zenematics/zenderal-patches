# WerewolfComboFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** Pandora patch `zwwcombo` (in Patch Collection)
- **Block:** none

Werewolf form (FS Theriantrophist): no left-right-left claw combo (evLRise 2026-11-29). Precision Creatures' Nemesis patch made `IdleOrMoving`'s chain-after-`AttackStop` transitions `(IsAttacking) && (Tits)`; `Tits` is no variable, so they never fire. Vanilla's two appended back (template `#0895`). Power-attack spam is vanilla graph + OCPA, not fixed. **Rerun Pandora** (`zwwcombo` added to ActiveMods.json), move werewolf files out of overwrite. Unverified in game

- **Source:** `src/WerewolfComboFix/Pandora_Engine/mod/zwwcombo/` (hand-written Pandora patch)
- **Ships:** Pandora patch `zwwcombo` inside Patch Collection (`Pandora_Engine/mod/zwwcombo`); added to Pandora's
  `ActiveMods.json` (backup `E:/Zenderal-backups/2026-11-29-werewolf-combo/`). **Rerun Pandora**, then move the werewolf
  files from `overwrite` into Pandora Output (see the Pandora creature-overwrite note).
- **FormID block:** none
- **Status:** built 2026-11-29. Pandora not rerun yet; unverified in game.

## Why

Player report (evLRise, 2026-11-29), werewolf form (Enderal FS Theriantrophist, race `02EE47`, Skyrim's
`WerewolfBeastProject` graph + Precision Creatures' Nemesis patch `colisc`): "I can't do a basic left right left combo.
Right click doesn't work unless I start attacking with right click. Power attacks don't have a cooldown."

Read from Pandora's template (`hkxconv --meta`) and the deployed `WerewolfBehavior.hkx`:

- Inside a claw swing, `Behavior16`'s wildcards take the other claw from `InitiateStartLeft/Right` (0.42 s) and the same
  claw from 0.80 s. Once the clip sends `AttackStop` (its last 0.2-0.3 s), `MovementBehavior00` is back in
  `IdleOrMoving`, whose two transitions take the next swing into `Left/RightAttackStandingBlendReset` while
  `IsAttacking`, inside `InitiateStartLeft/Right .. InitiateEnd` (template `#0895`/`#0896`).
- **Precision Creatures changed both**: condition `(IsAttacking) && (Tits)`, flags `0` (no initiate interval). `Tits`
  is not one of the graph's 73 variables (checked in the deployed file), so the condition is never true and every swing
  pressed after `AttackStop` was dropped. Everything else Precision changes is hit events, `WolfDummy` events, a power
  picker gate and the sprint attacks' initiate interval.

## Fix

Two transitions identical to vanilla's appended to `#0895` (own condition node `IsAttacking`, vanilla interval and
flags), after Precision's dead pair. No Precision node is edited, so its patch applies as before.

## Not fixed: power attacks

The power-attack wildcards (`AttackStartLeftPower` / `AttackStartRightPower`, in `Behavior16`) have no interval and no
condition, **in vanilla too** (template identical). From a power attack's main state a new power event restarts it.
Vanilla only rate-limits this by the hold time of a power attack; One Click Power Attack sends it on a press. Gating it
in the graph is untested: `IsAttacking` may already be true when the first power event arrives, which would block every
power attack. Needs an in-game check (stamina drain per spam, `IsAttacking` at the event) first.
