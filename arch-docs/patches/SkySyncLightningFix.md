# SkySyncLightningFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenSkySyncLightning.dll`
- **Block:** none

Bottled Shaders' Sky Sync works in storms: each lightning strike tilted the sun's directional light toward the zenith for the 0.5 s flash, and the sun shadows followed it up and down, so every strike swept the daylight (Sky Sync's own settings can't reach it; it had been disabled at boot since 2026-10-23). Detours-chained after Sky Sync's `Sky::Update` hook, it holds the light on its last flash-free rotation while `sky->flash` > 0; the flash's colour stays. Verified in game (forced storm, 2 strikes: light and shadows stayed flat)

- **Source:** `src/SkySyncLightningFix/` (CommonLibSSE-NG, AE through Address Library, Microsoft Detours; `build.cmd`)
- **Ships:** `ZenSkySyncLightning.dll` (MO2 mod `Zenderal - Sky Sync Lightning Fix`)
- **Pillar:** modern visuals
- **Log:** `My Games/Skyrim Special Edition/SKSE/ZenSkySyncLightning.log`

## Problem

With Bottled Shaders' **Sky Sync** on, every lightning strike in a storm made the daylight and the shadows sweep across
the scene, which looked like time passing quickly. It did not happen under ENB. It was found on 2026-10-23, and the
curator confirmed it again on 2026-10-29: one sweep per strike.

### Earlier attempts (2026-10-23, all failed or only avoided it)

Recorded in [`modlist/mod-gotchas.md`](../modlist/mod-gotchas.md):

- Sky Sync's `ShadowTransitionDuration` 300 → 0: it still swept.
- `UseAlternateSunPath` true → false: it still swept.
- Sky Sync disabled at boot: the sweep stopped, but Sky Sync was lost. This was the standing decision until 2026-10-29.
- Before that, *No Lightning Flash* (black lightning colour, zero fades) only hid strikes. Its real target was True Storms'
  thunder sounds ([`NoLightningFlash.md`](NoLightningFlash.md)).

## Cause (traced 2026-10-29)

[`ZenSkySyncTrace`](ZenSkySyncTrace.md) logged the sky, the sun and the sun shadow light every frame around 4 strikes
in weather `0001DF4E`, at 10:00 game time. Strike 1:

| ms after strike | flash | sun node / global sun position | directional light | shadow `sunVector` |
|---|---|---|---|---|
| 0 | 1.000 | h 6.13 e 35.50 | h 6.13 e 35.50 | e 35.50 |
| 17 | 0.968 | h 6.13 e 35.51 | h 6.13 e **84.84** | e 35.50 |
| 117 | 0.774 | unchanged | e 78.32 | e **78.32** |
| 234 | 0.548 | unchanged | e 66.25 | e 66.25 |
| 467 | 0.098 | unchanged | e 43.89 | e 43.89 |
| 535 | 0 | unchanged | e 35.53 | e 35.53 |

- The sun never moves.
- On a strike, the **directional light** keeps its heading and tilts to almost straight overhead. It falls back as the
  flash fades over `fWeatherFlashDuration` 0.5 s (`fWeatherFlashDirectional` 1).
- The sun shadow light takes the tilted vector each time its update timer runs out, about every 0.12 s, so the shadows
  shorten to almost nothing and then lengthen again. That is the sweep.
- Strikes 2–4 show the same.

Bottled Shaders' Sky Sync calls the game's own `Sky::Update` and then sets the light from the sun (`Sky_Update` thunk at
`CommunityShaders.dll` +0xC3B930, the original called first). Its only flash-related code
(`fWeatherFlashDirectional` × `sky->flash`, at +0xC3D690) changes the light **colour**, not its direction. Sky Sync's
own settings therefore have nothing to do with the tilt, which is why tuning them failed. Who writes the tilt was not
pinned down further, because the fix below does not depend on it.

## Fix

At data load, if `Sky::Update` (ID 25682/26229) already starts with a jump (Sky Sync's Detours hook), it hooks the same
function with Detours. Its hook runs after Sky Sync's:

- **No flash** (`sky->flash` = 0): it remembers the light's rotation, which is the one Sky Sync just set.
- **During a flash:** it puts that rotation back on the light and updates it.

The flash's colour and ambient boost are untouched, so a strike still lights the scene; only the direction stays put.
Holding the direction for 0.5 s is harmless, since the sun moves about 0.01° in that time.

If Sky Sync is disabled at boot, nothing hooks `Sky::Update`, and the DLL logs that it is not installing.

For the first 5 strikes it logs the light before and after it is held, plus whether the light is still held when an
SKSE task runs later in the same frame. `TILTED AGAIN` would mean something after `Sky::Update` tilts the light again,
and the hold has to move later in the frame.

## Install

- MO2 mod `Zenderal - Sky Sync Lightning Fix`. It shares no files with other mods, so its position doesn't matter.
- Sky Sync has to be enabled (not in *Disable at Boot* in *Zenderal - Settings*' `SettingsUser.json`); it is, as of
  2026-10-29.

## Status

Built and deployed 2026-10-29. **Verified in game 2026-10-29.** The curator tested a forced storm (`fw C8220`) and
confirmed Sky Sync works with it. The logs from that run show 2 strikes:

- the light stayed at elevation 40.5° for the whole flash (85° without the fix);
- the shadow `sunVector` did not move;
- all 63 later-in-frame checks read "still held".

The light was already at its pre-strike direction when this hook ran, both on the first flash frame and later, so the
tilt is not written inside `Sky::Update` itself. The fix still removes it, and which code wrote it was not investigated
further. If a Bottled Shaders update brings the sweep back, re-run [`ZenSkySyncTrace`](ZenSkySyncTrace.md) with the fix
on and with it off.

**Re-checked against Bottled Shaders 1.0.27 (2026-11-09), no rebuild.** Source diff `f9a357c1` (1.0.22) → `15b72841`
(1.0.27): Sky Sync still installs `stl::detour_thunk<Sky_Update>` at ID 25682/26229, so the first-byte jump check and
the chained hook are unchanged. Its 1.0.27 changes are moon/caster fades, sky rotation reset when disabled, fewer
transition resets on cell change and the alternate sun path's night half; none touches the flash or the light's
direction. The new **Procedural Lightning** (default on, kept on) draws bolts from a render hook (ID 99940/106585) and
only *reads* `sky->flash` and the flash start time, so the hold still keys on the same flash. The live copy is in
*Zenderal - Patch Collection* (`SKSE/Plugins`, byte-identical to `compiled/`), not a mod of its own. Storm check in
game still to do with 1.0.27.
