# WaterfallMistEdgeFix

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** 15 generated meshes, MO2 mod `Zenderal - Waterfall Mist Edge Fix` (not committed)
- **Block:** none

Mist at the foot of many waterfalls drew as hard-edged rectangles (curator 2026-12-11): Water for ENB - Particle Waterfalls (ticked again in Ultra 2026-12-11, off in co-op) clears the effect shader's Vertex_Alpha flag (SLSF1 `0x8`) on 45 mist/foam/ripple cards whose edge vertices carry alpha 0; the game's own copies keep it. Round 1 (`tools/01`: only that bit set back) changed nothing in game. **Round 2 (`tools/02`, current): the game's own copies of the 37 `meshes\effects` waterfall/rapids/splash meshes Water for ENB ships** (its 6 extra names left out), so the particle waterfalls are off while it stays ticked; the mod is at the top of Ultra's priority, so it also beats Particle Patch (square sprites) and PG Patcher Output. Own mod, not Patch Collection (co-op has no Water for ENB): ticked only in Ultra; Wabbajack Include rule. Unverified in game

- **Source:** `src/WaterfallMistEdgeFix/tools/02-game-waterfall-meshes.py` (round 2, current; `--check`).
  `tools/01` is round 1, kept for the record: do not run it over round 2.
- **Ships:** the game's own copies of 37 `meshes\effects\*.nif` (waterfall bodies, skirts, mist, rapids, splashes)
  in the MO2 mod **Zenderal - Waterfall Mist Edge Fix** (not committed), top priority in Ultra.
  Wabbajack Include rule added 2026-12-11.
- **FormID block:** none (no plugin).

## The report

Curator, 2026-12-11, two screenshots: at the foot of many waterfalls the mist drew as flat, straight-edged rectangles
(a whole sheet the width of the falls). With *Water for ENB - Particle Waterfalls* unticked, the mist at the foot
of a tall waterfall became overlapping square sprites instead (Particle Patch's copies win then).

## Cause

**Water for ENB - Particle Waterfalls** (Nexus 37061, f1.09, meshes only) replaces 43 waterfall, rapids and splash
meshes. On 45 of their mist, foam and ripple cards it clears the effect shader's **Vertex_Alpha** flag (SLSF1 bit 3,
`0x8`). Those cards are flat planes whose edge vertices carry alpha 0 (every one checked: vertex alpha min 0); the
flag is what fades the card out towards its edges. Without it each card draws as a hard-edged rectangle. Enderal's
and Skyrim's own copies of the same shapes all keep the flag (`fxwaterfallskirttallfront`'s `newFog`, the
~1200 x 3300-unit base mist of the tall waterfall: Enderal `e0000078`, Water for ENB `e0000050`).

The mod was ticked in Ultra until mid-November, unticked from about 2026-11-13 (profile backups of 11-13, 11-15,
11-16), and is ticked again in Ultra since 2026-12-11; the co-op profile still has it off.

Particle Patch's copies (the winners when Water for ENB is off) keep vertex alpha; they differ from the game's in
SLSF2 `0x800` on every effect, brighter base mist puffs (`PCloudSmoke*` emissive 2.0 against 0.85) and swapped
palettes. The square sprites were not traced further: with Water for ENB on, it wins those paths.

## The fix

For each mesh whose winner in Ultra is Water for ENB and which the game's archives also ship (E - Meshes.bsa first,
else Skyrim - Meshes0.bsa): every BSTriShape whose effect shader lacks `0x8`, whose vertex colours have an alpha
below 255 and whose same-named shape in the game's copy has the flag gets the flag back. One bit per shader is the
only change: the generator asserts the file round-trips and differs from the source in exactly that many bytes.
15 meshes, 40 shaders (shapes sharing a shader counted once). `fxrapidsringheavy1way.nif` has no game copy and is
left alone.

Its own MO2 mod, not Patch Collection: Patch Collection is ticked in co-op too, where Water for ENB is not, and would
put Water for ENB's meshes there by the back door. **Place it directly above Water for ENB (higher priority) and tick
it only where Water for ENB is ticked.** Rerun `tools/01` after a Water for ENB update.

## Round 1 changed nothing (2026-12-11)

The curator placed the mod (priority 2 in Ultra, ticked) and the rectangles were unchanged: under Bottled Shaders
the Vertex_Alpha flag is not what cuts these edges. The real cause stays unidentified.

## Round 2: the game's own meshes

`tools/02` puts the game's own copy (E - Update, E - Meshes, then Skyrim - Meshes0/1) of every
`meshes\effects\*.nif` Water for ENB ships into the same mod: 37 files. The 6 Water for ENB adds itself
(`fxwaterfallbodytall_t`, `...int`, `...norocks`, `fxwaterfallbodyslope_t`, `fxwaterfallthin2048x128_m`,
`fxrapidsringheavy1way`) have no game copy, and nothing names them (the mod has no plugin), so they are left out.
At the top of the priority list the mod also beats Particle Patch (whose copies made square sprites) and
PG Patcher Output's copies of `fxcreekflat*`, `fxrapidsrocks01` and `fxwaterfallthinsheet`. Water for ENB's other files
(Markarth waterfall architecture, wet rocks, DynDOLOD LOD) stay. In effect this turns the particle waterfalls off
while keeping the mod ticked.

## 2026-12-26: the player report's place, and what is ruled out

The Discord thread "waterfall lighting bug" (2026-12-09, a second player 12-12: "near the start of the game passed the
bridge after meeting jespar") shows thin falls from a rock arch with square and triangular sprites over the pool. The
place is most likely cell **`SonnenkuesteTempelschluchtFelsbogen 015D35`** (Vyn, block −1,0 / −4,0; found by scanning
the cells round the MQ01 campsite for effect refs): `FXWaterfallThin2048x512` ×4, `Thin128x128` ×4, `Thin256x128` ×3,
`FXWaterfallMistBlast` ×4, `FXWaterfallBodyTall` ×2, `SkirtSlopeNoMist` ×2, splashes, rapids. Every one of those
meshes is among round 2's 37. Test: `coc SonnenkuesteTempelschluchtFelsbogen`.

Static findings (nothing seen in game):

- **The reports predate round 2 reaching players.** Their release had Water for ENB unticked, so Particle Patch's
  copies won: the "square sprites" state. Particle Patch's `PCloudSmoke03` in `fxwaterfallmistblast` has emissive
  multiple 2.0 and lighting influence 255 against the game's 0.85 / 165; its splash `PCloud*` 255 against 165.
- **Textures are not the cause for the game's meshes.** Every texture and palette the 37 meshes name was compared
  between the game's archives and the Ultra/co-op winners (Water for ENB, Glorious Gradients, Particle Patch, Rally's
  Water Foam): palettes match the game's in alpha at every sampled row, and `FXfluidSub01.dds` (Water for ENB's wins in
  Ultra: a different, sharper splash atlas, same 4×2 layout) has clean cell borders (alpha mean ≤ 0.1/255).
- **PG Patcher Output outranks this mod** (modlist line 35 against 38), so for `fxcreekflatlarge`,
  `fxcreekflatlong01`, `fxrapidsrocks01`, `fxwaterfallthinsheet` PG's 2026-11-29 copies win, not the game's (the claim
  above is wrong for those four). They are not Water for ENB's (shape counts differ).
- **The co-op profile has no line for this mod**: there Particle Patch's copies still win until the profile is
  rebuilt from Ultra.
- `tools/02 --check`: all 37 deployed files still equal the game's.

If the squares are still there at that pool with round 2 on, the meshes and textures are the game's own and the cause
is in Bottled Shaders' `Effect.hlsl` path: click a square in the console for its base ID and take a screenshot.

## Status

Round 2 deployed 2026-12-11. Unverified in game. If the rectangles survive round 2, they are not from these meshes:
`prid` on the sheet in game names its base object.
Supersedes [`EnderalWaterfallMeshes`](EnderalWaterfallMeshes.md) while Water for ENB is ticked.
