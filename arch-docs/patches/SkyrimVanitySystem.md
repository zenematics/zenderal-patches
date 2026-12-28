# SkyrimVanitySystem

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** rebuilt `SkyrimVanitySystem.dll` + its `en.json`, written into the MO2 mod `Skyrim Vanity System`
- **Block:** none

Skyrim Vanity 1.4.10 (GPL) rebuilt for 1.7.104 (`patches/0001`, 2026-10-21) and, since 2026-12-06, with **Hide unwearable** (`0002`, on by default, `catalogHideUnwearable`): armor no playable race can wear (the engine's `TESObjectARMA::IsValidRace`; 47 in base Enderal: creature skins, child clothes, Draugr helmets) and outfits holding any are left out of the catalog; the curator reported crashes selecting such "vanilla Skyrim" entries (no crash log read). Reinstalling the mod reverts it. Unverified in game

- **Source:** `src/SkyrimVanitySystem/`: the rebuild's patches against PenguinToast/SkyrimVanitySystem `9f9514f`
  (tag v1.4.10, GPL-3.0, `LICENSE` copied here), its CMake files (`zen/`), `build.cmd` and the built DLL
  (`compiled/`). Working clone = the gitignored `lib/rebuilds/SkyrimVanitySystem` (steps at the top of `build.cmd`).
  - `patches/0001-commonlibng-11-build.patch`: the 2026-10-21 port to `lib/CommonLibNG` 11 for 1.7.104
    (`SKSEPluginLoad`, CommonLib's own `GFxCharEvent`); see
    [`enderal-update-migration.md`](../workspace/enderal-update-migration.md)
  - `patches/0002-hide-unwearable-armor.patch`: the *Hide unwearable* filter (2026-12-06, below)
- **Ships:** `SKSE/Plugins/SkyrimVanitySystem.dll` + `Interface/SkyrimVanitySystem/locales/en.json` written into
  the third-party MO2 mod `Skyrim Vanity System` (Wabbajack `NoMatchInclude`). Reinstalling that mod reverts both.
  Backup of the 2026-10-21 DLL and the original locale: `E:/Zenderal-backups/2026-12-06-skyrim-vanity-pre-wearable-filter`
- **FormID block:** _(none: a DLL, no plugin)_
- **Status:** built and deployed 2026-12-06 (`compiled/SkyrimVanitySystem.dll` 2,685,952 bytes, SHA-256
  `01cf8179d4491abbf11f70451a908d71fa533a2baac2af92f8d4cb12d277407c`), **unverified in game**

## Hide unwearable (2026-12-06)

**Report (curator):** Skyrim Vanity often crashed when a "vanilla Skyrim asset" was selected in its catalog.

**Why they are listed.** Its gear catalog takes every ARMO with a name or EditorID and skips only deleted and
ignored records (`BuildGearEntry`, `src/catalog/EntryBuilders.cpp`). Enderal's `Skyrim.esm` keeps Skyrim's creature
skins and other leftovers: in base Enderal + FS, **47 named armors have no addon any playable race can wear**
(read from `reference/`, 2026-12-06): the bear, chicken, elk, goat, horker, mammoth, rabbit, chaurus, Steam
Centurion, panda, pig and Draugr skins, Draugr helmets, child clothes, the Manakin, the Horse Flute and saddle
items. Creature mods in the list add more. Selecting one with *Preview Selected* on puts a mesh rigged to a
creature skeleton (or nothing) onto the player. **No crash log of such a selection has been read**: the crash
mechanism is inferred, not traced.

**The filter.** `sosr::armor::IsWearableByPlayableRace` (`src/ArmorUtils.cpp`): an armor is wearable when one of
its addons passes the engine's own `TESObjectARMA::IsValidRace` for at least one race flagged Playable at runtime
(it follows armor parent races, so addons listing only `DefaultRace` count when a playable race inherits it). The
playable races are read once from `TESDataHandler` (log: `Wearable filter: N playable races`); with none found,
nothing is hidden. Each `GearEntry`/`OutfitEntry` carries `wearable` (an outfit is unwearable when any of its
armors is); the browser hides them while **Hide unwearable** is ticked, a checkbox on the Gear and Outfits tabs next
to *Hide unnamed*, with a help tooltip. **On by default**: the setting `catalogHideUnwearable` in
`Data/SKSE/Plugins/SkyrimVanitySystem/settings.json` defaults to true when the key is absent (an existing
settings file lacks it). Ticking it clears a selection that is now hidden. Modex kits are not filtered.

**Not covered:** a crash on a wearable item (a missing mesh, a broken NIF) would be another cause; send that
crash log.

## Keeping it right

Rebuild after a Skyrim Vanity update: re-clone at the new tag, re-apply both patches (0001 may no longer be needed
if upstream moves to CommonLib NG 11), run `build.cmd`, deploy the DLL and the patched `en.json` (the locale
carries the two new strings `catalog.hide_unwearable` and `help.hide_unwearable.1`; other locales fall back).
