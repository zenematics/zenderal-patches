"""Diagnostic copy of Bottled Shaders' Effect.hlsl for the low-mist cards (TESTING TOOL, never ships).

Curator 2026-12-31: Enderal's own FXMistLow* cards (flat sheets + upright cards, every open edge at vertex alpha 0,
angle falloff, Soft_Effect) show as hard-edged sheets over water. The mesh and textures are sound, so this copy
draws every pixel of such a card, without the alpha discards, in a colour that shows its three fade terms:

    red   = angle falloff (TexCoord0.z)      0 = faded out (sheet seen edge-on), 1 = full
    green = vertex alpha x 2 (Color.w)       0 = card border, 1 = card middle (0.5)
    blue  = soft-depth fade (softMul)        0 = touching geometry behind it

at a fixed 60% opacity, so the card's whole footprint is visible. Applies to the permutation Bottled Shaders itself
names IS_VOLUMETRIC_FOG's superset: SOFT + NORMALS + TEXTURE + FALLOFF + VC, no particles/membrane/blood/add/mult.

Writes Shaders/Effect.hlsl into the MO2 mod "Zenderal - Mist Card Trace (testing)" (must sit directly above
Bottled Shaders; Wabbajack Ignore rule). Rerun after a Bottled Shaders update.

Modes (the file is rewritten each run; with Bottled Shaders' File Watcher on it reloads in the running game):
    colours  the fade terms as colour, as above (default)
    hide     the card's pixel shader discards every pixel: if the hard-edged footprint is still there, it does not
             come from this shader's outputs at all
    ghost    left of screen x 1680: the card runs with no discards but its colour output is 0 at alpha 0, so only
             its other outputs (motion vectors, normals, second colour target) reach the frame; right of it the
             card is discarded as in hide. Sheets on the left only = the non-colour outputs draw them
    color2   normal fog; left of screen x 1680 the card's second colour target (SV_Target2, Color2) gets 0 where
             the stock shader writes the fog colour again. Sheets on the right only = Color2 draws them
    bands    three vertical bands by screen UV (render-resolution safe): left third normal fog; middle third the
             card's FINAL alpha as opaque grey (sqrt, so low alphas show); right third the real alpha with a
             constant mid-grey colour. Hard steps in the middle = alpha is wrong; sheets left but not right =
             the colour path is wrong
    notest   (bands result 2026-12-31: the card's alpha ends in a hard contour at a clearly non-zero value, i.e. a
             discard cuts it.) Left third normal; middle third without the AlphaTestRefRS discard; right third
             without that one and without the 0.003 soft discard
    fix      whole screen: mist cards skip the AlphaTestRefRS discard (the candidate fix)
             (2026-12-31: changed nothing; the discards are not the cause)
    noshadow whole screen: the card is lit (Effect_Lighting) and GetLightingColor samples the sun shadow map at
             the card's surface, so tree and cliff shadows fall on the flat sheets as hard lines. Here the card
             takes no sun shadow (dirShadow stays 1), as in the stock game
    off      Bottled Shaders' file unchanged (same as unticking the mod)

Run: python src/MistCardTrace/tools/01-build-mist-card-trace.py [colours|hide|ghost|color2|bands|notest|fix|noshadow|off]
"""
import os
import sys

Z = 'E:/Zenderal'
SRC = Z + '/mods/Bottled Shaders/Shaders/Effect.hlsl'
DEST = Z + '/mods/Zenderal - Mist Card Trace (testing)/Shaders/Effect.hlsl'


def once(t, old, new):
    assert t.count(old) == 1, 'expected exactly one of %r, found %d' % (old[:60], t.count(old))
    return t.replace(old, new)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'off'  # a bare run must never leave a diagnostic in the game
    assert mode in ('colours', 'hide', 'ghost', 'color2', 'bands', 'notest', 'fix', 'noshadow', 'off'), mode
    t = open(SRC, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in t else '\n'
    t = t.replace('\r\n', '\n')
    if mode == 'off':
        with open(DEST, 'w', encoding='utf-8', newline='') as f:
            f.write(t.replace('\n', nl))
        print('wrote', DEST, '(unchanged copy)')
        return

    if mode == 'color2':
        t = once(t, '#	define IS_VOLUMETRIC_FOG\n#endif\n',
                 '#	define IS_VOLUMETRIC_FOG\n#endif\n\n'
                 '// ZEN MIST CARD TRACE (testing): see src/MistCardTrace\n'
                 '#if defined(SOFT) && defined(NORMALS) && defined(TEXTURE) && defined(FALLOFF) && defined(VC) && \\\n'
                 '	!defined(PARTICLES) && !defined(STRIP_PARTICLES) && !defined(BLOOD) && !defined(MEMBRANE) && \\\n'
                 '	!defined(ADDBLEND) && !defined(MULTBLEND) && !defined(MULTBLEND_DECAL) && !defined(DEFERRED) && !defined(SKINNED)\n'
                 '#	define ZEN_MIST_TRACE\n#endif\n')
        pass
    if mode == 'noshadow':
        t = once(t, '#	define IS_VOLUMETRIC_FOG\n#endif\n',
                 '#	define IS_VOLUMETRIC_FOG\n#endif\n\n'
                 '// ZEN MIST CARD TRACE (testing): see src/MistCardTrace\n'
                 '#if defined(SOFT) && defined(NORMALS) && defined(TEXTURE) && defined(FALLOFF) && defined(VC) && \\\n'
                 '	!defined(PARTICLES) && !defined(STRIP_PARTICLES) && !defined(BLOOD) && !defined(MEMBRANE) && \\\n'
                 '	!defined(ADDBLEND) && !defined(MULTBLEND) && !defined(MULTBLEND_DECAL) && !defined(DEFERRED) && !defined(SKINNED)\n'
                 '#	define ZEN_MIST_TRACE\n#endif\n')
        t = once(t, '	if (inWorld && ShadowSampling::HasDirectionalShadows())\n		dirShadow = ShadowSampling::Get3DFilteredShadow(worldPosition.xyz, viewDirection, screenPosition, unusedSurfaceShadow);\n',
                 '#		if !defined(ZEN_MIST_TRACE)\n'
                 '	if (inWorld && ShadowSampling::HasDirectionalShadows())\n		dirShadow = ShadowSampling::Get3DFilteredShadow(worldPosition.xyz, viewDirection, screenPosition, unusedSurfaceShadow);\n'
                 '#		endif\n')
        os.makedirs(os.path.dirname(DEST), exist_ok=True)
        with open(DEST, 'w', encoding='utf-8', newline='') as f:
            f.write(t.replace('\n', nl))
        print('wrote', DEST, 'mode', mode)
        return
    if mode in ('notest', 'fix'):
        t = once(t, '#	define IS_VOLUMETRIC_FOG\n#endif\n',
                 '#	define IS_VOLUMETRIC_FOG\n#endif\n\n'
                 '// ZEN MIST CARD TRACE (testing): see src/MistCardTrace\n'
                 '#if defined(SOFT) && defined(NORMALS) && defined(TEXTURE) && defined(FALLOFF) && defined(VC) && \\\n'
                 '	!defined(PARTICLES) && !defined(STRIP_PARTICLES) && !defined(BLOOD) && !defined(MEMBRANE) && \\\n'
                 '	!defined(ADDBLEND) && !defined(MULTBLEND) && !defined(MULTBLEND_DECAL) && !defined(DEFERRED) && !defined(SKINNED)\n'
                 '#	define ZEN_MIST_TRACE\n#endif\n')
        t = once(t, 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n',
                 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n'
                 '#	if defined(ZEN_MIST_TRACE)\n'
                 '	const float zenBand = FrameBuffer::ViewToUV(mul(FrameBuffer::CameraView, float4(input.WorldPosition.xyz, 1)).xyz).x;\n'
                 '#	else\n	const float zenBand = 0.0;\n#	endif\n')
        a, b = ('0.6667', '0.3333') if mode == 'notest' else ('2.0', '-1.0')
        t = once(t, '	if (baseColor.w - 0.003 < 0) {\n', '	if (zenBand <= %s && baseColor.w - 0.003 < 0) {\n' % a)
        t = once(t, '	if (alpha * fogMul.w - AlphaTestRefRS < 0) {\n', '	if (zenBand <= %s && alpha * fogMul.w - AlphaTestRefRS < 0) {\n' % b)
        os.makedirs(os.path.dirname(DEST), exist_ok=True)
        with open(DEST, 'w', encoding='utf-8', newline='') as f:
            f.write(t.replace('\n', nl))
        print('wrote', DEST, 'mode', mode)
        return
    if mode == 'bands':
        t = once(t, '#	define IS_VOLUMETRIC_FOG\n#endif\n',
                 '#	define IS_VOLUMETRIC_FOG\n#endif\n\n'
                 '// ZEN MIST CARD TRACE (testing): see src/MistCardTrace\n'
                 '#if defined(SOFT) && defined(NORMALS) && defined(TEXTURE) && defined(FALLOFF) && defined(VC) && \\\n'
                 '	!defined(PARTICLES) && !defined(STRIP_PARTICLES) && !defined(BLOOD) && !defined(MEMBRANE) && \\\n'
                 '	!defined(ADDBLEND) && !defined(MULTBLEND) && !defined(MULTBLEND_DECAL) && !defined(DEFERRED) && !defined(SKINNED)\n'
                 '#	define ZEN_MIST_TRACE\n#endif\n')
        t = once(t, '	float4 finalColor = float4(blendedColor, alpha);\n',
                 '	float4 finalColor = float4(blendedColor, alpha);\n'
                 '#	if defined(ZEN_MIST_TRACE)\n'
                 '	const float zenFinalAlpha = finalColor.w * (composeMedium ? 1.0 : fogMul.w);\n'
                 '	const float zenBand = screenUV.x;\n'
                 '#	endif\n')
        t = once(t, '	psout.Diffuse = finalColor;\n',
                 '#	if defined(ZEN_MIST_TRACE)\n'
                 '	if (zenBand > 0.6667)\n		finalColor = float4(0.25, 0.25, 0.25, zenFinalAlpha);\n'
                 '	else if (zenBand > 0.3333)\n		finalColor = float4(sqrt(saturate(zenFinalAlpha)).xxx, 1.0);\n'
                 '#	endif\n'
                 '	psout.Diffuse = finalColor;\n')
        os.makedirs(os.path.dirname(DEST), exist_ok=True)
        with open(DEST, 'w', encoding='utf-8', newline='') as f:
            f.write(t.replace('\n', nl))
        print('wrote', DEST, 'mode', mode)
        return
    if mode == 'color2':
        t = once(t, '#	else\n	psout.Color2 = finalColor;\n#	endif\n',
                 '#	else\n	psout.Color2 = finalColor;\n'
                 '#		if defined(ZEN_MIST_TRACE)\n	if (input.Position.x < 1680.0)\n		psout.Color2 = float4(0.0, 0.0, 0.0, 0.0);\n#		endif\n'
                 '#	endif\n')
        os.makedirs(os.path.dirname(DEST), exist_ok=True)
        with open(DEST, 'w', encoding='utf-8', newline='') as f:
            f.write(t.replace('\n', nl))
        print('wrote', DEST, 'mode', mode)
        return

    t = once(t, '#	define IS_VOLUMETRIC_FOG\n#endif\n',
             '#	define IS_VOLUMETRIC_FOG\n#endif\n\n'
             '// ZEN MIST CARD TRACE (testing): see src/MistCardTrace\n'
             '#if defined(SOFT) && defined(NORMALS) && defined(TEXTURE) && defined(FALLOFF) && defined(VC) && \\\n'
             '	!defined(PARTICLES) && !defined(STRIP_PARTICLES) && !defined(BLOOD) && !defined(MEMBRANE) && \\\n'
             '	!defined(ADDBLEND) && !defined(MULTBLEND) && !defined(MULTBLEND_DECAL) && !defined(DEFERRED) && !defined(SKINNED)\n'
             '#	define ZEN_MIST_TRACE\n#endif\n')

    t = once(t, '#	if defined(SOFT) && !(defined(FALLOFF) && defined(MULTBLEND))\n	if (baseColor.w - 0.003 < 0) {\n',
             '#	if defined(SOFT) && !(defined(FALLOFF) && defined(MULTBLEND)) && !defined(ZEN_MIST_TRACE)\n	if (baseColor.w - 0.003 < 0) {\n')

    t = once(t, '#	if !defined(MOTIONVECTORS_NORMALS)\n	if (alpha * fogMul.w - AlphaTestRefRS < 0) {\n		discard;\n	}\n\n'
                '#		if !defined(DEFERRED)\n',
             '#	if !defined(MOTIONVECTORS_NORMALS) && !defined(ZEN_MIST_TRACE)\n	if (alpha * fogMul.w - AlphaTestRefRS < 0) {\n		discard;\n	}\n\n'
             '#		if !defined(DEFERRED)\n')

    t = once(t, '	float4 finalColor = float4(blendedColor, alpha);\n',
             '	float4 finalColor = float4(blendedColor, alpha);\n'
             '#	if defined(ZEN_MIST_TRACE)\n'
             '	finalColor = float4(saturate(input.TexCoord0.z), saturate(input.Color.w * 2.0), saturate(softMul), 0.6);\n'
             '#	endif\n')

    t = once(t, '	finalColor *= composeMedium ? 1.0 : fogMul;\n',
             '#		if !defined(ZEN_MIST_TRACE)\n	finalColor *= composeMedium ? 1.0 : fogMul;\n#		endif\n')

    if mode == 'ghost':
        t = once(t, 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n',
                 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n'
                 '#	if defined(ZEN_MIST_TRACE)\n	if (input.Position.x >= 1680.0)\n		discard;\n#	endif\n')
        t = once(t, '	finalColor = float4(saturate(input.TexCoord0.z), saturate(input.Color.w * 2.0), saturate(softMul), 0.6);\n',
                 '	finalColor = float4(0.0, 0.0, 0.0, 0.0);\n')
    if mode == 'hide':
        t = once(t, 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n',
                 'PS_OUTPUT main(PS_INPUT input)\n{\n	PS_OUTPUT psout = (PS_OUTPUT)0;\n'
                 '#	if defined(ZEN_MIST_TRACE)\n	discard;\n#	endif\n')

    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    with open(DEST, 'w', encoding='utf-8', newline='') as f:
        f.write(t.replace('\n', nl))
    print('wrote', DEST, 'mode', mode)


if __name__ == '__main__':
    main()
