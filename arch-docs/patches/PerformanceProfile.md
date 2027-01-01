# PerformanceProfile

## Current summary

- **Ships:** MO2 profile `Performance` + MO2 mod `Zenderal - Performance Settings` (both generated, not committed)
- **Block:** none (no plugin)
- **Source:** `src/PerformanceProfile/tools/01-build-performance-profile.py`
- **State (2027-01-01):** in the Wabbajack settings (`AdditionalProfiles`, `Include`, `AlwaysEnabled`) for the build after
  1.0.1. **Never launched, no frame rate measured:** the curator can't test it, so it ships as a beta and is tuned from
  player feedback.

**Right before every compile, rerun `tools/01`.** It unticks every mod on the compiler's `Ignore` list (personal and
testing mods) and drops the plugins only they supply, so the list must be current.

A second profile for an 8 GB card at 1080p, aiming at 60 fps before frame generation. Same plugins and load order as
Ultra, so a save works in either. The only mod-list differences: `Zenderal - Performance Settings` and `Texture
Downscaler` are ticked, both above `Zenderal - Settings`.

**Rerun `tools/01` after any change to Ultra's mod list, plugins or INIs, or to `Zenderal - Settings`.** The settings
files are whole-file overrides, so a stale copy hides a fix made for Ultra. `--check` exits 1 when the output is out of
date: run it before every compile once the profile ships. A rerun replaces in-game setting changes made in Performance
(it backs them up to `Zenderal-backups` first), so put lasting changes in the script's tuning block.

| Setting | Ultra | Performance |
|---|---|---|
| Neural Rendering | on, full resolution | off |
| Frame generation (Theo's) | on, x2 | off |
| Upscaling (`qualityMode`) | 2 = Balanced | 1 = Quality |
| Shadow maps / distance | 4096 / 10240 | 2048 / 6000 |
| Volumetric light quality, screen-space reflections | 2, on | 0, off |
| Fade: objects / items / actors | 12 / 10 / 15 | 7 / 6 / 8 |
| SMP skeletons / budget / iterations / substeps | 60 / 5 ms / 32 / 4 | 15 / 2.5 ms / 16 / 2 |
| Shader compiler threads | chosen per PC | same |
| Textures | full size | 1K; 2K for characters and for landscape, rock, grass, dragon, PBR, armour and clothing colour maps |

## Facts behind it

- **Bottled Shaders sets the render scale, not Theo's Render Pipeline** (TRP's README: with Community Shaders, "CS
  upscales instead"). `UpscaleType = 3` (DLAA) in `TheosRenderPipeline.User.ini` therefore does not mean Ultra renders
  at native resolution. Non-DLSS cards use FSR by default. `qualityMode`: 0 DLAA, 1 Quality, 2 Balanced, 3 Performance,
  4 Ultra Performance (Community Shaders' `Upscaling.h`; Bottled's DLL strings agree).
- **Compiler threads:** with the keys absent from `SettingsUser.json`, Bottled Shaders uses all threads but 1-2 at startup
  and half the performance cores in game (`ShaderCache.h`). Saving in its menu writes fixed numbers back: remove them again.
- **Quality renders more pixels than Ultra's Balanced.** Chosen because Balanced is about 1114 x 626 at 1080p. If the
  target is missed, this is the first value to lower.
- **Textures:** simulated on the winning loose textures over 2.5 MB: 94.2 GB before, 22.6 GB after. That is the
  whole list on disk, not video memory in use, and BSA textures were not scanned. Still above 2K by design: sky, LOD,
  interface, terrain and fur `_shell` files. The downscaler's own default rules exempt mountains and rocks, which would
  have left 16K textures at full size, so this INI replaces them.
- Texture Downscaler 2.6.1 logged a start here on 2026-11-06.

## To do

1. Collect player reports: GPU, video memory, CPU, RAM, resolution, and frame rate and video memory at the same spot in
   Ultra and Performance. Ask for Ark market, Riverville, a Heartland forest, a Whisperwood horde and a storm. VSync is on
   and caps the frame rate. Get at least one AMD report.
2. If the graphics card is the limit: lower `qualityMode` to 2, then turn off Bottled's heavy features (Radiance Cascades
   GI, Radiance Reflections, volumetric fog, clouds, Skylighting, terrain parallax). Keep HiZ culling and Throttle Water
   Cubemap off. If video memory is the limit: lower the 2K texture rules first.
3. Only if still too slow: lighter DynDOLOD, sparser grass cache (density is baked into the cache), no Enemy Density
   (breaks the shared-save rule).
