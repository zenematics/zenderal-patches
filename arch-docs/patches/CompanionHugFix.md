# CompanionHugFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Companion Hug Fix.esp`
- **Block:** none

Immersive Interactions' follower/spouse hug (`pa_HugA 0F4699`, 1 in 15 / 4 in 15 on activating a companion) plays Enderal's romance clip `paired_hugb` in Enderal (playable since EnderalPairedAnims): a kiss scene with any companion. **Owns** its global `AR_hugspouse 04252B` = 0 (MCM *Hug Spouses and Followers*, gates both paths), **Constant since 2026-12-09**: the kiss came back, a save's old value or two MCM clicks); salutes stay. Masters ImmersiveInteractions.esp. Generated. Unverified in game

- **Source:** `src/CompanionHugFix/` (generated: `tools/01-build-companion-hug-fix.py`)
- **Ships:** `Zenderal - Companion Hug Fix.esp` (ESL, HEDR 1.7). Masters Skyrim, Update, FS and
  `ImmersiveInteractions.esp`. The live copy is in `Zenderal - Patch Collection`. Load after `ImmersiveInteractions.esp`.
- **FormID block:** none (one override)
- **Owns:** global `AR_hugspouse 04252B:ImmersiveInteractions.esp`
- **Status:** built and round-trip clean 2026-11-08, deployed. Constant since 2026-12-09 (kiss reported back). Unverified in game.

## Why

Player report (Junebug, 2026-11-08): holding E near a companion "randomly triggered a makeout animation"; hard to
reproduce.

- **The mod:** *Immersive Interactions - Animated Actions* (a Skyrim mod, with its Enderal patch). Its
  `AR_QuestScript.ffriend` runs when the player activates a follower or spouse. Sometimes it plays a hug instead of
  opening dialogue: `PlayerRef.PlayIdleWithTarget(pa_huga, friend)`.
  - relationship rank 3 (follower/ally): 1 in 15, when `AR_hugfollower` and `AR_hugspouse` are both 1;
  - rank 4 (lover): 4 in 15, when `AR_hugspouse` is 1.
  Both copies of `AR_Quest` (the mod's and its Enderal patch's) fill `pa_huga` with `pa_HugA 0F4699:Skyrim.esm`.
- **In Enderal that IDLE is a romance scene.** It sends `pa_HugB`, Enderal's own paired clip
  `enderal\paired_hugb.hkx`, one of the hug/kiss scenes [`EnderalPairedAnims`](EnderalPairedAnims.md) made playable
  under Pandora again. Before that patch the scene stood still; now the Skyrim "friendly hug" plays Enderal's kiss.
- The random rolls are why it was "pretty tricky to reproduce".

## The fix

`ImmersiveInteractions.esp`'s global `AR_hugspouse` verbatim with `Data` 1 → 0 (asserted). That is the MCM option
*Hug Spouses and Followers*, which gates both hug paths. Followers still salute (`AR_hugfollower` is untouched), and
activation goes straight to dialogue.

- The MCM toggle's own default is `True` in its script, so the menu shows the option on until the player clicks it.
  Clicking it twice sets the global to 1 again; that is the player's choice.
- A global keeps its plugin value in a save unless something changed it at runtime, so existing saves where nobody
  touched that MCM option should pick up 0. **[unverified]**

## Upkeep

After an Immersive Interactions update, re-serialize `ImmersiveInteractions.esp` into
`reference/mods/ImmersiveInteractions` and rerun `python -I src/CompanionHugFix/tools/01-build-companion-hug-fix.py`.

## To verify in game

Activate a companion 20+ times (third person, out of combat): no hug or kiss plays, and dialogue opens. In the console,
`help AR_hugspouse 3` shows the value 0.

## The kiss came back (2026-12-09): the global is now Constant

The curator: "the interact bug where you kiss a companion when pressing interact is back". The plugin was loaded and
winning (Patch Collection, `plugins.txt`). The MCM (`AR_MCMScript.psc`) never writes `AR_HugSpouse` on init or reload,
only from its toggle. Two ways the value could have gone back to 1:
- the toggle starts showing On (`hugspouse_Toggle = True`) while the value is 0, so the first click sets 0 (shows
  Off) and a second click sets 1;
- the "existing saves pick up 0" assumption above was never verified: a save may keep the global's old value.

The rebuilt record carries the **Constant** flag (`0x40`, Skyrim's constant globals' Spriggit shape: `MajorRecordFlagsRaw:
64` + `MajorFlags: Constant`), so `SetValue` cannot change it, whatever the MCM shows. The generator adds it and asserts
the record had no flags before. Built 2026-12-09 (GLOB flags `0x40` read back from the `.esp`). Deploy into Patch
Collection once the game is closed (MO2 held the file open). Unverified in game: `help AR_hugspouse 3` should show 0 on an
old save; if it shows 1, a save's stored value outranks the constant flag, and the fix has to move into a script.
