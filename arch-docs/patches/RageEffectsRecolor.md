# RageEffectsRecolor: Rage's effects in red and orange

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** generated meshes + textures (not committed)
- **Block:** none

Curator's taste: Prophecy's Rage actions (A Dark Warrior's Tale meshes) red/orange instead of pink/purple. Their palette paths repointed `gradients` → `gradientz` (same length) and those 23 palettes recoloured from the winning copies (Glorious Gradients), so vanilla spells keep theirs. 2026-11-10: `KEEP_NAMES` exempts Bloodletter's four `SlashGeometry` pieces (smoke-through-palette, the texture rule had cut the slash itself); a palette-wide exemption was tried and rejected (strips = 3 s red streaks, Shadow Carve's `Claw01` sheets = red bands on the ground). Soulrender's X is not shipped. **Blood re-skin since 2026-12-08 (curator: "blood trails instead of glowing red / orange bright flashes"): `tools/03` rebuilds the nine meshes with the game's blood shader setup** (normal blend, EffectLighting, gradblood palettes, base scale 1, white tints; drops / bloodstreams / FS blood mist / fluidsplat by shape class; 23 flares and glow spheres detached) **and writes both the standalone mod and Patch Collection**; the palette row is the RED of base x vertex colour (`Effect.hlsl`), not alpha; `*\kittyclass_darkwarrior\*` is in PGPatcher's blocklist (it held a stale beam mesh); `tools/04` renders a before/after sheet; **Heavenfall's and Shadowbringer's meshes are tools/01's build (the pack's own shapes; three crescent builds that day were rejected) with recipe palettes (`RECIPES`/`HSV_RECIPES`: Heavenfall under `gradientf`, all dark blood (16:30, curator: "black and dark blood trail", "replace them with blood splatters"; per-palette-file recipes `fissure_hsv`/`ember_hsv` exist, unused): the X trail and the sparks had NO palette-colour flag (texture x base tint; base white = white trail), tools/03 `pal_color` sets it, and 9 shapes (X trail, strips, both rings, sparks, particles, ground sheet) are `blooden`ed = lit normal-blend blood; Shadowbringer DARK BLOOD under `gradientb`) and tools/03's `RECIPE_TRIM` (16:00): flares, feathers, vapour and glow sheets detached ("a bright red flashbang"), Heavenfall's ground glow dimmed, Shadowbringer's glow-spot particles + strips detached too (16:25: "a blob of glowing red") and its three `ClawSB` crescent sheets drawn as lit normal-blend blood on our own `textures\zenderal\rage\clawblood.dds` (`claw_texture`: a narrow ragged band on each folded strip's SPINE, V 0.25 / 0.75, where the vertex alpha is; the flare texture under normal blend was a blob) ("a crescent slash of blood rather than glowing red energy"); 01 keeps pristine copies in `.build/`, 03 trims them into both mods: ALWAYS 01 then 03. THE PALETTE ROW for the other seven is the red of base x vertex colour and Glorious Gradients' blood palettes are black below row ~30: every blood shape runs at `BLOOD_ROW` 0 x `BLOOD_SCALE` 4, the first builds all drew black. `tools/05` puts the curator's six sword slashes at the pack's wav paths; **Heavenfall's DoT `000816` overridden in `Zenderal - Rage Effects.esp` (`tools/02`, 16:40): its illusion body-swirl art gone, Enderal's bloody shader `144758` as the hit shader = blood splatter on the struck enemy**. Rerun `tools/03` after Glorious Gradients or the pack changes. **Heavenfall since 2026-12-08 16:45 is `tools/06`'s own mesh `Zenderal\Rage\HeavenfallFissure.nif`** (curator: "3 forking cracks in a cone forward from the player, on the ground, with the cracks emitting fire and smoke", "Dark orange Fire glowing from the cracks", PoE 2 reference): three forking ground ribbons (own `fissure.dds` core + `fxcrackstile` glow) with the pack's Vapor/Sparks/DarkParticles as flames/embers/smoke on NiPSysMeshEmitters from the cracks; projectile `00087E` and DoT `000816` (now Burning: FireFXShader, fire resistance, no illusion art) overridden in `Zenderal - Rage Effects.esp` (tools/02); placed by Rage DLL 1.16.2 as an explosion at the player's feet (`explosion` in the action's JSON; the Cone projectile drew the model scaled at caster height), 15 m of cracks. **Dark Deluge (17:30, `LOOK` in `tools/03`): the swirl on our `graddarkblood` palette (near black to dark crimson, a contrast peak); palettes carry Glorious Gradients' alpha.** **Evening (curator: "both are bad"): Heavenfall reverted to the pre-today recolour, then at 18:00 made dark blood like the rest (`VIA_BLOOD` in `tools/03`: blood() + DEFAULT_LOOK on the pack's own X trail, no crescents; `tools/00` = the pre-today 01, kept unused; `tools/07` = 01 -> 03 + fissure cleanup), its JSON action back to `000835` + `00083D`; the red swirl on hit enemies = the pack's HitEffectArt (`000816` IllusionNegFXBody01, Dark Deluge `000829` SoulTrapTargetEffects): both overridden minus the art with Enderal's bloody shader `144758` (blood splatter); Dark Deluge's pillar gone (explosion `00088F` minus its hazard). **The swirl survived every override because `Zenderal - Unresolved References Cleanup.esp` (loads last) carries its own copy of `000816` with the art: hand-fixed there too (its regeneration reads the winner).** **Bloodletter = ONE blood stroke by strafe side (18:20)**: tools/03 `VARIANTS` writes `DarkWarriorSlashProj_Left/Right.nif` (one sheet pair, no centre particles), tools/02 copies the VFX chain as `000800–000805` of Rage Effects, Rage DLL 1.17.0 casts an action's `spellsLeft` / `spellsRight` by DMK cycle / stick (`g_paSide`); left/right swapped per the curator. **Soulrender (19:40) = vanilla's soul trap meshes in dark blood (`tools/08`, arts `000806`/`000807`, shader `000808` = SoulTrapFXShader recoloured) the first blood re-skin was rejected; since 20:05 a RECOLOUR (tools/08: vanilla's meshes and textures kept, palettes `gradsoulred(02)` = dark red at half alpha, stream base alpha x0.5, shader 000808 half alpha) applied for 1.2 / 1.0 / 1.2 s by Rage DLL 1.18.0's `targetArts` / `targetShaders`; its own VFX spell `00083E` is out of the action, its sound rides on PROJ `000879` (Sword9). Heavenfall's sound = Sword4 (`tools/05`).** Unverified in game

**Ships:** generated meshes and textures, not committed. MO2 mod *Zenderal - Rage Effects Recolor*, built from the
user's install by `src/RageEffectsRecolor/tools/01-build-rage-recolor.py`. Curator's taste (2026-10-27).

Prophecy's Rage casts A Dark Warrior's Tale's class actions ([`Prophecy`](Prophecy.md), Rage). Their meshes,
`KittyClass_DarkWarrior\*.nif` in the pack's BSA (9 of them), take their colour from greyscale textures looked up in
shared gradient palettes, `…\effects\gradients\grad*.dds`. The violet, blue and purple ones (summon burst, reanimate,
purple enchantment, shadow shield, telekinesis) made the actions pink and purple. The meshes' effect-shader base colours
are white, and the pack's two effect shaders are grey and dark red, so the palettes are all the colour there is.

The palettes are shared with vanilla spells, so they are not recoloured in place:

- **The meshes:** every `\gradients\` path is repointed to `\gradientz\`, the same length. The NIF stores paths as
  length-prefixed strings, so the file keeps its size and differs only in those letters; the tool checks this.
- **The palettes:** each one is copied from the winning copy (a loose file by MO2 priority, then Enderal's and Skyrim's
  texture BSAs) to the same path under `\gradientz\`, recoloured. Every coloured pixel's hue goes from red (dark) to (curator, 2026-10-27: 0–32° was too light, now 0–20°)
  orange (bright); saturation, brightness and alpha are kept.
  - 23 palettes. In this list all come from Glorious Gradients.
  - Vanilla's are in `Skyrim - Textures5`; Dawnguard's shadow-shield palettes are under `textures\dlc01\`.

**Second pass (curator: clouds still black/pink/purple):** 11 effect shaders carry a cool base colour, (0.75, 0.25,
1.0). Several have no palette at all, so that tint is their whole colour. The tool now warms those in place (fixed-size
floats, same red-to-orange rule). Surveyed and clean: particle emitters' starting colours, colour-controller keys, and
the cloud/smoke textures themselves (greyscale). One small bluish flash texture (`fxbrightfash01`) is left.

**Clouds removed (curator, same day):** every shape or particle system whose effect shader uses a cloud, smoke,
steam, vapour or swirl texture (`CLOUD_TEXTURES`: `cloud2`, `cloudtile`, `fxcloudroundtilenew`, `fxsmoke*`,
`fxsteamthickanim`, `darkswirls*`, `vaportile02`) is detached from its parent node: child ref → −1, as
[`IchorGooNoGlow`](IchorGooNoGlow.md) does. 27 across 8 meshes. Each mesh keeps its size and still parses; the orphaned
blocks stay in the file unreferenced. The beams, slashes, pillars, sparks and embers are kept.

**The side-attack cloud (curator's screenshot):** not a mesh. It is the pack's hit shader `_CDW_DarknessDamageFXS 00151E`,
played on targets by Shadow Carve, Shadowbringer, Bloodletter and Soulrender. Its particles (`SmokeInky01` through the vanilla
palette `GradDisguiseShader02`, scale up to 96, birth ratio 100) are the magenta cloud. `tools/02` writes
`Zenderal - Rage Effects.esp` (ESL, masters `KittyClass_DarkWarrior.esp`; YAML in `RageEffectsRecolorESP`): the record
verbatim with `ParticleFullBirthRatio` 0 (the only changed line). The membrane glow stays. **Load it after
`KittyClass_DarkWarrior.esp`.**

**Dark Deluge's beam restored:** keeping `vaportile02` shapes alone did not bring it back (curator), so both Dark Deluge
meshes (`KEEP_SHAPES`: `DarkWarriorPierceHazard`, `…CastProj`) now keep every shape; only their colours change.

**The absorb screen tint:** Bloodletter/Soulrender's `magicAbsorbFXScript` plays `_CDW_AbsorbImod 000890` (its `TrapImod`),
with magenta (`BF007F`) and purple (`8000FF`) tint/fade keys. `tools/02` adds it to `Zenderal - Rage Effects.esp` with
every cool `#AARRGGBB` key warmed (6 keys; alpha and times kept).

**The drain's absorb visuals emptied (curator: the side attack's purple cloud survived the hit-shader fix, plugin active):**
Bloodletter/Soulrender's `magicAbsorbFXScript` plays the pack's VisualEffects `001523`/`001525` (red) and `00151D`/
`001522` (blue). The cast ones carry a vanilla absorb mesh plus a vanilla particle shader (`AbsorbHealthFXS` /
`AbsorbBlueFXS`: `MagicCaustic01` particles); the target ones carry a mesh only. Vanilla Absorb spells share those, so
`tools/02` overrides the pack's four VFX records with their `EffectArt`/`Shader` removed: the drain plays no absorb cloud.

**The side attack's purple cloud, found:** after the hit shader and absorb visuals were ruled out in game (plugin active, log
showing Bloodletter + Soulrender fired), it was in both side-attack meshes (`DarkWarriorSlashProj`, `DarkWarriorFlashProj`):
particle system `Vapor01`, textured `magicicewisps.dds`. That texture is coloured by itself (Arctic Frost Effects Redux,
bluish-violet), and its base colour is white, so no palette or tint warms it. Its dark `Darkness01` glow too. The cloud
detach now also matches shape names (`CLOUD_NAMES`: vapor, darkness, smoke, cloud, mist, fog prefixes); Shadowbringer's
pillar `ShadowVapor` is not a prefix match and stays.

**Then the restores' shaders:** the cloud was still reported after `Vapor01` was gone, so `tools/02` also overrides the
"fake absorb" restore effects `001587` (Health) and `001588` (Mana) without their `HitShader`. Those shaders are vanilla
`AbsorbHealthFXS` and `AbsorbBlueFXS` (blue `MagicCaustic01` particles on the player). The restore itself is unchanged.
The plugin now holds 8 records.

**Then the membrane (curator's screenshot: a magenta sheet over a corpse after a side power attack):** with
`00151E`'s particles already off, its membrane remained: `ShockTile01` through Dawnguard's `GradVampireTrans01` palette
(Glorious Gradients colours it). `tools/02` now overrides all 11 pack effects that apply `00151E` (Shadowbringer, Shadow
Carve, Bloodletter, Soulrender, the spikes, and their aiming-fix twins) without `HitShader`. Damage and drain unchanged.

**The actual purple cloud: the particles' own tints (2026-10-27).** Making the class ability inert changed nothing. The
side power attack fires Bloodletter + Soulrender, whose projectiles `DarkWarriorSlashProj.nif`/`DarkWarriorFlashProj.nif`
tint their particles with `BSPSysSimpleColorModifier` (3 RGBA colours over a particle's life). Sparkle01 fades dark blue
(241 deg) -> red -> dark blue, which blends through magenta and violet; Sparkle01B goes blue -> purple. tools/01 now warms
those colours with the palette rule too (`particle_colours`); no cool tint is left in any of the 9 meshes.
Recoloured, the curator still wanted the cloud gone: Sparkle01 (64-unit wisp puffs, `fxmagicwisps01.dds`) is detached
from both side-attack projectiles by exact name (`CLOUD_SHAPES`); their small Sparkle01B sparks and BCut ripples stay.

**The real source: the pack's own class system, active on the character.** A clip (2026-10-27 20:28) showed the cloud on a
side power attack where ZenProphecyRage logged no hit and no action. The pack's class ability `_CDW_ClassMGEF 00080B`
("assumes the mantle of the Dark Warrior") was on the player. It applies class perk `000892`, whose `ApplyCombatHitSpell`
entries fire the pack's wrapper spells: `_CDW_ClassProgression` defaults to 1, the in-place Soulrender, and MCO reports
every power attack as standing. Its `_CDW_ClassAbMonitorScript` casts more on hits taken, and it carries its own hit shader
`00088A` and art `00089F`. `tools/02` overrides it inert (no script, perk, shader or art), so only Rage drives the actions.
The plugin holds 20 records.

**The side slashes themselves were gone (curator, 2026-11-10: "an X pattern slice ... never plays").** Kittytails draws
the slash shapes as a smoke texture (`fxsmokesub.dds`, in `CLOUD_TEXTURES`) masked through a palette: Soulrender's X is
`DarkWarriorFlashProj`'s strip particles `pStrips01` (palette `gradheal`), Bloodletter's slash its four `SlashGeometry`
pieces and `pStrips01` (`graddiscolightbeam` / `gradillusiondark01`). The cloud-texture rule detached all six, so a side
power attack showed only the ripple cuts and sparks (Soulrender fired in the Rage log all along). A first fix exempted every
palette shader from the texture rule, which brought back far more than the slash: the strips, and Shadow Carve's four
`Claw01` sheets (`cloud2` through a palette), which lay as long red bands along the ground in the curator's screenshot
("still happens"). Final shape: the texture rule is as it was, and `KEEP_NAMES` exempts Bloodletter's four
`SlashGeometry` pieces by exact name. Every other mesh is back to its 2026-10-27 state.
**Then the long red trail (curator's recording, 21:54 the same day):** with the strips back, every side power attack
left long red streaks hanging round the player for 3+ seconds. That is `pStrips01` itself: both side meshes emit strip
particles from a 700-unit ring mesh (`pStripEmitter03:0`, scale 10; 320 a second for 0.47 s, ~3 s life). Back off (the texture
rule, as before); Bloodletter keeps its `SlashGeometry` slash, Soulrender its `BCut01`/`BCut01B` ripple cuts, exactly as
before 2026-11-10. So the X the curator remembers from Kittytails' showcase is most likely the strips themselves, and
the only X that could ship would be a cut-down copy of them (small emitter ring, sub-second life): not built.
**The live copy is inside Patch Collection** (meshes + textures copied there 2026-11-09; the standalone MO2 folder holds
only its `meta.ini`): after a rerun, copy `meshes/` and `textures/` from the tool's output mod into Patch Collection.
Unverified in game.

**A boot crash right after the plugin was enabled (2026-10-27 19:17) was not the plugin.** It was in Community Shaders'
shader compiler (`ShaderCache::GetCompletedShader`, a grass shader, 24 s in), the same as a crash at 12:17 before
the plugin existed. The plugin has two records, which nothing reads at boot.

Loose files win over the pack's BSA, so the mod's place in the list does not matter. Rerun after Glorious Gradients or
the pack changes. Unverified in game.


## Blood re-skin (2026-12-08)

The curator: "could we change the rage talent effects to blood trails instead of glowing red / orange bright
flashes?", scope chosen "blood re-skin": keep each action's shapes and timing, draw them as blood, no additive glow.
`tools/03-build-rage-blood.py` rebuilds the nine meshes from the pack's BSA (tools/01's cloud rules reused: its
detaches, `KEEP_SHAPES`, `CLOUD_SHAPES`, `KEEP_NAMES`; the palette repoint and the warming are skipped, every palette
is replaced), then gives every attached drawn shape the shader of the game's own blood effects, read from FS's sword
blood burst / StingAndRise's `BloodBoilBurst.nif` and checked against Bottled Shaders' `Effect.hlsl`:

* NiAlphaProperty blend SRC_ALPHA / INV_SRC_ALPHA (normal) instead of SRC_ALPHA / ONE (additive); flags1 +=
  GreyscaleToPaletteColor + ExternalEmittance, flags2 += EffectLighting (lit by the scene, dark in the dark); base
  colour RGB white (the palette is the colour, its alpha kept: it is animated), **base colour scale 1.0** (several
  shapes carried 0: the dark twins, drawn black under the additive ones; sparks 2.4); particle tints
  (`BSPSysSimpleColorModifier`) and emitter colours white with their alphas kept, as the burst's are.
* The palette row is picked by the RED of base colour x vertex colour (`float2(baseTexColor.y, baseColorMul.x)` in
  `Effect.hlsl`: U = the texture's GREEN, V = that red), the palette colour times the base scale; GreyscaleToPaletteAlpha
  samples at (texture alpha, computed alpha). Not "1 - alpha", which the first preview assumed.
* Texture by what the shape was (`CLASS`, by source texture; `RECIPE` per class): flare / glow-spot / spark / ember / wisp
  / feather particles -> `effects\fluiddrops02.dds` + `gradblood.dds` (drops; the shader's UV scale 0.5 shows one of its
  four drops per sprite, `SPRITE_UV`); strips and sheet geometry with smoke / fire-scroll / vapour / swirl / cloud-tile /
  stream textures -> `effects\bloodstreams01.dds` + `gradblood02.dds` with palette alpha (streams: Shadowbringer's pillar
  a blood geyser, Dark Deluge's beam rings blood streaks, Heavenfall's X trail blood, Bloodletter's four `SlashGeometry`
  arcs blood smears); smoke / vapour / flame puffs -> FS's `enderal\forgottenstories\effects\fxbloodsub.dds` +
  `gradblood` (blood mist); the claw flashes (`fxbrightfash01`) and Soulrender's ripple cuts -> `effects\fluidsplatsub01.dds`
  + `gradblood02` with palette alpha (spatter; a glow-spot or ember SHEET is spatter too: the hazard's `Glow:0` pool,
  the spike's `Darken`, Heavenfall's `WaveComplete`/`WaveFront` ring).
* Detached (`DETACH`, `DETACH_IN`): the flares and glow spheres with no blood reading - `Demi`, `Flashes`,
  `Flashes_Worldspace`, `DarkFlashes`, `pGlowsParticles`, `pFlareParticles*`, `glow01`, `Sphere05`, Shadowbringer's
  `Glow:0-2`, the hazard's additive `Glow:1`. 23 across the nine meshes.
* The spike's body `Cylinder08:1` keeps its own colour, set dark blood (`OWN_COLOUR`), no palette.
* The palettes named are the list's winners (Glorious Gradients' `gradblood` / `gradblood02`); no texture is shipped and
  the `gradientz` copies are no longer referenced. Base-colour animations in these meshes are all greyscale envelopes
  (surveyed), so they stay as brightness.

**Written to both the standalone mod and Patch Collection** (the tool writes both). **PG Patcher Output held a
stale patched copy of `darkwarriorpiercehazardcastproj.nif`** (its `SlashTest:4` is a lighting shader): deleted, and
`*\kittyclass_darkwarrior\*` added to PG Patcher's blocklist (`Tools/PG Patcher/PGPatcher/cfg/settings.json`) so a
rerun does not bring it back.

`tools/04-preview-rage.py` renders a before/after sheet (`rage_blood_preview.png` next to it, committed): a numpy
rasteriser of every sheet with its texture through its palette and every particle system as sprites along its
emitter, blending per alpha property - the effect at its brightest, all at once, no timing. Enough to see "dark blood
smears and streaks that darken what is behind them" against the orange glow. Rerun 03 (then copy nothing: it deploys)
after a pack or Glorious Gradients update; tools/01 is no longer run for the live meshes.

**First in-game look (curator, 14:00): Heavenfall's "4 massive horizontal streaks that linger on the screen for a long
time" -> "an arcing blood swoosh", "something similar for Shadowbringer".** The streaks were `XTrailComplete:0/1`, a
1200-unit straight trail SHEET (bloodstreams' four rows across its 490-unit height), and it lingered because its fade
is an EmissiveMultiple envelope (0.01 -> 2 -> 0 over 1.33 s): under NORMAL blending a colour scale of 0 is a BLACK sheet
with the texture's alpha, not nothing. Rule: **a shape faded by EmissiveMultiple must fade by Alpha once it blends
normally** (`SWOOSH` retargets the controller: variable 0 -> 5, keys rewritten; the spike's `Cylinder08:1` keeps its
EmissiveMultiple fade, it was normal-blended and dark by design). `swoosh()` rebuilds `XTrailComplete:0` in place as an
arc ribbon (`arc_ribbon`: 48 segments x 5 across, a circular arc in the Y-Z plane from 110 deg top-behind to -45 deg
low-front, radius 220 about (0, 80, 60), crossing x +40 -> -70, width 80 tapered, vertex alpha fading to the ends
and edges, bloodstreams tiled 1.6x along and two streams across, the shader's UV scale back to 1), alpha envelope
0 / 0.08:1 / 0.45:1 / 0.8:0; `XTrailComplete:1` detached; the sprint strips `pStrips01` (1.33 s) kept. Shadowbringer:
`ClawSB:0` becomes the same arc about (0, -100, 10), radius 230, sweeping toward -Y (the claws' side; its own Alpha
envelope peaks 0.1-0.33 s, gone by 0.57), `ClawSB:1/2` detached, its blood geyser strips `pStrips01C` live 0.8 s
(were 3 s at speed 1450: long streams round the player). Deployed 14:03 while the game ran (meshes reload at the
next launch). Unverified in game.

**Second in-game look (curator, 15:03, both recordings): "not the desired effect I want for either"; "I want Heavensfall to
have a large Blood slash that spreads larger forward", "and shadowbringer to have a similar effect".** The arc ribbon is
gone (`SLASH` replaces `SWOOSH`). Both projectiles fly along +Y (their `Flashes_Worldspace` emitters sit at +284 / +300), so
Shadowbringer's arc, built at -Y, had been behind the player. Now each mesh's two trail / claw sheets become one sector
each with its apex at the hand (`apex`, root frame), 780 / 700 units long, +-45 / 48 degrees wide, rolled 35 degrees off
flat (`fan_sheet`): the first sheet is the mass (FS's `fxbloodsub.dds` blood mist with its drips mapped outward, texture v
along the radius), the second the streaks over it (`bloodstreams01` running outward, tiled twice across), 6 units
ahead. The shape's origin is moved onto the apex and a `NiTransformController` chain (layout of Claw01's, `add_scale_controller`)
scales it 0.12 -> 1.0 over 0.4 s, so the slash opens out of the hand and keeps widening; alpha in by 0.05 s, out by 1.0 / 0.9 s
(`set_float_keys` rewrites the fade controller's NiFloatData at any key count; Shadowbringer's claw controller already drove
Alpha, Heavenfall's EmissiveMultiple is retargeted). Shadowbringer's third claw is detached, its geyser strips still 0.8 s.
Deployed 15:11 into both mods, game closed. Unverified in game.

**Third look (curator, 15:25): "that is not what I mean by a blood arc: I mean a crescent shaped slash dripping with blood";
later "some contrast to the Blood crescent, not just 1 solid color red".** `SLASH` now builds a crescent (`crescent`): the
first sheet the blade, a band between an outer arc (radius 190 / 170) and an inner arc thinning to the horns, 105 degrees
either side of the bulge, standing across the flight, rolled 35 degrees (Shadowbringer the other way), bowed 60 / 50 forward;
the second sheet a skirt of drips hanging 90 / 80 units down from its underside (FS's `blooddrops.dds`). The blade is
vanilla `blooddrop.dds` (alpha 1 throughout: every splat / stream / drop sheet in the list is mostly transparent), its edge
the geometry's; its contrast is the VERTEX RED, a streak pattern along the arc that picks the palette row per vertex (the
blade's BaseColor red is 1; rows 0-77). Scale 0.25 -> 1 over 0.5 s from the crescent's centre, alpha out by 1.1 / 1.0 s.

**The palette row (found the same afternoon, the whole re-skin's fault):** Effect.hlsl samples the palette at
`float2(texture green, red of BaseColor x vertex colour)`, and Glorious Gradients' blood palettes are nearly black in their
lower rows (row 127: red 0.00-0.13; row 64: 0.03-0.17, white only at column 1.0) and reddest at row 0 (0.13-0.33). The
13:43 / 14:03 / 15:11 builds had white base and vertex colours = row 127 = black: the "massive horizontal streaks" and every
dark smear the curator saw. Now every blood shape's BaseColor red is `BLOOD_ROW` 0 and its base colour scale `BLOOD_SCALE`
4 (the alpha envelopes untouched). `tools/04`'s rule was right; its camera framing had hidden the result.

**15:11 build invisible:** the scale controller's interpolator stored NaN translation / rotation the way the pack's Claw01
does (which has translation keys); with none, the shape never drew. It stores the shape's own pose since 15:17.

**Sounds (curator 15:20: "replace Rage sound effects with these slash effects"):** `tools/05-install-slash-sounds.py` -
six of the fourteen SB Productions sword slashes (Music/Zen boss/Zen FX), one per action matched by length, 24 -> 16 bit,
peak-matched to the pack's file, written to `sound/fx/KittyClass_DarkWarrior/<original name>.wav` in Patch Collection and
the standalone mod (a loose file wins over the pack's BSA; no record touched; the descriptors play one file each, so one
slash per action). Not committed. Unverified in game.

**Heavenfall and Shadowbringer: dark-blood palettes only (2026-12-08, 15:50).** The curator tested the crescent builds
(one band, seven weaving ribbons, four tapered cuts: all today) and said "this looks nothing like what I want" and
"revert all the changes to heavensfall and shadowbringer from today and just change the colors of what is already shown
to dark blood with contrast". So those two meshes are tools/01's build again (the pack's own shapes and timing, the
cloud detaches), with `BLOOD_MESHES` in tools/01: their palette paths go to `...\gradientb\` (same length) and each
palette is the winning copy through `recolour_blood` (`blood_hsv`: value 0.05 + 0.75 v^1.6, hue 350 -> 4 degrees with
brightness, saturation >= 0.92 easing to 0.7 at the highlights, greys and whites included so nothing glows white), their
coloured shader tints and particle tints through `blood_tint`; tools/01 writes those two meshes and their 8 gradientb
palettes into Patch Collection as well. tools/03 skips them (`rr.BLOOD_MESHES`) and still writes the other seven. The
crescent code (`SLASH`, `crescent`, `swoosh`) stays in tools/03 for the record but no mesh uses it. Run order after a
pack or Glorious Gradients update: tools/01, then tools/03. Unverified in game.

**Heavenfall a fiery ground crack, Shadowbringer a blood crescent, no flashbang (2026-12-08, 16:00).** Screenshots of
the dark-blood build: Heavenfall "at the moment its just a bright red flashbang", "the aim is for it to look like the
player is slamming into the ground and creating this explosive crack on the ground", "fiery"; Shadowbringer "I want THIS
projectile to look like a crescent slash of blood rather than glowing red energy", "and again remove the flashbang glow".
tools/01 `RECIPES` gives each mesh a palette folder letter and `HSV_RECIPES` its mapping: Heavenfall `gradientf` =
`fire_hsv` (value 0.04 + 0.72 v^1.4, hue 2 -> 42 degrees with v^2, saturation >= 0.95: black-red through orange, no
white), Shadowbringer `gradientb` = `blood_hsv`; tools/01 also keeps a pristine copy of each recipe mesh in
`src/RageEffectsRecolor/.build/` (gitignored). tools/03 `RECIPE_TRIM` then trims that copy and writes both mods:
Heavenfall's four fxwhiteflare flare systems (`DarkFlashes`, `Flashes`, `Flashes_Worldspace`, `Demi`) and `Feathers`
detached, the 550-unit caustic ground sheet `WhispBase:0` at 0.3 and the ember ring `WaveComplete:1`/`WaveFront:1` at 0.5
of their base colour (what stays: the 1,200-unit fire-scroll X trail along the ground, embers, sparks, dark particles,
the stream strips); Shadowbringer's `ShadowVapor` fire column, the three 476-unit `Glow` sheets, `Demi` and the
`Flashes_Worldspace` wisps detached, and its three `ClawSB` crescent sheets `blooden`ed: same geometry and flash-texture
alpha (the crescent's shape), normal blend + EffectLighting + ExternalEmittance, base white at scale 1, so the slash is
the dark-blood palette lit by the scene instead of additive light. The trim is not idempotent on its own output (the
first run dimmed twice): always 01 then 03. Unverified in game.

**Heavenfall, round 2 (2026-12-08, 16:15):** screenshot of the fire build: "there's still glowing bright red FX, change
these to dark blood splatters / swirls. The ground fissure change it to black and dark orange with an orange fire
trail"; "atm its just glowing red and yellow". tools/01 `RECIPES` is now per mesh {folder, default, per-palette-file}:
Heavenfall's X trail palette `gradsummonedge` = `fissure_hsv` ('x': value 0.48 v^1.3, hue 8 -> 28: black to dark
orange), the trail strips' / `WaveFront:1`'s `gradhealmagic` = `ember_hsv` ('o': value 0.05 + 0.85 v^1.2, hue 12 -> 32:
orange fire, never yellow), its other three palettes (`gradtelekinesis01`, `gradillusiondark01`, `gradblood`) dark blood
'b'. tools/03 `RECIPE_TRIM`: `blooden` = the ember ring `WaveComplete:0/1`, `Sparks`, `DarkParticles` and the ground sheet
`WhispBase:0` (lit, normal blend: dark blood spatter instead of glow), `base_white` = the X trail's two shapes (their
reddish base tints would have muddied the fissure palette), the ground sheet dimmed to 0.5. Unverified in game.

**Shadowbringer, round 2 (2026-12-08, 16:30):** screenshot + recording of the 16:01 build: "its not at all a dark blood
crescent, its just a blob of glowing red". The blob was its additive glow-spot particle systems (`Particles`,
`DarkParticles`, `Sparks`) and the `pStrips01C` stream strips, the crescent lost inside them; all four detached too
(`RECIPE_TRIM`, 10 shapes detached in all). The three `ClawSB` sheets are two folded strips each (measured): the spine
of each strip (V 0.25 and 0.75, radius ~113 in the arc's plane) carries vertex alpha up to 1, the rims (V 0, 0.5, 1;
radius ~185) alpha 0, and the pack's flash texture (`fxbrightfash01`, a flare, alpha 0 at its edges) lit the spine as a
thin bright arc. `blooden`ing them with that texture drew the flare's alpha under normal blending: a soft blob. They now
get our own texture `textures\zenderal
age\clawblood.dds` (`claw_texture`, written by tools/03 into both mods, BC3 with
`-sepalpha`): alpha = a ragged band of half-width ~0.05 on each spine (a ~14-unit-wide arc of blood), thinning toward the
horns; green = the palette column, 0.3 with brighter streaks along the arc (wet highlights); red 0. So under normal
blending, lit, with the dark-blood `gradientb` palette, the arc alone is drawn. The band must sit on the spines: a band at
V 0.5 (the first try) lay in the alpha-0 rim and showed a faint fan. Unverified in game.

**Heavenfall, round 3 (2026-12-08, 16:30):** screenshot: "still has these red energy bursts, replace them with blood
splatters. The ground trail is just white?????? ... black and dark blood trail instead". The X trail's two shaders never
had GreyscaleToPaletteColor (palette alpha only): their colour was the fire-scroll texture times their reddish base tint,
so round 2's `base_white` made them white; the sparks likewise (texture x white base = white sparks). tools/03
`pal_color` switches the flag on for the X trail and `Sparks`, every Heavenfall palette is recipe 'b' (the fissure and
ember recipes stay in tools/01, unused), and the strips `pStrips01` and front ring `WaveFront:1` (the red rays) join the
`blooden` list, as does the X trail: lit, normal blend, dark blood. 9 shapes drawn as blood in all. Unverified in game.

**Heavenfall's hit on the enemy (2026-12-08, 16:40):** "the red rays are emitted from enemies struck by heavenfall and
then they do this swirling red energy ... I want this to be blood splatters instead." Not in the projectile mesh:
Heavenfall's damage-over-time effect `_CDW_DarkWarriorBeamSlash_UpgradedLingeringDmgMGEF 000816` (4/s for 10 s,
FXPersist) carries HitEffectArt `074795 IllusionNegFXBody01` (vanilla's Fear/Frenzy body swirl, red under Glorious
Gradients) and HitShader `021734:Dragonborn.esm`, an empty stub in Enderal. The only pack effect using that art.
`tools/02` now overrides it in `Zenderal - Rage Effects.esp` (already in the load order): the art dropped, the shader
Enderal's `_00E_BloodyFXShader 144758` (the blood-splatter decal membrane StingAndRise's Blood Boil copies), so the
struck enemy is splattered for the 10 s the damage runs. A first attempt wrote a second plugin and wiped this one's
YAML (restored from git): one plugin, `tools/02 --build`, then copy the esp into Patch Collection. Unverified in game.


## Heavenfall as a branching fissure (2026-12-08, 16:45)

The blood/palette rounds above never satisfied the curator for Heavenfall ("still a red swirl around enemies hit by
Heavensfall it changed nothing. the trail effect lingers too long and again is just red particles"), and the 16:42
recording showed what the pack's mesh really is: a vertical red curtain (the strip systems and ring sheets) and a
vertical black sheet standing on edge for ~2 s (`XTrailComplete`, 1181 units long, z -202..290). The red swirl around
struck enemies was NOT the 000816 override failing (the deployed plugin carries it, ticked, after the pack): the VFX
spell 00083D is cast at each target from the player's instant caster, and the mesh's sheets drawn around the enemy read
as a swirl. New direction, the curator's words: "instead of this single red and black trail, it creates a branching
fissure of molten fire cracks on the ground, use smoke and fire effects", "at least 3 branching fissures that fork and
crack on the floor", "3 forking cracks in a cone forward from the player, on the ground, with the cracks emitting fire
and smoke", "with Dark orange Fire glowing from the cracks"; reference: Path of Exile 2's branching fissures (orange fire
lines across the ground, flames licking up along them, soot). And the hit: "the on hit effect is burning fire Damage over
time instead of red illusion swirls, on top of heavensfalls actual hit damage".

`tools/06-build-heavenfall-fissure.py` (writes both mods; needs `.build/` from tools/01):

* Our own mesh `meshes\Zenderal\Rage\HeavenfallFissure.nif`, built from the pack's pristine mesh with its block
  indices kept (no reference remap): the two XTrail BSTriShapes get new geometry - flat ribbons on the ground, three
  root fissures from the origin (straight ahead and +-34 degrees, 430 / 340 units), each forking at 38% and 66% (the
  side roots' first fork outward), every fork forking once more; jagged 24-unit steps, width 18 tapering to 3, the
  last 28% of every crack fading by vertex alpha. `XTrailComplete:0` = the core (normal blend, our generated
  `textures\zenderal
ageissure.dds`: black sooty rims, dark red walls, a dark orange molten centre with brighter
  drops; base scale 1.6 so the melt blooms), `XTrailComplete:1` = the glow (additive, vanilla `fxcrackstile.dds` tiled
  along a 3.2x wider ribbon, dark orange, vertex alpha 1 on the spine / 0 at the edges: hairline cracks splaying off).
  Their alpha controllers rewritten (`set_float_keys`): core in over 0.12 s, full until 1.6 s before the end, cooled out
  by the end; glow dies 0.8 s earlier.
* The pack's particle systems re-aimed with NiPSysMeshEmitters emitting from the core ribbon's face surface, velocity
  straight up (type 2, axis z; block rewritten in place, `type_idx` switched): Vapor -> flames (`fxfireatlas02`, 4x2
  sub-frames: NiPSysData's sub-texture offsets rewritten to the grid, `(u0, u1, v0, v1)` each; BSPSysSubTexModifier
  random start frame), Sparks -> embers, DarkParticles -> smoke (`smokeparticles01` 4x4, one random puff each, normal
  blend, near-black, growing 0.5 -> 1.7), Demi -> the slam flash in orange at the origin. Palette flags cleared on all of
  them (colour = texture x tint). Emitter stop times from the NiPSysEmitterCtlr's visibility NiBoolData (the ref sits
  at offset 34, after the modifier-name string index).
* Detached: WhispBase, DarkFlashes, both strip systems, the whole Claw01 sweep (the Wave rings, BoneTip, the emitter
  node), Flashes, Flashes_Worldspace, Feathers. `AttachLight` moved to the root over the slam point (the pack's own
  orange light 00086B stays on the projectile). BSOrderedNode children = ribbons, smoke, flames, embers, flash, light.
* Records, in `Zenderal - Rage Effects.esp` (tools/02): projectile 00087E -> our mesh, Speed 1 / Range 4 (= `LIFE`
  4 s: the Cone from the player's instant caster at the target sits at the launch point for Range / Speed seconds),
  bounds widened; DoT 000816 -> Burning: FireFXShader 01B212, MagicDamageFire keyword, ResistFire, the firebolt impact,
  no HitEffectArt, name/description say fire. Damage unchanged (80 hit + 4/s for 10 s).
* OPEN: the ground height. The projectile's origin is the player's instant caster, somewhere on the body; the old
  sheets reached 140-200 units below it. `GROUND_Z` = -105 is a guess: if the cracks float or sink, change it. The
  projectile is aimed at the target, so up close (steep aim) the plane tilts with it. `--preview` writes a top-down
  layout PNG.

**First test (17:03) crashed** at `SkyrimSE.exe+0FB39D3` in the NiPSysMeshEmitter reading `ZenFissureCore`'s
triangle list from a null pointer: a BSTriShape used as an emitter mesh must carry the CPU-side copy of its geometry
after the triangles (`Particle Data Size` in 16-bit words, then positions and normals as half floats and the
triangles; the pack's own `pStripEmitter03:0` has it, `nifse.write_trishape` writes 0). `particle_data()` appends it
to the core shape since. **Second test (17:06 recording, one screenshot):** a thin dotted V of two cracks about 2 m
long and a white smoke ball round the player, no fire - "compare the range of heavens fall's previous effects", "the
crack / fissures should span out at least 10 meters in front of the player", plus an illustration (a figure hammering
the ground, fire and lava bursting up in front). The core texture's molten centre was 8.5% of the ribbon (a dotted
hairline) and the glow was fxcrackstile's hairlines; the particles came out at the origin only. Build 3 (17:10):
roots 1150 / 900 / 900 units (the pack's trail ran 1181), 48-unit steps, width 64 tapering, texture tiled every 150
units with the melt 26% + bright walls (orange-yellow centre), base scale 2.2; glow = generated `fissureglow.dds`
(a soft orange band, 3x the crack's width); the emitters now take a HIDDEN twin shape `ZenFissureEmitter`
(av flags 0x8000F, no shader, the particle data) and emit along its normals (velocity type 0, the pack's own setting);
smoke grey instead of near-black (invisible at night); light node 350 units out; projectile bounds +-700 x 1200.
Unverified in game.

## Dark Deluge: dark blood swirl, fire pillar (2026-12-08, 17:30)

The curator, from two screenshots: "1) the blood swirl I like this but: needs to be much darker blood with some
contrasting dark blood colors 2) the pillar effect currently a solid color of red blood, change this to fire with
contrasting darker tones". `tools/03`'s `LOOK` table gives a mesh its own palette in place of Glorious Gradients':

* `DarkWarriorPierceHazardCastProj.nif` (the swirl): `graddarkblood(02).dds`, the `DARK_BLOOD_RAMP` along U - near
  black at 0, a dark crimson peak at 0.58, back down to very dark at 0.78, dark blood at 1 (the contrast), still on the
  blood textures, lit, scale 4.
* `DarkWarriorPierceHazard.nif` (the pillar): `gradfire(02).dds`, the `FIRE_RAMP` - black, dark red, orange, yellow-
  white - on the PACK's own textures (`keep_src`: its flames, vapour, cloud and sparks are fire shapes already), emissive
  (no EffectLighting / ExternalEmittance), scale 2, normal blend kept so the dark tones draw (additive cannot).

The palettes are 512x128 like the originals, every row the same, RGB pre-divided by the scale, the ALPHA channel copied
from the palette they replace (`gradblood` for drops / mist, `gradblood02` for streams / spatter: the palette-alpha
lookups keep working). `write_look_palettes` decodes the winning Glorious Gradients copies (`winning_file`, Ultra
profile) through texconv. Written to both mods. Unverified in game.

## Evening 2026-12-08: Heavenfall reverted, Dark Deluge splatters, no pillar

The curator after testing both: "both are bad. Revert Heavensfall back to how it was before todays tinkering. For Dark
Deluge remove the large column of fire in favor of just triggering blood splatters from enemies. and still theres a Red
illusion swirl effect on hit enemies which has gone unchanged the entire time".

* **Heavenfall** = the recolour as committed before today (commit `3c8e9e93`'s tools/01, kept verbatim as
  `tools/00-build-rage-recolor-orig.py`): `tools/07-revert-heavenfall.py` runs it, keeps that mesh + the `gradientz`
  palettes, runs 01 -> 03 (03 now skips Heavenfall, `REVERTED`), writes the kept mesh and palettes into both mods and
  deletes the fissure files. **Run 07, not 01 -> 03.** The Rage JSON's Heavenfall action casts `000835` + `00083D`
  again, no `explosion` (the DLL's explosion field stays, unused). tools/02 no longer overrides the projectile `00087E`
  or writes `ZP_HeavenfallFissureExp 000800`; tools/06 and its `.build` notes stay as a record (the fissure was never
  accepted).
* **The red swirl on hit enemies** is the pack's HitEffectArt: Heavenfall's DoT `000816` carries IllusionNegFXBody01
  `074795`, Dark Deluge's `000829` SoulTrapTargetEffects `0506D6` (red under Glorious Gradients). Both overrides now
  drop the art and play Enderal's `_00E_BloodyFXShader 144758` as the hit shader (blood splatter on the struck enemy),
  nothing else of the records changed (Heavenfall's Burning rework went with the revert).
* **Dark Deluge's pillar** (hazard `000881`, placed by the VFX explosion `00088F`): the explosion overridden verbatim
  minus its PlacedObject; its sound stays. The swirl mesh keeps the 17:30 dark-blood palette; the pillar mesh's fire
  look (`LOOK`) is now unused in game.

Deployed into Patch Collection and the standalone mod at 17:39 (game closed). Unverified in game.

## 17:50: every blood shape on the dark-blood ramp (the curator's reference)

The curator, with a screenshot of the game's own hanging blood drips in front of a wolf: "you see this color blood and
its contrast? I want the blood effects to look like this. do not change Shadowbringer this one is good now." Bloodletter's
X had been pure red: row 0 of Glorious Gradients' palette times the base scale 4 clips to (1, 0, 0). `DEFAULT_LOOK` now
puts every blood() mesh (Bloodletter, Shadow Carve, Soulrender, both spikes, Dark Deluge's swirl) on `graddarkblood(02)`
with `DARK_BLOOD_RAMP` tuned to the reference: near black at the low end, dark crimson body, a dip, then brighter glossy
red highlights at the top (0.85, 0.18, 0.12 displayed). Shadowbringer and Heavenfall come from tools/01 and are untouched.
Rebuilt through tools/07 at 17:52 (meshes + palettes, fine with the game running). Unverified in game.

## 18:00: Heavenfall as blood too

"now do the same with Heavensfall make it blood effects, using the same color / blood contrast". Heavenfall now goes
through blood() with `DEFAULT_LOOK` (`VIA_BLOOD` in tools/03): its X trail, rings, wave front, whisp base and strips as
dark-blood streams / spatter, sparks and dark particles as drops, all on `graddarkblood(02)`; flares, flashes, Demi and
the feathers detached. The pack's own X trail SHAPE is kept (the swoosh crescents are skipped for it: those builds were
rejected earlier today). The revert (tools/00) stays on disk, unused; tools/07 now just runs 01 -> 03 and removes the
fissure files. Rebuilt 18:02. Unverified in game.

18:10, "Heavensfall leaves these lingering black trails, I don't want these" (screenshot: long dark sheets standing in
the air after the cast): the two `XTrailComplete` sheets (1181 units long, faded by an EmissiveMultiple controller that
means nothing under the palette blood shader) are detached for Heavenfall (`DETACH_IN`). Rings, wave front, whisp base,
strips, sparks and dark particles stay. Rebuilt and deployed. Unverified in game.

## 18:05: the swirl's real cause, and Bloodletter as one stroke per strafe direction

**Why the red swirl on Heavenfall's targets never changed** (curator 18:00, screenshot: "whatever you are changing
doesn't work"): `Zenderal - Unresolved References Cleanup.esp` loads LAST and carries its own copy of Heavenfall's DoT
`000816` (it dropped the unresolved Dragonborn hit shader and kept everything else, HitEffectArt `074795` included),
so every override of ours in `Zenderal - Rage Effects.esp` (load order 454 of 507) lost to it. Fixed by hand in that
plugin's YAML (the art dropped, `HitShader: 144758:Skyrim.esm` as ours), rebuilt and deployed: the next regeneration of
the cleanup plugin (tools 00a -> 00b -> 01) reads the winner, which is now our record, and keeps it. Dark Deluge's
`000829` / `00088F` were not in the cleanup plugin.

**Bloodletter** (curator 18:20, screenshot: the X with "a bright red slodge in the middle"): "remove it, just keep
one of the slashes of Blood, depending on which way you are strafing".
* The mesh's four `SlashGeometry` sheets are two mirrored pairs: 0 + 2 are one diagonal (long axis (0.91, 0, -0.41) in
  projectile space: high on the left, low on the right, seen from behind), 1 + 3 the other. The centre "sludge" is the
  `Sparkle01B` drop particles (`pStrips01` was already off). tools/03 `VARIANTS` writes `DarkWarriorSlashProj_Left.nif`
  (sheets 1 + 3) and `_Right.nif` (0 + 2), each without the particles, next to the base mesh in both mods.
* tools/02 copies the pack's VFX chain twice under our IDs: projectiles `000800` / `000801` (the one-stroke meshes),
  effects `000802` / `000803`, spells `000804` / `000805` (`ZP_BloodletterVFX_Left` / `_Right`).
* Rage DLL **1.17.0**: a power attack start records the strafe side (`g_paSide`: DMK cycle 7 = left, 3 = right, the
  diagonals 6/8 left and 2/4 right, else the stick's x past the dead zone); an action's `spellsLeft` / `spellsRight`
  (strings = the pack's IDs, objects = `{ "plugin", "id" }`) are cast after its `spells` for that side, the right set
  when the side is unknown. Bloodletter's JSON: `spells` = damage + fake absorb, `spellsLeft` 000804, `spellsRight`
  000805; the pack's X VFX `00083F` is no longer cast. The first guess read backwards in play (curator 19:30): strafing LEFT now casts 000805
  (the `_Right` mesh, sheets 0 + 2) and strafing right 000804 (the `_Left` mesh); the mesh names are the pair they keep, not the side.
Deployed (DLL, JSON, both plugins, meshes) into Patch Collection at 18:03 with the game closed. Unverified in game.

18:30, "blood letter still has this second effect ... remove this brighter Red middle splash" (the Rage log shows DLL
1.17.0 casting the Right stroke, so the starburst was in the one-stroke mesh itself): each diagonal's two sheets
scroll `bloodstreams01` in opposite directions (UV scale y 3 / -2), and where they overlap the streaks cross into a
starburst of bright needles. One sheet per stroke now (`VARIANTS`: Right = SlashGeometry:0, Left = SlashGeometry:1).
Meshes rebuilt and deployed 18:09. Unverified in game.

18:40, "Heavens fall darken the blood more and change the opacity to 75% on the larger swirls": Heavenfall gets its own
palette `gradheavenfallblood(02)` = the dark-blood ramp at 0.6 (`HEAVENFALL_LOOK`), and its four large sheets (the two
`WaveComplete` rings, `WaveFront:1`, `WhispBase:0`) a base-colour alpha of 0.75 (`SHAPE_ALPHA`, applied before the
palette-alpha lookups, which read the computed alpha). Sparks, dark particles and strips unchanged. Rebuilt 18:11.
Unverified in game.
18:50, screenshot of "the large swirls": the long ribbons across the screen are the `pStrips01` strip particles; those
get the 0.75 base alpha too. Rebuilt and deployed.

19:00, screenshot: Heavenfall's big sheets drew as SOLID RED RECTANGLES. Cause: a palette-alpha shape (streams /
spatter) samples its alpha from the palette at (texture alpha, computed alpha); base alpha 0.75 moved the lookup from
row 127 (alpha ~0 across most of the row) to row 96, which is nearly opaque. Palette-alpha shapes now keep base alpha 1
and take a copy of the palette with its alpha channel scaled (`gradheavenfallblood02_a75.dds`, written by
`write_look_palettes` for every factor in `SHAPE_ALPHA`); only shapes without palette alpha take the base alpha. Rule
for later: **never change a palette-alpha shape's base alpha; scale the palette's alpha instead.** Rebuilt 18:20.
Unverified in game.

## 19:15: the needle starburst was Soulrender, and the pillar came through the impact

Two corrections from the curator's screenshots ("you did NOT remove this bright red effect"; "I was not using
Heavensfall"):
* **The starburst of bright needles at the target of a side power attack is Soulrender's VFX**, not Bloodletter's:
  both actions fire on every side power attack (Rage log 18:14:46, the two lines a millisecond apart), and
  `DarkWarriorFlashProj.nif` (Soulrender's `bcut01` spatter sheets + `bcut01b` + `Sparkle01B` drops) renders as a dense
  burst of streaks (tools/04 render of the deployed meshes: the one-stroke Bloodletter meshes are a single clean arc).
  Soulrender's VFX spell `00083E` is out of its action in the Rage JSON; its damage + drain (`000833`, `00158B`) stay.
  "Keep the slash" = Bloodletter's one stroke.
* **The solid red quads were Dark Deluge's pillar, still placed**: its impact `000894` (impact set `000897`) spawns
  hazard `000881` as well as the explosion; with the pillar mesh on the fire LOOK (`keep_src` + palette alpha on the
  pack's own `darkswirls` sheets) it drew as opaque rectangles. tools/02 now overrides the HAZARD on `Effects\FXEmptyObject.nif`,
  so every spawn path shows nothing. (The 19:00 Heavenfall `_a75` change stays: it is right for Heavenfall anyway.)
Deployed (JSON + plugin) at 18:20 with the game closed. Unverified in game.

## 19:40: Soulrender = a brief dark-blood soul trap; Heavenfall's sound

Curator: "as for Soulrender, use the soultrap effect (similar to Whisper axe) but instead of purple make it the dark
blood textures"; "have the effect only happen briefly"; and `MA_SBProductions_MedievalSwordSlashes_Sword4.wav` as
Heavenfall's sound.

* `tools/08-build-soulrender-soultrap.py`: vanilla's two soul trap meshes from `Skyrim - Meshes1.bsa`
  (`Magic\SoulTrapTargetEffects.nif`: light rays, glow and dark wisps round the body; `Magic\SoulTrapTargetPointFX.nif`:
  the strip stream to the caster that Whisper plays) through tools/03's blood() with the dark-blood ramp, written as
  `meshes\Zenderal\Rage\SoulrenderSoul.nif` / `SoulrenderStream.nif` into both mods.
* tools/02: art records `000806` (soul) / `000807` (stream) on those meshes, and `000808` = SoulTrapFXShader `0506D7`
  with its violet colour keys turned dark blood and both dest blends `SourceInvertedAlpha` (Spriggit's name for
  inverse source alpha; `InverseSourceAlpha` is refused).
* Rage DLL **1.18.0**: an action's `targetArts` (`{plugin, id, duration, facePlayer}`) and `targetShaders`
  (`{plugin, id, duration}`) are applied on the struck enemy with `ApplyArtObject` / `ApplyEffectShader` for that many
  seconds (nothing on a whiff). Soulrender: the soul art 1.2 s, the stream 1.0 s facing the player, the shader 1.2 s.
  No magic effect record carries them, so nothing lingers past the duration.
* tools/05: Heavenfall's `darkwarriorbeamslashproj_upgraded.wav` is now Sword4 (was Sword8); 2.88 s against the
  original's 2.93.
Deployed (DLL, JSON, plugin, meshes, wav) into Patch Collection at 18:34 with the game closed. Unverified in game.

19:55, "revert that soul render change that doesn't look good": Soulrender's `targetArts` / `targetShaders` are out of
the Rage JSON again, so a side power attack shows Bloodletter's stroke only. The soul-trap records (000806-000808),
tools/08 and its two meshes stay in place unused, as do the DLL's `targetArts` / `targetShaders` fields.

20:00, Sword9 for Soulrender (tools/05, was Sword10). The pack played Soulrender's sound from its VFX projectile 00087D,
which is no longer cast, so tools/02 now overrides the damage projectile `000879` with that sound descriptor (`0008A5`),
verbatim otherwise. Rebuilt and deployed (plugin + wav). Unverified in game.

20:05, "can we just recolor the soultrap effect to a dark red opacity 50%" (for Soulrender): tools/08 rewritten as a
RECOLOUR, not a re-skin: vanilla's two soul trap meshes keep their textures, blends and animation; every effect shader's
palette is our `gradsoulred(02).dds` (the winning GradVioBright / GradSoulTrap01 with the RGB replaced by a dark-red
ramp along U and the alpha channel halved, base scale 1), and a shape that does not read alpha from the palette gets
base alpha x0.5 (the stream). Shader 000808's particle colour-key alphas and full-alpha ratios halved too. The
`targetArts` / `targetShaders` entries are back in Soulrender's JSON (1.2 / 1.0 / 1.2 s). Deployed 18:41 (plugin, JSON,
meshes, palettes), game closed. Unverified in game.

20:15, `MA_Negativist_GoryKnifeImpacts_1.wav` "also" on Heavenfall's trigger: the pack's second-layer descriptor
`_CDW_DarkWarriorBeamSlashProj_Upgraded_LayerB_SFX 0008A4` names a file the BSA does not ship and no record plays it, so
tools/02 overrides Heavenfall's damage projectile `000878` with that descriptor as its Sound (the VFX projectile keeps the
Sword4 slash) and tools/05 writes the gory clip at the descriptor's path (`MAP` takes a full clip name; with no original
to match it is written at full scale). Deployed (plugin + wav) 18:45. Unverified in game.

20:35, Shadow Carve's "visual red squares" (curator's screenshot: 300-unit flat red quads with dark blotches round the
player): its `ShadowVapor` particle system carries a `BSPSysSubTexModifier` (frames 20-30 of an 8x8 sheet), which showed
each particle one CELL of the texture. That fits `magicwisps01` (a sprite sheet) but the mist recipe put the FS blood
mist `fxbloodsub.dds` there, a single 256x256 blob, so a cell of its middle is alpha 1 to its edges: a solid square
coloured through the palette. tools/03 `blood()` now drops the sub-texture modifier from a mist particle system whose
texture changed (`sub-texture modifier dropped` in its log); the whole blob draws per particle. The only mist-class shape in
the current build is this one (the Dark Deluge hazard runs the fire look with its own textures). Rebuilt with 03 alone
(01's output unchanged), both mods, 20:40. Unverified in game.

19:30, "shadowcarve still does red squares" (game restarted after the sub-texture fix, so that was not the cause, or not
the whole cause). The mist class had never worked in game anywhere (Shadowbringer's, Heavenfall's and Bloodletter's
clouds are detached; the Dark Deluge pillar's mist sheets drew as rectangles too, and were emptied). So the mist
particle system is now drawn **exactly as Enderal draws `fxbloodsub.dds` itself** (`FS_MIST_*` in tools/03, read from
`abnormalitybloodexplosion.nif` WideMesh01:0): no palette, Use_Falloff + Vertex_Alpha + External_Emittance, EffectLighting,
additive blend (`0x100D`: src alpha / one), base (0.29, 0.14, 0.17) x3, FS's falloff and soft depth 40. Additive cannot
draw a square (dark = invisible); the look is the gore burst's dark-red haze (Sting's Blood Boil shows it in game). The
sub-texture modifier stays dropped. ShadowVapor is the only mist particle in the build. Rebuilt with 03, both mods,
19:35. Unverified in game. If it still squares, detach ShadowVapor (Shadowbringer's recipe does) and Shadow Carve keeps its
strips and drops.

19:41 recording ("you still haven't stopped this red square effect"): the frames show the squares are NOT the mist (that
is the soft full-screen red of the first frames, the 19:03 build's normal-blend mist; the 19:27 additive build had not
been loaded) but Shadow Carve's two STRIP systems (`pStripsHitEffects01/01B`): translucent pink sheets with the blood
streaks on them. Cause (from Bottled Shaders' `Effect.hlsl`): with GreyscaleToPaletteAlpha the alpha is the palette's
alpha at (texture alpha, computed alpha); a long thin strip samples `bloodstreams01` at a LOW MIP, where the texture's
alpha is its average (~21/255) over the whole strip, and Glorious Gradients' alpha ramp (our palettes copy it) already
gives 10-20% at that column: a uniform fill. Fix: `dead_zone` in tools/03 - every look palette's alpha is 0 below
texture alpha 0.25 (`ALPHA_DEAD`), the original ramp resampled over the rest; magnified sheets (Bloodletter's strokes)
keep their streaks, minified strips go clear. Shadowbringer's recipe palettes untouched. Rebuilt with 03, both mods,
19:50. Unverified in game (needs a restart: meshes and textures are cached for the session). Fallback: detach the two
strip systems (`DETACH_IN`).

19:56 recording, after a restart with the dead-zone palettes and the additive mist: the squares are still there, with
the streaks gone from them and the whole scene tinted red. The quads are screen-aligned and slightly rotated (ShadowVapor's
`NiPSysRotationModifier`); strips are world-oriented ribbons. So the squares were ShadowVapor's sprites all along, and
neither blend mode nor any alpha change touched the fill (cause still open: a particle sprite on `fxbloodsub.dds` fills
its quad while FS's sheets on the same texture do not). **ShadowVapor is detached** (`DETACH_IN`, 20:00), as Shadowbringer's
is; Shadow Carve keeps its two blood strips and its drops. The `dead_zone` palettes and the `FS_MIST_*` setup stay (the
mist setup is now unused). Rebuilt with 03, both mods. Unverified in game.
