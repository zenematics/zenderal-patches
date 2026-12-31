# HighPolyPlayerHead

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenHighPolyPlayerHead.dll`
- **Block:** none

High Poly Head as the default head **for the player only**: each frame, a vanilla face part on the player (explicit or race default) becomes its HPH `00KLH_*` twin (player's NPC record + 3D); NPCs and every record untouched. Twin texture sets set to Enderal's in memory (FemaleHeadNord). Needs HPH. Verified in game (new game, 1.0.1). **1.1.1 (2026-10-27) acts only inside the race menu**: race/sex change (or menu open on a new game) = HPH twin + all sliders 0 (picking a race applies a preset, whose sliders only suit vanilla); picking a preset reverts to vanilla; 1.0 swapped on menu close over the presets (beta reports). Unverified in game. **1.2.0 (2026-12-11): the female defaults are the curator's five RaceMenu presets**, one per playable race (`[FemalePresets]` in the ini: `013746`/`013748`/`013741`/`013743`/`013749` → `Female - <race>.jslot` in `SKSE/Plugins/CharGen/Presets`, written by `tools/01`, which only adds the ESL `SGEyebrows.esp` to their `modNames`): on a race/sex change to female (or the menu opening on a new game) the HPH neutral face is skipped and, on the next frame (`FemalePresetDelayMs=0` since the curator saw the first build's 1 s wait as a swap; 1000 waits out RaceMenu's slider rebuild if 0 ever loses part of the look), RaceMenu's own in-menu Load Preset runs (`presetEditor.onLoadFile` in the movie: skee load, then the menu re-reads sliders + hair colour); fallback `CharGen.LoadPreset`. **1.3.0 (2026-12-11, test build): a face darker and more orange than the neck after character creation, until the race menu was reopened** (curator's recording): the face colour is a render target drawn from the tint layers (`UpdatePlayerTints` 52396); `RedrawFaceTint=1` redraws it 2 s after the race menu closes and after each loading screen / game load, `[Debug] TintTrace=1` logs the layers at those moments and every change for 10 min (tint list at `PlayerCharacter`+0xB20 on 1.7.104: CommonLib's `GetTintList` has the pre-1.7.99 offset). Live copy in Patch Collection. Unverified in game. **1.4.0 (2026-12-27): the upper lash line hung across a woman's eye** = the female preset's eye SCULPT (made for the HPH head) left on a vanilla head; not an expression bug. Switching a preset character to a vanilla head in the race menu now runs RaceMenu's `skee erase sculpt`; existing characters: `prid 14`, `skee erase sculpt`. Unverified in game. **1.5.0 (2026-12-29): the female presets go in before the game builds the face**, so the standard face is never drawn (the 1.2 route showed it for 0.5 s or more at any delay), and the first entry of the Preset slider is the curator's preset; fixes the makeup and skin tone lost at `FemalePresetDelayMs=0`. **Verified in game 2026-12-29** (curator; all five races); the Preset slider's first entry and the discoloured face after a loading screen not yet checked. **1.6.0 (2026-12-29): the same for males** (`[MalePresets]`), including the male a new game opens the menu on; ini key `FemalePresetDelayMs` is now `PresetDelayMs`. Installed, unverified in game

- **Source:** `src/HighPolyPlayerHead/` (CommonLibSSE-NG SKSE plugin; `build.cmd`)
- **Ships:** `SKSE/Plugins/ZenHighPolyPlayerHead.dll` + `ZenHighPolyPlayerHead.ini` + (1.2.0) five female presets
  in `SKSE/Plugins/CharGen/Presets/`, inside `Zenderal - Patch Collection` (the only copy; there is no standalone
  MO2 mod any more)
- **FormID block:** none (no plugin)
- **Requires:** `High Poly Head.esm` and its files (HPH SE)

## Why

Replaces [`HighPolyDefaultHeads`](HighPolyDefaultHeads.md), which fixed the same problem and froze the game.

Enderal's chargen presets and playable races use the vanilla face parts (`MaleHeadNord`, …). The list's beards
are fitted to High Poly Head, so on a new character the head poked through their stubble shells. The curator
wants High Poly Head as the default head.

HighPolyDefaultHeads repointed the 18 shared vanilla head part records at HPH's mesh and .tri files. NPCs with
baked facegen keep their 898-vertex face mesh but take the record's 3598-vertex .tri morphs, and the MQP03
temple scene hard-froze (postmortem in that doc). So the change must never reach NPCs.

## What it does

- At `kDataLoaded` it pairs every face head part `00KLH_<name>` from High Poly Head.esm with the vanilla
  `<name>`. That gives 43 pairs, including vampire variants Enderal doesn't use.
- Where the twin's texture set differs from Enderal's, it is set to Enderal's, in memory only. This affects
  `FemaleHeadNord`, which has no texture set where HPH names `SkinHeadFemaleNord 03B522`. The old patch made
  the same choice.
- From `PlayerCharacter::Update` (vfunc `0xAD`, the hook ZenCCCStandDown uses), once per frame it reads the
  player's face part: the explicit one on the NPC record, else the race's default `HEAD` entry.
- If that part has a twin that is valid for the player's race, it calls `TESNPC::ChangeHeadPart(twin)` on the
  player's base record and `Actor::ChangeHeadPart(old, twin)` on the 3D. This covers new games, existing saves,
  race and preset changes in chargen, and scripted race swaps (MQP01's child race and back).
- There is a 1 s cooldown after each swap, so a menu that keeps re-applying the vanilla head can't make it
  rebuild the face every frame.
- No record or third-party file is edited. The player's face sliders carry over, because HPH's chargen .tri
  uses the same morph names.

The log is `ZenHighPolyPlayerHead.log` (every swap, plus texture-set fixes). `Enabled=0` in the ini turns it off.

## Status

Built and deployed 2026-10-25. **1.0.1 (2026-10-26)** logs the player's face part whenever it changes: its
EditorID, whether it is on the NPC record or the race default, and whether it has a twin.

**Verified in game on a new game (2026-10-26):** `MaleHeadBreton 051633` → `00KLH_MaleHeadBreton` 50 ms after
the first frame, and 43 twins were found. A save whose character already wore `00KLH_MaleHeadNord` on its own
record needed no swap and logged none, which is expected. Beard fit on the swapped head hasn't been checked
separately.

## Shipped off (2026-10-27)

At beta launch three players (Frosty, Rathma920, wotan774) reported the same thing: chargen looks
right, then the moment the RaceSex menu closes the head turns into HPH's and most presets (female and male) look
wrong — cheekbones and eyelids. Enderal's presets are morph values tuned on the vanilla head; the twin applies the
same values to a different mesh. `Enabled=0` in all three copies (Patch Collection, which loads; the disabled
standalone mod; `data/` here): the DLL then returns at load without registering anything. Players who want HPH
pick an `00KLH_*` head in RaceMenu themselves. Saves already swapped keep the HPH head (it is on the player's
NPC record in the save); `showracemenu` and re-pick the vanilla head to undo it. Backup:
`E:/Zenderal-backups/2026-10-27-hph-player-head-off/`.

## 1.1.0: only inside the race menu (2026-10-27)

The curator wants HPH as the race menu's default, with presets left as SureAI made them and nothing forced
afterwards. 1.0 hooked `PlayerCharacter::Update`, which does not tick while the RaceSex menu pauses the game, so
its swap always landed on menu close, over whatever the player had picked. 1.1 drops that hook and hooks
`RaceSexMenu::AdvanceMovie` (IMenu vfunc `0x05`, every frame while the menu is open) instead:

- **Menu opened, or race/sex changed**, with a vanilla face and all 19 sliders at 0 → the HPH twin. A face with no
  slider values looks right on HPH; one with values (an existing character in `showracemenu`) is left alone.
- **Preset picked**: the player's sliders + nose/eyes/mouth picks now equal one of the race's `presetNPCs` (RPRM/RPRF)
  while wearing the twin this DLL put on → back to the vanilla face. Presets with no slider values are skipped
  (they look the same on either head).
- **Anything else**: a head picked by hand, moved sliders, closing the menu, NPCs, every record: untouched.

The texture-set fix on the twins (`00KLH_FemaleHeadNord`) stays. `Enabled=1` again in all three copies.
**Unverified in game.** The log (`Race menu: face …, sliders …` and `Player head A -> B: reason`) shows whether the
engine applies a preset on race change (then the default stays vanilla) and whether the menu preview redraws after
`ChangeHeadPart`. A short-lived preset patch (`Zenderal - High Poly Presets.esp`, HPH twins added to the 32
`_00E_CharacterTemplate_*` records) was built and removed the same day: it forced HPH onto the presets.

## 1.1.1: HPH neutral face as the default (2026-10-27)

1.1.0 never swapped. Its log showed that picking a race makes the engine apply one of the race's presets: the
vanilla face goes **onto the player's NPC record** and the sliders take the preset's values (`sliders set` at every
race change; the player record itself has no face data in base, FS or EGO). So the race menu's default face *is* a
preset, and "sliders at default" never held. Curator's choice (option 1 of 3): the default becomes **HPH with all 19
sliders at 0**. On a race/sex change, or the menu opening on a new game (not after a save load: `showracemenu` must
not wipe a sculpted face), the face part becomes the twin, the morphs are zeroed (nose/eyes/mouth picks kept) and
`DoReset3D(false)` rebuilds the head. Picking a preset still reverts to the vanilla face. The log now names the
preset the engine applied (`= preset _00E_CharacterTemplate_…`). If option 1 doesn't look good, option 3 is the
fallback: refit each preset's sliders for the HPH mesh from the vanilla and HPH chargen `.tri` morphs.
**Unverified in game.** Watch for: the face redrawing after the reset, and the menu's slider bars showing the old
values until touched.

## 1.2.0: the curator's presets are the female defaults (2026-12-11)

The curator: *make these the default presets for Females when first making a character*, with five RaceMenu presets,
one per playable race. They are full RaceMenu saves made in this list: High Poly Head face parts, Dint999 hair, The
Eyes of Beauty / Fia's eyes, SG Female Eyebrows (ESL) or Hvergelmir's Brows, 32-113 RaceMenu custom sliders, sculpt
data, tints, overlays, XPMSE/CME node transforms, and (Starling) CBBE body morphs. A RACE preset record (RPRF) can
carry none of the RaceMenu-only data, so the look has to come from RaceMenu's own preset loader.

| Race (Skyrim.esm) | Name in game | Preset file (`SKSE/Plugins/CharGen/Presets/`) |
|---|---|---|
| `013746` | Half Arazealean | `Female - Half-Arazealean.jslot` |
| `013748` | Half Qyranian | `Female - Half-Qyranian.jslot` |
| `013741` | Half Kiléan | `Female - Half-Kilean.jslot` |
| `013743` | Half Aeterna | `Female - Half-Aeterna.jslot` |
| `013749` | Starling | `Female - Starling.jslot` (the curator's `Female-Starling.jslot`) |

**How it loads.** RaceMenu's movie (Patch Collection's loose `Interface/racesex_menu.swf` wins; decompiled with
FFDec) loads a preset from its file dialog with `PresetEditor.onLoadFile({directoryPath, input})`: skee's scaleform
`CharGen.LoadPreset` applies the file to the player, then `RaceMenu.onLoadPreset` saves the tints and, 0.5 s later,
`ReloadSliders` re-reads every slider and sends the hair colour, so the menu's bars show the loaded face. The DLL calls
that same function on `_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance.presetEditor` from its `AdvanceMovie`
hook, with RaceMenu's own path `Data\SKSE\Plugins\CharGen\Presets\`: the in-game result is the same as the player
loading the preset by hand. If the movie has no preset editor it falls back to Papyrus `CharGen.LoadPreset(name)`
(RaceMenu's player loader with its own hair colour form; the menu's bars are then not re-read).

**When.** Whenever the 1.1 code would put on the neutral HPH twin (race or sex changed in the menu, or the menu
opening on a new game) and the character is a female of a race in `[FemalePresets]`: the twin is skipped and the
preset is queued. It loads `FemalePresetDelayMs` later: 1000 in the first build, 0 (the next frame) since the curator's first look the same morning (the presets loaded, but a second after the race was picked the face visibly swapped). 1000 was a precaution, because RaceMenu rebuilds its slider list 0.5 s after
the engine's `SetSliders` (`RaceMenu.as` `InitializeSliders`), and on the menu's first opening `racemenu.psc`
`OnMenuInitialized` loads its saved tints and hair; loading before those might be overwritten. Read again: on a race change the rebuild only reads values back (`racemenu.psc` `OnMenuReinitialized` saves hair and tints), and on a new game the first opening's `LoadTints`/`LoadHair` have nothing saved to load, so 0 should lose nothing; if part of a look (tints, hair colour, XPMSE node transforms) goes missing in game, set 1000 again. A second race/sex
change before then replaces or drops the queued preset; closing the menu drops it. Males, and females of a race with
no line, keep the 1.1 behaviour. Like the engine's own preset on a race change, it also replaces a sculpted face if
the player changes race in a later `showracemenu`.

**The files.** `tools/01-build-default-presets.py --sex female --source <folder>` (named `01-build-female-presets.py` until 1.6.0) copies the curator's files into `data/` and Patch
Collection. It changes nothing in the look: head parts from light plugins are named by local id (Dakeyras' goatee
was lost to an identifier carrying the light index bits; these were already local) and each head part's plugin goes
into `modNames` (`SGEyebrows.esp`, ESL-flagged, was missing there in four files); it asserts every head part's plugin
is active in Ultra and that the ini's `[FemalePresets]` names exactly these five files. Written as compact JSON. Rerun
after the curator changes a preset. The XPMSE `XPMSEAA*` body-morph keys every RaceMenu save carries are kept: a
manual load of the same file writes them too.

**Log** (`ZenHighPolyPlayerHead.log`): `Female default for <race> ...` per ini line at data load (`FILE MISSING` if
the preset is not found), `Race menu: female <race> (...): preset '<name>' in 1.0 s` at the change, then `... loaded
through RaceMenu's Load Preset` (or the fallback/drop lines).

**First look (curator, 2026-12-11 09:13, log):** all five loaded through RaceMenu's Load Preset, each 1.0 s after the race change; the wait read as a swap. Delay set to 0 in both inis the same morning (no rebuild); 0 unverified. Why not bake them into the races' own preset records: an NPC record holds only the vanilla face (head parts, 19 sliders, nose/eyes/mouth, tints, hair colour, weight); each preset also has 32-113 RaceMenu sliders and ~4,000-4,500 sculpted vertices, and Expressive Facegen Morphs moves the face, eyes, brows and mouth through separate morph files, so a mesh bake would need every part re-baked per preset and would not follow a later hair/eye/brow change.

**Unverified in game.** Built and deployed 2026-12-11 (ini + presets at once; the DLL copied into Patch Collection
once the running game closed). Watch for: the face changing about a second after picking a race as a female, the
status line *Loaded preset from {Female - ...}*, the slider bars matching, the Starling's body shape, and that
switching back to male still gives the HPH neutral face.

## 1.3.0: face tint redraw + tint trace (2026-12-11, test build)

**Report (curator's recording, 09:19):** after creating a Half Aeterna woman (preset loaded by 1.2.0), past the Alt
Start loading screen, the face was a darker, more saturated orange-brown than the pale neck and chest, until the race
menu was opened again. The body skin matches the preset's skin tone (`C6A094`), so the body is right and the face is not.

**How the player's face gets its colour (read from 1.7.104's code):**

- The face shader blends the skin diffuse with a **tint render target** drawn from the player's tint layers
  (`PlayerCharacter` +0xB20, a `BSTArray<TintMask*>`; skin tone, lips, makeup, war paint...). An empty target in that
  blend gives exactly a darker, more saturated face.
- `UpdatePlayerTints` (ID 52396, 0x96BE70, the function SKSE's `Game.UpdateTintMaskColors` calls) redraws that target;
  the race menu calls it on every tint change. `FaceGen::RegenerateHead` (26838) draws a fresh target when the
  player's head is rebuilt (player = NPC `0x7` branch, `ApplyMasksToRenderTarget` 27040).
- RaceMenu keeps its own copy of the tints in Papyrus arrays (`racemenu.psc`): `SaveTints` on menu close, `LoadTints`
  + `QueueNiNodeUpdate` on the player alias's `OnLoad` and on game load.
- skee's preset loader (`PresetInterface::ApplyPresetData`) writes the main tint list only. The game's second list
  (the overlay pointer at +0xB38, which `GetTintList` prefers) is written only by `PlayerCharacter`'s constructor on
  1.7.104 (every `[x+0xB38]` access scanned), so it is always null and not the cause.
- **CommonLib-NG's `PlayerCharacter::GetTintList()` uses the pre-1.7.99 offsets (0xB18/0xB30)**: wrong on 1.7.104.

**Ruled out:** the makeup tint textures (Pocky's, Koralina's) store their mask in RGB with alpha 1, exactly like the
game's own tint masks (decoded with texconv); Face Discoloration Fix only acts on NPC facegen.

**The test (1.3.0):**

- `RedrawFaceTint=1` calls `UpdatePlayerTints` 2 s after the race menu closes, after every loading screen and after a
  game load (skipped while the race menu or a loading screen is open). Log: `Face tint redrawn (...)`.
- `[Debug] TintTrace=1` logs every tint layer (type, colour, alpha, texture), the body skin colour, the face texture
  set and the face node at those moments, at the race menu's opening, and every change for 10 minutes after
  (`Tints (...)` lines).

Reading the result: the face right after the redraw = the layers were right and only the drawn target was stale
(keep the redraw, turn the trace off). Still discoloured = the layers themselves are wrong: compare the `Tints (race
menu closed)` block with the one logged when the race menu is opened again (which fixes it) to see which layer
changed and when.

**Unverified in game.** Deployed into Patch Collection 2026-12-11 (old DLL and ini in
`E:/Zenderal-backups/2026-12-11-hph-1.3.0`). `TintTrace` goes back to 0 once the cause is known.

## 1.4.0: the female preset's sculpt erased with its head (2026-12-27)

**Report (curator, screenshot):** a woman's upper lash line hangs across the eye; picking another eye colour fixes it
"for only a moment"; suspected an expression bug.

**Cause: a leftover RaceMenu sculpt, not an expression.** The female presets carry eye and mouth *sculpts* made for the
High Poly head. RaceMenu keys a sculpt by the part's `.tri`, so on a switch to a vanilla head the head's own sculpt
stops applying (another `.tri`) while the eye sculpt (`EyesFemaleChargen.tri`) stays.

**Why a new eye is right for a moment** (read from `skee64.dll`): `UpdateMorph_Hooked` (0x2b9b70, one part changed)
adds the sculpt only to the part's stored resting shape (`FOD` extra data, loop at 0x2b9e80), not to the vertices being
drawn. The next face update (blink, expression) resets the part to that stored shape and the sculpt shows. The race menu
pauses the game, so no face update runs there: the eye stays right until the menu closes.

**Seen live** (read-only memory reads of the running game, 2026-12-27): the eye's resting shape without the sculpt fits
the lid under every held expression captured (sad 0.7, fear 0.7; only blinks move the lash strip past the lid). At
15:11:33 the race menu opened, the head was rebuilt and the resting shape became the old one plus the preset's sculpt.

**Evidence:** the curator's character (`Zen's - Shade.jslot`) wears `FemaleHeadBreton` (vanilla) with eye and mouth
sculpts; the mouth one is identical to `Female - Half-Kilean`'s. An offline render of the winning head and eye meshes
with her sliders shows the screenshot's gap and lash band with the sculpt, and a clean eye without it.

**Ruled out:** the expression files. The engine takes a part's resting shape from the loaded mesh (constructor
0x438a50 copies the geometry), not from the `.tri`'s own base, and Expressive Facial Animation's and Even More
Expressive's `EyesFemale.tri` both move the lashes correctly. The 2026-11-30 load-order change is not involved.

**Fix:** while the race menu is open, a face still on a preset *we* loaded that leaves the High Poly heads (head slider,
or one of the race's presets) gets RaceMenu's own console command, `skee erase sculpt`. A `.jslot` the player loads
changes the head and the sliders together and keeps its sculpt. `EraseStraySculpt=0` turns it off. Going back to the
High Poly head afterwards gives it unsculpted; picking the race again reloads the preset.

**Not covered:** a `.jslot` that itself pairs a vanilla head with the High Poly eye sculpt (the curator's `Zen's - Shade`),
characters already saved this way, and a head changed in a later `showracemenu`. For those: open the
console, select the player (`prid 14`), then `skee erase sculpt`, and save. It erases every sculpt on the character. The curator reports this fixed `Shade` (2026-12-27).

**Unverified in game.** Deployed into Patch Collection (old files in `E:/Zenderal-backups/2026-12-27-hph-1.4.0`).

## The eye sculpt removed from the five female presets (2026-12-29)

**Report (curator):** the eye bug is back on Shade; "I need this fixing on the presets too".

**Why it came back:** the save loaded was an older branch. In the SKSE co-saves of character `5368616465`, the branch
fixed on 12-27 (to hour 7:03) holds no `EyesFemaleChargen.tri` sculpt; the branch at hour 6:06-6:17 (saved 12-27
22:03-23:47, and 12-29 16:21) still does. `Zen's - Shade.jslot` itself is clean. The erase only lives in saves made after it.

**Presets:** `tools/01` now drops the eye sculpt (176 vertices) and nothing else; head, brow and mouth sculpts stay.
Offline renders with every High Poly slider file (including the ones inside `High Poly Head.bsa`): without it the lash
strip hangs less over the eye on four faces, Starling is almost unchanged, and blinks still close. So a new character
never gets the sculpt, and nothing is left behind on a head switch.

**Existing saves are not repaired:** per save branch, `prid 14`, `skee erase sculpt`, save. This erases every sculpt, so on
a High Poly preset face it also changes the face shape; there, load the preset again instead.
The curator's own `Tina Aeterna.jslot` (overwrite) had it removed too, at their request. Old files:
`E:/Zenderal-backups/2026-12-29-female-presets-eye-sculpt`. In Patch Collection; **unverified in game**.

## 1.5.0: the presets go in before the face is built (2026-12-29)

**Request (curator):** "can't we have it so the default presets initially load as the ones I want instead of them loading
in after the standard ones do?"

**Why 1.2-1.4 always showed the standard face first:** RaceMenu's in-menu Load Preset only writes the data. The face is
rebuilt by `CharGen.ReloadSliders`, which the movie calls from a fixed 500 ms timer (`RaceMenu.as` `requestSliderUpdate`),
so `FemalePresetDelayMs=0` only removed our own wait. The 2026-12-11 notes above that call 0 "no delay" are wrong.

**Delay 0 also broke the presets.** The log of 2026-12-29 (16:30-16:33, about 20 race changes) shows most loads losing the
preset's makeup and skin tone within a second: only the race's default lips (`A95452` at 0.376) and default skin tone
remain. `LoadSliders` snaps every tint to a colour of the race's own list; RaceMenu normally saves the tints before and
loads them after, but at 0 ms its own save, 0.5 s after a race change (`OnMenuReinitialized`), ran in between and saved the
snapped ones. The order is inferred from the scripts and the log; the loss itself is in the log.

**How the game changes race (1.7.104, disassembled):**

| Step | Code | What it does |
|---|---|---|
| `ChangeRace` / `ChangeSex` | 52351 / 52352 | set the race or sex on the player's record, start loading its head parts, set a flag |
| `RaceSexMenu::AdvanceMovie` | 52346 | once those parts are loaded: `LoadSliders`, then `UpdatePlayer`, then hides the loading icon |
| `LoadSliders(menu, npc, reset)` | 52409 | first time for a race and sex: puts the race's first preset NPC on the player; sends the bars to the movie |
| `UpdatePlayer` | 52391 | `DoReset3D`: the face and body are built here |
| Preset slider | 52382 | `LoadSliders(menu, preset NPC, true)`, then `UpdatePlayer` |

**What 1.5.0 does:** it wraps the `LoadSliders` calls at 52346+0x13F and 52382+0xB1. For a female of a race in
`[FemalePresets]`, right after the game's own `LoadSliders`:

1. skee's `CharGen.LoadPreset` (the data-only function the menu's Load Preset uses) puts the preset on the player;
2. `LoadSliders(menu, player, false)` gives the menu's bars the preset's values, as RaceMenu does;
3. the tint layers, face sliders, weight and any changed head part are put back as the preset had them, the body skin is
   set from the skin-tone layer, and the hair colour goes on RaceMenu's own colour record (`RaceMenu.esp` 000801).

The game then builds the face once. From the Preset slider this happens only for the race's first preset, so that entry is
now the curator's and the race's other presets stay SureAI's.

**Fallback:** both call sites must be the game's own call to 52409 on 1.7.104, else the 1.2 route stays (log: `female presets
load after it (1.2 route)`). That route also covers the menu opening on a female in a new game. Its delay is back to 1000.

**Log:** `Female preset '<name>' (<race>) put on before the face is built, <why>: N ms, N makeup layers on, body skin ..., hair ...`.

**Check in game:** no standard face before the preset; makeup and skin tone still there after a second; hair colour; slider
bars; the first and second entries of the Preset slider; switching to male and back.

**Not touched, noticed:** the male/unmapped neutral High Poly head is still set before the game's `LoadSliders`, which by the
code puts the race's first preset over it the first time each race is picked. Not checked in game.

In Patch Collection since 2026-12-29 16:43. Old DLL, ini and source: `E:/Zenderal-backups/2026-12-29-hph-1.5.0`.

**Verified in game (curator, 2026-12-29 16:46): "perfect they work".** The log shows all five races taking the preset before the
face was built, in 14-18 ms, with 14-15 makeup layers on and the preset's own skin tone, and no layer changing afterwards.
Not exercised in that log: the Preset slider, and the face colour after the menu closes and a loading screen (1.3.0's open
question, so `TintTrace` stays 1).

## 1.6.0: male defaults (2026-12-29)

**Request (curator):** the same for males, with these of their own presets:

| Race | Curator's file | Shipped as | Head |
|---|---|---|---|
| 013749 Starling | `Zen's Warlock` | `Male - Starling` | vanilla `MaleHeadWoodElf` |
| 013746 Half Arazealean | `Zen's Aza Male` | `Male - Half-Arazealean` | vanilla `MaleHeadNord` |
| 013748 Half Qyranian | `Zen's - Qyr Male` | `Male - Half-Qyranian` | High Poly |
| 013743 Half Aeterna | `Zen's Aeterna Male` | `Male - Half-Aeterna` | High Poly |
| 013741 Half Kilean | `Zen's Kile male` | `Male - Half-Kilean` | High Poly |

**The files:** `tools/01-build-default-presets.py --sex male`. The look is untouched. Only two things change: Starling's beard is
named by its local id (`Beards of Power.esp|000959`), and Kilean's `modNames` loses a plugin the list doesn't run. All head
parts exist, are male, and are valid for their race, except Starling's mouth (`MaleMouthHumanoidDefault` is not on that
race's list): RaceMenu skips it, so the race's own mouth stays. Sources: `E:/Zenderal-backups/2026-12-29-hph-1.6.0`.

**What the DLL needed beyond 1.5.0:**

- **The menu opening.** A new game opens it on a male Half Kilean, through a third `LoadSliders` call: `ProcessMessage`
  (52345) + 0x6E5, once the head parts are loaded. On 2026-12-29 the plugin's first look at the menu came before that call (no
  tint layers yet), so it no longer puts the neutral twin on there when the race has a preset. The call is wrapped and used
  once per new game (`kNewGame`); `showracemenu` and Enderal's later openings leave the player's face alone. If the build never
  comes, the 1.2 route loads the preset after 5 s.
- **Presets on a vanilla head.** `EraseStraySculpt` only follows a preset that wears a High Poly head. Before, it would have
  taken a vanilla-headed preset for a player who had left the High Poly head.

**Log:** `Male preset '<name>' (<race>) put on before the face is built, menu opened on a new game: ...`.

**Check in game:** the first male shown on a new game; all five male races; male to female and back on one race; reopening the
menu on a finished character must not change the face. **Unverified in game.**
