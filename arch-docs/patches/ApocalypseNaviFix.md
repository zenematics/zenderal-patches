# ApocalypseNaviFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** rebuilt Apocalypse `.esp` (hotfix)
- **Block:** none

Drops the `012FB4` NAVI that deleted a Forgotten Temple floor tile; retire once `enderal-mods` drops it. **A same-name copy that outranks Apocalypse - Enderal Patch: rerun its tool after every Apocalypse update, or it masks the update** (2.0 was masked until 2026-12-04, 2.1.0 on 2026-12-28; 2.1.0 still carries the NAVI)

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

- **Source:** `src/ApocalypseNaviFix/`
- **Ships:** *(HOTFIX — rebuilt `Apocalypse - Magic of Skyrim.esp`, MO2 mod `Zenderal - Apocalypse NAVI Fix`)*
- **FormID block:** _(none)_

## What it does

The rebuilt Apocalypse (`Apocalypse - Enderal Patch`) still carried Skyrim's `NavigationMeshInfoMap` at **`012FB4:Skyrim.esm`** — which in Enderal is the Forgotten Temple floor tile `DweRmLgMid01` (`ForgottenTemple 012C3B`, at -2560, 8576, 2368). The NAVI override replaced the REFR: no render, no collision, a triangular hole players fall through, reproducible for everyone. `src/ApocalypseNaviFix/tools/01-rebuild-without-navi.py` serializes the live `.esp`, drops only `NavigationMeshInfoMaps/012FB4`, deserializes, and **asserts** the rebuild re-serializes to the identical tree (3643 files) with the same header/masters (records 3964→3962 = the NAVI + its GRUP). Not committed: the `.esp` is the author's. Must sort above `Apocalypse - Enderal Patch`. **Retire it** once the `enderal-mods` Apocalypse tree drops `NavigationMeshInfoMaps/` (the real fix). Built 2026-10-07, not yet verified in game.

## Apocalypse - Enderal Patch 2.0 (2026-12-04)

2.0 (2026-11-26) **still carries the `012FB4` NAVI**, so the fix stays. Until it was rebuilt, this MO2 mod (row 109)
outranked the new `Apocalypse - Enderal Patch` (row 495) and kept loading the 1.x rebuild: **the whole 2.0 update was
masked.** Rebuilt from 2.0 with `01-rebuild-without-navi.py "<mods>/Apocalypse - Enderal Patch/Apocalypse - Magic of
Skyrim.esp" <mods>`: 3653 record files round-trip identically, records 3978 → 3976, masters unchanged. The 1.x copy is
backed up outside the repo. **Rerun the tool after every Apocalypse - Enderal Patch update**, or this mod will mask it again.
