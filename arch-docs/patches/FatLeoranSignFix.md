# Fat Leoran Sign Fix — `Zenderal - Fat Leoran Sign Fix.esp`

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Fat Leoran Sign Fix.esp` + mesh + texture (not committed), in Patch Collection
- **Block:** `0x800`

The Fat Leoran's sign in Ark's Nobles' Quarter showed Skyrim's Bee and Barb (2026-12-27): **a texture swap goes by the part's number, not its name**, and SMIM's mesh has the beam where Skyrim's has the board; PG Patcher keeps the mistake. **Owns** MSTT `152935`: our byte-for-byte copy of SMIM's mesh, swap on the right part, SureAI's own artwork (ETATU's 4K one bleaches the frame without its shader). **Load after `PG_1.esp`**; mesh folder in PGPatcher's blocklist. `tools/00` + `00b` compare every texture swap in the list with stock Enderal: ore veins, blue carpets, campfires and stream ends were wrong too: fixed by [`TextureSwapFixes`](TextureSwapFixes.md). Generated. Unverified in game

- **Ships:** the plugin (ESL, one TXST `0x800`), `meshes/Zenderal/Signs/FatLeoranSign.nif`,
  `textures/Zenderal/Signs/fatleoransign.dds` (mesh and texture written by `tools/01`, not committed). In Patch Collection.
- **Owns** MSTT `152935` `_00E_CapitalCity_Sign_FatLeoranInn` (one sign, cell `CapitalCityUpperCity00`).
- **Load after `PG_1.esp`.** Installed 2026-12-27. **Unverified in game.** The curator still saw the Bee and Barb sign that
  night: the plugin was unticked in Ultra, so the fix never loaded. MO2 had also put it **before** `PG_1.esp`, whose own
  copy of `152935` would have beaten it even when ticked (load order and records read from the profile). **Ticked after
  `PG_1.esp` in Ultra 2026-12-28**; it now has the last word on `152935`.

## Why

Curator, 2026-12-27: *"the Noble Quarter Tavern has a hanging sign for the "the bee and bard" which is a Skyrim thing.
why?"*

SureAI built The Fat Leoran's sign from Skyrim's Bee and Barb mesh plus a texture swap (`AlternateTextures`):
part 0, `SignBanneredMare:8` (the painted board) gets TXST `152934`. **The engine goes by the part's number, not its
name.** SMIM's mesh wins and lists its parts frame, board, metal, so part 0 is the wooden beam: the beam got the Fat
Leoran artwork and the board kept Skyrim's. PG Patcher then copied the mesh and renumbered the swap for its own part
order, still onto the beam (`PG_1.esp`: `_pgpatcher_dups\1\...`, index 2), so rerunning it changes nothing.

## Fix

- The record points at our own copy of SMIM's mesh, **byte for byte**, with the swap on the board's number there (1).
  SMIM's author (Brumbek, Nexus 659) allows its assets in any mod and any compatibility patch.
- The swap goes to our own texture set: SureAI's diffuse out of `E - Textures2.bsa` under our own path, ETATU's normal.
  **Not SureAI's TXST:** ETATU's 4K `fatleoransign.dds` wins that path and paints the frame as pale bare metal for a
  Complex Material shader (ETATU's own sign mesh has one, SMIM's does not), so the frame came out bleached in a render.
- `*\zenderal\signs\*` is in PG Patcher's blocklist: it reorders parts, and our record would then name the wrong one.

The plain Bee and Barb sign `0EA62B` at Riverville's Honey Farm (cell `001EA3`) is SureAI's own choice and stays.

## The same fault elsewhere (checked 2026-12-27)

`tools/00-scan-texture-swaps.py` compares every winning record's swaps with the loose mesh that wins; alone it overcounts
(694 swaps). `tools/00b-compare-with-stock.py` then compares each part's look in **stock Enderal** with its look in the
list: 135 of SureAI's own swaps name one part and number another in the stock game too (palace stairs, Ryneus' butterflies,
some ancient ruins), so that is how those look and they are left alone. The numbering is right: name and number agree on
4,277 stock swaps. Both sides of the common ones were rendered; **nothing was looked at in game.**

**Fixed the same day by [`TextureSwapFixes`](TextureSwapFixes.md)** (needs its PG Patcher run):

| What | Placed | What you see | Cause |
|---|---|---|---|
| Ore veins (535 records, 95 of them placed) | 466 | grey mine floor round the vein instead of snow, pebbles, sand...; loose stones on corundum and silver veins take the ground texture | SRP Enderal - Dungeons (2K)'s ore meshes list their ENB glow parts first (49 of its 65: glow first, the rest in stock order) |
| Blue carpets `0F9340` | 43 | a red runner with one blue square | RUGNAROK cut the carpet into 8 parts, the record swaps one: all 8 need the swap |
| Campfires on snow, rock, sand (`campfire01land*`, `giantcampfire01*`) | 42 | the ground under the fire looks like cracked charcoal | the campfire mesh's parts are in another order |
| Stream ends, creeks (`tundrastreamtransition01`, `fxcreekflatlong01`) | 156 | brown river bed instead of the ground around it; milder | Water for ENB's 10 extra foam parts; the creek mesh's order |
| Ice hammer lying in `MaxNordwindgebirgeL4` `1311F4` (uses the first-person mesh) | 1 | plain steel instead of ice | Pretty Enderal Armory's part order |

**Left alone:** Skyrim 3D Furniture's crates (its author put dummy parts `FAKE1`/`FAKE2` first to catch these swaps: the
weathered crates show his own wood on purpose; the 3 Sweetwater Company crates lose their logo), Ark's double doors (the
wrong part looks the same), the whispertree stumps (6), pull chains (3), the wishing well (1), snow logs and palm logs
whose meshes are built differently. The white stag, desert pus beetle and Aisolon queen skins come out scrambled or purple
on the replaced meshes, but no NPC or race in the list wears them.

A lasting fix has to sit under PG Patcher (which copies the numbers into `PG_1.esp`) and needs a PG Patcher run after it.
`TextureSwapFixes` does.
