# DBVOSexDefaults

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenDBVOSexDefaults.dll` + male/female/silent JSON; live copy in Patch Collection
- **Block:** none

New game starts with the player voice silent (1.2.0, `silent.json` = male at volume 0); chargen switches to male ("Gary") or female ("Mer"); calls DBVO.dll `+0x2AC20`, pinned to 2.0.2.2 (TimeDateStamp `0x6AB06DCE`). The writable `default_options.json` lives in `Zenderal - Settings`: keep it = male.json before compiling. 1.1.0 unverified in game. **1.3.0 (2026-12-07):** a save made on the ship before character creation carries DBVO's silent profile in its co-save; the voice is now switched on whenever the race menu closes during MQP02 stage 7-16 (1.2.0 skipped it once `default_options.json` held a voice); **1.4.0**: also on loading a save made on the ship after character creation (MQP02 stage 17 to 115), which keeps the muted settings; unverified. **1.5.0 (2026-12-31):** also moves DBVO's own tasks (subtitle, voice line, NPC resume) from SKSE's `AddTask` queue to `AddUITask`, against the dialogue crash at `SkyrimSE.exe+0E49E52` ([below](#fixed-in-150-dbvos-subtitle-write-can-crash-the-dialogue-menu-2026-12-31)); tested on the real DBVO.dll outside the game, unverified in game

- **Source:** `src/DBVOSexDefaults/` (C++ in `src/`, build with `build.cmd`)
- **Ships:** **no plugin**: `SKSE/Plugins/ZenDBVOSexDefaults.dll` + `SKSE/Plugins/ZenDBVOSexDefaults/male.json` /
  `female.json`. The list also carries a `SKSE/Plugins/DBVO2/default_options.json` in `Zenderal - Settings`
  (see "Where the writes land"). MO2 mod `Zenderal - DBVO Sex Defaults`
- **FormID block:** none

## What it does

A new character starts with the DBVO voice settings for their sex. Male: the curator's "Gary" settings
(Enderal Final Voice Pack, volume 224, reverb 21, pitch 100). Female: the curator's "Gunslinger"
settings retuned on "Mer" (2026-10-18 18:08, `Save1`): legacy DBVO 1.0 Ciri pack `FearTcbCiri`,
volume 178, reverb 32, pitch 100 (90 until 2026-10-27: too deep), NPC response delay 1000 ms, resolve alias dialogue on. To change a profile, edit its JSON. It uses the same keys as DBVO's own
`default_options.json`.

## Why a plugin

DBVO 2.0.2.2 has one `default_options.json` for every new game and no idea of the player's sex. In
Enderal the sex is chosen in the RaceSex menu long after the new game has started, by which time
DBVO has already loaded its defaults. **[verified by disassembly, 2026-10-18]**

## How DBVO stores settings (DBVO.dll 2.0.2.2, TimeDateStamp `0x6AB06DCE`)

- `0x6FB0` registers co-save callbacks for uid `DBVO`: save `0x8830`, load `0x80F0`, revert `0x6FF0`.
- **Revert** (every new game and before every load) calls `0x2AC20` (open `default_options.json` and
  parse it into the live settings via `0x2BAD0`), then `0x2AEF0` (read only `always_use_default_options`).
- **Load** applies the save's `STNG` record. It then re-reads `default_options.json` if the record's
  or the file's `always_use_default_options` is set, in which case the file overrides the save.
- `0x2AC20` and `0x2AEF0` take no arguments.
- `STNG` record v10 layout, confirmed by parsing six real records to the exact byte: `u8 use_legacy_voice_over,
  u8 use_localized_mappings, str legacy_pack, str locale, u32 dialogue_volume, u32 dialogue_reverb,
  u8 hide_dialogue_tree, u8 (internal, 0x161C8F), str current_pack, u32 npc_response_delay,
  u8 resolve_alias_dialogue, u8 force_localized, u8 disable_player_subtitles, u8 always_use_default_options,
  u8 (internal, 0x161C94), u32 dialogue_pitch`. `str` = `u32 length + bytes`. The Gary/Gunslinger values
  were decoded from `Save14` (Gary, 2026-10-17 23:30) and `Save16` (Gunslinger, 2026-10-17 22:20).
  Gunslinger's newer autosaves (2026-10-18) hold DBVO's stock values again.

## Mechanism

On `kNewGame`, and again when the RaceSex menu closes on that new game, a main-thread task reads the
player's sex, copies `male.json` or `female.json` over `Data/SKSE/Plugins/DBVO2/default_options.json`
(only if it differs), and calls DBVO's `0x2AC20`. The `kNewGame` step matters because Enderal's
prologue is played before character creation, as the default male player, and DBVO voices it.

**Postmortem (1.0.0 → 1.1.0, 2026-10-18):** 1.0.0 applied a profile only when the RaceSex menu closed.
Each chargen on the curator's machine rewrote the shipped `default_options.json`, and the compile packed
it holding the *female* profile (the last chargen was a female test character). Users' new games then
ran the prologue on the female voice, reported as "male character with female voice". 1.1.0 also
applies at `kNewGame`, so the shipped file's content no longer decides anything.
**Before every compile, check that `Zenderal - Settings/SKSE/Plugins/DBVO2/default_options.json` is
still `male.json`**: every chargen on this machine overwrites it. The new settings are live at once, and the first save
stores them in DBVO's own record. Any save load disarms the plugin, so later RaceSex visits (e.g.
`showracemenu`) and every existing save are left alone. Player changes in DBVO's menu persist as normal.
`always_use_default_options` stays `false` in both profiles. Setting it would make the file override
every save.

The call is pinned: `DBVO.dll` must have TimeDateStamp `0x6AB06DCE` and the 18 prologue bytes at
`+0x2AC20` must match. On any other build the file is still written, so the *next* new game picks it
up through revert, but nothing is called and the log says so. **Re-check both values after every
DBVO update.**

## Where the writes land

Under MO2 the write goes to whichever mod's `default_options.json` wins. DBVO's own copy belongs to the
Nexus download, and changing it would break the Wabbajack match. So `Zenderal - Settings` (No Match
Include, MO2 row 44, above `Dragonborn Voice Over 2` at row 50) carries a copy that takes the writes.

## Limits

- Saves made with no DBVO record (before DBVO 2 was installed) get whatever profile was written last,
  through revert. Every save made since then has its own record.
- ~~A player who will pick female hears the male profile during the prologue.~~ Since 1.2.0 the
  prologue is silent instead (below).

## 1.2.0: silent until character creation (2026-10-27)

Curator's request: no player voice before the character exists. `kNewGame` now applies `silent.json`
(`male.json` with `dialogue_volume` 0, generated from it — keep the two identical apart from that line)
instead of the male profile, and the RaceSex menu closing applies male or female as before. Volume 0
rather than an empty pack: DBVO keeps running exactly as configured, only inaudible, and the subtitles stay.
A save made before character creation stores the silent settings; on load the plugin is disarmed, so the
RaceSex close also switches when `default_options.json` still holds `silent.json` (the voice was never
switched on). The shipped `default_options.json` stays `male.json`: if the plugin ever fails, players get
the old male default, never a voice stuck at 0. Both copies (Patch Collection, which loads, and the
disabled standalone mod) replaced; backup `E:/Zenderal-backups/2026-10-27-dbvo-silent-prologue/`.
**Unverified in game:** a new game should log `DBVO reloaded its defaults: silent profile is live`, then
`male`/`female profile is live` when the RaceSex menu closes.

**Status:** 1.0.0 worked for a female chargen (curator, 2026-10-18). **1.1.0 (new-game apply) is
unverified in game.** On a new game the log should show `new game: player is male` and
`DBVO reloaded its defaults: male profile is live`. To check, look in `ZenDBVOSexDefaults.log` (`My Games/Skyrim Special
Edition/SKSE/`) for `DBVO reloaded its defaults: female profile is live` after a female chargen.

## 1.3.0 (2026-12-07): saves made before character creation

Curator: after character creation, no player voice to Sirius. Testing from a save made on the ship before the
race menu: that save's DBVO co-save holds the silent profile (volume 0), restored on load. 1.2.0 only switched
the voice on for such a save if `default_options.json` still held `silent.json`, but an earlier session's new
game had already left `male.json` there (Settings' copy last written 11:35, before every test that day), so it
did nothing and the voice stayed at 0. 1.3.0 also switches it on when the race menu closes while MQP02 is
running at stage 7-16 (Enderal's own character creation; 17 = done). `ApplyProfile` reloads DBVO's defaults
even when the file already holds the profile. Unverified in game.

## 1.4.0 (2026-12-07): saves made on the ship after character creation

Test of 1.3.0: still silent, but that test loaded a save made after the race menu (no race-menu line in the log;
ZenDBVOLipSync saw DBVO start the player voice once, for a "..." line). Saves made during today's tests carry
DBVO's muted settings in their co-save and never show the race menu again. 1.4.0 applies the player's profile
on `kPostLoadGame` while MQP02 is running past stage 17 (the ship, after character creation, until 115).
Saves made after leaving the ship with the voice muted are not repaired: set the volume in DBVO's MCM.
Unverified in game.

## Fixed in 1.5.0: DBVO's subtitle write can crash the dialogue menu (2026-12-31)

Two identical crashes at `SkyrimSE.exe+0E49E52` (ID 88580+0x122), both while the main thread drew the dialogue menu:
the curator's on 2026-11-29 (Tilda's shop line) and a player's on 2026-12-31 (new install, first talk with the father).

**What the logs show [verified]**
- The field is `SubtitleText` in Vel'dun's `dialoguemenu.swf` (x 17580, inner width 15920 twips, the same in both stacks).
- The text iterator on the stack stands at character 0 with format-run index -1: there is a character but no format for it.
  The character is a space in the player's log and `W` in the curator's.
- `HideDialogueText` sets the field to one space. `ShowDialogueText` puts the line in it ("What do you have?" for Tilda's shop).
  DBVO 2.0.2.2 calls both (`0x61400` show, `0x51890` hide). The game calls them too, for NPC lines.
- DBVO queues those calls at `0x6CE89` (`call [rax+8]`) = SKSE `AddTask`. That queue is drained by the main loop and by ID 36588,
  and our DLLs' `AddTask` lines come from worker threads in the log. `AddUITask` is drained in ID 82082, right before the menu
  draw (36555) and on the same thread.
- The silent profile does not avoid it: it sets the volume to 0, and DBVO still shows the player's line.

**Inferred, not proven:** that DBVO's write and the draw overlapped in these two sessions. No DBVO code is on the stack.

**The fix (1.5.0, the curator's choice).** At `kDataLoaded`, after the TimeDateStamp check and a 13-byte check at `DBVO.dll+0x6CE7F`, the
DLL changes the byte at `+0x6CE8B` from `08` to `10`: `call [rax+8]` (`AddTask`) becomes `call [rax+0x10]` (`AddUITask`). Another DBVO build
is left alone and the log says so. The player's subtitle stays, and existing saves are covered.
- `0x6CCA0` is DBVO's only way to queue work: start the line (`0x61400`), hide the subtitle (`0x51890`), the 100 ms step (`0x51510`) and
  the diagnostics. All of it now runs on the main thread, right before the menu draw.
- SKSE holds the UI queue's lock while a task runs (its `AddTask` drain does not). DBVO's own code in those tasks has no waits or file reads, only
  logger and first-use locks, so nothing in them waits on another thread. **[verified by disassembly]**
- The task object fits: both queues call `Run` at vtable +0 and `Dispose` at +8. The real `DBVO.dll` was loaded outside the game with a stand-in
  task interface: before the patch the task arrived at `AddTask`, after it at `AddUITask`, and it ran once and was freed both times. **[verified]**
- **To check in game:** the log line `DBVO's tasks ... moved to SKSE's UI queue at +6CE7F`; a voiced player line plays with its subtitle; the
  NPC answers after it; skipping the line and leaving the dialogue mid-line still work.

**Not used:** `"disable_player_subtitles": true` in `male.json`, `female.json`, `silent.json` and Settings' `default_options.json`. It gates the show
call (`0x9800`), and the hide call only follows a show. The player's line would no longer be shown while spoken, and existing saves
keep their own setting (co-save `STNG`).
