# ArmedLocomotionUnlock → `ZenArmedLocomotionUnlock.dll`

## Current summary

- **Ships:** nothing. Testing mod `Motion Matching Locomotion - Drawn Unlock (testing)`, Wabbajack-ignored, ticked only in the
  MO2 profile `WEAPONS DRAWN TEST`.
- **Block:** none

**0.1.0 (2027-01-01):** lets Motion Matching Locomotion 0.9.65 (Nexus 201770, lingsamuel) use its own "Enable locomotion with
weapons drawn" on 1.7.104. **Works in game (curator, 2027-01-01; log "live armed ground: enabled=true").**

## Why

`[Features] ArmedLocomotion=true` in `MISLocomotion.ini` is ignored here. `LoadConfiguration` only reads that flag when both are
true: `MIS.ini` has `[Runtime] EnableExperimentalFeatures` on, and the game is exactly **1.5.97**. On any other version the
feature is masked out and nothing is logged about it. The author gives no reason; drawn mode may simply be untested on 1.7.104.

## How it works

At SKSE `kPostLoad` (his settings load later, at `kDataLoaded`) it replaces two branches in memory: `0x7FB55` (`74 43`, the
experimental check) and `0x7FB80` (`75 18`, the version check). His files are untouched and his other experimental features stay
off. Any build other than 0.9.65 (timestamp `0x6B1A4555`, image size `0x3FF000`) is left alone. An update needs new addresses.
Log: `ZenArmedLocomotionUnlock.log`.

Permission: the author's sticky post (4 Dec 2026) allows code changes. The animation database must never be altered or re-uploaded.

## The A-pose

The first test (profile `Ultra - Motion Matching (testing)`) had everyone A-posing. The list's Pandora output was built with
SkyParkour, and `0_Master.hkx` refers to `behaviors/skyparkour_behavior.hkx`; that profile has SkyParkour unticked, so the file
was missing. The testing mod therefore also carries SkyParkour's 30 `.hkx` files (no plugin, no DLL). They are SkyParkour's: never
ship them from here. Found by comparing files; confirmed in game 2027-01-01.
