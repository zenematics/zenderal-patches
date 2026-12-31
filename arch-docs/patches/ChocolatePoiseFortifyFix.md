# ChocolatePoiseFortifyFix

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** patched `ChocolatePoiseReforged.dll` (not committed)
- **Block:** none

Blessing of Life often staggered the player (tester 2026-12-09; also Lightborn Recital casts, sneak attacks broken): CPR 4.2's magic-poise hook at ID 35086 +0x2CC (`ModifyActorValue`, also `PeakValueModifierEffect` slot 0x20) drops the modifier, so a Fortify Health ENDING (a recast dispels the running blessing; `ModifyOnFinish` 35084 negates) read as 15-70 Health damage. The thunk now counts only kDamage (2); kTemporary (Recover-flagged fortify/drain) skipped. 64 bytes in RVA `0x2B740` + int3 caves. MO2 mod *Chocolate Poise - Fortify End Fix (Zenderal)* directly above CPR in Ultra + co-op, Wabbajack Include rule; rerun `tools/01` after a CPR update (md5-pinned). Unverified in game

- **Source:** `src/ChocolatePoiseFortifyFix/tools/01-patch-dll.py`. It is a byte patch that asserts every original
  byte. Chocolate Poise Reforged is GPL-3.0 (source: `github.com/BlessingS91/Chocolate-Poise-Reforged`), so this
  script is the published change.
- **Ships:** MO2 mod *Chocolate Poise - Fortify End Fix (Zenderal)*, which must **outrank** *Chocolate Poise -
  Reforged* (above it in `modlist.txt`). It holds `SKSE/Plugins/ChocolatePoiseReforged.dll`, a patched copy of CPR
  4.2.0 (Nexus 181084, md5 `729b2b0e…`) that is generated and not committed. Ticked in Ultra and Ultra - Co-op
  (testing) directly above CPR (2026-12-09); Wabbajack `Include` rule, because the patched DLL matches no download.
  Backups of both `modlist.txt` and `Zenderal.compiler_settings`: `E:/Zenderal-backups/2026-12-09-cpr-fortify-fix`.
- **FormID block:** _(none)_

## Why (2026-12-09)

**Tester report:** casting Blessing of Life often staggers the player, also when Kata's Lightborn Recital casts it at
the start of a fight, which breaks sneak attacks.

**Not the spell.** EGO's five ranks (`0F858F`, `0F8581`, `0F8582`, `12E169`, `04623D`) are a Fortify Health
(`FortifyHealthFFSelf*`, PeakValueModifier, flag `Recover`, keyword `MagicBlessing`) plus
`_00E_DispelMagicBlessing 042B1E` (no script; `DispelWithKeywords` = removes the blessing already running). Nothing
there staggers. Lightborn Recital just casts the stored spells by script (`kata_enderal_recitalcast`).
Deadly Spell Impacts is impact data only.

**The cause: CPR's magic-poise hook.** From CPR's source (`include/ActiveEffectHandler.h`, 4.2-era commit `c4fa836f`;
still the same in 5.x as of `16d6ca9a`) and SkyrimSE.exe 1.7.104 (disassembled, `exedis.py`-style read of the
Address Library, format 5):

- CPR write-thunks the call at **ID 35086 +0x2CC**. 35086 is `ValueModifierEffect::ModifyActorValue`, vtable slot
  0x20, and `PeakValueModifierEffect`'s slot 0x20 is the same function (read from both vtables). The thunk passes
  `-value` to `ProcessValueModifier` and **throws the modifier argument away**. Any fall in Health through that call
  is "Damage" (`ChocolatePoise.json` *Magic Effects / Actor Values / Damage / Health* = 1.0, Patch Collection's copy
  too) and costs poise.
- 35086 +0x1CB reads the base effect's `Recover` flag and jumps to +0x2BE with `edx = 1` (kTemporary); without it
  +0x2B9 sets `edx = 2` (kDamage). Both reach +0x2CC.
- `ModifyOnFinish` (ID 35084 +0xB1) negates the magnitude and calls slot 0x20.

So when a blessing ends, the player's max Health drops by 15-70 through the hooked call; CPR reads it as 15-70 Health
damage (above 25 it is scaled: 70 → about 56 poise) and staggers the player. A recast dispels the running blessing
first, so **every recast while a blessing is up, and every Recital combat start while one is up, hits poise**; so does
a blessing running out. That is the "often".

The same hit came from every Recover-flagged Health effect ending or applying downwards: other Fortify Health spells
and max-Health drains (the 2026-12-09 magic dataset: 13 hostile + 48 beneficial PeakValueModifier Health effects with
Recover, mostly abilities and diseases). For the player, abilities/enchantments/potions are routed around the call by
the engine (35086 +0x7F-0x152), so spells were the ones that hit.

## The fix

The thunk (RVA `0x2B740`) now keeps the modifier and returns without calling `ProcessValueModifier` unless it is
**kDamage (2)**. Temporary modifiers are max-value changes (fortify, max-Health drain, fever abilities), not hits.
Health damage spells go through kDamage, or CPR's separate `DamageHealth` hook at 35086 +0x232, which is untouched,
so magic poise damage stays; heals (kDamage, positive) still give poise back. 64 bytes: two 5-byte jumps in the
thunk and three stubs in int3 padding (`0x99301`, `0xC51CC`, `0xC51EB`); the modifier is kept in the thunk's own r8
home slot (`[rsp+0x60]`). Rerun `tools/01` after a CPR update (md5-pinned: it refuses any other build); report the
dropped modifier upstream.

**Unverified in game.** Check: cast Blessing of Life twice in a row (and let one run out) with `LogMagicEffectCalcs`
on in `ChocolatePoise.ini`: no `[Magic Poise] … Health` line and no stagger; a fire spell from an enemy still logs
magic poise damage.
