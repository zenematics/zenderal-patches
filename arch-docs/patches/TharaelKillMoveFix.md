# TharaelKillMoveFix → recompiled `_00E_FS_NQR05_Functions`

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** recompiled `_00E_FS_NQR05_Functions`
- **Block:** none

Dark Corners of Our Mind, the Father's last words (scene `02A070` phase 32): `killLetho` plays the paired kill move `pa_KillMoveDualWieldDecap 0F46A0` (event only in `1hm_behavior`) without equipping/drawing Tharaêl's daggers (SureAI's own debug path does); in Puffer's video (2026-12-09) it never played and Brother Sorrow stood through the ending. Now daggers drawn, one retry, Letho killed by Tharaêl if still standing; logs `[ZP Tharael kill move]`. The frozen slow-mo lunge afterwards is SureAI's design. Forked from SureAI's source; live copy in Patch Collection. Unverified in game

- **Status:** built 2026-12-09. **Unverified in game.** The cause is the likeliest one found statically, not traced.
- **Shape:** script only, no plugin. A fork of SureAI's `_00E_FS_NQR05_Functions` (ScriptsEnderal.zip 2.1.4.4).
  Properties are the same 332 as base Enderal's; the fix adds non-property code only.
- **Ships in:** `Zenderal - Patch Collection` (`Scripts/` + `Scripts/Source/`, deployed 2026-12-09). The only other
  copy is base Enderal's in `E - Misc.bsa`; no list mod ships this script.
- **Generated:** `tools/01-build-tharael-kill-move-fix.py` (added code in `tools/fix_body.psc.txt`). It checks that
  SureAI's source rebuilds to the shipped `.pex`, then that the fork keeps every shipped string and property.

## The report

Puffer (Discord, 2026-12-09, "Glitched Animation"): at the end of *Dark Corners of Our Mind*, when you confront the
Father, Tharaêl's animation is bugged and ruins the ending. 24 s video, 854x480.

What the video shows (frames read at 2-6 fps):

| Time | Seen | Script step |
|---|---|---|
| 0–6 s | Father: "I am not the monster you think I am, Tharaêl … ready to forgiv-" | SC19 phase 31, topic `02A3E4` + 6 s timer |
| 6–8 s | Tharaêl: "NO!" | phase 32 OnStart → `killLetho()` → `Say(FS_NQR05_D99_TharaelKillLethoTopic)` |
| 9–11 s | Tharaêl steps over to the purple-handed hooded figure (Letho, Brother Sorrow) | `PlayIdleWithTarget(pa_KillMoveDualWieldDecap)` should start here |
| 11–19 s | The two stand merged, motionless; **Letho never falls**, and is still standing at 24 s | kill move did not play |
| 19.5–24 s | Tharaêl reappears by Letho and glides left at the Father in one crouched lunge pose, scream "Gaaaah", slow motion, "Fight the Father / or Fight Tharaêl" | `StartSC19_02` (`MoveTo` stab marker, `TranslateToRef` 600), `Stab()` sends `attackPowerStartForward`, `EnterSlowMotion` — **as designed** |

The frozen glide at the end is SureAI's slow-motion lunge. The part that is broken is the decapitation of
Brother Sorrow: it never happens, so he stands through the ending.

## Cause

Forgotten Stories' `FS_NQR05` (`0438D2:Skyrim.esm`, FS override), scene `FS_NQR05_SC19_FatherStory 02A070`.
Phase 32's OnStart fragment calls `_00E_FS_NQR05_Functions.killLetho()`:

```papyrus
FS_NQR03_LethoREF.SetGhost(false)
wait(0.1)
FS_NQR05_TharaelREF.Say(FS_NQR05_D99_TharaelKillLethoTopic)
FS_NQR05_TharaelREF.PlayIdleWithTarget(pa_2HMKillMoveDualWieldDecap, FS_NQR03_LethoREF)
Wait(2.75)
_00E_FS_NQR05_BrotherSorrowDeathM.Play(FS_NQR03_LethoREF)
Wait(1.0)
FS_NQR05_SC19_LethoKilled.SetValueInt(1)
; FS_NQR03_LethoREF.SetMotionType(4) not needed anymore
```

- The IDLE `pa_KillMoveDualWieldDecap 0F46A0:Skyrim.esm` (event `pa_KillMoveDWDecap`, no conditions) is vanilla and
  overridden by nothing in the list. The event is declared in **`1hm_behavior`** (Pandora's template and our Pandora
  output both have it, with `Paired_1HMKillMoveDualWieldDecap.hkx`, which `defaultmale.hkx` registers; no mod
  replaces the clip). So the graph only takes it while Tharaêl is in one-handed melee with his weapons out.
- `killLetho` never makes sure of that. SureAI's own `DebugKillLetho()` calls `TharaelEquipDaggers()` and waits 4 s
  before `killLetho()`, and `StartSC19_02()` re-equips the daggers too, but the real path doesn't. Tharaêl last got
  the daggers at Temple 05 (`TharaelEquipDaggers()` in the stage before), and earlier in the quest he fights with
  his bow (`ShootArrow`, stage 215). A refused `PlayIdleWithTarget` just returns false and nothing else happens.
  The global is set regardless, so the scene runs on and Letho is left standing.
- Nothing in the list edits the quest's records: a scan of every enabled plugin for Letho (NPC `01C8FF`, ref
  `01C902`), Tharaêl's ref `01EFB7`, both scenes, the packages `02A405`/`02E8D6` and topic `02E352` finds base FS
  only. Tharaêl's NPC `13A1CA` is won by `Zenderal - Malphas Fixes Merge.esp` (MB face, EGO's three perks, stats);
  no weapon or outfit change.
- Not ruled out: something in the list's animation stack (MCO/SCAR/FHR, Paired Animation Improvements) refusing the
  event while the daggers *are* drawn. The fix logs enough to tell the two apart.

## Fix

Two calls in `killLetho`:

| Where | Call | Does |
|---|---|---|
| instead of the `PlayIdleWithTarget` line | `ZP_KillLetho()` | equips the daggers (`TharaelEquipDaggers`, SureAI's) unless both hands already hold daggers, `DrawWeapon`, waits up to 2.5 s for them to be out, then plays the kill move; if refused, sends `IdleForceDefaultState` to Letho, draws again, retries once |
| before the death sound | `ZP_EnsureLethoDead()` | if Letho is not dead, `Kill(Tharaêl)`: his alias is `AllowDead` and SureAI's comment says the kill move leaves him dead |

Log: `[ZP Tharael kill move]` — hand types, drawn state, dagger count, distance, Letho's dead/3D/ghost, and both
`PlayIdleWithTarget` results.

## What to ask a reporter for

`Documents\My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log` after the scene (lines
`[ZP Tharael kill move]`). `PlayIdleWithTarget -> False` twice with `drawn TRUE, hands 2/2` means the graph refuses
the event even with daggers out: then look at the animation stack, not the script. `-> TRUE` and Letho still
standing would mean the clip played wrong.

A save past this point keeps whatever happened; the fix only acts when phase 32 starts, so a reporter retesting
needs a save from before the Father's last line (`FS_NQR05` stage 305–315).
