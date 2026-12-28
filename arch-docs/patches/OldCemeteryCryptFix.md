# OldCemeteryCryptFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Old Cemetery Crypt Fix.esp`
- **Block:** none

Old Cemetery house `016A98` back on `SStyrrsHouse 037F05`: ETATU CM Fixes re-bases it onto `SStyrrsHouse ark`, a mesh no ETATU archive ships, so only the crypt door stood. Masters ETATU CM Fixes. Generated. Verified in game. **Since 2026-12-07 also disables all six decals on the prologue ship deck** (paper `0DB527`/`0DB528`, straw `0DB529`-`0DB52C`; worldspace `MQP02Ship 07731A`, persistent cell `07738B`): both kinds flickered (not frame gen), cause open, curator asked for them to go; the `0C6653` override from rounds 1-3 is dropped; unverified

- **Source:** `src/OldCemeteryCryptFix/` (generated: `tools/01-build-old-cemetery-crypt-fix.py`)
- **Ships:** `Zenderal - Old Cemetery Crypt Fix.esp` (ESL, HEDR 1.7)
- **FormID block:** none (one override)
- **Status:** built, round-trip clean; **verified in game 2026-10-19** (Ultra profile: the house is back behind the crypt door)

## The bug

Reported 2026-10-19 on Discord as "Old Cemetery Crypt Missing Texture". Outside the Old Cemetery Crypt
(interior `Friedhofsgruft 01CB58`) the door stands by itself on the paving with nothing around it.
The dead stone gargoyle there floated in mid-air.

The door is `01D188:Skyrim.esm` (`SHouseDoor02`, persistent, Vyn). Its building is the house shell
`016A98:Skyrim.esm` in exterior cell `Friedhof 001FF8` (grid −7,−6). Its base is `SStyrrsHouse 037F05`
and its scale is 1.09. The gargoyle was perched on that house's roof.

`Enderal TAT CM Fixes.esp` (ETATU - Complex Material Addon, Enderal Nexus 811, the "Save compatible"
plugin, 0.92a) overrides `016A98` and changes only its base, to its own static `0039C5`
`SStyrrsHouse ark`. That static's model is `Architecture\Solitude\SStyrrsHouse ark.nif`, and the mesh
is in no mod folder and no BSA of the install. "ETATU - CM Meshes" ships other `* ark.nif` variants
(`cwtower01 ark`, `sfarmhousesilo ark`), but not this one. A static whose mesh is missing renders
nothing and logs no error.

A binary scan of the `Ultra` profile found these overrides, in load order:

- `016A98`: only ETATU.
- Cell `001FF8`: FS, `GargoylesInEnderal.esp`, then ETATU.
- WRLD `Vyn`: ~80 plugins, won by `DynDOLOD.esp`.

The other ref there is the door frame `01D189` (`SDoorFrameExterior01`), placed pitched 90°. It is
not the cause: SRP Enderal - Architecture's mesh only adds parallax to Enderal's original
(`Skyrim - Meshes0.bsa`), and the geometry is identical.

Four more ETATU statics point at meshes that aren't installed. Three are DynDOLOD LOD
models (`0039C1`–`0039C4`) and one is the Silvercloud sign `074550`. None of those were traced.

## The fix

The script copies ETATU's override of `016A98` verbatim and sets `Base` back to `037F05:Skyrim.esm`.
ETATU's position, rotation, scale and VisibleWhenDistant flag stay as they are. The cell header, the
Vyn header and the block/sub-block scaffolding are also copied verbatim from ETATU, which is the last
overrider of the cell. Vyn's WRLD record is won by DynDOLOD.esp regardless.

Masters: Skyrim, Update, FS, `Enderal TAT CM Fixes.esp`. No record references ETATU; the master is
there only to force the patch to load after it. Place it after ETATU CM Fixes and before
`Occlusion.esp` / `DynDOLOD.esp`.

It is a plugin record, not save state, so the house should come back on an existing save the next
time the cell loads.

## Regenerating

Re-serialize `Enderal TAT CM Fixes.esp` → `reference/mods/ETATUCMFixes`, then run
`python src/OldCemeteryCryptFix/tools/01-build-old-cemetery-crypt-fix.py`. The script refuses to
build if ETATU's cell no longer holds exactly `016A98` on base `0039C5`. Retire the patch if ETATU
starts shipping the mesh or drops the re-base. Check 0.93.0 when the list updates it.

## Hay-cover decal without parallax (2026-12-07)

**Report (curator, video 2026-12-07):** on the prologue ship's deck (MQP02 SC5, the player knocked out
with the camera at floor level, Rocio talking), the straw on the floor flickered hard: consecutive
frames alternate between two straw patterns. Frame generation off: still flickers (curator).

**What is there:** four placed hay decals `_00E_DecalHayCover 0C6653` (refs `0DB529`–`0DB52C`, all at
z 346.33 in worldspace `MQP02Ship 07731A`), 116–160 units apart, so the 128–164-wide decals overlap.
Base Enderal's decal has no Parallax flag and ParallaxScale 1. **ETATU CM Fixes adds the Parallax flag
and raises ParallaxScale to 10** on this record (plus a Complex Material env mask and a black cubemap),
and does the same to all 29 Enderal decal texture sets it carries (moss covers, papers, floor cracks,
mud sticks, bounty crosses…). Nothing later in the list overrides `0C6653`.

**Fix:** this plugin (it already masters ETATU CM Fixes and loads right after it) carries ETATU's
`0C6653` minus the Parallax flag, ParallaxScale back to 1; ETATU's env mask and cubemap are kept.
Generated by the same `tools/01`, which refuses to build if ETATU's record no longer has exactly
those two values.

**Status:** deployed into Patch Collection 2026-12-07, unverified in game. The cause is inferred
(parallax ×10 on overlapping alpha-blended decals), not traced. If the straw still flickers, the
decals are not the cause and the next suspect is the ship mesh's own floor. If it stops, the other
28 ETATU parallax decals are the next to check wherever a flicker is seen near one.

### Round 2: two of the four decals disabled (same day)

**Test 1 (curator, video 12:55):** still flickers. The console pick on the flickering straw names the ship
(`_00E_MQP02RocioShip 07747A`, `ShipRosella02.nif`), and that mesh's 46 textures hold no straw (wood, rope,
sail, metal only): the straw on the deck is the four hay decals alone. The parallax theory is out.

**Second theory:** the decals overlap (refs 116-160 apart, each 128-164 wide), and two alpha-blended decals
on one surface drawn in an order that can change between frames show two straw patterns in turn - what the
frames show. **Fix:** `0DB52A` and `0DB52C` (each overlapping two others) disabled xEdit-style
(InitiallyDisabled, enable parent = player, opposite, z -30000) in the ship worldspace's persistent cell
`07738B`; `0DB52B` and `0DB529` stay, 280 units apart. Nothing else in the list edits worldspace `07731A`
(EDID scan of every plugin in `mods/`), so its header and the cell header are base Enderal's verbatim.
The parallax removal stays. Deployed into Patch Collection; unverified in game. If it still flickers, the
decals are drawn with nothing overlapping and the cause is in the renderer (DLSS upscaler on alpha-blended
decals is the next suspect).

### Round 3: the decal back to base Enderal; the four decals all on again (same day)

**Test 2 (curator):** still flickers with `0DB52A`/`0DB52C` disabled, so overlap alone is not it.
ETATU's Complex Material mask `DecalStrawPile_m.dds` (BC3, 1024²) carries a height map in its alpha (113-126 of
255, mean 118), and Complex Material reads that alpha as parallax with or without the decal's Parallax flag:
rounds 1 and 2 left the decal with parallax depth. **Fix:** `0C6653` = base Enderal's record verbatim (no env
mask, no cubemap, no Parallax flag, scale 1). ETATU's 4x normal map, a loose texture, still applies. The
round-2 disable is switched off in `tools/01` (`DISABLE_OVERLAPPING_DECALS = False`), so the deck keeps all
four decals as SureAI placed them. Unverified in game. If it still flickers, the decal is plain base Enderal
and the cause is the renderer (upscaler on an alpha-blended decal) or ETATU's 4x normal map.

### Round 4: the straw patch removed (same day)

**Test 3 (curator):** base Enderal's own decal record flickered too, so neither ETATU's parallax nor its
Complex Material mask is the cause. Curator: "can't you just remove that patch of straw?" All four deck
hay decals `0DB529`-`0DB52C` are disabled (xEdit-style, persistent cell `07738B` of `MQP02Ship 07731A`), and
the `0C6653` override is dropped (`OVERRIDE_HAY_DECAL = False`), so ETATU's record wins again everywhere else
the hay decal is placed. Cause left open: the renderer (upscaler on an alpha-blended decal) or ETATU's 4x
normal map. Unverified in game.

### Round 5: the paper decals, not the straw (same day)

Curator: "its not the straw thats flickering its some paper decal underneath". The deck's two
`_00E_DecalPapers1 06C765` decals `0DB527`/`0DB528` (z 364.43, 147 and 289 units from the execution marker;
ETATU CM Fixes also makes this decal parallax) are disabled the same way; the four straw decals are back as
SureAI placed them and nothing overrides `0C6653`. Deployed into Patch Collection, unverified in game.
Rounds 1-4 chased the wrong decal: the straw is what fills the frame, the flicker was the paper under it.

### Round 6: all six deck decals removed (same day)

Curator: the straw flickers too, remove it. All six decals on that deck (paper `0DB527`/`0DB528`, straw
`0DB529`-`0DB52C`) are disabled. Unverified in game.
