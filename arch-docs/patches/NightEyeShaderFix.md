# NightEyeShaderFix → `Zenderal - Night Eye Shader Fix.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Night Eye Shader Fix.esp`
- **Block:** none

Night Eye showed as active but brightened nothing (evLRise 2026-12-07): Bottled Shaders 2.0.9's Night Eye feature switches on only for MGEFs on a list hardcoded in its DLL (`06B10C:Skyrim.esm` + two non-Enderal ones; log `Resolved 1 listed Night Eye magic effects`), and the list's Night Eye is EGO's spell `000875` on EGO's own copy `000876`. **Owns** SPEL `000875` (effect → `06B10C`) and MGEF `06B10C` (= EGO's `000876`). Masters EGO. In Patch Collection; ticked in Ultra + co-op after the LEE tome fix. **It only shows with [`FramebufferTextureFix`](FramebufferTextureFix.md)** (Bottled draws nothing while the game's framebuffer slot has no texture); Steamin's Nighteye Fix off in Settings' `Root/enbseries/enbeffect.fx.ini`; a light stand-in (`0x800`-`0x801`) was withdrawn, never reuse. Generated. Verified in game 2026-12-08

- **Status:** built and deployed into `Zenderal - Patch Collection` 2026-12-07, ticked in Ultra and
  `Ultra - Co-op (testing)` directly after `Zenderal - Legendary Enemies Tome Fix.esp` (any spot after EGO works). **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7, no new records. Two overrides: SPEL `000875:EGO`, MGEF `06B10C:Skyrim.esm`.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Enderal SE - Gameplay Overhaul.esp`.
- **Source:** `src/NightEyeShaderFix/` (generated: `tools/01-build-night-eye-fix.py`). Rerun after an EGO or a
  Bottled Shaders update.

## The report

evLRise (Discord, 2026-12-07): *Night eye doesn't really have any effect after the update. I see it in the active
effects but the brightness doesn't change.*

## Cause

"The update" is **Bottled Shaders 2.0.9** (MO2 mod `Bottled Shaders`, installed 2026-12-06). It adds a **Night Eye
feature**, a port of Truly Night Eye (`Shaders/NightEye/NightEye.hlsl`, `src/Features/NightEye.cpp`): its own
exposure / gamma / shadow-lift / tint post-process, drawn while the player has Night Eye.

How it decides the player has Night Eye (disassembled from `CommunityShaders.dll` 2.0.9, 2026-12-07):

- `NightEye::DataLoaded` (code at `+0xC8EA8E` onwards) resolves a **hardcoded** list of magic effects into the
  feature's vector at `this+0xF8`: `06B10C:Skyrim.esm` (vanilla `NightEyeEffect`), one effect from
  `ccBGSSSE037-curios.esl` and `0BC4F8:Ordinator - Perks of Skyrim.esp`; and the IMADs `06B108`/`06B10A`/`06B10B`
  (vanilla Night Eye imods) + `2C242C:GodsAndWorship.esp` into `this+0x110`. No config file or setting extends it.
- The per-frame check (`+0xC8E1F0`) walks the player's active effects with a visitor that carries the `+0xF8` list
  and switches the effect on only when an active effect's base MGEF is on it.
- The log confirms only Skyrim's effect resolved here:
  `[NightEye] Resolved 1 listed Night Eye magic effects and 3 imagespace modifiers` (`BottledShaders.log`).

The only Night Eye a player can get in the list (master-aware scan of every winning SPEL/ALCH/ENCH/SCRL/RACE in Ultra,
2026-12-07) is **EGO's spell `XionSpellNightEye 000875`** (tome `XionNightVision 000877`), and its effect is
**EGO's own copy `XionNightEyeEffect 000876`**: the same `magicNightEyeScript` and the same three IMADs as vanilla
`06B10C`, but a different FormID. So the effect shows in Active Effects and the feature never turns on. The only
other user of `06B10C` is Skyrim's `VampireHuntersSight 0C4DE1`, a Skyrim leftover no Enderal spell, potion or race in the scan carries.

The vanilla IMADs still run under Steamin through Effects 11 (`UseOriginalPostProcessing=false`), where the game's
night-eye brightening (HDR target luminance, cinematic brightness) is not used; Steamin's `enbeffect.fx` has Phinix's
night-eye correction, which keys on a narrow `Params01[4].w`/`[5].w` window. Whether that window still matched
under Bottled 2.0.9 was not checked; the fix does not depend on it.

## Fix

- SPEL `000875`: EGO's record verbatim, its one effect pointed at `06B10C:Skyrim.esm`.
- MGEF `06B10C`: EGO's `000876` record verbatim (only FormKey and EditorID `NightEyeEffect` kept), so the spell
  keeps EGO's cost 59, Illusion/Psionics skill 25, 120 s, power-affects-duration and text.

The generator asserts, against the live Ultra load order, that EGO is still the last plugin defining
`000875`/`000876`, that only Skyrim.esm defines `06B10C`, and that the installed EGO spell still names `000876` with
the YAML's cost and duration.

A save with Night Eye running when the plugin is added keeps the old `000876` effect until it ends (120 s).

## If it does not work

- Check Bottled's in-game menu: *Night Eye* → *Enable Night Eye* (no key in `SettingsUser.json`, so its default).
- `BottledShaders.log` must still say `Resolved 1 listed Night Eye magic effects`; a Bottled update that changes
  the list (or adds a config) may make this patch unnecessary: rerun `tools/01` and re-read `NightEye::DataLoaded`.

## Still no visible change (2026-12-08)

evLRise, on 0.9.9.8: Night Eye still does nothing. The curator reproduced it. `ZenNightEyeTrace` showed that Bottled's
check works with this plugin: `active 1` within a second of each cast, for as long as `06B10C` runs. Nothing on screen
changes, with Bottled's *Enable Night Eye* on or off. `NightEyeTransitionGlobal 0EFC75` is 0 in all 16 recent saves.

The list draws its final image with Bottled's **Effects 11** (`Post Processing Mode: Effects11`) running Steamin ENB's
`enbeffect.fx`. Steamin's own *Nighteye Fix* (Phinix) is on in its `enbeffect.fx.ini`; it recognises vanilla Night Eye
by `Params01[5].w` in 0.156–0.314 and `Params01[4].w` in 0.90–0.91 and adds brightness and a blue tint.

Curator's call, same night: Steamin's fix turned off. `Zenderal - Settings/Root/enbseries/enbeffect.fx.ini` is
Steamin's file with only `Use Nighteye Fix=false` (Settings outranks Steamin ENB). Copy Steamin's file again after a
Steamin update. Unverified in game.

Still nothing with Steamin's fix off (curator, same night: "no sliders in Effect 11 for nighteye or bottledshaders seem
to do anything"). Bottled's Night Eye pass hooks a call inside ID 107052 (SE 100430) plus a detour at ID 82084 (SE
79947); under Effects 11 it reaches nothing on screen. Neither post-process route is used any more.

## The light (2026-12-08, withdrawn)

A build 2 hung a wide dim light (Light archetype, `0x800`-`0x801`) on the spell as a stand-in. The curator stopped it
the same night ("I just want Nighteye fixing"); it was never deployed and its records and generator code were removed.
The plugin is build 1. Never reuse `0x800`/`0x801`.

## The real cause: the framebuffer slot has no texture (2026-12-08)

`ZenNightEyeTrace` 1.1.0 read Bottled's pass state: `activation` 1.0, the pass running every frame, shaders compiled,
but no input. Bottled takes its scene target from the game's `kFRAMEBUFFER` render target only when its RTV views the
slot's texture (`CameraFX::GetSceneTarget`, `ViewsResource`). 1.2.0 found the slot's `texture` null (its RTV and SRV
set, the RTV viewing a 3360x1440 R8G8B8A8 texture); pointing the texture at that resource made Night Eye show
(curator: "Night Eye works now"). Camera FX takes the same path, so it was silently off too. The fix ships as
[`FramebufferTextureFix`](FramebufferTextureFix.md) (`ZenFramebufferTextureFix.dll`). This plugin stays: without it
Bottled never detects the list's Night Eye. Steamin's Nighteye Fix stays off (both together would double the grade;
untested). Which list component leaves the slot null is unknown (Bottled only swaps it for HDR, off here); the curator
chose the DLL over hunting it. Verified in game 2026-12-08 (with the trace's repair).
