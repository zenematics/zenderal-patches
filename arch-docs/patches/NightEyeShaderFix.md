# NightEyeShaderFix → `Zenderal - Night Eye Shader Fix.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Night Eye Shader Fix.esp`
- **Block:** none

Night Eye showed as active but brightened nothing (evLRise 2026-12-07): Bottled Shaders 2.0.9's Night Eye feature switches on only for MGEFs on a list hardcoded in its DLL (`06B10C:Skyrim.esm` + two non-Enderal ones; log `Resolved 1 listed Night Eye magic effects`), and the list's Night Eye is EGO's spell `000875` on EGO's own copy `000876`. **Owns** SPEL `000875` (effect → `06B10C`) and MGEF `06B10C` (= EGO's `000876`). Masters EGO. In Patch Collection; ticked in Ultra + co-op after the LEE tome fix. Generated. Unverified in game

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
