# RhalataMaskChinFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** generated meshes, MO2 mod `Zenderal - Rhalata Mask Chin Fix` (not committed)
- **Block:** none

The First Seer's chin clipped through his mask (Puffer 2026-11-20): Pretty Enderal Armory's face-only Rhalata Voice mask (`02E533`, all 4 meshes) sits closer than FS's hood; his facegen chin is 0.22 outside it. Copies with the mask bulged out locally (≤ 0.53 units) wherever any wearer's face skin (25 male + female facegens, MO2's winning copies) comes within 0.175 of it; only moved vertices' position floats rewritten. Outranks Pretty in Ultra + co-op; Wabbajack NoMatchInclude. Rerun `tools/01` after a Pretty or wearer facegen update. Generated. Unverified in game

- **Source:** `src/RhalataMaskChinFix/` (generated: `tools/01-build-rhalata-mask-chin-fix.py`)
- **Ships:** MO2 mod `Zenderal - Rhalata Mask Chin Fix`, four generated meshes, not committed (they are Pretty's
  work, built from the user's own install). No plugin, so no manifest entry. **Must outrank Pretty Enderal Armory in
  MO2** (in `modlist.txt` the line directly above `+Pretty Enderal Armory`, i.e. directly below it in MO2's left
  pane); placed so in Ultra and Ultra - Co-op (testing) on 2026-12-06. Wabbajack: `NoMatchInclude` in
  `Zenderal.compiler_settings`.
- **FormID block:** none
- **Status:** built and deployed 2026-12-06. Unverified in game.

## Why

Player report (Puffer, 2026-11-20): the First Seer's chin clips through his mask.

- The First Seer is `_00E_FS_SC_FirstSeer 01C914:FS` (WoodElfRace, Height 1.05). His outfit `01F124` carries the
  Rhalata Voice mask `_00E_FS_Rhalata_Voice_Mask 02E533` (Circlet + Ears), addon `02E532`:
  male `Enderal\ForgottenStories\Armor\Rhalata\Voice\Sithis Armour - Skull Mask_0/_1.nif`,
  female `...Female Mask 02_0/_1.nif`. No plugin in the list overrides the armor, the addon or him.
- **Pretty Enderal Armory replaces all four meshes** (the only enabled mod shipping that folder). FS's original is a
  hood with a mask (shape `Hood`); Pretty's is a face-only mask (shape `ruggedmask`, 3114 vertices) that sits closer
  to the face.
- Measured in head-bone space (each shape's skin-to-bone transform for `NPC Head`; y forward, z up), against the
  First Seer's own facegen (`facegeom\enderal - forgotten stories.esm\0001c914.nif` in `E - Meshes.bsa`; no mod
  ships a loose copy): his chin skin is 0.22 units **outside** Pretty's mask at (−1.1, 9.9, −4.2) and 0.11 at
  (−1.3, 9.5, −5.0). FS's own mask leaves it inside.
- The mask is in four FS outfits (`01F124`, `01C6EC`, `02E534`, `02E555`): 25 male and several female NPCs, and the
  player can temper it. Over all male wearers, 128 face points come within 0.175 of Pretty's mask or through it
  (chins, lips, nose tips), worst +0.224 (the First Seer); female wearers 20 points, worst +0.028.

## The fix

The generator copies Pretty's four meshes and moves the mask outward only where a wearer's face reaches it.

- **Wearers:** every NPC record in `reference/base/EnderalFS/Npcs` whose `DefaultOutfit` is one of the four outfits,
  split by the Female flag. Each facegen head is read from MO2's winning copy: a loose file in an enabled mod
  (Malphas' Blessing for Tharaël, Enderal NPC Overhaul for four guardians), otherwise Enderal's BSA.
- **What counts:** only shapes named `*Head*` (the skin), and only the front of the face (head-bone y > 5). Beards,
  hair, brows and the ears beside the mask stick out of any face mask and are not the clip. A point more than 1.0
  outside its nearest mask triangle is beside the mask's rim, not through it (`OUTSIDE_MAX`).
- **Score:** for each face point, the signed distance to the closest mask triangle whose interior it projects onto
  (outward = the vertex normals' side).
- **The bulge:** each point closer than `MARGIN/2` (0.175) to the outside needs its depth + `MARGIN` (0.35). Mask
  vertices take the largest need with a gaussian falloff (σ 0.7) from that point's closest spot. Only vertices
  facing the same way as that spot's triangle move, so an eye-hole rim beside it is left alone. The bulge is then
  spread to neighbours without lowering any vertex, and the loop repeats until every such point is `MARGIN/2` inside.
- **Result:** male 1217 of 3114 vertices move, at most 0.533. Female 828, at most 0.499. Every flagged point ends at
  least 0.19 inside.
- **Writing:** SSE stores a skinned BSTriShape's vertices in its `NiSkinPartition`'s global vertex buffer (40-byte
  vertices, full-float position at offset 0). Only the moved vertices' 12 position bytes are rewritten. The
  displacement is mapped back to shape space with the inverse of the skin-to-bone rotation and scale. Asserted:
  - the buffer matches PyNifly's vertices before the edit;
  - the file length is unchanged;
  - at most 12 bytes change per moved vertex;
  - no vertex moves more than 1.0.

  Normals are left as they are: the bulge is under half a unit.

## Upkeep

Rerun `python src/RhalataMaskChinFix/tools/01-build-rhalata-mask-chin-fix.py` after:

- a Pretty Enderal Armory update;
- a facegen change for a wearer (Malphas' Blessing, Enderal NPC Overhaul, a face mod);
- a change to the four outfits.

The generator refuses to read its own output as the source: it skips its own mod and asserts the mask comes from
Pretty. With `ZEN_DEBUG=1` it lists the worst points before and after.

## To verify in game

Find the First Seer (Forgotten Stories, the Rhalata questline) and look at his mask from the front and the side:
no chin through it. While there, check that no bulge shows at the mask's chin or nose.
