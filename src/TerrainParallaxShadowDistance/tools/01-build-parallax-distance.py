"""Build the MO2 mod `Zenderal - Terrain Parallax Shadow Distance`: Bottled Shaders' terrain parallax reaches further.

Bottled Shaders (Nexus 192816, 1.0.22) limits terrain parallax by view depth, all hard-coded (no setting):

  1. Shadows: `Lighting.hlsl` sets `hasTerrainParallaxShadow = viewPosition.z < ExtendedMaterials::ParallaxCheapDistance
     && ...`; `ParallaxCheapDistance` is `static const float 1024.0` in `ExtendedMaterials/ExtendedMaterials.hlsli`.
     A hard cut: past ~15 m the cobbles lose their crevice shadows at once (a line that moves with the player).
  2. Depth: `ExtendedMaterialsParallaxCore.hlsli` fades the displacement to flat over
     `smoothstep(1024.0 * 1024.0, 2048.0 * 2048.0, distance * distance)` (`nearBlendToFar`).
  3. Cut-off: `Lighting.hlsl` skips terrain parallax entirely past `viewPosition.z < 2048.0` (`doTerrainPom`).

  4. Height detail (v1.3, 2027-01-01, Bottled Shaders 2.0.24): `ExtendedMaterialsTerrain.hlsli` reads the ground's
     height from ONE whole mip (`heightMip`, rounded), and a view ray longer than 12 samples x 4 texels drops whole
     mips more. Small pebbles average flat in the coarser mip, so their bump and shadow pop in at a line that moves
     with the player. Here the level is fractional and the two mips around it are blended, and the ray may take
     TRACE_SAMPLES samples (24: one level finer, so about twice the texels) and SHADOW_TAPS shadow taps (12).
  5. Upscaler (v1.4, 2027-01-01): the terrain pages (colour and height) are picked from the RENDER resolution's pixel
     footprint, so under DLSS the ground drops to coarser pages much nearer the player. Upstream fixed it after 2.0.24
     (Community Shaders #3698, `SharedData::TerrainMipBias`, which needs the DLL). Here the bias is log2 of the dynamic
     resolution ratio, which both the pixel shader and the page request pass have, limited so that the page demand
     stays at MAX_PAGE_PIXELS native pixels (the pool holds 4096 tiles and this DLL cannot ease off). Heights read
     HEIGHT_BIAS mips finer still, never finer than the colour's pages, which are the ones resident.
     DROP THIS EDIT once Bottled Shaders ships TerrainMipBias (the edit asserts will fail then).
  6. Terrain Blending band (v1.5, 2027-01-02, Bottled Shaders 2.2.0): with the terrain virtual texture, the bottom
     12 units of every static are repainted with the ground's colour AND the ground's normal. A steep stone face is
     then lit like flat ground: measured in the curator's recording, a wall base went from luma 64 to 144 against 149
     for open ground ("a light base on everything"). Here the band is OBJECT_BLEND_BAND units tall and the face keeps
     most of its own normal (the ground normal's share, see v1.8), so the band is shaded as the face is.
     v1.6 (same day): on desert sand the fully repainted band was still brighter and LESS saturated than the sand
     (BGR 202/213/242, saturation 42, against 177/194/229, saturation 57: white added on top, with sparkles). The band
     takes the ground's gloss and specular power but keeps the OBJECT's specular flag and colour, so a stone gets a
     highlight the sand itself never shows. OBJECT_BLEND_GLOSS scales the ground gloss the band takes (0 = none).
     A candidate cause, not a proven one: if the pale wash is unchanged in game, set it back to 1.0.
     v1.7 (same day): blood decals on the ground vanished with Terrain Blending on (curator's recording: 1200-1400
     red pixels with it off, 0 with it on, toggled nine times). A decal lies at height 0, so the band repaints it
     entirely with the ground's colour. Draws with a decal depth offset (Permutation::DecalDepthOffset, "0 for
     everything else") now skip the band.
     v1.8 (same day): "the trim around the edges of rocks looks awful" (curator's recording, desert rocks): a flat
     sand rim with a hard outer edge that traces the rock's polygons. The constant 30% normal share of v1.5 made
     it: at the contact line the band kept 70% of the ROCK's normal, so it was lit unlike the land it touches and
     carried none of the sand's ripples. The ground normal's share is now blend ^ OBJECT_BLEND_NORMAL_POWER: all
     of it at the contact (no edge against the land), falling off faster than the colour above it (steep faces
     are not lit like flat ground, the v1.5 complaint).
     v1.9 (same day): "these painted trims are awful" on the desert's dome rocks, still, with v1.8. The band is a
     HEIGHT above the ground, so on a shallow face it spreads wide: 4 units of height on a 20 degree dome is a
     12-unit rim, and the rim is flat (an object cannot carry the land's parallax ripples). Upstream only narrows
     faces within ~8 degrees of the ground. Here the band's height is OBJECT_BLEND_BAND x sin(angle between the
     face and the ground), so the rim is about OBJECT_BLEND_BAND units wide ALONG the surface at every slope
     (walls keep the full height), never under OBJECT_BLEND_MIN_SHARE of it.
  7. OLD_BLENDING (v2.0, 2027-01-02): the curator asked for the pre-2.1 Terrain Blending back (the ground faded
     over the buried part of an object, not the object's base repainted). That depth blend is still in the DLL
     (TerrainBlending::BlendsDepth: loaded && Enabled && !useTerrainVT) and runs whenever the terrain virtual
     texture is off. The virtual texture has no setting, but it turns itself off when its feedback compute shader
     fails to compile (TerrainVT::FeedbackShaderReady: "feedback shader failed to compile; it is off"), and
     Extended Materials then drops the shaders built with EM_TERRAIN_VT. With OLD_BLENDING the patched
     TerrainVTFeedback.cs.hlsl carries an #error, on purpose. Everything the virtual texture does goes with it
     (edits 4-6 become inert; the land draws through the legacy per-layer path, as in Bottled Shaders 2.0.x).

This copies the installed files verbatim with only those numbers scaled by FACTOR (default 2: shadows 4096,
depth fade 2048-4096, cut-off 4096) and the height edits, each replacement asserted to hit exactly once, into the MO2 mod, which must
OUTRANK Bottled Shaders (below it in MO2's left pane). The output is Bottled Shaders' own source and is not committed.
Community Shaders recompiles shaders when their source changes; if nothing moves, clear the shader cache in its menu
and restart.

Usage: python 01-build-parallax-distance.py [<factor>] [<MO2 root>] [<output mod folder>]
       [--vt-blending]
       (defaults 2, E:/Zenderal, the MO2 mod; the third argument builds elsewhere for a compile test, tools/02;
        --vt-blending keeps Bottled Shaders' terrain virtual texture and its object-repaint blending, tuned by 6)
"""
import os
import sys

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
FACTOR = float(_args[0]) if len(_args) > 0 else 2.0
MO2 = _args[1] if len(_args) > 1 else "E:/Zenderal"
SRC_MOD = os.path.join(MO2, "mods", "Bottled Shaders")
OUT_MOD = _args[2] if len(_args) > 2 else os.path.join(MO2, "mods", "Zenderal - Terrain Parallax Shadow Distance")


def f(v):
    return b"%.1f" % (v * FACTOR)


# v1.2 (2026-12-09, Bottled Shaders 2.0.9): ParallaxCheapDistance cuts the terrain parallax shadows AND drops the
# parallax/normal-map shadow quality 1.0 -> 0.5 at once. At 1024 x FACTOR it sat inside the displacement fade
# (1024..2048 x FACTOR), so the edge showed again (curator, snowy Crystal Forest road). It now sits at the fade's END,
# where the ground is already flat: 2048 x FACTOR.
SHADOW_FACTOR = 2.0 * FACTOR

# v1.3: height detail. Upstream: 12 samples, 6 taps.
TRACE_SAMPLES = 24
HEIGHT_BIAS = 1.0
MAX_PAGE_PIXELS = 5.0e6  # 3440x1440 native
SHADOW_TAPS = 12  # ParallaxShadowIterations caps it at 12 anyway

# v1.5: Terrain Blending's band on statics. Upstream: 12.0 units, ground normal share 1.0.
OBJECT_BLEND_BAND = 4.0
OBJECT_BLEND_NORMAL_POWER = 2.0  # upstream 1.0; v1.5-1.7 used a constant 0.3 share instead
OBJECT_BLEND_GLOSS = 0.0
OBJECT_BLEND_MIN_SHARE = 0.2

# v2.0: True = terrain virtual texture off, so the old depth-based Terrain Blending runs (see 7 above).
OLD_BLENDING = "--vt-blending" not in sys.argv


EDITS = {
    os.path.join("Shaders", "ExtendedMaterials", "ExtendedMaterials.hlsli"): [
        (b"static const float ParallaxCheapDistance = 1024.0;",
         b"static const float ParallaxCheapDistance = " + (b"%.1f" % (1024 * SHADOW_FACTOR)) + b";"),
    ],
    os.path.join("Shaders", "ExtendedMaterials", "ExtendedMaterialsParallaxCore.hlsli"): [
        (b"smoothstep(1024.0 * 1024.0, 2048.0 * 2048.0, distance * distance)",
         b"smoothstep(" + f(1024) + b" * " + f(1024) + b", " + f(2048) + b" * " + f(2048) + b", distance * distance)"),
    ],
    os.path.join("Shaders", "Lighting.hlsl"): [
        (b"const bool doTerrainPom = viewPosition.z < 2048.0 && terrainHasDisplacement;",
         b"const bool doTerrainPom = viewPosition.z < " + f(2048) + b" && terrainHasDisplacement;"),
        (b"define EM_TERRAIN_OBJECT_BLEND 12.0", b"define EM_TERRAIN_OBJECT_BLEND %.1f" % OBJECT_BLEND_BAND),
        (b"worldNormal = normalize(lerp(worldNormal, detail, blend));",
         b"worldNormal = normalize(lerp(worldNormal, detail, pow(blend, %.1f)));" % OBJECT_BLEND_NORMAL_POWER),
        (b"SharedData::terrainBlendingSettings.Enabled && (Permutation::ExtraFeatureDescriptor & Permutation::ExtraFeatureFlags::TerrainNoBlend) == 0)\n\t{\n\t\tconst float3 absolutePosition",
         b"SharedData::terrainBlendingSettings.Enabled && Permutation::DecalDepthOffset == 0.0 && (Permutation::ExtraFeatureDescriptor & Permutation::ExtraFeatureFlags::TerrainNoBlend) == 0)\n\t{\n\t\tconst float3 absolutePosition"),
        (b"const float band = EM_TERRAIN_OBJECT_BLEND * lerp(1.0, 0.25, smoothstep(0.95, 0.99, dot(surfaceNormal, groundNormal)));",
         b"const float faceToGround = dot(surfaceNormal, groundNormal);\n"
         b"\t\t\tconst float band = EM_TERRAIN_OBJECT_BLEND * max(sqrt(saturate(1.0 - faceToGround * faceToGround)), %.2f);" % OBJECT_BLEND_MIN_SHARE),
        (b"glossiness = lerp(glossiness, groundGloss, baseBlend);",
         b"glossiness = lerp(glossiness, groundGloss * %.2f, baseBlend);" % OBJECT_BLEND_GLOSS),
    ],
    os.path.join("Shaders", "ExtendedMaterials", "ExtendedMaterialsTerrain.hlsli"): [
        (b"\tuint heightMip;  ", b"\tfloat heightLevel;  "),
        (b"static TerrainVT::HeightPage terrainHeightPage = TerrainVT::NoHeightPage();",
         b"static TerrainVT::HeightPage terrainHeightPage = TerrainVT::NoHeightPage();\n"
         b"static TerrainVT::HeightPage terrainHeightPageCoarse = TerrainVT::NoHeightPage();"),
        (b"view.heightMip = (uint)clamp(round(log2(max(footprint, 1e-6) / EM_VT_TEXEL0)), 0.0, EM_VT_MIPS - 1.0);",
         b"view.heightLevel = max(TerrainVT::FootprintMip(footprint * %.4f), view.level);" % 2.0 ** -HEIGHT_BIAS),
        (b"\treturn TerrainVT::SampleHeightAt(world, terrainParallax.heightMip, terrainHeightPage) * terrainParallax.heightScale;",
         b"\t// Zenderal: blend the two mips around the fractional level, so small bumps fade in instead of popping.\n"
         b"\tconst uint mip = (uint)terrainParallax.heightLevel;\n"
         b"\tconst float coarser = frac(terrainParallax.heightLevel);\n"
         b"\tfloat height = TerrainVT::SampleHeightAt(world, mip, terrainHeightPage);\n"
         b"\t[branch] if (coarser > 0.0)\n"
         b"\t\theight = lerp(height, TerrainVT::SampleHeightAt(world, min(mip + 1, EM_VT_MIPS - 1), terrainHeightPageCoarse), coarser);\n"
         b"\treturn height * terrainParallax.heightScale;"),
        (b"exp2((float)terrainParallax.heightMip)", b"exp2(terrainParallax.heightLevel)"),
        (b"Coarsens terrainParallax.heightMip to fit", b"Coarsens terrainParallax.heightLevel to fit"),
        (b"TerrainTraceSamples = 12.0;", b"TerrainTraceSamples = %d.0;" % TRACE_SAMPLES),
        (b"terrainParallax.heightMip = min(terrainParallax.heightMip + (uint)ceil(log2(rayTexels / (TerrainTraceStride * TerrainTraceSamples))), EM_VT_MIPS - 1);",
         b"terrainParallax.heightLevel = min(terrainParallax.heightLevel + log2(rayTexels / (TerrainTraceStride * TerrainTraceSamples)), EM_VT_MIPS - 1.0);"),
        (b"TerrainShadowTaps = 6;", b"TerrainShadowTaps = %d;" % SHADOW_TAPS),
    ],
    os.path.join("Shaders", "ExtendedMaterials", "ExtendedMaterialsTerrainVT.hlsli"): [
        (b"#define EM_TERRAIN_VT_HLSLI\n",
         b"#define EM_TERRAIN_VT_HLSLI\n\n#include \"Common/FrameBuffer.hlsli\"\n"
         b"#if !defined(EM_VT_DISPLAY_SIZE)\n#\tinclude \"Common/SharedData.hlsli\"\n"
         b"#\tdefine EM_VT_DISPLAY_SIZE SharedData::BufferDim.xy\n#endif\n"),
        (b"\t/// Continuous mip matching the footprint of world gradients dx, dy",
         b"\t/// Zenderal: mips the upscaler takes off the page choice (0 at native resolution), limited by the tile pool.\n"
         b"\tfloat UpscalerMipBias()\n\t{\n"
         b"\t\tconst float2 ratio = clamp(FrameBuffer::DynamicResolutionParams1.xy, 0.25, 1.0);\n"
         b"\t\tconst float2 rendered = max(EM_VT_DISPLAY_SIZE * ratio, 1.0);\n"
         b"\t\tconst float poolLimit = 0.5 * log2(rendered.x * rendered.y / %.1f);\n"
         b"\t\treturn min(max(log2(ratio.x), poolLimit), 0.0);\n\t}\n\n"
         b"\t/// Continuous mip whose texel matches `footprint` world units at the displayed resolution.\n"
         b"\tfloat FootprintMip(float footprint)\n\t{\n"
         b"\t\treturn clamp(log2(max(footprint, 1e-6) / EM_VT_TEXEL0) + UpscalerMipBias(), 0.0, EM_VT_MIPS - 1.0);\n\t}\n\n"
         b"\t/// Continuous mip matching the footprint of world gradients dx, dy" % MAX_PAGE_PIXELS),
        (b"return clamp(log2(max(footprint, 1e-6) / EM_VT_TEXEL0), 0.0, EM_VT_MIPS - 1.0);", b"return FootprintMip(footprint);"),
    ],
    os.path.join("Shaders", "ExtendedMaterials", "TerrainVTFeedback.cs.hlsl"): [
        (b"#include \"Common/FrameBuffer.hlsli\"\n#include \"ExtendedMaterials/ExtendedMaterialsTerrainVT.hlsli\"\n\n"
         b"Texture2D<float> TexDepth : register(t0);\n",
         b"#include \"Common/FrameBuffer.hlsli\"\n\nTexture2D<float> TexDepth : register(t0);\n\n"
         b"// Zenderal: this pass has no SharedData bound, so the display size comes from the depth buffer.\n"
         b"float2 FeedbackDisplaySize()\n{\n\tuint2 size;\n\tTexDepth.GetDimensions(size.x, size.y);\n\treturn float2(size);\n}\n"
         b"#define EM_VT_DISPLAY_SIZE FeedbackDisplaySize()\n"
         b"#include \"ExtendedMaterials/ExtendedMaterialsTerrainVT.hlsli\"\n"),
    ],
}

out = {}
for rel, edits in EDITS.items():
    raw = open(os.path.join(SRC_MOD, rel), "rb").read()
    crlf = b"\r\n" in raw
    for old, new in edits:
        if crlf:
            old, new = old.replace(b"\n", b"\r\n"), new.replace(b"\n", b"\r\n")
        n = raw.count(old)
        if n != 1:
            raise SystemExit("%s: expected 1 of %r, found %d (Bottled Shaders changed - re-read it)" % (rel, old, n))
        raw = raw.replace(old, new)
        print("%s: %s" % (rel, new.decode()))
    if b"terrainParallax.heightMip" in raw or b"view.heightMip" in raw:
        raise SystemExit("%s: an unpatched heightMip use is left (Bottled Shaders changed - re-read it)" % rel)
    if OLD_BLENDING and rel.endswith("TerrainVTFeedback.cs.hlsl"):
        raw = b"#error Zenderal: terrain virtual texture switched off on purpose (old Terrain Blending), see tools/01" + (b"\r\n" if crlf else b"\n") + raw
        print("%s: #error added (terrain virtual texture off)" % rel)
    out[rel] = raw
for rel, raw in out.items():  # every edit hit: only now write
    dst = os.path.join(OUT_MOD, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(raw)
with open(os.path.join(OUT_MOD, "meta.ini"), "w", encoding="utf-8", newline="\r\n") as fh:
    fh.write("[General]\ngameName=EnderalSE\nmodid=0\nversion=2.0.0\n"
             "comments=Generated by zenderal-patches src/TerrainParallaxShadowDistance/tools/01 from Bottled Shaders. "
             "Must outrank Bottled Shaders (below it in MO2's left pane).\n")
