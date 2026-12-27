# QuieterFires

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Quieter Fires.esp` (in Patch Collection)
- **Block:** none

18 world fire loops (campfires, embers, sconces, wall torches) +8 dB attenuation over RAO / Enderal's own campfire at 0 (2026-11-21: the Marketplace fire drowned the Pathless Hand's lines); torch in hand untouched. Generated (`tools/00` scan → `01`). Unverified in game

- **Source:** `src/QuieterFires/`
- **Ships:** `Zenderal - Quieter Fires.esp` (in `Zenderal - Patch Collection`, like Quieter Waterfalls)
- **FormID block:** none (overrides only)
- **Pillar:** modern visuals (the world's sound)

## What it does

**GENERATED: never hand-edit `SoundDescriptors/`.** Run `tools/00-scan-fire-sounds.py` (reads the Ultra profile's
load order, writes `tools/fire-sounds.json`) and then `tools/01-build-quieter-fires.py`. The result is 18 SNDR
overrides of the world's fire loops: campfires, the giant campfire, fireplace and forge embers (three kinds), large
and medium fires, sconces, the Dwemer flame jets, and Enderal's own `_00E_` campfire, embers and wall-torch loops with
their `DUPLICATE001` copies. Each gets `StaticAttenuation` = the live winner's value + 8 dB (`EXTRA_DB`; higher is
quieter, and absent means 0). Everything else in the winner is forwarded verbatim.

## Why

The curator, 2026-11-21: "fire noise in general is too loud". The cooking fire by The Honest Penny's door in the
Undercity Marketplace drowned out Ostric and Brakk. That fire is Enderal's own `_00E_FXFireCampfireLPSD 131576`
(played by the sound marker `_00E_FXFireCampfireLP_Attenuated`). It sits at StaticAttenuation **0**, the loudest a
descriptor can be, and nothing in the list touches it.

For Skyrim's loops, Reverb and Ambiance Overhaul - Enderal (RAO) wins and, as with the waterfalls
([`QuieterWaterfalls`](QuieterWaterfalls.md)), it took back Audio Overhaul's quieter levels:

| Descriptor | Skyrim | Audio Overhaul | RAO (winner) | Now |
|---|---|---|---|---|
| `FXFireEmbers01LPSD` (fireplaces) | 0.88 | 8.75 | 1 | 9 |
| `FXFireEmbers01ForgeLPSD` | 2.2 | 8.37 | 1 | 9 |
| `FXFireSconceMediumLPSD` | 1.76 | 8 | 2 | 10 |
| `FXFireCampfireLPSD` | 5.73 | 10.22 | 9 | 17 |
| `_00E_FXFireCampfireLPSD` (Enderal's) | 0 | - | - | 8 |

The script prints the full table. Fires share their sound category with other ambience, so a category volume cannot
target them.

Left alone: the torch in the hand (`OBJTorchBurnLPSD 03CDEA`, a light's own sound; the scan reports it), fire magic,
the oil trap, `FXFireOut` and burning bodies.

## Checks

- The generator asserts that the winner's YAML (base 2.1, `reference/mods/RAO` or Audio Overhaul's) carries the value
  the scan read from the winning plugin, so a stale serialization stops the build.
- It asserts that every form a forwarded record names belongs to a master (Skyrim, FS, RAO).
- It asserts the count (`EXPECTED` 18).
- Built and read back with Spriggit 2026-11-21: 18 records, the attenuation identical.
- Masters RAO, so the engine enforces load-after. No plugin after RAO touches these 18 records (the scan's chains).

**Rerun 00 then 01 after any audio mod change.** Unverified in game.
