# PerformanceProfile

## Current summary

- **Ships:** four pick-one MO2 mods, `Zenderal - INI Performance` / `Standard` / `Ultra` / `4K`, and the MO2 profile
  `Performance`, which ticks the first (all generated, not committed)
- **Block:** none (no plugin)
- **Source:** `src/PerformanceProfile/tools/01-build-performance-profile.py`
- **State (2027-01-02):** the options sit unticked above `Texture Downscaler` in Ultra. All four are in the Wabbajack
  `Include` and `AlwaysEnabled` lists for the build after 1.0.1. **No option has been launched or measured**; they ship
  to be tuned from player feedback.

**Right before every compile, rerun `tools/01`.** It unticks every mod on the compiler's `Ignore` list (personal and
testing mods) and drops the plugins only they supply, so the list must be current.

A second profile for an 8 GB card at 1080p, aiming at 60 fps before frame generation. Same plugins and load order as
Ultra, so a save works in either. The only mod-list differences: `Zenderal - INI Performance` and `Texture
Downscaler` are ticked, both above `Zenderal - Settings`.

**Rerun `tools/01` after any change to Ultra's mod list, plugins or INIs, or to `Zenderal - Settings`.** The settings
files are whole-file overrides, so a stale copy hides a fix made for Ultra. `--check` exits 1 when the output is out of
date: run it before every compile once the profile ships. A rerun replaces in-game setting changes made in Performance
(it backs them up to `Zenderal-backups` first), so put lasting changes in the script's tuning block.

## The four INI options

**Curator's decision (2027-01-02): the list keeps shipping on Ultra; the other options are advertised to players.**

Tick **one**; they replace the same whole files, so they do not stack. None ticked = Ultra. Limits on textures need
`Texture Downscaler` ticked too.

| Setting | Performance | Standard | Ultra (as shipped) | 4K |
|---|---|---|---|---|
| Neural Rendering | off | off | on, full resolution, after upscaling | off |
| Frame generation (Theo's) | off | x2 | x2 | x2 |
| Upscaling (`qualityMode`) | 2 Balanced | 2 Balanced | 1 Quality (curator, 2027-01-02; was Balanced) | 3 Performance |
| God-ray quality (Bottled) | 0 Low | 1 Medium | 2 High | 2 High |
| Radiance Reflections | off | off | on | on |
| Volumetric fog, capsule shadows, soft body | off | on | on | on |
| Skylighting height map, ms between renders | 200 | 100 | default (33 in the 1.0.18 dump) | 100 |
| `SkipRedundantLightAttach` | on | on | off | on |
| Indoor GI half rate | on | on | default | default |
| SMP skeletons / budget | 15 / 2.5 ms | 30 / 3.5 ms | 60 / 5 ms | 60 / 5 ms |
| Textures (with the downscaler) | 1K, 2K for key colour maps | 2K | full size | colour 4K, rest 2K |

A mod cannot change the engine INIs here (they are per profile), so only the **Performance profile** also lowers:
shadow maps 4096 to 2048, shadow distance 10240 to 6000, volumetric quality 2 to 0, engine screen-space reflections off,
fades for objects / items / actors 12 / 10 / 15 to 7 / 6 / 8.

## Measurements

- **5080, reported on Discord 2027-01-02, outside the apothecary house, frame generation off, DLSS Balanced:** 4K 32 fps
  with NR, 45 without (NR = 9.0 ms); 3840x1600 47 and 61 (NR = 4.9 ms). GPU 95-99%: GPU limited. Downscaler off at
  3840x1600, unknown at 4K; video memory nearly full in both.
- **Curator's 5090 at 3360x1440, Ultra, 84 minutes, from `TheosRenderPipeline.log` (2027-01-02):** D3D11 frame median
  6.9 ms + NR 4.4 ms. That sum stayed about 11.4 ms whether the game ran at its 60 fps cap or at 40-50 fps, and 54% of
  samples were slower than 17 ms. **The curator was streaming during this session**, so the slow stretches may be
  the stream's CPU/GPU load, not the list. Not evidence of a CPU limit until repeated without streaming (the log also has
  no CPU timing, and frame generation's own cost is outside the sum).
- **Video memory in that session (the game's own process, so the streaming program is not counted):** median 14.2 GB, a quarter of samples above 17.2, peak 21.7. That is more than a
  16 GB card has, so 16 GB cards should use `Texture Downscaler`.
- The log writes these lines every 2 s in every player's game: ask for `TheosRenderPipeline.log` with any report.
- Theo's own defaults run NR *before* upscaling; `Zenderal - Settings` runs it after, which costs more. `NRModelRate=1`
  (every other frame) is documented as about half the cost, with some ghosting.

## Review of the rest of the list (2027-01-02, read-only)

- **Textures:** [`texture-downsize.md`](../modlist/texture-downsize.md). Six swaps to smaller official downloads take about
  26.9 GB of textures to 6.8 GB.
- **Our 26 live DLLs:** none is a leftover testing tool (`ZenKeyTrace` is the stance hotkeys, keep it). Switched off
  2027-01-02: `ZenICSheatheFix.ini` `Debug` (live; 92,000 log lines in 84 minutes, plus hardware write watches) and
  `ZenHighPolyPlayerHead.ini` `TintTrace` (live and `src/`). Set them back to 1 for the open camera and face-colour tests.
  `ZenProphecyRage` always logs the player's graph events
  (1.3 MB a session), with no switch.
- **`ZenSkySyncLightning` looks redundant:** Sky Sync is `Enabled: false`, and its log shows it correcting the light by 0.03 degrees
  or less. It costs next to nothing, so this is tidying.
- **HiZ occlusion culling:** back on, see the next section.

## Measured outside Ark (2027-01-02, curator's 5090, 3360x1440, frame generation off)

| Change | Fps |
|---|---|
| NR on, HiZ off -> on | 45-49 -> 61-65 (CPU use 36% -> 19%; the HiZ run was a fresh launch) |
| NR off, HiZ off -> on | 44 -> 70 |
| NR on -> off, HiZ on | 61-65 -> 70 |
| `tg` (grass hidden) | no change |
| `tll` (distant land hidden), render 67% | 66 -> 86 |
| `fBlockLevel0Distance` 57344 -> 32768, forest | 66 -> 72 |
| the same, free camera above the trees | 73 -> 83 |

One reading each. The level 4 object LOD is 204 `.bto` files, 3 GB (largest 79 MB); levels 8 and 16 are 144 and 60 MB.
`setini "fBlockLevel0Distance:TerrainManager" <n>` applies live.

**Curator's decision (2027-01-02): ship HiZ on and 32768, with NR and frame generation on in Ultra.** HiZ needs no key of its own:
`Disable at Boot/HiZOcclusion` false, and its default is on. It was off from 2026-10-30 because v0.3.0 drew random objects flat white;
v0.5.0 has had no long session yet. If white objects return, toggle it live with one on screen, then disable it at boot in
Zenderal - Settings **and** rerun this generator.

Bottled Shaders also saves `Advanced/Compiler Threads` and `Background Compiler Threads`, sized for the PC it ran on: delete both
from Zenderal - Settings before a compile (done 2027-01-02).

## Facts behind it

- **Bottled Shaders sets the render scale, not Theo's Render Pipeline** (TRP's README: with Community Shaders, "CS
  upscales instead"). `UpscaleType = 3` (DLAA) in `TheosRenderPipeline.User.ini` therefore does not mean Ultra renders
  at native resolution. Non-DLSS cards use FSR by default. `qualityMode`: 0 DLAA, 1 Quality, 2 Balanced, 3 Performance,
  4 Ultra Performance (Community Shaders' `Upscaling.h`; Bottled's DLL strings agree).
- **Compiler threads:** with the keys absent from `SettingsUser.json`, Bottled Shaders uses all threads but 1-2 at startup
  and half the performance cores in game (`ShaderCache.h`). Saving in its menu writes fixed numbers back: remove them again.
- **Textures:** simulated on the winning loose textures over 2.5 MB: 94.2 GB before, 22.6 GB after. That is the
  whole list on disk, not video memory in use, and BSA textures were not scanned. Still above 2K by design: sky, LOD,
  interface, terrain and fur `_shell` files. The downscaler's own default rules exempt mountains and rocks, which would
  have left 16K textures at full size, so this INI replaces them.
- Texture Downscaler 2.6.1 logged a start here on 2026-11-06.

## To do

0. Repeat the 5090 session without streaming. Only if it still dips with GPU work flat, find the CPU cost: same spot, one change at a time (Enemy Density, SMP, shadow distance,
   `SkipRedundantLightAttach`, Skylighting interval). Whatever helps without showing belongs in Ultra.
1. Collect player reports: GPU, video memory, CPU, RAM, resolution, and frame rate and video memory at the same spot in
   Ultra and Performance. Ask for Ark market, Riverville, a Heartland forest, a Whisperwood horde and a storm. VSync is on
   and caps the frame rate. Get at least one AMD report.
2. If the graphics card is the limit: lower `qualityMode` to 3, then turn off Bottled's heavy features (Radiance Cascades
   GI, clouds, Skylighting, terrain parallax). Keep HiZ culling and Throttle Water
   Cubemap off. If video memory is the limit: lower the 2K texture rules first.
3. Only if still too slow: lighter DynDOLOD, sparser grass cache (density is baked into the cache), no Enemy Density
   (breaks the shared-save rule).
