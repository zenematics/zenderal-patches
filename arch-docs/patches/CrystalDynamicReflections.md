# CrystalDynamicReflections

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** 81 generated meshes + a static cubemap + a flat normal + Light Placer JSON, MO2 mod `Zenderal - Crystal Reflections` (not committed)
- **Block:** none

Crystals matte under Bottled Shaders vs the alpha's ENB (curator 2026-12-09). 22 rounds; **current (round 22)**: the stock MLP shader on every crystal and mound (piles/bases included), inner layer = **Frost Atronach SE's ice** `textures\1IceGolem\T_IceGolem_Base_color1.dds` by path (curator's idea; **needs Frost Atronach SE + its Zenderal fix ticked**, done in Ultra + co-op 2026-12-09, fix mod has an Include rule), a flat normal of our own (Enderal ships no crystal normals; ETATU nor 4x added bumpy ones), glow x0.25, our static glass cube, and a Light Placer light per crystal mesh (fade 0.45; curator: the ground glow "looks great"). The blue `clutter\blackreach` crystals SureAI scattered in the desert stay stock (`EXCLUDE_RE`: reworked they were blue rocks there). Meshes are SureAI's geometry (checked); the alpha look is not fully reachable under Bottled ("better ... still not like the alpha"). A type change needs a native block's flags: round 15's envmap conversion kept Back_Lighting and crashed every save load. Line 32 in Ultra + co-op, Include rule. Run 00 → 01 → 02 after PGPatcher, Collision MOPP Fix or a crystal mesh/texture mod changes. Generated. Unverified in game (round 22)

- **Source:** `src/CrystalDynamicReflections/` (generated: `tools/01-build-crystal-meshes.py`)
- **Ships:** *(no plugin — 95 generated meshes + one 1x1 cubemap, MO2 mod `Zenderal - Crystal Reflections`)*
- **FormID block:** _(none)_

## What it does

**Enderal's crystals reflect the scene around them again.** The curator's report (2026-10-29, again
2026-12-09 with a screenshot from the list's ENB alpha): since the switch to Community Shaders and PBR
textures, the Crystal Forest crystals look matte; under the ENB they were glossy and see-through.

**Cause [verified 2026-10-29, read from the meshes and the shader source; not tested in game]**

- Enderal's crystals are multi-layer parallax shapes (`BSLightingShaderProperty` type 11) with a fixed
  reflection map, `textures\cubemaps\Chitin_e.dds`, env mask `White.dds`, inner layer `MountainSlab01.dds`,
  glow map `crystal01_g.dds`, emissive x3.0.
- Bottled Shaders' `Lighting.hlsl` (env-map block, `if (envSize.x == 1 && envSize.y == 1)`) gives a shape
  live, scene-based reflections only when its env texture is **1x1**, or it is a complex material, or
  Vanilla Fresnel's list-wide *Auto Cubemaps Conversion* (`EnableDynamicCubemapsConversion`) is on. The list
  leaves that off (default 0; `Zenderal - Settings`' `SettingsUser.json` does not set it). So the crystals
  sample only the dull Chitin map. ENB replaced those reflections with its own and bloomed the glow.
- The list-wide switch was offered first; the curator chose a crystal-only patch (2026-12-09), so nothing
  else in the list changes.

**The fix**

- `tools/01` copies each **winning** crystal mesh (loose by Ultra's MO2 priority, else `E - Update.bsa`,
  `E - Meshes.bsa`, `Skyrim - Meshes1/0.bsa`) and, in each shape with shader type 11, a `crystal` diffuse and
  the Chitin cubemap, rewrites that one slot to `textures\cubemaps\ZCryst_e.dds`. The new path has the
  same length (30 bytes), so the edit is in place; no other byte changes.
- `ZCryst_e.dds` is a 1x1 RGBA8 cubemap with Precious Objects' `dynamic_e.dds` header byte for byte. Bottled
  reads its material from it: face +Y must be black (its "is this a dynamic cubemap" test), face +X holds
  F0 in game gamma (RGB) and roughness (alpha, must be < 1, else Bottled falls back to F0 1.0).
  `F0 = 0.12` (a little above real quartz, so the gloss reads at a distance), `ROUGHNESS = 0.10`. Change
  both constants in `tools/01` to tune the look.
- Scope (2026-12-09 build): **95 meshes, 105 shapes** — Enderal's green/pink/red/blue crystals, bases and
  piles (ETATU - CM Meshes, PG Patcher Output's 12 piles, 11 blue/Old Sherath ones from `E - Meshes.bsa`),
  the MQ07a crystal shards and sigil stones, and SMIM's Blackreach crystals. Creatures
  (`meshes\enderal\actors\`: crystal atronach, crystal widow) are left alone; they use `ShinyDull_e.dds`.
  Nothing was skipped.

## Install and shipping

- MO2 mod **`Zenderal - Crystal Reflections`** at the top of the mesh-fix block, **above Collision MOPP Fix
  and PG Patcher Output** (Ultra and co-op line 32), so it wins over both. Backups of both `modlist.txt` and
  the compiler settings: `E:/Zenderal-backups/2026-12-09-crystal-reflections/`.
- Wabbajack `Include` rule in `Zenderal.compiler_settings`, next to Convex Planes Fix's: the meshes are
  generated, so no download matches them.
- The meshes are the authors' work (ETATU, SMIM, PG Patcher's output of them, SureAI): generated from the
  user's install, never committed.
- **Rerun `tools/01` after PG Patcher or Collision MOPP Fix is regenerated, or any crystal mesh mod
  changes**; `--check` lists stale copies. The script never reads its own mod as a source.

## Round 2 (2026-12-09)

First in-game look (curator, night, Crystal Forest near the Fogstone Bridge): **no real change**. Read from the
meshes: the crystals' MLP **envmap strength is 0.3**, which scales Bottled's reflection mask, so F0 landed near
0.05; and their pink **emissive multiple 3.0** (1.7 on bases) washes the body out milky over any reflection.
Round 2: envmap strength **1.0**, F0 **0.20**, emissive multiple **x0.6** (3.0 -> 1.8). Both floats asserted
in range before the edit (`ENV_STRENGTH`, `EMISSIVE_SCALE`, `F0` in `tools/01`). At night the reflected scene
is dark, so the gloss shows as sharp highlights rather than a mirror.

## Rounds 3-4 and the load test (2026-12-09)

- Round 3 (F0 0.35, roughness 0.05, glow x0.45): curator saw no difference.
- **Load test** (`tools/01 --test-dark`, glow 0): the crystals went dark in game, so the game does use these
  meshes **[verified]**. With the glow off they read as matte grey stone, no visible shine: Bottled adds the
  1x1 dynamic cubemap as an indirect specular term, which a dark night forest leaves near black, and
  glossiness only shows highlights from lights, of which there are almost none. The ENB's glassy look was
  ENB's own crystal shading and bloom; these meshes cannot reproduce it under Bottled.
- **Round 4, kept as a glow tweak** (curator's choice): glow x**0.7** (3.0 -> 2.1, bases 1.7 -> 1.19); the
  reflection settings stay (harmless, and they show in brighter places). Retune with `EMISSIVE_SCALE`.

## Round 5: the real cause, the inner layer (2026-12-09)

Curator: still matte, "I want them glowing shards of crystal". Asked whether the crystal material changed
since the alpha: the **mesh** material is SureAI's own (ETATU's copy differs only by its own normal map path),
but the crystals' MLP **inner layer is a landscape texture**, `textures\landscape\mountains\MountainSlab01.dds`,
and Bottled sets the surface colour to `lerp(diffuse, inner, (1 - diffuse alpha) * facing)` (`Lighting.hlsl`,
MULTI_LAYER_PARALLAX block). The crystal diffuses have alpha ~0.22, so ~78% of each crystal shows the inner
layer, which in this list is **Vanaheimr Mountains'** grey-brown rock (4K, mean 0.25/0.23/0.19). That is the
matte stone; any mountain retexture changes the crystals.

- `tools/00` builds one interior per crystal colour from the crystal's own diffuse (saturated x1.6, blurred,
  veins from its luminance, mean luminance 0.55; alpha = parallax depth 0.35-1.0), BC7 at 512:
  `textures\zenderal\crystals\CrystalInner_{pnk,grn,red,prp,azr}.dds` (47 characters, `MountainSlab01`'s
  length, swapped in place by `tools/01`; all 95 meshes asserted).
- Glow x**1.15** of stock (3.0 -> 3.45). Reflection settings kept.
- **Run 00 then 01.** Rerun 00 after a crystal texture mod changes.

## Round 6: real light, less blown out (2026-12-09)

Round 5 in game: the crystals glowed through (no stone), but blown out, facets flat. Curator: (1) "they don't
emit an actual glow to the ground", (2) still matte, not glassy.

- **Light:** an emissive material never casts light. `tools/02` writes `LightPlacer/Zenderal/Crystals.json`
  for po3's **Light Placer** (in the list with CS Light, line 97-98 in Ultra): one light per crystal mesh
  (95), at the crystal shapes' centre and 40% height, in the crystal's colour, radius 1.6 x its width
  (140-420), fade 1.6, `PortalStrict|Linear`, `MagicLightWhite01` (CS Light's format). The lights also give
  neighbouring faces specular highlights (glossiness 187), the night-time glass cue. Watch performance in the
  Crystal Forest (many lights; Bottled's Light Limit Fix carries them).
- Interior brightness 0.55 -> **0.40**, glow back to **stock** (x1.0), for facet contrast.
- **Run 00 -> 01 -> 02.**

## Round 7 (2026-12-09)

Round 6 in game: "adding the light looks great", but the crystals read as white-hot blocks, still not glassy
(their bright interior lit by their own light; glossiness 187 = pinpoint highlights). Interior luminance
0.40 -> **0.22**, saturation 1.6 -> **2.0**; glossiness 187 -> **80**, specular strength 1.04 -> **2.5**
(`emm + 16` / `emm + 32` in the shader block, asserted); glow x**0.8**. Lights unchanged.
If still not glassy, the remaining step is real transparency (alpha blending on the crystal shapes), with
sorting artefacts in dense clusters as its cost.

## Round 8 (2026-12-09)

Curator's reference: fractured, faceted interiors with bright edges; asked for "a wetness effect to make them
glossy". Bottled's wetness is driven by weather and water for the whole scene, not per mesh; a wet surface is
low roughness plus strong specular, so that is set on the crystals directly: specular strength **4.0**,
glossiness **110**. Interior: blur 6 -> **0.8**, high-contrast fracture lines from the crystal's own high-pass
detail, luminance **0.30**, depth 0.2-1.0 (bright fractures shallow).

## Round 9 (2026-12-09)

Round 8 in game (rain, wet ground): "nope", crystals flat bright pink, no fractures. Read from `Lighting.hlsl`:
the glow map is only sampled by the Glowmap technique (`hasEmissive`), so an MLP crystal's emissive is a flat
`EmitColor x multiple` added to its light over the whole surface; at night auto-exposure pushes that past white
and hides the interior. Glow x**0.35** of stock (3.0 -> 1.05); the Light Placer lights keep the ground glow.

## Round 10 (2026-12-09)

Round 9 in game: "looks awful", the crystals' own glow too intense (not the ground light); flat bright pink with a
white hot spot where the Light Placer light sits inside a cluster. Glow x**0.15** of stock (3.0 -> 0.45), specular
back to round 7's **2.5** / glossiness **80**, interior luminance **0.20** (round 8's sharp fractures kept).
Material tuning has not given a glassy look in ten rounds; the one untried lever is real transparency.

## Round 11 (2026-12-09)

Curator: the mounds round the crystals look odd (glowing pink blobs). Piles and bases (`KEEP_STOCK_RE`:
`crystalbase*`, `crystalpile*`, 17 meshes) keep the winner's own material; 01 still writes them byte for byte, and
02 colours their lights by diffuse, so they stay lit.

## Round 12 (2026-12-09)

Curator: the mounds still look bad on their own material, and the crystals still matte. Mounds: glow x**0.25** of
stock (1.7 -> 0.425), no Light Placer light of their own (02 lights only meshes carrying our interior; 78 lit).
Crystals: `ZCryst_e.dds` is now a **static** 128-px cube of our own (`STATIC_CUBE`, `static_cubemap_bytes`): dark,
with 14 soft bright panels and two faint horizon bands, full mips. The dynamic 1x1 cube reflected the dark night
forest, which shows nothing; a static cube shows highlights in any light. `STATIC_CUBE = False` restores the dynamic one.

## Round 13 (2026-12-09)

Crystals: "a little better" with the static cube. Mounds: curator wants snow. The 17 pile/base meshes' crystal
texture sets now name the landscape snow (`textures\landscape\snow01.dds` / `_n`, the list's winner by path,
nothing copied; inner layer snow too, glow map cleared), glow and reflection 0, glossiness 20, specular 0.25. The
paths differ in length, so the texture-set blocks are rebuilt with `src/StingAndRise/tools/nifse.py` (round trip
asserted). `MOUND_SNOW = False` restores round 12's dimmed stock look.

## Round 14 (2026-12-09)

Curator's alpha screenshot (ENB): crystals and mounds alike show the crystal diffuse's own facets, high
contrast; round 13 in game "too smooth", snow mounds rejected. Bottled draws the MLP inner layer over ~78% of
the surface, which hid the diffuse, so `INNER_IS_DIFFUSE`: slot 6 = slot 0 (texture sets rebuilt with
`nifse.py`; tools/00's interiors are no longer used). `MOUNDS_AS_CRYSTALS`: piles and bases get the crystals'
full treatment again (`MOUND_SNOW = False`). Tool 02 finds crystals by diffuse when the inner is the diffuse
(95 lit, mounds included).

## Round 15 (2026-12-09)

Round 14 in game: "not even close"; too bright in places, too smooth, and the curator suspected different
meshes/textures than the alpha. Checked: the winning crystal meshes (ETATU - CM Meshes, installed 2026-10-15;
PG Patcher Output) have SureAI's geometry vertex for vertex (`crystal01pink` 238/238, `crystalbase01pink`
232/232, `crystalpile02pink` 13+232+232), only texture paths differ; the diffuse is Enderal's own
(`E - Textures2.bsa`); ETATU adds `_m` CM masks and 4x `_n` normals (normals since 2026-08-07). So the difference
is the shader: `AS_ENVMAP` turns every crystal shader from type 11 (MLP) into type 1 (Environment Map) with
SLSF1 Environment_Mapping, the MLP's 5 trailing floats replaced by one env map scale 1.0 (`to_envmap`, block
100+4 bytes, round trip asserted). Light Placer `FADE` 1.6 -> 0.8.

**First build crashed on save load** (2026-12-09 16:57, `SkyrimSE.exe+154CC55`, ID 107347 via Community Shaders'
`PBR_BSLightingShader_SetupMaterial`, on `crystal04Pink.nif`'s `BSLightingShaderMaterialEnvmap`, rcx = 0x3F800000 =
the env map scale 1.0 read as a pointer): the converted shaders kept the MLP's SLSF2 `0x09008001`, whose
Back_Lighting (bit 24) makes the engine read a back-light texture the Envmap material has no field for. Enderal's
own type-1 crystal (`optional\crystalbase01blue_nosmooth.nif`) has SLSF2 `0x00000001` and empty glow/inner slots;
the shaders now copy that (`ENVMAP_SLSF2`, slots 2/3/6/7 cleared). **Never change a shader's type without
matching its flags to a native block of that type.**

## Round 16 (2026-12-09)

Round 15 (fixed) loads and "looks better but not the same as the Alpha": whiter and dimmer than the alpha's
saturated purple. Glow x**0.40** of stock (was 0.15), env map scale **0.5** (Enderal's own type-1 crystal's value;
1.0 washed the colour toward white).

## Round 17 (2026-12-09)

Round 16 "looks better but not the same as the Alpha". The curator's alpha shots show bright white crack lines
over the crystals: the glow map `crystal01_g`, which Bottled samples only for the Glowmap technique
(`hasEmissive`), so on MLP and Envmap shaders the glow was one flat colour. `SHADER_MODE = 'glow'`: shader type 2,
flags as Enderal's own type-2 meshes (SLSF1 `0x82400301`, SLSF2 `0x8041` + the source's Vertex_Colors bit, read
from ETATU - CM Meshes' type-2 shaders), glow slot kept (`crystal01_g` given to the 20 shapes that had none), slots
3-7 empty, the MLP's 20 trailing bytes dropped (block 100 bytes). Glow x**0.70** of stock. No reflection in this
mode (`'envmap'` restores round 16).

## Round 18 (2026-12-09)

Round 17 (glow shader) brought the alpha's crack detail but read darker; glow back to stock (x**1.0**). The
curator: "they still look like they use a different mesh ... to the original". Geometry is SureAI's (round 15), but
**Enderal ships no normal map for its crystals**: every archive holds only `pink/green/purple/redcrystal01(v2).dds`,
so stock Enderal draws them with the engine's flat default normal, faceted by geometry alone. ETATU nor
architecture 4x (installed 2026-08-07) generated `*crystal*_n.dds` for them, mottled bumps over every face. The
crystals' normal slot now names our own flat normal `textures\zenderal\crystals\CrystalFlat_n.dds` (4x4 RGBA8
128/128/255, alpha 255, written by 01; `FLAT_NORMAL = ''` restores ETATU's).

## Round 19 (2026-12-09)

Round 18 in game: flat facets, but dark and mottled, "nothing like the alpha"; curator: keep trying. The raw
diffuse is that dark mottled texture; the alpha reads pale lilac. First idea (bake the stock MLP's blend with the
inner rock MountainSlab01 into the diffuse) came out muddy brown in a preview and was not shipped. Shipped: tools/00
writes `CrystalSkin_<suffix>.dds` per crystal, the diffuse with its contrast x**0.6** around its mean, screened
toward a pale tint of its own hue by **0.45** (pink mean rgb 0.67/0.50/0.73); tools/01 (`USE_SKIN`) puts it in the
glow shaders' diffuse slot; 02 matches `crystalskin_`. Glow map, flat normal, stock glow and lights as round 18.

## Round 20 (2026-12-09)

Round 19 (pale skins, glow shader) "looks nothing like the alpha"; also "low resolution textures you've replaced
don't look good" (tools/00 built everything at 512 px). New lead: the stock crystal shows its inner layer
`MountainSlab01` through the surface, and that texture changed since the alpha. Enderal's own (`E - Textures1.bsa`,
2048 px) is pale grey stone full of fine fractures, which matches the alpha's faceted veins; Vanaheimr Mountains
(installed 2026-08-01) replaced it with smooth brown rock with sparse cracks, the matte stone of round 1. Round 20
is stock everywhere except what changed since the alpha: shader type 11 (MLP) at stock values (glow x1.0, glossiness
187, specular 1.04, envmap strength 0.3), inner layer `CrystalInner_<suffix>.dds` = Enderal's slab byte for byte
(tools/00 `INNER_SOURCE = 'enderal'`, no resampling), flat normal (`set_flat_normal`, replacing ETATU's), static
cube, Light Placer lights. Glow shader, envmap shader, skins and generated interiors all off (switches kept).

## Round 21 (2026-12-09)

Round 20 in game: "completely smooth blobs as mounds and crystals have no detail and are just matte glowing
objects"; the curator suggested the frost atronach texture. The MLP inner layer of every crystal shape names
Frost Atronach SE's ice `texturesIceGolem\T_IceGolem_Base_color1.dds` (4096 px, sharp white fractures) by path,
nothing copied (`ICE_INNER`, written by `set_flat_normal`); glow x**0.35**. **Needs Frost Atronach SE enabled**: it
was unticked; ticked in Ultra and co-op together with `Zenderal - Frost Atronach SE Fix` above it (2026-12-09,
curator's go-ahead), and the fix mod got a Wabbajack Include rule. Tool 02 now lights any crystal-diffuse shape.

## Round 22 (2026-12-09)

Round 21 (atronach ice inner layer) in game: "better but still too bright in areas", hot spots where each
cluster's light sits inside the crystals. Light Placer `FADE` 0.8 -> **0.45**, glow x0.35 -> **x0.25**.

## Desert crystals left stock (2026-12-09)

The curator asked why there were blue rocks in the desert: those are SureAI's blue Blackreach crystals
(`_00E_CrystalBlue_*`, `clutterlackreach\*.nif`, about 90 refs in the desert cells), and round 22 had turned them into
glowing ice pebbles. `EXCLUDE_RE` now skips `clutterlackreach`; those 14 meshes left the mod (moved to
`E:/Zenderal-backups/2026-12-09-crystal-reflections/blackreach-clutter`) and got no Light Placer lights. The mod now has
81 meshes and 82 lights.

## Status

Built and deployed 2026-12-09 (round 2 the same day). **Unverified in game.** Look for: crystals mirroring the cave around them,
with sharp highlights. If they read as chrome, lower `F0`; if still dull, check that Bottled's Dynamic
Cubemaps feature is on (it fills 1x1 cubemaps) and raise `F0`. The ENB's see-through look and bloom are
not part of this: bloom is Bottled's Post Processing, which the list disables at boot.
