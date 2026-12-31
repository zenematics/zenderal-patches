# FogWoodDev

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Fog Wood Dev.esp` (MO2 mod `Zenderal - Fog Wood Dev (testing)`, Wabbajack Ignore)
- **Block:** `0x800`

**The curator's personal plugin, never shipped** (2026-11-20): one GLOB `ZFW_DevMode` = 1. While it is loaded, the Fog Wood script's `DevMode()` lets the console stay open during a run and god mode pass (`Immortal()` = god mode and no dev mode, at the dialogue global, the stone, `RogueTake`, the tick). `tools/01-deploy.py --enable` builds, deploys, adds the Ignore rule and ticks it in Ultra. Since 2026-12-29 it also lets god mode pass in **Zen's fight** (`ZNC_ZenScript.DevMode`, same global). Unverified in game

- **Source:** `src/FogWoodDev/` (one hand-written GLOB; `tools/01-deploy.py` builds and deploys)
- **Ships:** nothing. **The curator's personal plugin, never in the list:** `Zenderal - Fog Wood Dev.esp` (ESL, HEDR 1.7,
  masters Skyrim/Update/FS) in MO2 mod `Zenderal - Fog Wood Dev (testing)`, with a Wabbajack **Ignore** rule (the tool
  adds it). No `build/manifest.json` entry on purpose: it must never be released.
- **Requires:** `Zenderal - Fog Wood.esp` with its `ZFW_ArenaQuest.pex` of 2026-11-20 or later (the gate lives in the
  arena script, which ships in Patch Collection); SKSE (`Game.IsPluginInstalled`).
- **FormID block:** `0x800` GLOB `ZFW_DevMode` = 1
- **Status:** built and ticked in Ultra 2026-11-20 (curator's request: "allowing me to use console and TGM"). Unverified
  in game.

## What it does

The Fog Wood arena ends a run when the console opens and refuses a player in god mode (the curator's own rule of
2026-11-06, so that a build test is a real test). For their own testing the curator wanted both back, without changing
what players get. The arena script's `DevMode()` is true while this plugin is loaded (`Game.IsPluginInstalled`, then
`Game.GetFormFromFile(0x800, ...)`) and `ZFW_DevMode` is 1 or more. Then:

- `OnMenuOpen("Console")` no longer ends the run (the Console menu stays registered; nothing else about the run changes).
- `Immortal()` (god mode on **and** no dev mode) replaced the four `PO3_SKSEFunctions.GetGodMode()` checks: the
  dialogue global `ZFW_GodMode` stays 0, so Dakeyras' *Take me* answers normally instead of refusing; the stone's entry
  message, `RogueTake` and the running tick no longer throw the player out.
- `StartRun` logs `ZFW: dev mode (...)` and shows the notification *Fog Wood dev mode: console and god mode allowed*.

`set ZFW_DevMode to 0` in the console turns the restrictions back on with the plugin still loaded; `set ZFW_DevMode to 1`
lifts them again. One other script reads the global: Zen's fight (`ZNC_ZenScript.DevMode`, 2026-12-29, for filming), whose
`NoGodMode` otherwise turns god mode off as the fight begins and on every tick ([Necromancers](Necromancers.md), No god mode).

Why a plugin, not an overriding `.pex`: a same-named copy of the arena script would go stale with every arena change
(it changed daily in November 2026), while a presence check never does. Why `IsPluginInstalled` first:
`GetFormFromFile` on a plugin that is not loaded logs a Papyrus error on every call, and the shipped script runs this
check on every load and every run start.

## Building and deploying

```
python -I src/FogWoodDev/tools/01-deploy.py --enable
```

Deserializes with the pinned Spriggit CLI straight into the MO2 mod, adds `mods\Zenderal - Fog Wood Dev (testing)` to
`Zenderal.compiler_settings`' Ignore list if missing, and with `--enable` ticks the mod (directly above Patch
Collection; the position is cosmetic, it is a plugin only) and the plugin (right after `Zenderal - Fog Wood.esp`) in
the Ultra profile. The enable step is refused while Mod Organizer runs, because MO2 rewrites the profile files on exit.
The co-op profile is rebuilt from Ultra before each compile and would inherit the tick; the Ignore rule keeps the mod
out of the compile either way.

The arena script's side is in `src/FogWood/Scripts/source/ZFW_ArenaQuest.psc` (`DEV_PLUGIN_FILE`, `DevMode`,
`Immortal`); recompile and redeploy that into Patch Collection as usual after any change.
