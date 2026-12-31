# DBVOPlayerLipSync

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenDBVOLipSync.dll` + CCC `SD_user.ini`
- **Block:** none

Player mouth plays each DBVO line's real `.lip` (file = XXH64 of the prompt); CCC's letter-guessed fallback off (`[Performance]`, not `[Direction]`). **1.1.0 (2026-12-07): the player's face is reset to neutral when the dialogue menu closes and again 1 s later** (expression override cleared + `BSFaceGenAnimationData::Reset`, as Papyrus `ResetExpression`; stuck expressions after dialogue, curator), `[Expression]` log lines, `ResetExpressionAfterDialogue` in the ini; live copy in Patch Collection. Unverified in game

- **Source:** `src/DBVOPlayerLipSync/` (C++ in `src/`, build with `build.cmd`; `tools/lipdump.py`)
- **Ships:** **no plugin** — `SKSE/Plugins/ZenDBVOLipSync.dll` + `ZenDBVOLipSync.ini`, and CCC's
  `SKSE/Plugins/SD_user.ini`. MO2 mod `Zenderal - DBVO Player Lip Sync`
- **FormID block:** none

## What it does

The player's mouth plays the voice line's real `.lip` track while DBVO speaks it.
Cinematic Conversation Camera's (CCC, `SceneDirector.dll` 1.5.0) Lip Sync Fallback is turned off.

## Why

Two facts from CCC's own diagnostics in `SceneDirector.log` (2026-10-17) **[verified]**:

1. **Nothing reaches the player's mouth from DBVO 2.0.2.2.** During a conversation, before the
   player's first line: `NOTHING wrote the player's viseme track this conversation (0 slots, peak
   0.000)`. Slots light only once CCC logs `LipSync: driving the player's mouth`. DBVO.dll does have
   `[lip] prepared/attached` code, but it does not show on the face here. CCC's `SpeakSound` watch
   never logged a player line, because DBVO does not go through the console command (the string
   `SpeakSound` is absent from `DBVO.dll`).
2. **CCC's fallback guesses.** It builds mouth "positions" from the subtitle's a–z letters, spaces
   them evenly, and uses its own length estimate. "I'm new in the city…" was logged as `67 positions
   over 3.76s`, but the recording decodes to 4.37 s and its `.lip` speech ends at 4.47 s. The mouth
   was running about 15% fast, on shapes that weren't timed to the syllables.

The DLL replaces the fallback, and `SD_user.ini` turns it off. Both together, or two writers fight
over one mouth.

### Trap: CCC's key is in `[Performance]`

`bSynthLipSync` sits under **`[Performance]`** in `SD.ini`, not `[Direction]` (the comment block
above it reads as if it belonged to the camera section). The first build of this patch wrote it
under `[Direction]`, and CCC kept `synthesis ENABLED`. Check the log line `LipSync: synthesis ...`
after any change.

## How the DLL works

- **Line start:** one of the player's two `HighProcessData::soundHandles` starts playing (engine
  `IsPlaying()`) while `MenuTopicManager::menuOpen`. The text is `lastSelectedDialogue->topicText`.
- **File:** `Sound\DBVO\<pack>\<XXH64(text), seed 0, upper hex>.fuz`. All 6 lines from the CCC log
  matched **[verified]**, including Enderal's `>> ` prefix kept verbatim. Every folder under
  `Data/Sound/DBVO` is searched (the two installed packs share no filenames), or only
  `VoicePack=` when it is set. A self-check of two real hashes is logged at startup.
- **Playback:** linear interpolation between 30 fps frames, written to the player's
  `BSFaceGenAnimationData::phenomeKeyFrame` (the channel the `mfg phoneme` console command uses)
  under its lock. Zeroed when the track ends, the handle stops (a skipped line), the menu closes or
  the next line starts.
- **INI** (`ZenDBVOLipSync.ini`): `OffsetMs` (positive = mouth later), `Strength` (%), `FrameRate`
  (raise it if DBVO's dialogue pitch is above 100), `VoicePack`, `Log`.
- **Log:** `My Games\Skyrim Special Edition\SKSE\ZenDBVOLipSync.log` gets one line per player line:
  the frames and file found, or why nothing was played.

**Built clean; not yet verified in game.** Things to check first if it does nothing:

- The log has no line at all when you speak → the player's sound handles never showed DBVO's voice.
  The start trigger needs another source.
- `no ….fuz` → the prompt text differs from what DBVO hashed (DBVO also logs a `raw=` variant).

## Face reset after dialogue (1.1.0, 2026-12-07)

Curator's report: the player's facial expression often stayed stuck after a conversation. Nothing in the
list takes a dialogue mood off the player again (the engine's dialogue emotion, CCC or an expression mod
may leave it on). When `MenuTopicManager::menuOpen` goes from true to false, the same per-frame
`PlayerCharacter::Update` tick now does what Papyrus `ResetExpression` does: under the face data's lock it
clears the expression override, then calls `BSFaceGenAnimationData::Reset(0, expression, modifiers +
phonemes, custom, eyes open)` (ID 26586). It does it once more 1 s later (`ResetAgainAfterSeconds`) in
case a mod puts the mood back as the menu closes; opening another dialogue cancels the second reset.
Every reset logs `[Expression] face reset (...): expression was N[, override on]` in `ZenDBVOLipSync.log`
— N is the strongest mood index before the reset (7 = neutral), so the log shows whether a mood was stuck.

ini: `ResetExpressionAfterDialogue=1` (0 turns it off), `ResetAgainAfterSeconds=1` (0 = only once).
Live copy in Patch Collection. **Unverified in game.**

## The `.lip` format

Reverse-engineered from the pack. `tools/lipdump.py` decodes every one of the 3551 files and asserts
the sizes.

- `.fuz` = `FUZE` | u32 1 | u32 lipSize | lip | xWMA RIFF audio
- `.lip` = u32 1 | u32 decodedSize | u32 13 | body. The body is zero-run compressed: `00 <u16 n>` is
  n zero bytes, and any other byte is a literal.
- The decoded body is u32 frames | i32 (unknown, −12..0) | u32 16 | frames × 33 float32.
  `decodedSize == len(decoded) + 16` in every file.
- Each frame holds 16 phoneme weights in the engine's `BSFaceGenKeyframeMultiple::Phoneme` order
  (Aah BigAah BMP ChJSh DST Eee Eh FV I K N Oh OohQ R Th W), then the 17 modifiers in `Modifier` order
  (blink L/R, brow down/in/up L/R, look ×4, squint L/R, head pitch/roll/yaw). The order is confirmed
  by "Is there any news?", which decodes to Eh/Eee → Th/DST → Eh → Eee+N → N→OohQ → DST.
- Frames run at **30 fps**: frames = 30.56 × audio seconds + 10 across the pack, and speech ends
  within about 0.1 s of the decoded audio length.

## Side finding

`Fix Lip Sync` (Nexus 75951) is a **32-bit Skyrim LE** DLL (PE machine `0x14c`, built against SKSE
1.7.3). `skse64.log`: `couldn't load plugin LipSyncFix.dll (Error 193)`. It does nothing in this list.

## Better Facial Animations off for the player (2026-12-09)

The curator: "half the time I leave a conversation and my character's mouth is just wide open"; the 1.1.0 face reset did
not help. Two plugins drove the player's mouth on DBVO lines: this DLL (the line's `.lip`, through the engine's
`BSFaceGenAnimationData`) and Better Facial Animations with `PlayerFacialAnimations=1`, which deforms the head mesh
itself ("Direct frames"). Its log shows player lines ended at 0.17-0.25 s of 2-3 s recordings, when the player skipped
a line or the menu closed. A Direct deformation cut short is not in `BSFaceGenAnimationData`, so 1.1.0's
`Reset` (which does fire: `[Expression] face reset (dialogue closed)`) cannot clear it.

`Zenderal - Settings` now ships `SKSE/Plugins/BetterFacialAnimations.ini` = BFA's own file with
`PlayerFacialAnimations=0` ("0 keeps native player lip-sync; NPCs are unaffected"). The player's mouth is this DLL's
alone; NPCs keep BFA. The player loses BFA's brows, eyes and emotions while speaking. Settings outranks Better Facial
Animations in Ultra and co-op. Re-copy after a BFA update (its `IniVersion` may change). Unverified in game.
