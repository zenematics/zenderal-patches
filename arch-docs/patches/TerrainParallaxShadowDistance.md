# TerrainParallaxShadowDistance

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** 6 generated Bottled Shaders files (not committed)
- **Block:** none

Bottled Shaders cut terrain parallax self-shadows off at a hard 1024 units (`ParallaxCheapDistance`, a `static const`: a line across the ground that moves with you); v1.1 doubles all three limits (shadows 2048, depth fade 2048–4096, `doTerrainPom` cut-off 4096) in copies of its 3 files. Must outrank Bottled Shaders (below it in MO2's left pane); rerun `tools/01` after a Bottled Shaders update (last: 2026-12-31 from BS 2.2.0, unverified in game; skipping it after the 2.2.0 update left a stale `Lighting.hlsl` that failed 160 Lighting pixel shaders with `undeclared identifier 'SharedData::snowBlanketSettings'`). **v1.2 (2026-12-09, BS 2.0.9): the shadow cut-off is at 4096, the displacement fade's end** (in BS 2 it also halves the shadow quality, so a line showed at 2048). Generated. Verified in game (v1.2 2026-12-09). **v1.3 (2027-01-01, BS 2.0.24): small ground pebbles fade in instead of popping** (height mips blended, 24 trace samples, 12 shadow taps; `ExtendedMaterialsTerrain.hlsli`). v1.3 changed nothing visible (curator); **v1.4 (same day) also picks the ground pages at the displayed resolution instead of DLSS's render resolution** (upstream's fix, Community Shaders #3698, is newer than 2.0.24). Compile-tested with `tools/02`, **v1.4 not yet seen in game**; costs GPU time in every profile that ticks the mod, Performance included. **v1.5 (2027-01-02, BS 2.2.0): Terrain Blending's band on statics is 5 units tall instead of 12 and keeps 70% of the face's own normal** (`OBJECT_BLEND_BAND`, `OBJECT_BLEND_NORMAL` in `tools/01`). Upstream repaints the bottom 12 units of every static with the ground's colour and the ground's normal, so a steep stone face is lit like flat ground: in the curator's recording a wall base went from luma 64 to 144 against 149 for open ground. v1.5 seen in game 2027-01-02: "better but not perfect" (curator; it compiles and the band shrank). **v1.6 (same day): band 4 units, and the band takes none of the ground's gloss** (`OBJECT_BLEND_GLOSS = 0.0`): on desert sand the repainted band was brighter and less saturated than the sand, as if a highlight were added on top; a candidate cause, not proven. v1.6 seen in the curator's recording (sand pit rocks): the band now reads as the sand's own colour. **v1.7 (same day): decals skip the band** (`Permutation::DecalDepthOffset == 0.0` in the band's condition): blood on the ground vanished with Terrain Blending on, because a decal lies at height 0 and was repainted with the ground. v1.7 seen in game: blood fixed (curator). **v1.8 (same day): the ground normal's share of the band is `blend ^ 2`** instead of a constant 30%: the constant left a flat sand rim with a hard, polygon-shaped outer edge around desert rocks ("the trim looks awful"), because the band at the contact line was lit unlike the land it touches. v1.8 seen in game: the painted rim on the desert's dome rocks is still "awful" (curator, who wants Terrain Blending kept because other things blend better with it). **v1.9 (same day): the band's height is 4 x sin(angle between face and ground), minimum 20%**, so the rim is about 4 units wide along the surface at any slope; before, 4 units of height spread to a ~12-unit rim on a 20 degree dome. The rim itself stays flat: an object cannot carry the land's parallax ripples. v1.9 never seen in game. **v2.0 (same day): the pre-2.1 Terrain Blending is back by switching Bottled Shaders' terrain virtual texture off** (`OLD_BLENDING`, the default; `--vt-blending` keeps the virtual texture and the v1.5-1.9 tuning). The old depth blend is still in the DLL (`TerrainBlending::BlendsDepth`) and runs whenever the virtual texture is off; the virtual texture has no setting but turns itself off when its feedback compute shader fails to compile, so the patched `TerrainVTFeedback.cs.hlsl` carries an `#error` on purpose (expect `[Extended Materials] Terrain virtual texture feedback shader failed to compile; it is off` in CommunityShaders.log). Side effects: the land draws through the legacy per-layer path as in BS 2.0.x, and the v1.3/v1.4 pebble edits and the v1.5-1.9 band edits are inert. v2.0 **verified in game 2027-01-02** (curator: "so much better"). Rerun `tools/01` after every Bottled Shaders update, and re-read `TerrainVT::FeedbackShaderReady` upstream if the old blending stops coming back

- **Source:** `src/TerrainParallaxShadowDistance/` (generated: `tools/01-build-parallax-distance.py`)
- **Ships:** *(no plugin: one generated shader include, MO2 mod `Zenderal - Terrain Parallax Shadow Distance`, not committed)*
- **FormID block:** none
- **Pillar:** modern visuals

## Why

Curator's video (Crystal Forest, 2026-10-26): a line across the ground some way ahead, which moves with the player.
Nearer than it, the cobbles have deep crevice shadows; past it the ground looks flat.

**[verified in Bottled Shaders 1.0.18's source]** Bottled Shaders (the list's Community Shaders build, Nexus 192816)
turns terrain parallax **self-shadows** off at a hard view depth: `Lighting.hlsl` ~1509,

```
hasTerrainParallaxShadow = viewPosition.z < ExtendedMaterials::ParallaxCheapDistance && ...
```

with `static const float ParallaxCheapDistance = 1024.0;` in `Shaders/ExtendedMaterials/ExtendedMaterials.hlsli`, so
there is no setting for it. The parallax displacement itself fades smoothly between 1024 and 2048
(`ExtendedMaterialsParallaxCore.hlsli`, `nearBlendToFar`); the shadows do not, which is the line. The terrain here
is PBR (TruePBR) landscape: Extended Materials' own terrain parallax is off (`EnableTerrain` 0).

## What it does

v1.1 (2026-10-26): every terrain-parallax distance limit doubled (`tools/01 [factor]`, default 2), each a one-line
change in a verbatim copy of Bottled Shaders' file:

| File | Limit | 1.0.22 | Here |
|---|---|---|---|
| `ExtendedMaterials/ExtendedMaterials.hlsli` | `ParallaxCheapDistance` (shadows on/off; object shadow quality near/far) | 1024 | 2048 |
| `ExtendedMaterials/ExtendedMaterialsParallaxCore.hlsli` | `nearBlendToFar` depth fade to flat | 1024–2048 | 2048–4096 |
| `Lighting.hlsl` | `doTerrainPom` hard cut-off | 2048 | 4096 |

The curator's screenshot (2026-10-26, green line about 15–20 m out) was still taken without the override (it sat on
the losing side), so which limit draws the line is not settled: this covers both. Costs some GPU time; `tools/01 1.5`
for less. v1.0 changed only the shadow constant (to 3072).

## Load order

The MO2 mod must **outrank** Bottled Shaders: in MO2's left pane it goes **below** Bottled Shaders (in `modlist.txt`, above its line). First try (2026-10-26) sat on the wrong side and changed nothing. Community Shaders recompiles a shader when its source changes; if
the line has not moved, clear the shader cache from its menu and restart. **Rerun `tools/01` after a Bottled Shaders
update** (it refuses if the constant has moved or gone).

## Status

**Verified in game 2026-10-26 (v1.1, factor 2): the line is gone at the curator's spot.** Generated 2026-10-26, regenerated the same day from Bottled Shaders **1.0.22** (constant now at line 35; 1.0.22 also adds a hard `doTerrainPom = viewPosition.z < 2048.0`, hidden because the displacement has already faded to flat between 1024 and 2048, `ExtendedMaterialsParallaxCore.hlsli` line 259).

**Enabled 2026-10-26** in Ultra: `modlist.txt` line 56, directly ahead of Bottled Shaders (57). The compiled cache `overwrite/ShaderCache` (13,201 files) was moved to `E:/Zenderal-backups/2026-10-26-parallax-distance/` so the next launch recompiles from the new source (slow first load).

**Came back 2026-10-27.** Load order and the override files were still right, but Bottled Shaders' 275 shader files had been rewritten at 01:54 (a reinstall during that night's Vanta Core / Bottled add-on tests), so they were newer than the override's copies, and `overwrite/ShaderCache` had been rebuilt until 10:25. Treated as a stale compiled cache: `tools/01` rerun (fresh file dates, same 3 one-line changes against 1.0.22) and the cache moved to `E:/Zenderal-backups/2026-10-27-parallax-cache/`. **After any Bottled Shaders reinstall: rerun `tools/01` and clear the shader cache.** **Verified in game 2026-10-27: the line is gone again** after the recompile, so a stale compiled cache was the cause.

**Regenerated from Bottled Shaders 1.0.27 (2026-11-09).** Until then the mod still held 1.0.22's three files, which
outranked 1.0.27's own (a mixed shader tree). The three lines are unchanged in 1.0.27 (`ExtendedMaterials.hlsli` 35,
`ExtendedMaterialsParallaxCore.hlsli` 69, `Lighting.hlsl` 1542); each output differs from 1.0.27's file in exactly that
line. `overwrite/ShaderCache` (7,433 files, 279 MB) moved to `E:/Zenderal-backups/2026-11-09-bottled-1.0.27-update/`,
so the next launch recompiles everything (slow first load). Unverified in game with 1.0.27.

**v1.2 (2026-12-09), Bottled Shaders 2.0.9.** The curator saw the line again on a snowy Crystal Forest road. The
override still matched 2.0.9 except for its three lines (same constants, `ExtendedMaterials.hlsli` 35, `ParallaxCore` 69,
`Lighting.hlsl` 1569). In BS 2, `ParallaxCheapDistance` both cuts terrain parallax shadows (`hasTerrainParallaxShadow`)
and drops parallax/normal-map shadow quality from `ParallaxNearShadowQuality` 1.0 to `ParallaxFarShadowQuality` 0.5. At
2048 that edge sat inside the displacement fade (2048–4096). Now `SHADOW_FACTOR` = 2 x factor puts the shadow cut-off at
**4096**, the fade's end, where the ground is already flat; the fade and `doTerrainPom` are unchanged.
`overwrite/ShaderCache` was moved to `E:/Zenderal-backups/2026-12-09-parallax-bs2/` (slow first load). BS 2 also adds a
normal-map shadow fade (`NormalMapShadowMaxDistance` 4096, 3072–4096), which this leaves alone. **Verified in game 2026-12-09: the line is gone.**

**v1.3 (2027-01-01), Bottled Shaders 2.0.24: pebbles popping in near the player.** Curator's video: on a sandy path the
big stones stay put, but tiny dark-shadowed pebbles appear in the sand at a boundary that moves with the camera.

- **Cause, from the shader source and the tracked video (not isolated in game):** the terrain virtual texture's height
  layer is read at ONE whole mip (`heightMip`, rounded, "no mip blend"), while the colour blends two. A view ray longer
  than `TerrainTraceSamples` 12 x `TerrainTraceStride` 4 texels drops whole mips more. Small pebbles average flat in the
  coarser mip, so relief and shadow arrive at once when the mip changes. No menu setting reaches these constants.
- **Change:** `heightMip` is now a fractional `heightLevel`; `TerrainParallaxRaw` blends the two mips around it (one page
  cache each); the ray-length limit is continuous; samples 12 -> 24 (about one level finer where the limit applied);
  `TerrainShadowTaps` 6 -> 12.
- **Cost:** up to about four times the height fetches per ground pixel. To cut it, lower `TRACE_SAMPLES` / `SHADOW_TAPS`
  in `tools/01`; the blend alone removes the hard edge.
- **Not covered:** the feedback pass requests colour mips m, m+1 (only when blended) and m+2, so a height mip may be
  missing and fall back to a coarser page. If square patches of ground still pop, look there
  (`TerrainVTFeedback.cs.hlsl`).
- **Checked:** `tools/02-compile-test.py <empty folder>`: 16 landscape permutations compile, stock and patched, with the
  defines approximated from the DLL's strings. Run it after every regeneration.

**v1.4 (2027-01-01): v1.3 changed nothing the curator could see.** It had loaded: all 9 recompiled land shaders with a
height trace in `ShaderCache/DDC/Lighting` held its 96-texel limit, none the stock 48.

- **Missed cause [verified in source]:** `TerrainVT::MipLevel` and the height mip come from the pixel footprint at the
  RENDER resolution. The list runs DLSS (`qualityMode` 2), so colour and height drop to coarser pages much nearer the
  player. Upstream fixed this on 2026-12-31 (`fix(emat): apply upscaler mip bias to terrain VT (#3698)`), which needs the
  DLL's `SharedData::TerrainMipBias`; the installed build has neither.
- **Change:** `FootprintMip` adds log2(dynamic resolution ratio) in the pixel shaders and in the page request pass
  (`TerrainVTFeedback.cs.hlsl`, which has no SharedData bound, so it takes the size from the depth buffer). Limited to
  the page demand of 5 MP native, because this DLL cannot ease off when its 4096 tiles run out: at 4K the gain is smaller.
  Heights read one mip finer than their footprint, never finer than the colour's pages, which are the resident ones.
- **By estimate, not measured:** the distance where a height texel reaches 0.5 units goes from about 230 to about 620.
- **When Bottled Shaders ships `TerrainMipBias`:** the generator's asserts fail; drop the two upscaler edits then.
